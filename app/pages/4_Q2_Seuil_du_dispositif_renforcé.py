"""Page Streamlit Q2 : analyse du dispositif renforcé avec seuil IFM à 21,3."""

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from db import requete
from style import (appliquer_theme, bandeau, conclusion, entonnoir, navigation, titre_filtres,
                   vers_recommandation)

MOIS = {
    1: "janvier",
    2: "février",
    3: "mars",
    4: "avril",
    5: "mai",
    6: "juin",
    7: "juillet",
    8: "août",
    9: "septembre",
    10: "octobre",
    11: "novembre",
    12: "décembre",
}

SAISONS = {
    "Toute l'année": list(range(1, 13)),
    "Été (juin à septembre)": [6, 7, 8, 9],
    "Hors été": [1, 2, 3, 4, 5, 10, 11, 12],
}
FEUX_ANNEE_FORTE = 2
MIN_ANNEES_FORTES = 2


def verifier_colonnes(donnees: pd.DataFrame, colonnes: set[str], nom: str) -> None:
    manquantes = colonnes.difference(donnees.columns)
    if manquantes:
        st.error(f"Colonnes absentes des données {nom} : {', '.join(sorted(manquantes))}.")
        st.stop()


def filtrer_periode(
    donnees: pd.DataFrame,
    colonne_date: str,
    annees_selectionnees: list[int],
    mois_selectionnes: set[int],
) -> pd.DataFrame:
    dates = donnees[colonne_date]
    masque = dates.dt.year.isin(annees_selectionnees) & dates.dt.month.isin(
        mois_selectionnes
    )
    return donnees.loc[masque].copy()


def calculer_kpis(
    feux: pd.DataFrame,
    jours: pd.DataFrame,
    seuil: float,
) -> dict[str, float | int]:
    valeurs_feux = feux["ifm_departement"].to_numpy(dtype=float)
    valeurs_exploitables = valeurs_feux[np.isfinite(valeurs_feux)]

    nombre_feux = len(feux)
    nombre_feux_exploitables = len(valeurs_exploitables)
    feux_couverts = int((valeurs_exploitables >= seuil).sum())
    feux_sous_seuil = int((valeurs_exploitables < seuil).sum())
    part_feux_couverts = (
        feux_couverts / nombre_feux_exploitables
        if nombre_feux_exploitables > 0
        else np.nan
    )

    jours_valides = jours.dropna(subset=["ifm_max"]).copy()
    jours_activation = jours_valides.loc[jours_valides["ifm_max"] >= seuil, "jour"]
    dates_avec_feu = set(feux.loc[feux["ifm_departement"].notna(), "date_alerte"])
    couvertures_sans_feu = int((~jours_activation.isin(dates_avec_feu)).sum())
    part_couvertures_sans_feu = (
        couvertures_sans_feu / len(jours_activation)
        if len(jours_activation) > 0
        else np.nan
    )

    return {
        "feux_total": nombre_feux,
        "feux_exploitables": nombre_feux_exploitables,
        "feux_couverts": feux_couverts,
        "feux_sous_seuil": feux_sous_seuil,
        "part_feux_couverts": part_feux_couverts,
        "jours_activation": len(jours_activation),
        "couvertures_sans_feu": couvertures_sans_feu,
        "part_couvertures_sans_feu": part_couvertures_sans_feu,
    }


def calculer_kpis_mensuels(
    feux: pd.DataFrame,
    jours: pd.DataFrame,
    seuil: float,
    mois_selectionnes: set[int],
) -> pd.DataFrame:
    lignes = []
    for mois in sorted(mois_selectionnes):
        feux_mois = feux.loc[feux["date_alerte"].dt.month == mois].copy()
        jours_mois = jours.loc[jours["jour"].dt.month == mois].copy()
        valeurs = calculer_kpis(feux_mois, jours_mois, seuil)
        lignes.append(
            {
                "mois_numero": mois,
                "Part des feux couverts": valeurs["part_feux_couverts"],
                "Part des couvertures sans feu": valeurs[
                    "part_couvertures_sans_feu"
                ],
            }
        )
    return pd.DataFrame(lignes)


def calculer_kpis_annuels(
    feux: pd.DataFrame,
    jours: pd.DataFrame,
    seuil: float,
    annees_selectionnees: list[int],
) -> pd.DataFrame:
    lignes = []
    for annee in sorted(annees_selectionnees):
        feux_annee = feux.loc[feux["date_alerte"].dt.year == annee].copy()
        jours_annee = jours.loc[jours["jour"].dt.year == annee].copy()
        valeurs = calculer_kpis(feux_annee, jours_annee, seuil)
        lignes.append(
            {
                "Année": annee,
                "Jours d'activation": valeurs["jours_activation"],
                "Couvertures sans feu": valeurs["couvertures_sans_feu"],
                "Feux analysés": valeurs["feux_total"],
                "Feux couverts": valeurs["feux_couverts"],
                "Feux sous le seuil": valeurs["feux_sous_seuil"],
                "Part des feux couverts": valeurs["part_feux_couverts"],
                "Part des couvertures sans feu": valeurs[
                    "part_couvertures_sans_feu"
                ],
            }
        )
    return pd.DataFrame(lignes)


def afficher_nombre(valeur: float | int) -> str:
    return "—" if pd.isna(valeur) else f"{int(valeur)}"


def afficher_taux(valeur: float) -> str:
    return "—" if pd.isna(valeur) else f"{valeur:.1%}"


st.set_page_config(
    page_title="Q2 — Seuil IFM à 21,3",
    layout="wide",
    initial_sidebar_state="expanded",
)

