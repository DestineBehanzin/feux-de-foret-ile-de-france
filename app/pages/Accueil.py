"""Restitution du projet « Feux de forêt en Île-de-France » pour le SDIS 77.

Lancement : streamlit run app/Accueil.py
"""
import streamlit as st

from db import requete

st.set_page_config(page_title="Feux de forêt — SDIS 77", page_icon=":material/local_fire_department:", layout="wide")

st.title("Feux de forêt en Seine-et-Marne", icon=":material/local_fire_department:")
st.caption("Aide à la décision pour le SDIS 77 · saison 2027 · données 2020-2025")

st.markdown(
    """
Le SDIS 77 prépare la saison des feux 2027 avec un budget qui ne permet pas de renforcer
le dispositif partout et tout l'été. Cette application répond aux quatre questions retenues
(menu de gauche) :

| N° | Question |
|---|---|
| Q1 | Où faut-il concentrer nos moyens pour lutter au mieux contre les départs de feu ? |
| Q2 | À partir de quel niveau de danger devons-nous déclencher le dispositif renforcé ? |
| Q3 | Un seuil donné convient-il (alertes sans feu, feux partis par danger bas) ? |
| Q4 | Comment le 77 se situe-t-il par rapport au reste du territoire ? |
"""
)

st.subheader("Chiffres clés", icon=":material/insights:")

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

col1, col2, col3 = st.columns(3, border=True)
col1.metric("Feux en Île-de-France", int(chiffres["feux_idf"]))
col2.metric("Feux en Seine-et-Marne", int(chiffres["feux_77"]))
col2.caption(f"soit {100 * chiffres['feux_77'] / chiffres['feux_idf']:.0f} % des feux d'Île-de-France")
col3.metric("Surface parcourue dans le 77", f"{chiffres['surface_77']:.1f} ha".replace(".", ","))
st.caption(f"Période : du {chiffres['debut']:%d/%m/%Y} au {chiffres['fin']:%d/%m/%Y}.")

st.subheader("État des données", icon=":material/database:")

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

col1, col2 = st.columns(2, border=True)
col1.metric("Sources chargées", len(sources))
col2.metric("Règles de qualité conformes", f"{(qualite['resultat'] == 'OK').sum()} / {len(qualite)}")
st.dataframe(
    sources,
    hide_index=True,
    width="stretch",
    column_config={
        "source": "Source",
        "dernier_chargement": st.column_config.DatetimeColumn("Dernier chargement (UTC)", format="DD/MM/YYYY HH:mm"),
        "lignes_chargees": "Lignes chargées",
        "lignes_rejetees": "Lignes rejetées",
    },
)

st.caption(
    "Sources : BDIFF (feux), IFM Copernicus (indice de danger météo), Admin Express (communes et départements). "
    "Toutes publiques et gratuites."
)
