"""Évolution de l'indice de danger (IFM) d'une commune sur 2020-2025, toute l'année ou en été.

Page de Sandrine YAO. L'IFM est donné par maille de 0,25° : une commune prend l'IFM de la maille
qui contient son centre (marts.dim_commune). Lit staging.stg_ifm, marts.dim_commune,
marts.fait_danger_jour et marts.fait_feux.
"""
import altair as alt
import pandas as pd
import streamlit as st

from db import requete
from style import COULEUR_77, COULEUR_AUTRES

SEUIL_ELEVE = 21.3
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
DEPARTEMENTS = {"77": "77 · Seine-et-Marne", "91": "91 · Essonne", "78": "78 · Yvelines", "95": "95 · Val-d'Oise"}

st.set_page_config(page_title="Danger par commune", page_icon=":material/thermostat:", layout="wide")
st.title("Le danger d'une commune, de 2020 à 2025", icon=":material/thermostat:")
st.caption(
    "L'indice de danger météo (IFM) est calculé sur une grille de cases d'environ 28 km × 18 km : "
    "une commune prend la valeur de la case qui contient son centre. Le trait en pointillé marque "
    "IFM = 21,3, seuil de référence du projet (décision D40)."
)

# ---------------------------------------------------------------- filtres
filtres = st.container(border=True)
filtres.markdown("**:material/tune: Filtres**")
col1, col2 = filtres.columns(2)
departement = col1.selectbox("Département", list(DEPARTEMENTS), format_func=DEPARTEMENTS.get)
communes = requete(
    """
    SELECT code_insee, nom_commune, nb_feux, latitude_maille, longitude_maille
    FROM marts.dim_commune
    WHERE code_departement = :departement AND latitude_maille IS NOT NULL
    ORDER BY nb_feux DESC, nom_commune
    """,
    departement=departement,
)
codes = communes["code_insee"].tolist()
libelles = {
    r.code_insee: f"{r.nom_commune} ({r.code_insee}) · {r.nb_feux} feu(x)" for r in communes.itertuples()
}
defaut = codes.index("77186") if "77186" in codes else 0
code = col2.selectbox(
    "Commune (classées par nombre de feux)", codes, index=defaut, format_func=libelles.get
)

col1, col2 = filtres.columns(2)
periode = col1.radio("Période de l'année", ["Toute l'année", "Été (juin à septembre)"], horizontal=True)
choisie = communes[communes["code_insee"] == code].iloc[0]

ifm = requete(
    """
    SELECT i.jour, i.ifm
    FROM staging.stg_ifm AS i
    JOIN marts.dim_commune AS c
      ON i.latitude = c.latitude_maille AND i.longitude = c.longitude_maille
    WHERE c.code_insee = :code
    """,
    code=code,
)
departement_jour = requete(
    "SELECT jour, ifm_max FROM marts.fait_danger_jour WHERE code_departement = :departement",
    departement=departement,
)
feux = requete(
    "SELECT annee, count(*) AS feux FROM marts.fait_feux WHERE code_insee = :code GROUP BY annee",
    code=code,
)

jours = ifm.merge(departement_jour, on="jour", how="inner")
jours["jour"] = pd.to_datetime(jours["jour"])
jours["annee"] = jours["jour"].dt.year
jours["mois"] = jours["jour"].dt.month
toutes_annees = sorted(jours["annee"].unique().tolist())
annees = col2.multiselect("Années", toutes_annees, default=toutes_annees)

jours = jours[jours["annee"].isin(annees)]
if periode.startswith("Été"):
    jours = jours[jours["mois"].between(6, 9)]
if jours.empty:
    st.warning("Aucun jour ne correspond aux filtres choisis : ajoute une année.")
    st.stop()

voisines = int(
    (
        (communes["latitude_maille"] == choisie.latitude_maille)
        & (communes["longitude_maille"] == choisie.longitude_maille)
    ).sum()
) - 1
filtres.caption(
    f"{choisie.nom_commune} est dans la case {float(choisie.latitude_maille):.2f}° N, "
    f"{float(choisie.longitude_maille):.2f}° E, ".replace(".", ",")
    + f"partagée avec {voisines} autre(s) commune(s) du département : elles ont exactement le même indice."
)

# ---------------------------------------------------------------- chiffres
jours_eleves = int((jours["ifm"] >= SEUIL_ELEVE).sum())
jours_eleves_dep = int((jours["ifm_max"] >= SEUIL_ELEVE).sum())
col1, col2, col3 = st.columns(3, border=True)
col1.metric("Indice moyen de la commune", f"{jours['ifm'].mean():.1f}".replace(".", ","), icon=":material/thermostat:")
col2.metric("Jours à IFM ≥ 21,3", jours_eleves, icon=":material/notifications_active:")
col2.caption(f"soit {100 * jours_eleves / len(jours):.1f} % des jours".replace(".", ","))
col3.metric("Jours d'alerte du département", jours_eleves_dep, icon=":material/map:")
col3.caption("IFM maximum des cases du département (décision D39)")