appliquer_theme("q2")
bandeau(
    "Question 2 · Seuil du dispositif renforcé",
    "Q2 · Résultats du seuil IFM de 21,3 pour le dispositif renforcé",
    "Le seuil de référence est fixé à 21,3. L'analyse porte par défaut sur les communes "
    "prioritaires identifiées dans Q1, les feux d'au moins 1 hectare et la saison choisie.",
)
entonnoir("q2")

feux = requete(
    """
    SELECT f.date_alerte, d.ifm_max AS ifm_departement, f.surface_parcourue_ha,
           f.code_insee, f.nom_commune
    FROM marts.fait_feux f
    LEFT JOIN marts.fait_danger_jour d
      ON d.code_departement = '77' AND d.jour = f.date_alerte
    WHERE f.code_departement = '77'
    """
)
jours = requete(
    """
    SELECT jour, ifm_max
    FROM marts.fait_danger_jour
    WHERE code_departement = '77'
    """
)

verifier_colonnes(
    feux,
    {"date_alerte", "ifm_departement", "surface_parcourue_ha", "code_insee", "nom_commune"},
    "des feux",
)
verifier_colonnes(jours, {"jour", "ifm_max"}, "du calendrier IFM")

if feux.empty or jours.empty:
    st.error("Les données nécessaires à la page ne sont pas disponibles.")
    st.stop()

feux = feux.copy()
jours = jours.copy()
feux["date_alerte"] = pd.to_datetime(feux["date_alerte"], errors="coerce").dt.normalize()
feux["ifm_departement"] = pd.to_numeric(feux["ifm_departement"], errors="coerce")
feux["surface_parcourue_ha"] = pd.to_numeric(
    feux["surface_parcourue_ha"], errors="coerce"
)
feux["code_insee"] = feux["code_insee"].astype("string").str.strip()
feux["nom_commune"] = feux["nom_commune"].astype("string").str.strip()
jours["jour"] = pd.to_datetime(jours["jour"], errors="coerce").dt.normalize()
jours["ifm_max"] = pd.to_numeric(jours["ifm_max"], errors="coerce")

for colonne in ("ifm_departement", "surface_parcourue_ha"):
    feux[colonne] = feux[colonne].replace([np.inf, -np.inf], np.nan)
jours["ifm_max"] = jours["ifm_max"].replace([np.inf, -np.inf], np.nan)
feux = feux.dropna(subset=["date_alerte"])
jours = jours.dropna(subset=["jour"])
jours = jours.groupby("jour", as_index=False)["ifm_max"].max().sort_values("jour")

annees_disponibles = sorted(jours["jour"].dt.year.dropna().unique().tolist())
noms_communes = (
    feux.dropna(subset=["code_insee"])
    .drop_duplicates("code_insee")
    .set_index("code_insee")["nom_commune"]
    .to_dict()
)

feux_reference_q1 = feux.loc[
    feux["date_alerte"].dt.year.between(2020, 2025)
].copy()
par_commune_annee = (
    feux_reference_q1.assign(annee=feux_reference_q1["date_alerte"].dt.year)
    .groupby(["code_insee", "annee"])
    .size()
    .unstack(fill_value=0)
)
annees_fortes = (par_commune_annee >= FEUX_ANNEE_FORTE).sum(axis=1)
total_par_commune = par_commune_annee.sum(axis=1)
codes_prioritaires = sorted(
    annees_fortes[annees_fortes >= MIN_ANNEES_FORTES].index.tolist(),
    key=lambda code: (-annees_fortes.get(code, 0), -total_par_commune.get(code, 0)),
)

if not codes_prioritaires:
    codes_prioritaires = sorted(noms_communes)


def libelle_commune(code: str) -> str:
    nom = noms_communes.get(code)
    return f"{nom} ({code})" if pd.notna(nom) and nom else code


with st.container(key="filtres"):
    titre_filtres("Filtres issus des conclusions de Q1")
    st.caption(
        "Par défaut : seuil IFM 21,3, feux d'au moins 1 ha, communes prioritaires "
        "identifiées dans Q1 et choix entre toute l'année, l'été ou le hors été."
    )

    ligne_1 = st.columns([1.1, 1, 1.8])
    with ligne_1[0]:
        seuil_ifm = st.number_input(
            "Seuil IFM à tester",
            min_value=0.0,
            max_value=200.0,
            value=21.3,
            step=0.1,
            help="21,3 est le seuil de référence retenu pour le dispositif renforcé.",
        )
    with ligne_1[1]:
        surface_minimale = st.number_input(
            "Surface minimale des feux (ha)",
            min_value=0.0,
            value=1.0,
            step=1.0,
            help="L'analyse principale porte sur les feux d'au moins 1 hectare.",
        )
    with ligne_1[2]:
        communes_selectionnees = st.multiselect(
            "Communes prioritaires",
            options=codes_prioritaires,
            default=codes_prioritaires,
            format_func=libelle_commune,
            help=(
                "Communes ayant enregistré au moins 2 feux dans une année, "
                "pendant au moins 2 années entre 2020 et 2025, selon la règle Q1."
            ),
        )

    ligne_2 = st.columns([1.2, 1])
    with ligne_2[0]:
        saison = st.segmented_control(
            "Saison",
            options=list(SAISONS),
            default="Toute l'année",
            help="Été : juin à septembre. Hors été : les huit autres mois.",
        ) or "Toute l'année"
        mois_selectionnes = set(SAISONS[saison])
    with ligne_2[1]:
        annees_selectionnees = st.multiselect(
            "Années",
            options=annees_disponibles,
            default=annees_disponibles,
        )

