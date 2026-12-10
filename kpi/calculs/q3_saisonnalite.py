"""Q3 · Saisonnalité de chaque année : feux et danger (IFM) mois par mois, 2020-2025.

Question : la saison des feux a-t-elle la même forme chaque année, ou certaines années ont-elles
un pic de printemps (mars-mai) que le seuil IFM ne couvre pas ?

Ce que le script produit :
1. le nombre de feux par mois, une ligne par année ;
2. la part des feux par saison (printemps mars-mai, été juin-septembre, reste de l'année) ;
3. l'IFM moyen par mois, une ligne par année (le danger météo suit-il la même forme ?) ;
4. la composante saisonnière STL de chaque année (statsmodels, cycle de 12 mois) : la forme de la
   saison telle que la décomposition l'estime année par année (seasonal=7 laisse la forme évoluer
   d'une année à l'autre) ;
5. deux graphiques :
   - /tmp/q3_saisonnalite.png : cartes de chaleur année × mois (feux, puis IFM moyen) ;
   - /tmp/q3_saisonnalite_annees.png : un petit graphique par année, les feux de chaque mois
     comparés à une année moyenne (moyenne 2020-2025 du même mois).

Lancement (même conteneur que q3_decomposition.py) :
    Get-Content kpi\\calculs\\q3_saisonnalite.py | docker compose exec -T streamlit python - 77
    docker compose cp streamlit:/tmp/q3_saisonnalite.png kpi\\calculs\\q3_saisonnalite.png
    docker compose cp streamlit:/tmp/q3_saisonnalite_annees.png kpi\\calculs\\q3_saisonnalite_annees.png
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
MOIS = ["jan", "fév", "mar", "avr", "mai", "juin", "juil", "août", "sep", "oct", "nov", "déc"]
TEXTE = "#252423"
GRILLE = "#e1dfdd"
moteur = create_engine(os.environ["DATABASE_URL"])

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)


def lire(sql: str, **parametres) -> pd.DataFrame:
    with moteur.connect() as connexion:
        return pd.read_sql(text(sql), connexion, params=parametres)


# ------------------------------------------------------------------ données
jours = lire(
    """
    SELECT jour, ifm_max, nb_feux
    FROM marts.fait_danger_jour
    WHERE code_departement = :d
    """,
    d=DEPARTEMENT,
)
jours["jour"] = pd.to_datetime(jours["jour"])
jours["annee"] = jours["jour"].dt.year
jours["mois"] = jours["jour"].dt.month

feux = jours.pivot_table(index="annee", columns="mois", values="nb_feux", aggfunc="sum").reindex(columns=range(1, 13))
ifm = jours.pivot_table(index="annee", columns="mois", values="ifm_max", aggfunc="mean").reindex(columns=range(1, 13))
feux.columns = ifm.columns = MOIS
print(f"Département {DEPARTEMENT} : {len(feux)} années, {int(jours['nb_feux'].sum())} feux.\n")

# ------------------------------------------------------------------ 1. feux par mois
tableau = feux.fillna(0).astype(int)
tableau["total"] = tableau.sum(axis=1)
print("=== 1. Feux par mois et par année")
print(tableau.to_string(), "\n")

# ------------------------------------------------------------------ 2. part par saison
saisons = pd.DataFrame({
    "printemps (mars-mai)": feux[["mar", "avr", "mai"]].sum(axis=1),
    "été (juin-sept)": feux[["juin", "juil", "août", "sep"]].sum(axis=1),
    "reste de l'année": feux[["jan", "fév", "oct", "nov", "déc"]].sum(axis=1),
})
parts = saisons.div(saisons.sum(axis=1), axis=0).mul(100).round(0).astype(int)
print("=== 2. Part des feux par saison (%)")
print(parts.to_string())
print("Mois du pic de chaque année :",
      ", ".join(f"{a} : {m} ({int(feux.loc[a, m])} feux)" for a, m in feux.idxmax(axis=1).items()), "\n")

# ------------------------------------------------------------------ 3. IFM moyen par mois
print("=== 3. IFM moyen par mois et par année (maximum des mailles du département, D39)")
print(ifm.round(1).to_string(), "\n")

# ------------------------------------------------------------------ 4. composante saisonnière STL
serie = jours.set_index("jour")["nb_feux"].resample("MS").sum()
if len(serie) >= 3 * 12:
    stl = STL(serie, period=12, seasonal=7).fit()
    saisonnier = stl.seasonal.to_frame("s")
    saisonnier["annee"], saisonnier["mois"] = saisonnier.index.year, saisonnier.index.month
    forme = saisonnier.pivot_table(index="annee", columns="mois", values="s").round(1)
    forme.columns = MOIS
    print("=== 4. Composante saisonnière STL (feux en plus ou en moins par rapport à la moyenne de l'année)")
    print(forme.to_string())
    print("Lecture : une valeur positive en mars-mai qui grandit d'une année à l'autre = la saison se")
    print("décale vers le printemps ; des valeurs stables = même forme chaque année.\n")
else:
    print("=== 4. STL non calculée : il faut au moins 3 années complètes.\n")

# ------------------------------------------------------------------ graphique 1 : cartes de chaleur
figure, axes = plt.subplots(2, 1, figsize=(11, 7.5))
for axe, donnees, titre, couleurs, format_ in [
    (axes[0], feux, "Feux par mois", "Oranges", "{:.0f}"),
    (axes[1], ifm, "IFM moyen par mois", "Purples", "{:.0f}"),
]:
    image = axe.imshow(donnees.values, cmap=couleurs, aspect="auto")
    axe.set_xticks(range(12), MOIS)
    axe.set_yticks(range(len(donnees)), donnees.index)
    axe.set_title(titre, loc="left", fontsize=12, color=TEXTE, fontweight="bold")
    axe.tick_params(length=0, colors=TEXTE)
    for cote in axe.spines.values():
        cote.set_visible(False)
    seuil_texte = (donnees.max().max() or 1) * 0.6
    for i in range(donnees.shape[0]):
        for j in range(12):
            valeur = donnees.iat[i, j]
            if pd.notna(valeur):
                axe.text(j, i, format_.format(valeur), ha="center", va="center", fontsize=9,
                         color="white" if valeur > seuil_texte else TEXTE)
    axe.add_patch(plt.Rectangle((1.5, -0.5), 3, len(donnees), fill=False, edgecolor=TEXTE, linewidth=1.2,
                                linestyle="--"))
    figure.colorbar(image, ax=axe, shrink=0.8)
figure.suptitle(f"Saisonnalité de chaque année, département {DEPARTEMENT} (cadre pointillé : printemps, mars-mai)", x=0.01, ha="left", fontsize=13,
                color=TEXTE)
figure.tight_layout()
figure.savefig("/tmp/q3_saisonnalite.png", dpi=130)

# ------------------------------------------------------------------ graphique 2 : une année par panneau
moyenne = feux.fillna(0).mean()
annees = list(feux.index)
colonnes = 3
lignes = -(-len(annees) // colonnes)
figure, axes = plt.subplots(lignes, colonnes, figsize=(12, 3.2 * lignes), sharey=True)
axes = axes.ravel()
for axe, annee in zip(axes, annees):
    valeurs = feux.loc[annee].fillna(0)
    couleurs = ["#e06425" if m in ("mar", "avr", "mai") else "#8a8886" for m in MOIS]
    axe.bar(range(12), valeurs, color=couleurs, width=0.75)
    axe.plot(range(12), moyenne.values, color=TEXTE, linewidth=1.5, linestyle="--", label="année moyenne")
    axe.set_title(f"{annee} · {int(valeurs.sum())} feux · printemps {parts.loc[annee].iloc[0]} %",
                  loc="left", fontsize=10, color=TEXTE)
    axe.set_xticks(range(12), [m[0].upper() for m in MOIS])
    axe.grid(axis="y", color=GRILLE)
    axe.set_axisbelow(True)
    for cote in ("top", "right"):
        axe.spines[cote].set_visible(False)
for axe in axes[len(annees):]:
    axe.set_visible(False)
axes[0].legend(frameon=False, fontsize=9)
axes[0].set_ylabel("feux")
figure.suptitle(f"Feux par mois, chaque année comparée à l'année moyenne (orange : mars-mai), "
                f"département {DEPARTEMENT}", x=0.01, ha="left", fontsize=12, color=TEXTE)
figure.tight_layout()
figure.savefig("/tmp/q3_saisonnalite_annees.png", dpi=130)
print("Graphiques : /tmp/q3_saisonnalite.png et /tmp/q3_saisonnalite_annees.png")
