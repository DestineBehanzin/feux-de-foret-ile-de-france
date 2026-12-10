"""Page qualité : résultat des règles de contrôle (S01 à S05, Q01 à Q21) exécutées par le pipeline."""
import streamlit as st

from db import requete
from style import appliquer_theme, bandeau, conclusion, navigation

st.set_page_config(page_title="Qualité des données", layout="wide")
appliquer_theme("qualite")
bandeau(
    "Annexe · Contrôles du pipeline",
    "Qualité des données",
    "Contrôles exécutés automatiquement après chaque chargement. "
    "Une règle « block » en échec arrête le pipeline avant le nettoyage.",
)

dernier = requete(
    """
    SELECT executed_at, regle, source, dimension, severite, mesure, seuil, resultat, decision
    FROM audit.quality_results
    WHERE run_id = (SELECT run_id FROM audit.quality_results ORDER BY executed_at DESC LIMIT 1)
    ORDER BY regle
    """
)

if dernier.empty:
    st.warning("Aucun contrôle de qualité n'a encore été exécuté.")
    st.stop()

ok = (dernier["resultat"] == "OK").sum()
bloquants = ((dernier["resultat"] == "ÉCHEC") & (dernier["severite"] == "block")).sum()
alertes = ((dernier["resultat"] == "ÉCHEC") & (dernier["severite"] == "warn")).sum()
non_exec = (dernier["resultat"] == "NON EXÉCUTABLE").sum()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Règles OK", f"{ok} / {len(dernier)}")
col2.metric("Échecs bloquants", int(bloquants))
col3.metric("Alertes", int(alertes))
col4.metric("Non exécutables", int(non_exec))
st.caption(f"Contrôle du {dernier['executed_at'].max():%d/%m/%Y à %H:%M} (UTC)")

onglet_regles, onglet_historique = st.tabs(["Détail des règles", "Historique des contrôles"])
with onglet_regles:
    st.subheader("Détail des règles")
    sources = st.multiselect("Source", sorted(dernier["source"].unique()))
    affiche = dernier if not sources else dernier[dernier["source"].isin(sources)]
    st.dataframe(
        affiche.drop(columns="executed_at"),
        hide_index=True,
        width="stretch",
        column_config={
            "regle": "Règle",
            "source": "Source",
            "dimension": "Dimension",
            "severite": "Sévérité",
            "mesure": "Mesure",
            "seuil": "Seuil",
            "resultat": "Résultat",
            "decision": "Décision",
        },
    )

with onglet_historique:
    st.subheader("Historique des contrôles")
    historique = requete(
        """
        SELECT min(executed_at) AS controle,
               count(*) FILTER (WHERE resultat = 'OK') AS ok,
               count(*) FILTER (WHERE resultat = 'ÉCHEC' AND severite = 'block') AS echecs_bloquants,
               count(*) FILTER (WHERE resultat = 'ÉCHEC' AND severite = 'warn') AS alertes,
               count(*) AS regles
        FROM audit.quality_results
        GROUP BY run_id
        ORDER BY controle DESC
        """
    )
    st.dataframe(
        historique,
        hide_index=True,
        width="stretch",
        column_config={
            "controle": st.column_config.DatetimeColumn("Contrôle (UTC)", format="DD/MM/YYYY HH:mm"),
            "ok": "OK",
            "echecs_bloquants": "Échecs bloquants",
            "alertes": "Alertes",
            "regles": "Règles",
        },
    )

conclusion(
    """
<ul>
<li>Que tous les feux sont dans la BDIFF : un feu jamais saisi est invisible.
<li>Que les surfaces sont exactes : elles sont presque toutes estimées.
<li>Que la cause est juste : elle est déclarative et souvent non renseignée (règle Q05).
<li>Que les départements 75, 92, 93 et 94 n'ont aucun feu : ils ne sont pas couverts par la BDIFF (BSPP).
</ul>
""",
    "Ce que ces contrôles ne permettent pas d'affirmer",
)

navigation("qualite")