if not mois_selectionnes or not annees_selectionnees or not communes_selectionnees:
    st.warning("Sélectionnez au moins une commune prioritaire, une saison et une année.")
    st.stop()

feux_periode = filtrer_periode(
    feux, "date_alerte", annees_selectionnees, mois_selectionnes
)
jours_periode = filtrer_periode(
    jours, "jour", annees_selectionnees, mois_selectionnes
)
feux_filtres = feux_periode.dropna(subset=["surface_parcourue_ha"]).loc[
    lambda donnees: donnees["surface_parcourue_ha"] >= surface_minimale
].copy()
feux_filtres = feux_filtres.loc[
    feux_filtres["code_insee"].isin(communes_selectionnees)
].copy()

if feux_filtres.empty:
    st.warning("Aucun feu ne correspond aux filtres sélectionnés.")
    st.stop()
if jours_periode.empty or not jours_periode["ifm_max"].notna().any():
    st.warning("Aucune donnée IFM ne correspond aux filtres sélectionnés.")
    st.stop()

resultats = calculer_kpis(feux_filtres, jours_periode, float(seuil_ifm))

# ------------------------------------------------------------------ synthèse générale
feux_exploitables_synthese = feux_filtres.loc[
    feux_filtres["ifm_departement"].notna()
    & feux_filtres["surface_parcourue_ha"].notna()
].copy()
feux_exploitables_synthese["Statut_seuil"] = np.where(
    feux_exploitables_synthese["ifm_departement"] >= seuil_ifm,
    "Couvert",
    "Sous le seuil",
)

# Le périmètre métier concerne les feux de 1 ha ou plus (journal D41).
feux_plus_1ha = feux_exploitables_synthese.loc[
    feux_exploitables_synthese["surface_parcourue_ha"] >= 1
].copy()
feux_plus_1ha_couverts = feux_plus_1ha.loc[
    feux_plus_1ha["ifm_departement"] >= seuil_ifm
].copy()
feux_plus_1ha_non_couverts = feux_plus_1ha.loc[
    feux_plus_1ha["ifm_departement"] < seuil_ifm
].copy()

nombre_plus_1ha = len(feux_plus_1ha)
nombre_plus_1ha_couverts = len(feux_plus_1ha_couverts)
taux_feux_plus_1ha_couverts = (
    nombre_plus_1ha_couverts / nombre_plus_1ha
    if nombre_plus_1ha
    else np.nan
)

surface_totale_exploitable = feux_exploitables_synthese["surface_parcourue_ha"].sum()
surface_feux_couverts = feux_exploitables_synthese.loc[
    feux_exploitables_synthese["ifm_departement"] >= seuil_ifm,
    "surface_parcourue_ha",
].sum()
part_surface_couverte = (
    surface_feux_couverts / surface_totale_exploitable
    if surface_totale_exploitable > 0
    else np.nan
)

onglets = st.tabs(["Synthèse générale", "Lecture visuelle des résultats", "Feux situés sous le seuil", "Points communs"])

