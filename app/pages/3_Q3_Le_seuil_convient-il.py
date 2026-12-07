"""Q3 : un seuil donné convient-il ? Alertes sans feu et feux partis par danger bas.

Page de Sandrine YAO. Lit marts.fait_danger_jour (un département × un jour, 2020-2025).
"""
import altair as alt
import streamlit as st

from db import requete
from style import CLASSES_DANGER, COULEUR_AUTRES, COULEURS_DANGER

st.set_page_config(page_title="Q3 · Le seuil convient-il", page_icon="⚖️", layout="wide")
st.title("Q3 · Le seuil de déclenchement convient-il ?")
st.caption(
    "Un seuil de danger déclenche le dispositif renforcé. On mesure ce qu'il aurait donné sur 2020-2025 : "
    "les jours d'alerte sans feu, et les feux partis un jour où le dispositif n'aurait pas été déclenché. "
    "Le seuil actuel du SDIS 77 n'est pas public : on évalue ici le seuil choisi ci-dessous."
)

DEPARTEMENTS = {"77": "77 · Seine-et-Marne", "91": "91 · Essonne", "78": "78 · Yvelines", "95": "95 · Val-d'Oise"}
col1, col2, col3 = st.columns(3)
departement = col1.selectbox("Département", list(DEPARTEMENTS), format_func=DEPARTEMENTS.get)
seuil = col2.selectbox(
    "Déclencher à partir de la classe",
    CLASSES_DANGER[1:],
    index=2,
    format_func=lambda c: c[4:],
)
saison = col3.toggle("Saison seulement (juin à septembre)", value=False)

jours = requete(
    """
    SELECT jour, annee, mois, classe_danger, nb_feux, jour_avec_feu
    FROM marts.fait_danger_jour
    WHERE code_departement = :departement
    """,
    departement=departement,
)
if saison:
    jours = jours[jours["mois"].between(6, 9)]
jours["alerte"] = jours["classe_danger"] >= seuil

alertes = jours[jours["alerte"]]
nb_alertes = len(alertes)
alertes_sans_feu = int((~alertes["jour_avec_feu"]).sum())
total_feux = int(jours["nb_feux"].sum())
feux_sans_alerte = int(jours.loc[~jours["alerte"], "nb_feux"].sum())

# ---------------------------------------------------------------- indicateurs
col1, col2, col3 = st.columns(3)
col1.metric("Jours d'alerte", nb_alertes)
col1.caption(f"soit {100 * nb_alertes / len(jours):.1f} % des jours de la période".replace(".", ","))
col2.metric("Jours d'alerte sans feu", alertes_sans_feu)
if nb_alertes:
    col2.caption(f"soit {100 * alertes_sans_feu / nb_alertes:.0f} % des jours d'alerte")
col3.metric("Feux partis sans alerte", feux_sans_alerte)
if total_feux:
    col3.caption(f"soit {100 * feux_sans_alerte / total_feux:.0f} % des {total_feux} feux")

# ---------------------------------------------------------------- graphique
st.subheader("Où tombent les feux par rapport au seuil ?")
par_classe = jours.groupby("classe_danger", as_index=False).agg(jours=("jour", "count"), feux=("nb_feux", "sum"))
par_classe["position"] = par_classe["classe_danger"].map(
    lambda c: "au-dessus du seuil (alerte)" if c >= seuil else "sous le seuil (pas d'alerte)"
)
par_classe["classe"] = par_classe["classe_danger"].str[4:]

graphique = (
    alt.Chart(par_classe)
    .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
    .encode(
        x=alt.X("classe:N", sort=[c[4:] for c in CLASSES_DANGER], title="Classe de danger du jour", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("feux:Q", title="Feux 2020-2025"),
        color=alt.condition(
            alt.datum.position == "au-dessus du seuil (alerte)",
            alt.Color("classe_danger:N", scale=alt.Scale(
                domain=CLASSES_DANGER, range=[COULEURS_DANGER[c] for c in CLASSES_DANGER]), legend=None),
            alt.value(COULEUR_AUTRES),
        ),
        tooltip=[
            alt.Tooltip("classe:N", title="Classe"),
            alt.Tooltip("feux:Q", title="Feux"),
            alt.Tooltip("jours:Q", title="Jours"),
            alt.Tooltip("position:N", title="Position"),
        ],
    )
    .properties(height=320)
)
st.altair_chart(graphique, width="stretch")
st.caption(
    "En couleur : les feux partis un jour d'alerte (le dispositif était en place). "
    "En gris : les feux partis un jour sous le seuil, sans dispositif renforcé."
)

# ---------------------------------------------------------------- par année
st.subheader("Par année")
jours["alerte_sans_feu"] = jours["alerte"] & ~jours["jour_avec_feu"]
jours["feux_sans_alerte"] = jours["nb_feux"].where(~jours["alerte"], 0)
par_annee = (
    jours.groupby("annee")
    .agg(
        jours_alerte=("alerte", "sum"),
        alertes_sans_feu=("alerte_sans_feu", "sum"),
        feux=("nb_feux", "sum"),
        feux_sans_alerte=("feux_sans_alerte", "sum"),
    )
    .reset_index()
)
st.dataframe(
    par_annee,
    hide_index=True,
    width="stretch",
    column_config={
        "annee": st.column_config.NumberColumn("Année", format="%d"),
        "jours_alerte": "Jours d'alerte",
        "alertes_sans_feu": "Alertes sans feu",
        "feux": "Feux",
        "feux_sans_alerte": "Feux sans alerte",
    },
)

st.info(
    "**Comment lire ces chiffres.** Une alerte sans feu n'est pas forcément une erreur : le dispositif a pu "
    "empêcher un départ, ce qui ne se mesure pas. Un feu sans alerte est un feu parti alors que le dispositif "
    "n'aurait pas été déclenché. Un seuil plus bas réduit les feux sans alerte, mais multiplie les alertes "
    "sans feu : c'est l'arbitrage à faire."
)
st.caption(
    "Indice de danger : IFM Copernicus, maximum des mailles du département. Classes de danger de l'EFFIS. "
    "Période 2020-2025 (6 saisons) : les classes les plus hautes reposent sur peu de jours."
)
