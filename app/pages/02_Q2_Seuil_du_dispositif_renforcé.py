"""Page Streamlit Q2 : choix du seuil d'activation."""

import numpy as np
import pandas as pd
import streamlit as st

from db import requete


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


CLASSES_EFFIS = {
    "Toutes les classes": (0.0, np.inf),
    "1 - Faible (< 11,2)": (0.0, 11.2),
    "2 - Modéré (11,2 à < 21,3)": (11.2, 21.3),
    "3 - Élevé (21,3 à < 38)": (21.3, 38.0),
    "4 - Très élevé (38 à < 50)": (38.0, 50.0),
    "5 - Extrême (50 à 70)": (50.0, 70.0),
    "6 - Très extrême (> 70)": (70.0, np.inf),
}


def classe_effis(ifm: float) -> str:
    if pd.isna(ifm):
        return "Non renseigné"
    if ifm < 11.2:
        return "1 - Faible"
    if ifm < 21.3:
        return "2 - Modéré"
    if ifm < 38.0:
        return "3 - Élevé"
    if ifm < 50.0:
        return "4 - Très élevé"
    if ifm <= 70.0:
        return "5 - Extrême"
    return "6 - Très extrême"


def filtrer_classe_effis(kpis: pd.DataFrame, classe: str) -> pd.DataFrame:
    minimum, maximum = CLASSES_EFFIS[classe]
    if classe == "5 - Extrême (50 à 70)":
        masque = kpis["seuil_ifm"].between(minimum, maximum, inclusive="both")
    elif classe == "6 - Très extrême (> 70)":
        masque = kpis["seuil_ifm"] > minimum
    else:
        masque = (kpis["seuil_ifm"] >= minimum) & (kpis["seuil_ifm"] < maximum)
    return kpis.loc[masque].copy()


def verifier_colonnes(
    donnees: pd.DataFrame, colonnes: set[str], nom: str
) -> None:
    manquantes = colonnes.difference(donnees.columns)
    if manquantes:
        st.error(
            f"Colonnes absentes des données {nom} : "
            f"{', '.join(sorted(manquantes))}."
        )
        st.stop()


def filtrer_periode(
    donnees: pd.DataFrame,
    colonne_date: str,
    annee_debut: int,
    annee_fin: int,
    mois_selectionnes: set[int],
) -> pd.DataFrame:
    dates = donnees[colonne_date]
    masque = (
        dates.dt.year.between(annee_debut, annee_fin)
        & dates.dt.month.isin(mois_selectionnes)
    )
    return donnees.loc[masque].copy()


def calculer_kpis(
    feux: pd.DataFrame, jours: pd.DataFrame, nombre_annees: int
) -> pd.DataFrame:
    valeurs_feux = feux["ifm_jour"].to_numpy(dtype=float)
    nombre_ifm_non_exploitable = int(np.isnan(valeurs_feux).sum())
    valeurs_jours = jours["ifm_max"].to_numpy(dtype=float)
    valeurs_valides = np.concatenate([valeurs_feux, valeurs_jours])
    valeurs_valides = valeurs_valides[np.isfinite(valeurs_valides)]
    maximum = max(0.0, float(valeurs_valides.max()))
    maximum = np.ceil(maximum * 10) / 10
    seuils = np.arange(0.0, maximum + 0.051, 0.1)

    nombre_feux = len(feux)
    dates_avec_feu = set(feux["date_alerte"])
    jour_sans_feu = ~jours["jour"].isin(dates_avec_feu).to_numpy()
    feux_couverts = np.array(
        [(valeurs_feux >= seuil).sum() for seuil in seuils], dtype=int
    )
    jours_activation = np.array(
        [(valeurs_jours >= seuil).sum() for seuil in seuils], dtype=int
    )
    jours_activation_sans_feu = np.array(
        [
            ((valeurs_jours >= seuil) & jour_sans_feu).sum()
            for seuil in seuils
        ],
        dtype=int,
    )

    couverture = np.divide(
        feux_couverts,
        nombre_feux,
        out=np.full(feux_couverts.shape, np.nan, dtype=float),
        where=nombre_feux > 0,
    )
    feu_alerte = np.divide(
        feux_couverts,
        jours_activation,
        out=np.full(jours_activation.shape, np.nan, dtype=float),
        where=jours_activation > 0,
    )
    jours_moyens = np.divide(
        jours_activation,
        nombre_annees,
        out=np.zeros_like(jours_activation, dtype=float),
        where=nombre_annees > 0,
    )
    taux_sans_feu = np.divide(
        jours_activation_sans_feu,
        jours_activation,
        out=np.full(jours_activation.shape, np.nan, dtype=float),
        where=jours_activation > 0,
    )

    return pd.DataFrame(
        {
            "seuil_ifm": seuils,
            "feux_total": nombre_feux,
            "feux_couverts": feux_couverts,
            "feux_survenus_sous_seuil": nombre_feux - feux_couverts - nombre_ifm_non_exploitable,
            "ifm_non_exploitable": nombre_ifm_non_exploitable,
            "couverture": couverture,
            "jours_activation": jours_activation,
            "alertes_avec_feu": jours_activation - jours_activation_sans_feu,
            "alertes_sans_feu": jours_activation_sans_feu,
            "jours_moyens_par_an": jours_moyens,
            "feu_alerte": feu_alerte,
            "taux_jours_sans_feu": taux_sans_feu,
        }
    )