with onglets[0]:
    st.header("Synthèse générale", divider="orange")
    st.caption(
        "Analyse restreinte aux communes prioritaires, c'est-à-dire celles ayant enregistré "
        "le plus de départs de feu selon la règle de sélection Q1. Les résultats décrivent "
        "la couverture des feux observés par un déclenchement à IFM ≥ 21,3."
    )

    synthese_cols = st.columns([1, 1, 1, 1, 1.45])
    synthese_cols[0].metric(
        "Feux de 1 ha ou plus couverts",
        f"{nombre_plus_1ha_couverts} / {nombre_plus_1ha}" if nombre_plus_1ha else "—",
        help=(
            "Nombre de feux de 1 ha ou plus dont l'IFM du département est "
            "supérieur ou égal au seuil, rapporté au nombre total de feux de 1 ha ou plus avec IFM exploitable."
        ),
    )
    synthese_cols[1].metric(
        "Taux de couverture des feux de 1 ha ou plus",
        afficher_taux(taux_feux_plus_1ha_couverts),
        help="Part des feux de 1 ha ou plus couverts par le seuil testé.",
    )
    synthese_cols[2].metric(
        "Surface des feux couverts",
        f"{surface_feux_couverts:.1f} ha",
        help=(
            "Somme des surfaces parcourues par les feux dont l'IFM est supérieur ou égal au seuil. "
            "Il ne s'agit pas d'une estimation de surface évitée."
        ),
    )
    synthese_cols[3].metric(
        "Part de surface associée aux feux couverts",
        afficher_taux(part_surface_couverte),
        help=(
            "Surface cumulée des feux couverts divisée par la surface cumulée de tous les feux "
            "avec IFM exploitable. Cet indicateur mesure la couverture des événements observés, "
            "pas l'efficacité réelle d'extinction."
        ),
    )
    with synthese_cols[4]:
        conclusion(
            f"""
            Retenir le seuil IFM de <strong>{seuil_ifm:.1f}</strong> comme seuil de référence dans
            les communes prioritaires, sous réserve d'une validation élargie. Il couvre
            <strong>{afficher_taux(taux_feux_plus_1ha_couverts)}</strong> des feux de 1 ha ou plus,
            et <strong>{afficher_taux(part_surface_couverte)}</strong> de la surface totale brûlée par les feux analysés.
            Les jours d'alerte, le renfort va d'abord dans les 5 communes prioritaires, avec les moyens actuels.
            """,
            "Recommandation",
        )

    feux_non_couverts_synthese = feux_exploitables_synthese.loc[
        feux_exploitables_synthese["ifm_departement"] < seuil_ifm
    ].copy()

    if feux_non_couverts_synthese.empty:
        texte_non_couverts = "Aucun feu avec un IFM exploitable n'est situé sous le seuil testé."
    else:
        communes_non_couvertes = (
            feux_non_couverts_synthese["nom_commune"]
            .fillna("Commune non renseignée")
            .value_counts()
        )
        commune_principale = str(communes_non_couvertes.index[0])
        nombre_commune_principale = int(communes_non_couvertes.iloc[0])
        mois_non_couverts = sorted(
            feux_non_couverts_synthese["date_alerte"].dt.month.dropna().unique().tolist()
        )
        noms_mois = [MOIS[int(mois)] for mois in mois_non_couverts]
        if len(noms_mois) == 1:
            texte_mois_non_couverts = noms_mois[0]
        elif len(noms_mois) == 2:
            texte_mois_non_couverts = " et ".join(noms_mois)
        else:
            texte_mois_non_couverts = ", ".join(noms_mois[:-1]) + " et " + noms_mois[-1]

        surface_min_non_couverte = feux_non_couverts_synthese["surface_parcourue_ha"].min()
        surface_max_non_couverte = feux_non_couverts_synthese["surface_parcourue_ha"].max()
        ifm_min_non_couvert = feux_non_couverts_synthese["ifm_departement"].min()
        ifm_max_non_couvert = feux_non_couverts_synthese["ifm_departement"].max()
        nombre_non_couverts = len(feux_non_couverts_synthese)
        nombre_non_couverts_plus_1ha = len(feux_plus_1ha_non_couverts)

        texte_non_couverts = (
            f"Les {nombre_non_couverts} feux non couverts sont observés principalement à "
            f"{commune_principale} ({nombre_commune_principale} feu"
            f"{'x' if nombre_commune_principale > 1 else ''}), en {texte_mois_non_couverts}. "
            f"Leurs surfaces sont comprises entre {surface_min_non_couverte:.2f} et "
            f"{surface_max_non_couverte:.2f} ha et leurs IFM entre {ifm_min_non_couvert:.1f} "
            f"et {ifm_max_non_couvert:.1f}. Parmi eux, {nombre_non_couverts_plus_1ha} "
            f"feu{'x' if nombre_non_couverts_plus_1ha > 1 else ''} "
            f"{'atteignent' if nombre_non_couverts_plus_1ha > 1 else 'atteint'} 1 hectare ou plus."
        )

    if nombre_plus_1ha:
        conclusion_couverture = (
            f"Au seuil IFM de {seuil_ifm:.1f}, {nombre_plus_1ha_couverts} des "
            f"{nombre_plus_1ha} feux de 1 ha ou plus sont couverts "
            f"({afficher_taux(taux_feux_plus_1ha_couverts)})."
        )
    else:
        conclusion_couverture = (
            "Aucun feu de 1 ha ou plus avec un IFM exploitable ne correspond "
            "aux filtres sélectionnés."
        )

    conclusion(
        f"""
        {conclusion_couverture} La surface cumulée des feux couverts représente
        <strong>{afficher_taux(part_surface_couverte)}</strong> de la surface cumulée des feux analysés.
        {texte_non_couverts}
        """,
        f"Conclusion sur le seuil de {seuil_ifm:.1f}",
    )
    st.caption(
        "La surface cumulée sert à décrire la part des événements observés associée aux feux "
        "couverts. Elle ne mesure ni les hectares sauvés ni l'effet causal du dispositif."
    )

    st.subheader("Indicateurs au seuil renseigné")
    st.caption(
        f"Seuil testé : IFM ≥ {seuil_ifm:.1f}. Univers : tous les feux répondant aux "
        "filtres de période, de mois, de commune et de surface."
    )

    kpi_cols = st.columns(4)
    kpi_cols[0].metric(
        "Part des feux couverts",
        afficher_taux(resultats["part_feux_couverts"]),
        help="Feux avec IFM ≥ seuil, divisés par les feux avec IFM exploitable.",
    )
    kpi_cols[1].metric(
        "Part des couvertures sans feu",
        afficher_taux(resultats["part_couvertures_sans_feu"]),
        help="Jours avec IFM ≥ seuil sans feu observé, divisés par les jours avec IFM ≥ seuil.",
    )
    kpi_cols[2].metric("Feux couverts", afficher_nombre(resultats["feux_couverts"]))
    kpi_cols[3].metric(
        "Feux sous le seuil", afficher_nombre(resultats["feux_sous_seuil"])
    )

