"""Q3 : un seuil donné convient-il ? Alertes sans feu et feux partis par danger bas.

Page de Sandrine YAO. Lit marts.fait_danger_jour (un département × un jour, 2020-2025), et marts.fait_feux
avec marts.dim_commune pour le zoom sur les communes prioritaires de Q1 (décision Q1-2).
"""
import altair as alt
import streamlit as st

from db import requete
from style import (CLASSES_DANGER, COULEUR_AUTRES, COULEURS_DANGER, appliquer_theme, bandeau, conclusion, entonnoir,
                   navigation, titre_filtres, vers_recommandation)

st.set_page_config(page_title="Q3 · Le seuil convient-il", layout="wide")
appliquer_theme("q3")
bandeau(
    "Question 3 · Le seuil convient-il",
    "Q3 · Le seuil de déclenchement convient-il ?",
    "Un seuil de danger déclenche le dispositif renforcé. On mesure ce qu'il aurait donné sur 2020-2025 : "
    "les jours d'alerte sans feu, et les feux partis un jour où le dispositif n'aurait pas été déclenché. "
    "Le seuil actuel du SDIS 77 n'est pas public : on évalue ici le seuil choisi ci-dessous.",
)
entonnoir("q3")

DEPARTEMENTS = {"77": "77 · Seine-et-Marne", "91": "91 · Essonne", "78": "78 · Yvelines", "95": "95 · Val-d'Oise"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
TAILLES = {"tous": "Tous les feux", "1ha": "Feux de 1 ha ou plus"}
PERIMETRES = {"departement": "Tout le département", "prioritaires": "5 communes prioritaires de Q1"}
# Intervalles d'IFM affichés (borne basse incluse, borne haute exclue), d'après les classes de l'EFFIS.
# Les deux classes sous 11,2 sont réunies : c'est le « danger faible » du garde-fou G1.
CLASSES_AFFICHEES = CLASSES_DANGER[1:]
BORNES = ["0", "11,2", "21,3", "38", "50"]
INTERVALLES = {
    classe: f"[{bas} ; {haut}[" for classe, bas, haut in zip(CLASSES_AFFICHEES, BORNES, BORNES[1:] + ["+∞"])
}
DEBUTS = dict(zip(CLASSES_AFFICHEES, BORNES))

# ---------------------------------------------------------------- filtres
filtres = st.container(key="filtres")
with filtres:
    titre_filtres("Filtres")
col1, col2, col3 = filtres.columns(3)
departement = col1.selectbox("Département", list(DEPARTEMENTS), format_func=DEPARTEMENTS.get)
seuil = col2.selectbox(
    "Déclencher quand l'IFM atteint",
    CLASSES_AFFICHEES[1:],
    index=1,
    format_func=lambda c: f"IFM ≥ {DEBUTS[c]}",
)
taille = col3.radio("Feux comptés", list(TAILLES), format_func=TAILLES.get, horizontal=True)

col1, col2, col3 = filtres.columns(3)
debut, fin = col1.select_slider(
    "Mois pris en compte",
    options=list(range(1, 13)),
    value=(1, 12),
    format_func=lambda m: MOIS[m - 1],
    help="Saison du dispositif : de juin à septembre.",
)
jours = requete(
    """
    SELECT jour, annee, mois, classe_danger, nb_feux
    FROM marts.fait_danger_jour
    WHERE code_departement = :departement
    """,
    departement=departement,
)
toutes_annees = sorted(jours["annee"].unique().tolist())
annees = col2.multiselect("Années", toutes_annees, default=toutes_annees)
# Communes prioritaires de Q1 : définies pour le 77 seulement (décision Q1-2).
perimetre = col3.radio(
    "Feux de",
    list(PERIMETRES),
    format_func=PERIMETRES.get,
    disabled=departement != "77",
    help="Les 5 communes où les feux reviennent (Q1) : Fontainebleau, Nemours, Le Vaudoué, "
         "Arbonne-la-Forêt, Larchant. L'alerte reste celle du département.",
)
if departement != "77":
    perimetre = "departement"

# Feux de 1 ha ou plus, ou feux des communes prioritaires : comptés depuis fait_feux, par jour d'alerte.
if taille == "1ha" or perimetre == "prioritaires":
    conditions = ["f.code_departement = :departement"]
    if taille == "1ha":
        conditions.append("f.surface_parcourue_ha >= 1")
    if perimetre == "prioritaires":
        conditions.append("c.commune_prioritaire")
    feux_retenus = requete(
        f"""
        SELECT f.date_alerte AS jour, count(*) AS nb_feux
        FROM marts.fait_feux AS f
        JOIN marts.dim_commune AS c ON c.code_insee = f.code_insee
        WHERE {" AND ".join(conditions)}
        GROUP BY f.date_alerte
        """,
        departement=departement,
    )
    jours = jours.drop(columns="nb_feux").merge(feux_retenus, on="jour", how="left")
    jours["nb_feux"] = jours["nb_feux"].fillna(0).astype(int)

jours = jours[jours["mois"].between(debut, fin) & jours["annee"].isin(annees)].copy()
if jours.empty:
    st.warning("Aucun jour ne correspond aux filtres choisis : ajoute une année ou élargis les mois.")
    st.stop()

periode = f"{MOIS[debut - 1]} à {MOIS[fin - 1]}" if (debut, fin) != (1, 12) else "toute l'année"
filtres.caption(
    f"Période : {periode}, {len(annees)} année(s). {TAILLES[taille]}, {PERIMETRES[perimetre].lower()}."
    + (" Ces feux sont peu nombreux : lire les taux sur toutes les années réunies." if taille == "1ha" else "")
    + (" Alerte : IFM du département ; une alerte sans feu est un jour d'alerte sans feu dans ces 5 communes."
       if perimetre == "prioritaires" else "")
)

jours["jour_avec_feu"] = jours["nb_feux"] > 0
jours["alerte"] = jours["classe_danger"] >= seuil

alertes = jours[jours["alerte"]]
nb_alertes = len(alertes)
alertes_sans_feu = int((~alertes["jour_avec_feu"]).sum())
total_feux = int(jours["nb_feux"].sum())
feux_couverts = int(jours.loc[jours["alerte"], "nb_feux"].sum())

onglet_resultats, onglet_retenu = st.tabs(["Résultats au seuil choisi", "Ce qu'on retient"])

# ---------------------------------------------------------------- indicateurs
with onglet_resultats:
    col1, col2, col3 = st.columns(3)
    col1.metric("Jours d'alerte", nb_alertes)
    col1.caption(f"soit {100 * nb_alertes / len(jours):.1f} % des jours de la période".replace(".", ","))
    col2.metric("Jours d'alerte sans feu", alertes_sans_feu)
    if nb_alertes:
        col2.caption(f"soit {100 * alertes_sans_feu / nb_alertes:.0f} % des jours d'alerte")
    col3.metric("Feux couverts", feux_couverts)
    if total_feux:
        col3.caption(f"soit {100 * feux_couverts / total_feux:.0f} % des {total_feux} feux, partis un jour d'alerte")

    # ---------------------------------------------------------------- graphique
    carte_graphique, carte_annees = st.columns(2, border=True)
    carte_graphique.markdown("**Où tombent les feux par rapport au seuil ?**")
    jours["classe_affichee"] = jours["classe_danger"].replace(CLASSES_DANGER[0], CLASSES_DANGER[1])
    par_classe = jours.groupby("classe_affichee", as_index=False).agg(jours=("jour", "count"), feux=("nb_feux", "sum"))
    par_classe["position"] = par_classe["classe_affichee"].map(
        lambda c: "au-dessus du seuil (alerte)" if c >= seuil else "sous le seuil (pas d'alerte)"
    )
    par_classe["classe"] = par_classe["classe_affichee"].map(INTERVALLES)

    graphique = (
        alt.Chart(par_classe)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("classe:N", sort=[INTERVALLES[c] for c in CLASSES_AFFICHEES], title="IFM du jour (maximum des cases du département)", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("feux:Q", title="Nombre de feux"),
            color=alt.condition(
                alt.datum.position == "au-dessus du seuil (alerte)",
                alt.Color("classe_affichee:N", scale=alt.Scale(
                    domain=CLASSES_DANGER, range=[COULEURS_DANGER[c] for c in CLASSES_DANGER]), legend=None),
                alt.value(COULEUR_AUTRES),
            ),
            tooltip=[
                alt.Tooltip("classe:N", title="IFM du jour"),
                alt.Tooltip("feux:Q", title="Feux"),
                alt.Tooltip("jours:Q", title="Jours"),
                alt.Tooltip("position:N", title="Position"),
            ],
        )
        .properties(height=320)
    )
    carte_graphique.altair_chart(graphique, width="stretch")
    carte_graphique.caption(
        "En couleur : les feux partis un jour d'alerte (le dispositif était en place). "
        "En gris : les feux partis un jour sous le seuil, sans dispositif renforcé."
    )

    # ---------------------------------------------------------------- par année
    carte_annees.markdown("**Par année**")
    jours["alerte_sans_feu"] = jours["alerte"] & ~jours["jour_avec_feu"]
    jours["feux_couverts"] = jours["nb_feux"].where(jours["alerte"], 0)
    par_annee = (
        jours.groupby("annee")
        .agg(
            jours_alerte=("alerte", "sum"),
            alertes_sans_feu=("alerte_sans_feu", "sum"),
            feux=("nb_feux", "sum"),
            feux_couverts=("feux_couverts", "sum"),
        )
        .reset_index()
    )
    carte_annees.dataframe(
        par_annee,
        hide_index=True,
        width="stretch",
        column_config={
            "annee": st.column_config.NumberColumn("Année", format="%d"),
            "jours_alerte": "Jours d'alerte",
            "alertes_sans_feu": "Alertes sans feu",
            "feux": "Feux",
            "feux_couverts": "Feux couverts",
        },
    )

    conclusion(
        "Une alerte sans feu n'est pas forcément une erreur : le dispositif a pu "
        "empêcher un départ, ce qui ne se mesure pas. Un feu couvert est un feu parti un jour d'alerte, quand le "
        "dispositif était en place. Un seuil plus bas couvre plus de feux, mais multiplie les alertes sans feu ; "
        "un seuil plus haut fait l'inverse : c'est l'arbitrage à faire.",
        "Comment lire ces chiffres",
    )

# ---------------------------------------------------------------- conclusion et recommandation
with onglet_retenu:
    # Chiffres fixes : Seine-et-Marne, seuil 21,3, 2020-2025 (fiche indicateurs Q3, décisions Q3-11 à Q3-14, journal D47).
    # Ils ne suivent pas les filtres ci-dessus.
    st.subheader("Ce qu'on retient", divider="orange")
    st.caption("Seine-et-Marne, seuil IFM ≥ 21,3, 2020-2025. Ces chiffres ne suivent pas les filtres de la page.")
    carte_conclusion, carte_recommandation = st.columns(2, border=True)

    carte_conclusion.markdown("#### Conclusion")
    carte_conclusion.markdown(
        """
    1. **Le seuil a deux limites.** L'été, 7 jours d'alerte sur 10 n'ont vu aucun feu (165 sur 235) :
       c'est la part des couvertures sans feu. Toute l'année, 1 feu sur 2 part un jour sans alerte (102 sur 209).
    2. **L'indice reste utile.** Un jour de danger élevé compte 0,39 feu, contre 0,17 en danger moyen
       et 0,03 en danger faible : monter le seuil ferait rater plus de feux.
    3. **Les feux non couverts partent surtout au printemps.** Près de la moitié des feux sous le seuil partent de mars à mai
       (46 sur 102), contre 10 % des feux couverts. À danger égal, les vacances ne changent rien.
    4. **Mais pas chaque année.** Abaisser le seuil chaque printemps couvrirait 24 feux de plus, dont 22 en 2021 et 2025 ;
       les quatre autres années, 59 jours d'alerte pour 2 feux.
    5. **Dans les 5 communes prioritaires de Q1**, le seuil se comporte comme sur tout le département :
       63 feux couverts sur 127 (50 %), et 6 grands feux (1 ha ou plus) sur 7.
    """
    )

    carte_recommandation.markdown("#### Recommandation au SDIS 77")
    carte_recommandation.markdown(
        """
    1. **Garder le seuil de 21,3 toute l'année, sans jour d'alerte en plus.** C'est le meilleur compromis entre
       couvertures sans feu et feux non couverts : aucune autre règle testée ne fait mieux (score F1 de 0,364).
    2. **Les jours d'alerte, placer les moyens d'abord dans les 5 communes prioritaires** : Fontainebleau, Nemours,
       Le Vaudoué, Arbonne-la-Forêt, Larchant. Le seuil y couvre 6 grands feux (1 ha ou plus) sur 7.
    3. **Seul petit ajout : une vigilance de printemps.** Dès que 3 feux sont partis de mars à mai un jour d'IFM entre
       11,2 et 21,3, déclencher l'alerte dès 11,2 jusqu'au 31 mai. Sur 2020-2025 : 15 feux couverts en plus pour 34 jours
       d'alerte, soit 2,3 jours par feu, et aucun jour ajouté les années calmes.
    4. **Mesurer chaque année** les jours d'alerte sans feu, les feux par danger faible et les feux de printemps
       sous le seuil. Un écart de plus de 32 points d'un été à l'autre est un vrai changement ; en dessous, ce peut être le hasard.
    """
    )
    carte_recommandation.caption(
        "Limites : le seuil de 3 feux a été choisi sur les années qui servent à le juger, à vérifier sur les suivantes ; "
        "le coût d'un jour d'alerte et la valeur d'un feu évité sont à demander au SDIS 77."
    )

    st.caption(
        "Indice de danger : IFM Copernicus, maximum des mailles du département. Classes de danger de l'EFFIS. "
        "Période 2020-2025 : les classes les plus hautes reposent sur peu de jours. "
        "Feux de 1 ha ou plus : borne proposée en D41. "
        "Communes prioritaires : au moins 2 feux dans l'année, au moins 2 années (Q1-2)."
    )

    vers_recommandation(
        "Cette analyse dit quand : l'alerte reste à 21,3, et on ne l'avance qu'au printemps, quand elle rate des feux."
    )

navigation("q3")