st.set_page_config(
    page_title="Q2 — Seuil du dispositif",
    page_icon="🔥",
    layout="wide",
)

st.title("Q2 — Quel seuil retenir pour renforcer le dispositif préventif en Seine-et-Marne ? ")

feux = requete(
    """
    SELECT date_alerte, ifm_jour, surface_parcourue_ha, code_insee, nom_commune
    FROM marts.fait_feux
    WHERE code_departement = '77'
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
    {"date_alerte", "ifm_jour", "surface_parcourue_ha", "code_insee", "nom_commune"},
    "des feux",
)
verifier_colonnes(jours, {"jour", "ifm_max"}, "du calendrier IFM")

if feux.empty:
    st.error("Aucun feu du 77 n’est disponible dans marts.fait_feux.")
    st.stop()
if jours.empty:
    st.error("Aucun jour IFM du 77 n’est disponible dans marts.fait_danger_jour.")
    st.stop()

feux = feux.copy()
jours = jours.copy()
feux["date_alerte"] = pd.to_datetime(feux["date_alerte"], errors="coerce").dt.normalize()
feux["ifm_jour"] = pd.to_numeric(feux["ifm_jour"], errors="coerce")
feux["surface_parcourue_ha"] = pd.to_numeric(
    feux["surface_parcourue_ha"], errors="coerce"
)
feux["code_insee"] = feux["code_insee"].astype("string").str.strip()
feux["nom_commune"] = feux["nom_commune"].astype("string").str.strip()
jours["jour"] = pd.to_datetime(jours["jour"], errors="coerce").dt.normalize()
jours["ifm_max"] = pd.to_numeric(jours["ifm_max"], errors="coerce")

for colonne in ("ifm_jour", "surface_parcourue_ha"):
    feux[colonne] = feux[colonne].replace([np.inf, -np.inf], np.nan)
jours["ifm_max"] = jours["ifm_max"].replace([np.inf, -np.inf], np.nan)

dates_feux_invalides = int(feux["date_alerte"].isna().sum())
dates_jours_invalides = int(jours["jour"].isna().sum())
feux = feux.dropna(subset=["date_alerte"])
jours = jours.dropna(subset=["jour"])

if dates_feux_invalides or dates_jours_invalides:
    st.warning(
        f"Lignes écartées pour date invalide : {dates_feux_invalides} feu(x), "
        f"{dates_jours_invalides} jour(s) IFM."
    )

# Le mart porte déjà le maximum des mailles par département ; cette agrégation
# garantit en plus un seul jour calendaire même si des lignes sont dupliquées.
jours = (
    jours.groupby("jour", as_index=False, dropna=True)["ifm_max"]
    .max()
    .sort_values("jour")
)

annees_disponibles = sorted(jours["jour"].dt.year.dropna().unique().tolist())
if not annees_disponibles:
    st.error("Aucune année valide n’est disponible dans le calendrier IFM.")
    st.stop()
if not jours["ifm_max"].notna().any():
    st.error("Aucune valeur IFM exploitable n’est disponible pour le 77.")
    st.stop()

st.sidebar.header("Périmètre d’analyse")
annee_debut = st.sidebar.selectbox(
    "Année de début",
    options=annees_disponibles,
    index=0,
    key="q2_annee_debut",
)
annees_fin = [annee for annee in annees_disponibles if annee >= annee_debut]
annee_fin = st.sidebar.selectbox(
    "Année de fin",
    options=annees_fin,
    index=len(annees_fin) - 1,
    key="q2_annee_fin",
)

mois_labels = list(MOIS.values())
mois_choisis_labels = st.sidebar.multiselect(
    "Mois",
    options=mois_labels,
    default=mois_labels,
)
mois_selectionnes = {
    mois for mois, libelle in MOIS.items() if libelle in mois_choisis_labels
}

surface_minimale = st.sidebar.number_input(
    "Surface parcourue minimale (ha)",
    min_value=0.0,
    value=0.0,
    step=1.0,
    help="Les feux sans surface renseignée ne satisfont pas ce filtre.",
)

noms_communes = (
    feux.dropna(subset=["code_insee"])
    .drop_duplicates("code_insee")
    .set_index("code_insee")["nom_commune"]
    .to_dict()
)
codes_communes = sorted(noms_communes)


def libelle_commune(code: str) -> str:
    if not code:
        return "Toute la Seine-et-Marne"
    nom = noms_communes.get(code)
    return f"{nom} ({code})" if pd.notna(nom) and nom else code


commune_selectionnee = st.sidebar.selectbox(
    "Commune",
    options=["", *codes_communes],
    format_func=libelle_commune,
)


if not mois_selectionnes:
    st.warning("Sélectionne au moins un mois pour calculer les seuils.")
    st.stop()

feux_periode = filtrer_periode(
    feux, "date_alerte", annee_debut, annee_fin, mois_selectionnes
)
jours_periode = filtrer_periode(
    jours, "jour", annee_debut, annee_fin, mois_selectionnes
)

if jours_periode.empty:
    st.warning("Aucun jour du calendrier IFM ne correspond à cette période.")
    st.stop()
if not jours_periode["ifm_max"].notna().any():
    st.warning("Aucune valeur IFM exploitable ne correspond à cette période.")
    st.stop()

# La surface et la commune limitent les feux, jamais le calendrier départemental.
feux_avec_surface = feux_periode.dropna(subset=["surface_parcourue_ha"])
feux_filtres = feux_avec_surface.loc[
    feux_avec_surface["surface_parcourue_ha"] >= surface_minimale
].copy()
if commune_selectionnee:
    feux_filtres = feux_filtres.loc[
        feux_filtres["code_insee"] == commune_selectionnee
    ].copy()

nombre_annees = int(jours_periode["jour"].dt.year.nunique())

st.subheader("Analyse par classe de danger EFFIS")
selection_cols = st.columns([1, 2])
classe_effis_selectionnee = selection_cols[0].selectbox(
    "Classe de danger EFFIS",
    options=[classe for classe in CLASSES_EFFIS if classe != "Toutes les classes"],
    help=(
        "La classe sélectionnée filtre les feux analysés selon leur IFM et limite "
        "la barre de seuil aux valeurs appartenant à son intervalle EFFIS."
    ),
)

minimum_classe, maximum_classe = CLASSES_EFFIS[classe_effis_selectionnee]
if classe_effis_selectionnee == "5 - Extrême (50 à 70)":
    masque_feux_classe = feux_filtres["ifm_jour"].between(
        minimum_classe, maximum_classe, inclusive="both"
    )
elif classe_effis_selectionnee == "6 - Très extrême (> 70)":
    masque_feux_classe = feux_filtres["ifm_jour"] > minimum_classe
else:
    masque_feux_classe = (
        (feux_filtres["ifm_jour"] >= minimum_classe)
        & (feux_filtres["ifm_jour"] < maximum_classe)
    )

feux_classe = feux_filtres.loc[masque_feux_classe].copy()
if feux_classe.empty:
    st.warning(
        "Aucun feu avec un IFM appartenant à la classe EFFIS sélectionnée "
        "ne correspond aux autres filtres."
    )
    st.stop()

kpis = calculer_kpis(feux_classe, jours_periode, nombre_annees)
kpis_classe = filtrer_classe_effis(kpis, classe_effis_selectionnee)
if kpis_classe.empty:
    st.warning("Aucun seuil IFM disponible pour cette classe dans les données sélectionnées.")
    st.stop()

seuils_disponibles = kpis_classe["seuil_ifm"].round(1).tolist()
seuil_selectionne = selection_cols[1].select_slider(
    "Seuil IFM de la classe sélectionnée",
    options=seuils_disponibles,
    value=seuils_disponibles[0],
)
ligne_selection = kpis_classe.loc[
    kpis_classe["seuil_ifm"].round(1) == round(seuil_selectionne, 1)
].iloc[0]

kpi_cols = st.columns(4)
kpi_cols[0].metric(
    "Feux couverts",
    f"{int(ligne_selection['feux_couverts'])}",
    help="Feux avec un IFM exploitable supérieur ou égal au seuil sélectionné.",
)
kpi_cols[1].metric(
    "Feux survenus sous le seuil",
    f"{int(ligne_selection['feux_survenus_sous_seuil'])}",
    help="Feux avec un IFM exploitable inférieur au seuil sélectionné.",
)
kpi_cols[2].metric(
    "Part des feux couverts",
    f"{ligne_selection['couverture']:.1%}",
    help=(
        "Feux couverts ÷ nombre total de feux analysés. Les feux sans IFM exploitable "
        "restent dans le total et ne sont pas considérés comme couverts."
    ),
)
kpi_cols[3].metric(
    "Taux de fausses alertes",
    f"{ligne_selection['taux_jours_sans_feu']:.1%}",
    help="Part des alertes déclenchées sans feu correspondant aux filtres sélectionnés.",
)

st.caption(
    f"Classe sélectionnée : {classe_effis_selectionnee}. "
    f"Les KPI sont calculés sur les feux dont l’IFM appartient à cette classe, "
    f"pour le seuil IFM {seuil_selectionne:.1f}."
)

st.subheader("Caractéristiques des feux survenus sous le seuil")
feux_sous_seuil = feux_classe.loc[
    feux_classe["ifm_jour"].notna()
    & (feux_classe["ifm_jour"] < seuil_selectionne),
    ["date_alerte", "nom_commune", "code_insee", "surface_parcourue_ha", "ifm_jour"],
].copy()

if feux_sous_seuil.empty:
    st.success("Aucun feu avec un IFM exploitable n’est survenu sous le seuil sélectionné.")
else:
    feux_sous_seuil = feux_sous_seuil.sort_values(
        ["date_alerte", "nom_commune", "code_insee"],
        ascending=[False, True, True],
    ).reset_index(drop=True)

    def libelle_feu(index: int) -> str:
        feu = feux_sous_seuil.iloc[index]
        commune = feu["nom_commune"] if pd.notna(feu["nom_commune"]) else "Commune inconnue"
        code = feu["code_insee"] if pd.notna(feu["code_insee"]) else "Code inconnu"
        return (
            f"{feu['date_alerte']:%d/%m/%Y} — {commune} ({code}) — "
            f"IFM {feu['ifm_jour']:.1f}"
        )

    feux_selectionnes = st.multiselect(
        "Sélectionner les feux à détailler",
        options=list(range(len(feux_sous_seuil))),
        format_func=libelle_feu,
    )
    if not feux_selectionnes:
        st.info("Sélectionne un ou plusieurs feux pour afficher leurs caractéristiques.")
    else:
        tableau_feux_selectionnes = feux_sous_seuil.iloc[feux_selectionnes].rename(
            columns={
                "date_alerte": "Date du feu",
                "nom_commune": "Commune",
                "code_insee": "Code INSEE",
                "surface_parcourue_ha": "Surface parcourue (ha)",
                "ifm_jour": "IFM du jour",
            }
        )
        st.dataframe(
            tableau_feux_selectionnes.style.format(
                {
                    "Date du feu": lambda valeur: valeur.strftime("%d/%m/%Y"),
                    "Surface parcourue (ha)": "{:.2f}",
                    "IFM du jour": "{:.1f}",
                },
                na_rep="Non renseigné",
            ),
            hide_index=True,
            width="stretch",
        )


tableau = kpis_classe[
    [
        "seuil_ifm",
        "feux_total",
        "feux_couverts",
        "feux_survenus_sous_seuil",
        "couverture",
        "jours_activation",
        "taux_jours_sans_feu",
    ]
].rename(
    columns={
        "seuil_ifm": "Seuil IFM",
        "feux_total": "Feux analysés",
        "feux_couverts": "Feux couverts",
        "feux_survenus_sous_seuil": "Feux survenus sous le seuil",
        "couverture": "Part des feux couverts",
        "jours_activation": "Nombre total d’alertes",
        "taux_jours_sans_feu": "Taux de fausses alertes",
    }
)

def mettre_en_evidence_seuil(ligne: pd.Series) -> list[str]:
    if round(float(ligne["Seuil IFM"]), 1) == round(float(seuil_selectionne), 1):
        couleur = "background-color: #d9f2df; font-weight: bold"
    else:
        couleur = ""
    return [couleur] * len(ligne)

tableau_style = (
    tableau.style.apply(mettre_en_evidence_seuil, axis=1)
    .format(
        {
            "Seuil IFM": "{:.1f}",
            "Part des feux couverts": "{:.1%}",
            "Taux de fausses alertes": "{:.1%}",
        },
        na_rep="—",
    )
)
st.dataframe(tableau_style, hide_index=True, width="stretch")