with onglets[1]:
    st.header("Lecture visuelle des résultats", divider="orange")
    st.caption(
        "Les graphiques distinguent la capacité du seuil à couvrir les feux de son coût "
        "opérationnel en jours d'activation sans feu."
    )

    # ------------------------------------------------------------------ synthèse du compromis
    couverture_pct = (
        100 * resultats["part_feux_couverts"]
        if pd.notna(resultats["part_feux_couverts"])
        else 0.0
    )
    activations_sans_feu_pct = (
        100 * resultats["part_couvertures_sans_feu"]
        if pd.notna(resultats["part_couvertures_sans_feu"])
        else 0.0
    )

    synthese_taux = pd.DataFrame(
        {
            "Indicateur": [
                "Feux couverts",
                "Activations sans feu",
            ],
            "Taux": [couverture_pct, activations_sans_feu_pct],
            "Lecture": [
                f'{resultats["feux_couverts"]} feux couverts sur {resultats["feux_exploitables"]}',
                f'{resultats["couvertures_sans_feu"]} jours sans feu sur {resultats["jours_activation"]} jours activés',
            ],
        }
    )
    synthese_taux["Libellé"] = synthese_taux["Taux"].map(lambda valeur: f"{valeur:.1f} %")

    base_synthese = alt.Chart(synthese_taux).encode(
        y=alt.Y(
            "Indicateur:N",
            sort=["Feux couverts", "Activations sans feu"],
            title=None,
            axis=alt.Axis(labelLimit=260, ticks=False, domain=False),
        )
    )
    graphique_synthese = alt.layer(
        base_synthese.mark_bar(cornerRadiusEnd=5, height=28).encode(
            x=alt.X(
                "Taux:Q",
                title="Part (%)",
                scale=alt.Scale(domain=[0, 100]),
                axis=alt.Axis(gridOpacity=0.25, tickCount=5),
            ),
            color=alt.Color(
                "Indicateur:N",
                scale=alt.Scale(
                    domain=["Feux couverts", "Activations sans feu"],
                    range=["#2f7d32", "#df6717"],
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Indicateur:N", title="Indicateur"),
                alt.Tooltip("Taux:Q", title="Taux", format=".1f"),
                alt.Tooltip("Lecture:N", title="Détail"),
            ],
        ),
        base_synthese.mark_text(align="left", dx=7, fontWeight=700, fontSize=14).encode(
            x="Taux:Q",
            text="Libellé:N",
        ),
    ).properties(
        height=alt.Step(58),
        title=f"Compromis observé avec un seuil IFM de {seuil_ifm:.1f}",
    )
    st.altair_chart(
        graphique_synthese.configure_axis(labelFontSize=13, titleFontSize=13).configure_title(
            fontSize=16, anchor="start", offset=10
        ).configure_view(stroke=None),
        width="stretch",
    )
    conclusion(
        f"le seuil IFM de {seuil_ifm:.1f} couvre "
        f"{resultats['feux_couverts']} des {resultats['feux_exploitables']} feux analysables "
        f"({afficher_taux(resultats['part_feux_couverts'])}). En parallèle, "
        f"{afficher_taux(resultats['part_couvertures_sans_feu'])} des jours d'activation "
        "ne correspondent à aucun feu observé. Le seuil assure donc une couverture partielle "
        "des feux, au prix d'un nombre élevé d'activations sans feu."
    )

    # ------------------------------------------------------------------ résultats annuels
    st.subheader("Couverture des feux année par année")
    kpis_annuels = calculer_kpis_annuels(
        feux_filtres,
        jours_periode,
        float(seuil_ifm),
        annees_selectionnees,
    )

    feux_annuels = kpis_annuels.melt(
        id_vars=["Année"],
        value_vars=["Feux couverts", "Feux sous le seuil"],
        var_name="Statut",
        value_name="Nombre de feux",
    )

    base_feux_annuels = alt.Chart(feux_annuels).encode(
        x=alt.X("Année:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y(
            "Nombre de feux:Q",
            title="Nombre de feux",
            stack="zero",
            axis=alt.Axis(gridOpacity=0.25, tickMinStep=1),
        ),
        color=alt.Color(
            "Statut:N",
            sort=["Feux couverts", "Feux sous le seuil"],
            scale=alt.Scale(
                domain=["Feux couverts", "Feux sous le seuil"],
                range=["#2f7d32", "#c73e3a"],
            ),
            legend=alt.Legend(title=None, orient="top"),
        ),
        order=alt.Order("Statut:N", sort="descending"),
        tooltip=[
            alt.Tooltip("Année:O", title="Année"),
            alt.Tooltip("Statut:N", title="Statut"),
            alt.Tooltip("Nombre de feux:Q", title="Feux"),
        ],
    )
    graphique_feux_annuels = base_feux_annuels.mark_bar(
        cornerRadiusTopLeft=3,
        cornerRadiusTopRight=3,
    ).properties(
        height=300,
        title="Combien de feux le seuil couvre-t-il chaque année ?",
    )

    activation_annuelle = kpis_annuels[[
        "Année",
        "Jours d'activation",
        "Couvertures sans feu",
    ]].copy()
    activation_annuelle["Activations avec feu"] = (
        activation_annuelle["Jours d'activation"]
        - activation_annuelle["Couvertures sans feu"]
    ).clip(lower=0)
    activation_longue = activation_annuelle.melt(
        id_vars=["Année"],
        value_vars=["Activations avec feu", "Couvertures sans feu"],
        var_name="Type d'activation",
        value_name="Nombre de jours",
    )

    graphique_activations = alt.Chart(activation_longue).mark_bar(
        cornerRadiusTopLeft=3,
        cornerRadiusTopRight=3,
    ).encode(
        x=alt.X("Année:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y(
            "Nombre de jours:Q",
            title="Jours d'activation",
            stack="zero",
            axis=alt.Axis(gridOpacity=0.25, tickMinStep=1),
        ),
        color=alt.Color(
            "Type d'activation:N",
            sort=["Activations avec feu", "Couvertures sans feu"],
            scale=alt.Scale(
                domain=["Activations avec feu", "Couvertures sans feu"],
                range=["#2f7d32", "#df6717"],
            ),
            legend=alt.Legend(title=None, orient="top"),
        ),
        order=alt.Order("Type d'activation:N", sort="descending"),
        tooltip=[
            alt.Tooltip("Année:O", title="Année"),
            alt.Tooltip("Type d'activation:N", title="Type"),
            alt.Tooltip("Nombre de jours:Q", title="Jours"),
        ],
    ).properties(
        height=300,
        title="Combien de jours le dispositif aurait-il été activé ?",
    )

    col_feux, col_activations = st.columns(2)
    with col_feux:
        st.altair_chart(
            graphique_feux_annuels.configure_axis(
                labelFontSize=13, titleFontSize=13
            ).configure_title(fontSize=16, anchor="start", offset=10).configure_view(stroke=None),
            width="stretch",
        )
    with col_activations:
        st.altair_chart(
            graphique_activations.configure_axis(
                labelFontSize=13, titleFontSize=13
            ).configure_title(fontSize=16, anchor="start", offset=10).configure_view(stroke=None),
            width="stretch",
        )

    annees_avec_feux = kpis_annuels.loc[kpis_annuels["Feux analysés"] > 0, "Année"].astype(str).tolist()
    annees_avec_feux_non_couverts = kpis_annuels.loc[
        kpis_annuels["Feux sous le seuil"] > 0, "Année"
    ].astype(str).tolist()
    annees_couverture_complete = kpis_annuels.loc[
        (kpis_annuels["Feux analysés"] > 0)
        & (kpis_annuels["Feux sous le seuil"] == 0),
        "Année",
    ].astype(str).tolist()
    conclusion(
        "des feux analysables sont observés en "
        + (", ".join(annees_avec_feux) if annees_avec_feux else "aucune année sélectionnée")
        + ". Des feux restent sous le seuil en "
        + (", ".join(annees_avec_feux_non_couverts) if annees_avec_feux_non_couverts else "aucune année")
        + ", tandis que la couverture est complète en "
        + (", ".join(annees_couverture_complete) if annees_couverture_complete else "aucune année")
        + ". La performance du seuil n'est donc pas homogène d'une année à l'autre."
    )

    # ------------------------------------------------------------------ position des feux par rapport au seuil
    st.subheader("Position des feux par rapport au seuil")
    feux_position = feux_filtres.loc[
        feux_filtres["ifm_departement"].notna()
        & feux_filtres["surface_parcourue_ha"].notna()
    ].copy()
    feux_position["Statut"] = np.where(
        feux_position["ifm_departement"] >= seuil_ifm,
        "Feu couvert",
        "Feu sous le seuil",
    )
    feux_position["Date"] = feux_position["date_alerte"].dt.strftime("%d/%m/%Y")

    nuage = alt.Chart(feux_position).mark_circle(
        size=150,
        opacity=0.82,
        stroke="white",
        strokeWidth=1,
    ).encode(
        x=alt.X(
            "ifm_departement:Q",
            title="IFM le jour du feu",
            scale=alt.Scale(zero=False),
            axis=alt.Axis(gridOpacity=0.25),
        ),
        y=alt.Y(
            "surface_parcourue_ha:Q",
            title="Surface parcourue (ha)",
            scale=alt.Scale(zero=True),
            axis=alt.Axis(gridOpacity=0.25),
        ),
        color=alt.Color(
            "Statut:N",
            scale=alt.Scale(
                domain=["Feu couvert", "Feu sous le seuil"],
                range=["#2f7d32", "#c73e3a"],
            ),
            legend=alt.Legend(title=None, orient="top"),
        ),
        tooltip=[
            alt.Tooltip("Date:N", title="Date"),
            alt.Tooltip("nom_commune:N", title="Commune"),
            alt.Tooltip("ifm_departement:Q", title="IFM", format=".1f"),
            alt.Tooltip("surface_parcourue_ha:Q", title="Surface (ha)", format=".2f"),
            alt.Tooltip("Statut:N", title="Statut"),
        ],
    )
    ligne_seuil = alt.Chart(pd.DataFrame({"Seuil": [float(seuil_ifm)]})).mark_rule(
        color="#171717",
        strokeDash=[7, 5],
        strokeWidth=2,
    ).encode(
        x="Seuil:Q",
        tooltip=[alt.Tooltip("Seuil:Q", title="Seuil IFM", format=".1f")],
    )
    etiquette_seuil = alt.Chart(
        pd.DataFrame({"Seuil": [float(seuil_ifm)], "Texte": [f"Seuil {seuil_ifm:.1f}"]})
    ).mark_text(
        align="left",
        dx=7,
        dy=-135,
        fontWeight=700,
        color="#171717",
    ).encode(x="Seuil:Q", text="Texte:N")

    graphique_position = alt.layer(nuage, ligne_seuil, etiquette_seuil).properties(
        height=390,
        title="IFM et surface des feux analysés",
    )
    st.altair_chart(
        graphique_position.configure_axis(
            labelFontSize=13, titleFontSize=13
        ).configure_title(fontSize=16, anchor="start", offset=10).configure_view(stroke=None),
        width="stretch",
    )
    surface_max_couverte = feux_position.loc[
        feux_position["Statut"] == "Feu couvert", "surface_parcourue_ha"
    ].max()
    surface_max_non_couverte = feux_position.loc[
        feux_position["Statut"] == "Feu sous le seuil", "surface_parcourue_ha"
    ].max()
    conclusion(
        f"les feux non couverts se situent tous sous l'IFM {seuil_ifm:.1f}. "
        f"Leur surface maximale est de {surface_max_non_couverte:.2f} ha, contre "
        f"{surface_max_couverte:.2f} ha pour les feux couverts. Dans le périmètre analysé, "
        "le seuil couvre donc les feux aux surfaces les plus élevées, mais laisse également "
        "plusieurs feux d'au moins 1 hectare sous le seuil."
    )

with onglets[2]:
    # ------------------------------------------------------------------ détail des feux sous le seuil
    st.subheader("Feux situés sous le seuil")
    feux_sous_seuil = feux_filtres.loc[
        feux_filtres["ifm_departement"].notna()
        & (feux_filtres["ifm_departement"] < seuil_ifm),
        ["date_alerte", "nom_commune", "code_insee", "surface_parcourue_ha", "ifm_departement"],
    ].copy()

    if feux_sous_seuil.empty:
        st.success("Aucun feu avec un IFM exploitable n’est situé sous le seuil renseigné.")
    else:
        feux_sous_seuil["Écart au seuil"] = seuil_ifm - feux_sous_seuil["ifm_departement"]
        feux_sous_seuil["Feu"] = (
            feux_sous_seuil["date_alerte"].dt.strftime("%d/%m/%Y")
            + " · "
            + feux_sous_seuil["nom_commune"].fillna("Commune non renseignée")
        )
        ordre_ecarts = list(
            feux_sous_seuil.sort_values("Écart au seuil", ascending=False)["Feu"]
        )
        feux_sous_seuil["Libellé"] = feux_sous_seuil["Écart au seuil"].map(
            lambda valeur: f"-{valeur:.1f} point{'s' if valeur >= 2 else ''}"
        )

        base_ecarts = alt.Chart(feux_sous_seuil).encode(
            y=alt.Y(
                "Feu:N",
                sort=ordre_ecarts,
                title=None,
                axis=alt.Axis(labelLimit=330, ticks=False, domain=False),
            )
        )
        graphique_ecarts = alt.layer(
            base_ecarts.mark_bar(cornerRadiusEnd=4, height=22, color="#c73e3a").encode(
                x=alt.X(
                    "Écart au seuil:Q",
                    title=f"Points d'IFM manquants pour atteindre {seuil_ifm:.1f}",
                    axis=alt.Axis(gridOpacity=0.25),
                ),
                tooltip=[
                    alt.Tooltip("Feu:N", title="Feu"),
                    alt.Tooltip("ifm_departement:Q", title="IFM du département", format=".1f"),
                    alt.Tooltip("Écart au seuil:Q", title="Écart", format=".1f"),
                    alt.Tooltip("surface_parcourue_ha:Q", title="Surface (ha)", format=".2f"),
                ],
            ),
            base_ecarts.mark_text(align="left", dx=6, fontWeight=700, fontSize=13).encode(
                x="Écart au seuil:Q",
                text="Libellé:N",
            ),
        ).properties(
            height=max(170, 42 * len(feux_sous_seuil)),
            title="À quelle distance du seuil se trouvent les feux non couverts ?",
        )
        st.altair_chart(
            graphique_ecarts.configure_axis(
                labelFontSize=13, titleFontSize=13
            ).configure_title(fontSize=16, anchor="start", offset=10).configure_view(stroke=None),
            width="stretch",
        )
        ecart_min = feux_sous_seuil["Écart au seuil"].min()
        ecart_max = feux_sous_seuil["Écart au seuil"].max()
        conclusion(
            f"les feux non couverts se situent entre {ecart_min:.1f} et "
            f"{ecart_max:.1f} points d'IFM sous le seuil. Les événements les plus proches "
            f"sont à {ecart_min:.1f} points du seuil : il faudrait abaisser le seuil "
            "d'au moins autant pour les couvrir."
        )

        tableau = feux_sous_seuil.sort_values(
            ["ifm_departement", "date_alerte"], ascending=[True, False]
        ).rename(
            columns={
                "date_alerte": "Date du feu",
                "nom_commune": "Commune",
                "code_insee": "Code INSEE",
                "surface_parcourue_ha": "Surface parcourue (ha)",
                "ifm_departement": "IFM du département",
            }
        )
        with st.expander("Voir le détail des feux situés sous le seuil"):
            st.dataframe(
                tableau[[
                    "Date du feu",
                    "Commune",
                    "Code INSEE",
                    "Surface parcourue (ha)",
                    "IFM du département",
                    "Écart au seuil",
                ]].style.format(
                    {
                        "Date du feu": lambda valeur: valeur.strftime("%d/%m/%Y"),
                        "Surface parcourue (ha)": "{:.2f}",
                        "IFM du département": "{:.1f}",
                        "Écart au seuil": "{:.1f}",
                    },
                    na_rep="Non renseigné",
                ),
                hide_index=True,
                width="stretch",
            )
            st.download_button(
                "Télécharger le détail (CSV)",
                tableau.to_csv(index=False).encode("utf-8-sig"),
                "q2_feux_sous_le_seuil.csv",
                "text/csv",
            )

with onglets[3]:
    st.subheader("Points communs entre les feux sous le seuil")
    st.caption(
        "Cette analyse compare les feux situés sous le seuil aux autres feux du même "
        "périmètre. Elle cherche des caractéristiques communes dans les données disponibles : "
        "mois, année, commune, surface parcourue et niveau d’IFM."
    )

    feux_modeles = feux_filtres.loc[feux_filtres["ifm_departement"].notna()].copy()
    feux_modeles["sous_seuil"] = (feux_modeles["ifm_departement"] < seuil_ifm).astype(int)
    feux_modeles["mois_numero"] = feux_modeles["date_alerte"].dt.month
    feux_modeles["mois"] = feux_modeles["mois_numero"].map(
        {mois: nom.capitalize() for mois, nom in MOIS.items()}
    )
    feux_modeles["annee"] = feux_modeles["date_alerte"].dt.year
    feux_modeles["surface_log"] = np.log1p(feux_modeles["surface_parcourue_ha"])
    feux_modeles["ecart_au_seuil"] = seuil_ifm - feux_modeles["ifm_departement"]

    if feux_modeles.empty or feux_modeles["sous_seuil"].sum() == 0:
        st.info("Aucun feu sous le seuil ne permet d’effectuer l’analyse statistique.")
    elif feux_modeles["sous_seuil"].nunique() < 2:
        st.info(
            "Tous les feux exploitables ont le même statut par rapport au seuil. "
            "Une comparaison statistique n’est donc pas possible."
        )
    else:
        repartition_mois = (
            feux_modeles.groupby("mois", as_index=False, observed=False)
            .agg(
                feux_sous_seuil=("sous_seuil", "sum"),
                feux_total=("sous_seuil", "size"),
            )
        )
        repartition_mois["Part sous le seuil"] = (
            repartition_mois["feux_sous_seuil"] / repartition_mois["feux_total"]
        )
        ordre_mois = [MOIS[mois].capitalize() for mois in sorted(mois_selectionnes)]
        repartition_mois["mois"] = pd.Categorical(
            repartition_mois["mois"], categories=ordre_mois, ordered=True
        )
        repartition_mois = repartition_mois.sort_values("mois")

        repartition_communes = (
            feux_modeles.groupby(["code_insee", "nom_commune"], as_index=False, dropna=False)
            .agg(
                feux_sous_seuil=("sous_seuil", "sum"),
                feux_total=("sous_seuil", "size"),
                surface_mediane_ha=("surface_parcourue_ha", "median"),
                ifm_moyen=("ifm_departement", "mean"),
            )
        )
        repartition_communes["Part sous le seuil"] = (
            repartition_communes["feux_sous_seuil"] / repartition_communes["feux_total"]
        )
        repartition_communes["Commune"] = repartition_communes["nom_commune"].fillna(
            repartition_communes["code_insee"].fillna("Non renseignée")
        )
        communes_principales = repartition_communes.sort_values(
            ["feux_sous_seuil", "Part sous le seuil", "feux_total"],
            ascending=[False, False, False],
        ).head(12)

        col_mois, col_communes = st.columns(2)
        with col_mois:
            st.markdown("#### Saisonnalité des feux sous le seuil")
            st.bar_chart(
                repartition_mois.set_index("mois")[["Part sous le seuil"]]
            )
            mois_avec_feux_non_couverts = repartition_mois.loc[
                repartition_mois["feux_sous_seuil"] > 0, "mois"
            ].astype(str).tolist()
            st.caption(
                "Conclusion : les feux sous le seuil apparaissent en "
                + (", ".join(mois_avec_feux_non_couverts) if mois_avec_feux_non_couverts else "aucun mois")
                + ". Leur répartition sur plusieurs périodes ne met pas en évidence une "
                "saisonnalité unique avec les effectifs disponibles."
            )
        with col_communes:
            st.markdown("#### Communes les plus concernées")
            st.bar_chart(
                communes_principales.set_index("Commune")[["feux_sous_seuil"]],
                horizontal=True,
            )
            commune_max = communes_principales.iloc[0]
            st.caption(
                f"Conclusion : {commune_max['Commune']} concentre "
                f"{int(commune_max['feux_sous_seuil'])} feu"
                f"{'x' if int(commune_max['feux_sous_seuil']) > 1 else ''} sous le seuil. "
                "La localisation constitue le point commun géographique principal des feux non couverts."
            )

        col_surface, col_ecart = st.columns(2)
        with col_surface:
            st.markdown("#### Surface parcourue selon le statut")
            distribution_surface = (
                feux_modeles.assign(
                    statut=np.where(
                        feux_modeles["sous_seuil"] == 1,
                        "Sous le seuil",
                        "Couvert par le seuil",
                    )
                )
                .groupby("statut", as_index=False)
                .agg(
                    surface_mediane_ha=("surface_parcourue_ha", "median"),
                    surface_moyenne_ha=("surface_parcourue_ha", "mean"),
                )
                .set_index("statut")
            )
            st.bar_chart(distribution_surface)
            mediane_sous = distribution_surface.loc["Sous le seuil", "surface_mediane_ha"]
            mediane_couverts = distribution_surface.loc["Couvert par le seuil", "surface_mediane_ha"]
            st.caption(
                f"Conclusion : la surface médiane des feux sous le seuil est de "
                f"{mediane_sous:.2f} ha, contre {mediane_couverts:.2f} ha pour les feux couverts. "
                "Les feux non couverts sont donc, dans les données observées, de plus faible surface."
            )
        with col_ecart:
            st.markdown("#### Distance des feux non couverts au seuil")
            ecarts = feux_modeles.loc[feux_modeles["sous_seuil"] == 1, "ecart_au_seuil"]
            if ecarts.empty:
                st.info("Aucun écart au seuil à représenter.")
            else:
                categories_ecart = pd.cut(
                    ecarts,
                    bins=[-np.inf, 2, 5, 10, 20, np.inf],
                    labels=["< 2", "2 à < 5", "5 à < 10", "10 à < 20", "≥ 20"],
                    right=False,
                )
                histogramme_ecart = (
                    categories_ecart.value_counts(sort=False)
                    .rename("Nombre de feux")
                    .to_frame()
                )
                st.bar_chart(histogramme_ecart)
                st.caption(
                    f"Conclusion : les écarts au seuil s'étendent de {ecarts.min():.1f} à "
                    f"{ecarts.max():.1f} points d'IFM. Les feux non couverts ne sont donc pas "
                    "tous immédiatement proches du seuil de déclenchement."
                )

        st.info(
            "L'analyse reste descriptive : saisonnalité, communes, surfaces et distance au seuil. "
            "Aucun modèle Statsmodels n'est utilisé, car les effectifs de feux de 1 ha ou plus "
            "sont trop faibles pour une analyse multivariée robuste."
        )

vers_recommandation(
    "Cette analyse dit quoi faire les jours d'alerte : le renfort va d'abord dans les 5 communes, "
    "où il aurait été en place pour 6 des 7 feux de 1 hectare ou plus."
)

navigation("q2")
