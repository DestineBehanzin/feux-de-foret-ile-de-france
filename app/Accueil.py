"""Restitution du projet « Feux de forêt en Île-de-France » pour le SDIS 77.

Lancement : streamlit run app/Accueil.py
"""
import streamlit as st

from db import requete
from style import PAGES, appliquer_theme, bandeau, entonnoir, navigation

st.set_page_config(page_title="Feux de forêt — SDIS 77", layout="wide")
appliquer_theme("accueil")

bandeau(
    "Aide à la décision pour le SDIS 77 · saison 2027 · données 2020-2025",
    "Feux de forêt en Seine-et-Marne",
    "Le SDIS 77 prépare la saison des feux 2027 avec un budget qui ne permet pas de renforcer "
    "le dispositif partout et tout l'été. Cette application répond aux trois questions retenues "
    "(menu de gauche) :",
)

# Les trois questions, dans l'ordre de lecture de l'entonnoir : Q1, puis Q3, puis Q2.
QUESTIONS = [
    ("q1", "Q1", "Où faut-il concentrer nos moyens pour lutter au mieux contre les départs de feu ?"),
    ("q3", "Q3", "Un seuil donné convient-il (alertes sans feu, feux partis par danger bas) ?"),
    ("q2", "Q2", "À partir de quel niveau de danger devons-nous déclencher le dispositif renforcé ?"),
]
for colonne, (cle, numero, question) in zip(st.columns(3), QUESTIONS):
    with colonne.container(border=True, height="stretch"):
        st.markdown(f'<div class="question-num">{numero}</div><div class="question-texte">{question}</div>',
                    unsafe_allow_html=True)
        st.page_link(PAGES[cle][0], label=f"Ouvrir {numero}")
st.markdown(
    "<style>.question-num{font-size:.78rem;font-weight:800;letter-spacing:.14em;color:#c14e18}"
    ".question-texte{font-size:1.12rem;font-weight:650;line-height:1.45;margin:.3rem 0 .4rem}</style>",
    unsafe_allow_html=True,
)
st.write("")
entonnoir("")

st.subheader("Chiffres clés")

chiffres = requete(
    """
    SELECT
        (SELECT count(*) FROM marts.fait_feux)                                  AS feux_idf,
        (SELECT count(*) FROM marts.fait_feux WHERE code_departement = '77')    AS feux_77,
        (SELECT round(sum(surface_parcourue_ha), 1) FROM marts.fait_feux
          WHERE code_departement = '77')                                        AS surface_77,
        (SELECT min(jour) FROM marts.fait_danger_jour)                          AS debut,
        (SELECT max(jour) FROM marts.fait_danger_jour)                          AS fin
    """
).iloc[0]

col1, col2, col3 = st.columns(3)
col1.metric("Feux en Île-de-France", int(chiffres["feux_idf"]))
col2.metric("Feux en Seine-et-Marne", int(chiffres["feux_77"]))
col2.caption(f"soit {100 * chiffres['feux_77'] / chiffres['feux_idf']:.0f} % des feux d'Île-de-France")
col3.metric("Surface parcourue dans le 77", f"{chiffres['surface_77']:.1f} ha".replace(".", ","))
st.caption(f"Période : du {chiffres['debut']:%d/%m/%Y} au {chiffres['fin']:%d/%m/%Y}.")

st.subheader("État des données")

sources = requete(
    """
    SELECT source_name AS source,
           max(completed_at) AS dernier_chargement,
           sum(rows_inserted) AS lignes_chargees,
           sum(rows_rejected) AS lignes_rejetees
    FROM audit.load_log
    WHERE status = 'SUCCESS'
    GROUP BY source_name
    ORDER BY source_name
    """
)
qualite = requete(
    """
    SELECT resultat, severite
    FROM audit.quality_results
    WHERE run_id = (SELECT run_id FROM audit.quality_results ORDER BY executed_at DESC LIMIT 1)
    """
)

col1, col2 = st.columns(2)
col1.metric("Sources chargées", len(sources))
col2.metric("Règles de qualité conformes", f"{(qualite['resultat'] == 'OK').sum()} / {len(qualite)}")
with st.expander("Voir le détail des sources chargées"):
    st.dataframe(
        sources,
        hide_index=True,
        width="stretch",
        column_config={
            "source": "Source",
            "dernier_chargement": st.column_config.DatetimeColumn("Dernier chargement (UTC)",
                                                                  format="DD/MM/YYYY HH:mm"),
            "lignes_chargees": "Lignes chargées",
            "lignes_rejetees": "Lignes rejetées",
        },
    )

st.info(
    "Sources : BDIFF (feux), IFM Copernicus (indice de danger météo), Admin Express (communes et départements). "
    "Toutes publiques et gratuites."
)

navigation("accueil")
