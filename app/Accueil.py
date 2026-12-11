"""Restitution du projet « Feux de forêt en Île-de-France » pour le SDIS 77.

Lancement : streamlit run app/Accueil.py
"""
import streamlit as st

from db import requete
from style import PAGES, PHRASE_FINALE, SOUS_PHRASE, appliquer_theme, bandeau, entonnoir, navigation

st.set_page_config(page_title="Feux de forêt — SDIS 77", layout="wide")
appliquer_theme("accueil")

bandeau(
    "Notre recommandation au SDIS 77 · saison 2027 · données 2020-2025",
    PHRASE_FINALE,
    f"{SOUS_PHRASE} Le budget 2027 ne permet pas de renforcer le dispositif partout et tout l'été : "
    "les trois analyses ci-dessous disent où, quand et comment placer les moyens actuels.",
)

# Les trois analyses, dans l'ordre de lecture : chacune apporte une partie de la recommandation.
ANALYSES = [
    ("q1", "Où faut-il concentrer nos moyens pour lutter au mieux contre les départs de feu ?",
     "Ce qu'elle apporte : d'abord Fontainebleau et les 4 autres communes, l'après-midi."),
    ("q3", "Un seuil donné convient-il (alertes sans feu, feux partis par danger bas) ?",
     "Ce qu'elle apporte : l'alerte reste à 21,3, avancée seulement au printemps."),
    ("q2", "À partir de quel niveau de danger devons-nous déclencher le dispositif renforcé ?",
     "Ce qu'elle apporte : les jours d'alerte, le renfort va d'abord dans ces communes."),
]
for colonne, (cle, question, apport) in zip(st.columns(3), ANALYSES):
    with colonne.container(border=True, height="stretch"):
        st.markdown(f'<div class="question-num">{PAGES[cle][1]}</div>'
                    f'<div class="question-texte">{question}</div>'
                    f'<div class="question-apport">{apport}</div>',
                    unsafe_allow_html=True)
        st.page_link(PAGES[cle][0], label="Ouvrir l'analyse")
st.markdown(
    "<style>.question-num{font-size:.78rem;font-weight:800;letter-spacing:.14em;color:#c14e18;"
    "text-transform:uppercase}"
    ".question-texte{font-size:1.12rem;font-weight:650;line-height:1.45;margin:.3rem 0 .4rem}"
    ".question-apport{color:#3d5c41;font-weight:600;line-height:1.5;margin-bottom:.4rem}</style>",
    unsafe_allow_html=True,
)
st.write("")
st.page_link(PAGES["synthese"][0], label="Voir nos recommandations")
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