# ---------------------------------------------------------------- évolution mensuelle
carte_mois = st.container(border=True)
carte_mois.markdown("**Évolution du danger, mois par mois**")
par_mois = (
    jours.groupby(["annee", "mois"], as_index=False)
    .agg(commune=("ifm", "mean"), departement=("ifm_max", "mean"))
)
par_mois["date"] = pd.to_datetime(dict(year=par_mois["annee"], month=par_mois["mois"], day=15))
long = par_mois.melt(
    id_vars=["date", "annee", "mois"], value_vars=["commune", "departement"],
    var_name="serie", value_name="ifm_moyen",
)
long["serie"] = long["serie"].map(
    {"commune": choisie.nom_commune, "departement": "Département (case maximum)"}
)
long["mois_nom"] = long["mois"].map(lambda m: MOIS[m - 1])

lignes = (
    alt.Chart(long)
    .mark_line(point=alt.OverlayMarkDef(size=25), strokeWidth=2)
    .encode(
        x=alt.X("date:T", title=None, axis=alt.Axis(format="%Y", tickCount="year")),
        y=alt.Y("ifm_moyen:Q", title="Indice moyen du mois"),
        color=alt.Color(
            "serie:N",
            scale=alt.Scale(
                domain=[choisie.nom_commune, "Département (case maximum)"],
                range=[COULEUR_77, COULEUR_AUTRES],
            ),
            legend=alt.Legend(title=None, orient="top"),
        ),
        detail="annee:N",
        tooltip=[
            alt.Tooltip("serie:N", title="Série"),
            alt.Tooltip("mois_nom:N", title="Mois"),
            alt.Tooltip("annee:Q", title="Année", format="d"),
            alt.Tooltip("ifm_moyen:Q", title="Indice moyen", format=".1f"),
        ],
    )
)
seuil = alt.Chart(pd.DataFrame({"y": [SEUIL_ELEVE]})).mark_rule(strokeDash=[4, 3], color="#8a8a8a").encode(y="y:Q")
carte_mois.altair_chart((lignes + seuil).properties(height=320), width="stretch")
carte_mois.caption(
    "Chaque point est la moyenne d'un mois. Une moyenne mensuelle sous 21,3 peut contenir des jours "
    "au-dessus : les jours à IFM ≥ 21,3 sont comptés dans le graphique suivant."
)

# ---------------------------------------------------------------- par année
carte_graphique, carte_tableau = st.columns([3, 2], border=True)
carte_graphique.markdown("**Jours à IFM ≥ 21,3 par année**")
carte_tableau.markdown("**Danger et feux de la commune, par année**")
par_annee = (
    jours.assign(eleve=jours["ifm"] >= SEUIL_ELEVE)
    .groupby("annee", as_index=False)
    .agg(ifm_moyen=("ifm", "mean"), ifm_max=("ifm", "max"), jours_eleves=("eleve", "sum"))
    .merge(feux, on="annee", how="left")
)
par_annee["feux"] = par_annee["feux"].fillna(0).astype(int)
if periode.startswith("Été"):
    carte_tableau.caption("Les feux du tableau comptent toute l'année ; les jours de danger, seulement l'été.")

barres = (
    alt.Chart(par_annee)
    .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color=COULEUR_77)
    .encode(
        x=alt.X("annee:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("jours_eleves:Q", title="Jours à IFM ≥ 21,3"),
        tooltip=[
            alt.Tooltip("annee:O", title="Année"),
            alt.Tooltip("jours_eleves:Q", title="Jours à IFM ≥ 21,3"),
            alt.Tooltip("feux:Q", title="Feux de la commune"),
        ],
    )
    .properties(height=260)
)
carte_graphique.altair_chart(barres, width="stretch")
carte_tableau.dataframe(
    par_annee,
    hide_index=True,
    width="stretch",
    column_config={
        "annee": st.column_config.NumberColumn("Année", format="%d"),
        "ifm_moyen": st.column_config.NumberColumn("Indice moyen", format="%.1f"),
        "ifm_max": st.column_config.NumberColumn("Indice le plus haut", format="%.1f"),
        "jours_eleves": "Jours à IFM ≥ 21,3",
        "feux": "Feux de la commune",
    },
)

st.info(
    "**Comment lire cette page.** L'indice mesure un danger météo, pas le risque qu'un feu parte : "
    "deux communes de la même case ont le même indice, même si l'une est boisée et l'autre non. "
    "Une commune avec beaucoup de feux à danger égal est un argument pour cibler un lieu (zonage), "
    "plus que pour changer le seuil.",
    icon=":material/lightbulb:",
)
