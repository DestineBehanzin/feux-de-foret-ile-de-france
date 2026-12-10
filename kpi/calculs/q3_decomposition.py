"""Q3 · Décomposition temporelle (STL) des feux et du danger, puis analyse des résidus.

Question : une fois retirée la saisonnalité (plus de feux l'été) et la tendance, que reste-t-il ?
Les mois où il y a plus (ou moins) de feux que prévu ont-elles un point commun : un danger
météo plus fort que d'habitude, des vacances scolaires, une commune précise ?

Méthode : STL (Seasonal-Trend decomposition using LOESS, bibliothèque statsmodels) sur des séries
mensuelles du département, cycle de 12 mois.
- feux : nombre de feux du mois ;
- ifm : IFM moyen du mois (maximum des cases du département, D39) ;
- jours_vacances : jours de vacances scolaires (zone C) dans le mois, hors confinement et sorties
  limitées à 10 km (staging.stg_vacances_scolaires, D42).
Résidu = valeur observée − (tendance + saisonnalité).

Lancement (le conteneur streamlit a déjà DATABASE_URL et pandas) :
    docker compose exec streamlit pip install statsmodels matplotlib
    Get-Content kpi\\calculs\\q3_decomposition.py | docker compose exec -T streamlit python - 77
Le graphique est écrit dans /tmp/q3_decomposition.png du conteneur :
    docker compose cp streamlit:/tmp/q3_decomposition.png kpi\\calculs\\q3_decomposition.png
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402
from statsmodels.tsa.seasonal import STL  # noqa: E402

DEPARTEMENT = sys.argv[1] if len(sys.argv) > 1 else "77"
SORTIE = "/tmp/q3_decomposition.png"
moteur = create_engine(os.environ["DATABASE_URL"])


def lire(sql: str, **parametres) -> pd.DataFrame:
    with moteur.connect() as connexion:
        return pd.read_sql(text(sql), connexion, params=parametres)


# ------------------------------------------------------------------ données journalières
jours = lire(
    """
    SELECT jour, ifm_max, nb_feux
    FROM marts.fait_danger_jour
    WHERE code_departement = :d
    """,
    d=DEPARTEMENT,
)
vacances = lire(
    """
    SELECT jour
    FROM staging.stg_vacances_scolaires   -- dates corrigées (D42)
    WHERE vacances_zone_c AND NOT confinement AND NOT sorties_limitees_10_km
    """
)
feux = lire(
    """
    SELECT date_alerte AS jour, nom_commune, surface_parcourue_ha
    FROM marts.fait_feux
    WHERE code_departement = :d
    """,
    d=DEPARTEMENT,
)
jours["jour"] = pd.to_datetime(jours["jour"])
jours["vacances"] = jours["jour"].isin(pd.to_datetime(vacances["jour"]))
feux["jour"] = pd.to_datetime(feux["jour"])

# ------------------------------------------------------------------ séries mensuelles
# Le mois plutôt que la semaine : avec 209 feux en 6 ans, la plupart des semaines n'en ont aucun,
# et la saisonnalité se lit mal. 72 mois donnent 6 cycles de 12.
mois = (
    jours.set_index("jour")
    .resample("MS")
    .agg({"nb_feux": "sum", "ifm_max": "mean", "vacances": "sum"})
    .rename(columns={"nb_feux": "feux", "ifm_max": "ifm", "vacances": "jours_vacances"})
)
mois = mois[mois["ifm"].notna()]
print(f"Département {DEPARTEMENT} : {len(mois)} mois, de {mois.index.min():%m/%Y} à {mois.index.max():%m/%Y}, "
      f"{int(mois['feux'].sum())} feux.\n")
if len(mois) < 3 * 12:
    sys.exit("Il faut au moins trois années complètes pour une décomposition fiable sur 12 mois.")

# Décomposition de chaque série : tendance + saisonnalité (cycle de 12 mois) + résidu.
stl = {nom: STL(mois[nom], period=12, seasonal=7).fit() for nom in ["feux", "ifm", "jours_vacances"]}
mois["feux_attendus"] = stl["feux"].trend + stl["feux"].seasonal
for nom, resultat in stl.items():
    mois[f"residu_{nom}"] = resultat.resid


def force_saison(resultat) -> float:
    """Part de la variation (hors tendance) expliquée par la saisonnalité : 0 = aucune, 1 = toute."""
    return max(0.0, 1 - resultat.resid.var() / (resultat.resid + resultat.seasonal).var())


# ------------------------------------------------------------------ résultats
print("=== 1. Force de la saisonnalité (0 = aucune, 1 = toute la variation)")
print(f"Feux : {force_saison(stl['feux']):.2f}   IFM : {force_saison(stl['ifm']):.2f}\n")

print("=== 2. Qu'est-ce qui accompagne les mois anormaux en feux, une fois la saison retirée ?")
print(f"Corrélation résidu des feux / résidu de l'IFM : {mois['residu_feux'].corr(mois['residu_ifm']):.2f}")
print(f"Corrélation résidu des feux / résidu des jours de vacances : "
      f"{mois['residu_feux'].corr(mois['residu_jours_vacances']):.2f}")
print("(proche de 0 : pas de lien ; positive : un mois plus sec, ou avec plus de vacances que d'habitude,")
print(" a plus de feux que la saison ne le prévoit. Le résidu des vacances vient surtout du déplacement")
print(" des vacances de printemps entre avril et mai selon les années.)\n")

print("=== 3. Les mois avec beaucoup plus de feux que prévu")
lignes = []
for debut, ligne in mois.sort_values("residu_feux", ascending=False).head(8).iterrows():
    feux_mois = feux[(feux["jour"].dt.year == debut.year) & (feux["jour"].dt.month == debut.month)]
    communes = feux_mois["nom_commune"].value_counts().head(2)
    lignes.append({
        "mois": f"{debut:%m/%Y}",
        "feux": int(ligne["feux"]),
        "attendus": round(ligne["feux_attendus"], 1),
        "IFM moyen": round(ligne["ifm"], 1),
        "écart IFM": round(ligne["residu_ifm"], 1),
        "jours de vacances": int(ligne["jours_vacances"]),
        "1 ha ou plus": int((feux_mois["surface_parcourue_ha"] >= 1).sum()),
        "communes": ", ".join(f"{c} ({n})" for c, n in communes.items()),
    })
print(pd.DataFrame(lignes).to_string(index=False))
print("(écart IFM : danger du mois au-dessus (+) ou au-dessous (-) de ce que la saison prévoit)\n")

print("=== 4. Les mois avec beaucoup moins de feux que prévu")
creux = mois.sort_values("residu_feux").head(5)
creux = creux.assign(mois=creux.index.strftime("%m/%Y"))[["mois", "feux", "feux_attendus", "ifm", "residu_ifm", "jours_vacances"]]
print(creux.round(1).to_string(index=False))

# ------------------------------------------------------------------ graphique
figure, axes = plt.subplots(4, 1, figsize=(11, 9), sharex=True)
axes[0].bar(mois.index, mois["feux"], width=25, color="#b3b3b3", label="Feux observés")
axes[0].plot(mois.index, mois["feux_attendus"], color="#e06425", label="Attendus (tendance + saison)")
axes[0].legend(loc="upper left", frameon=False)
axes[0].set_title(f"Feux par mois, département {DEPARTEMENT}", loc="left")
axes[1].plot(mois.index, stl["feux"].seasonal, color="#e06425")
axes[1].set_title("Saisonnalité des feux", loc="left")
axes[2].bar(mois.index, mois["residu_feux"], width=25,
            color=["#c14e18" if r > 0 else "#b3b3b3" for r in mois["residu_feux"]])
axes[2].set_title("Résidu des feux : ce que la saison n'explique pas", loc="left")
axes[3].plot(mois.index, mois["residu_ifm"], color="#605e5c")
axes[3].axhline(0, color="#c8c6c4", linewidth=0.8)
axes[3].set_title("Résidu de l'IFM : danger plus ou moins fort que d'habitude", loc="left")
for axe in axes:
    axe.spines[["top", "right"]].set_visible(False)
figure.tight_layout()
figure.savefig(SORTIE, dpi=130)
print(f"\nGraphique : {SORTIE}")
