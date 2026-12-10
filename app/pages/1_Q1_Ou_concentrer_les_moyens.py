"""Q1 : où concentrer les moyens ? Les feux du 77 de 2020 à 2025, étape par étape.

Page de Destiné BEHANZIN. Suivi des feux par année et par commune, d'où se déduisent les communes prioritaires,
puis causes, où et quand, population, et une conclusion avec des recommandations.
Lit marts.fait_feux, marts.dim_commune, marts.fait_danger_jour, staging.stg_ifm et les sources bonus nettoyées (décision D42) :
staging.stg_surface_foret_communes_77 (BD Forêt) et staging.stg_vacances_scolaires (printemps 2021 corrigé).
Trois catégories de jours (décision Q1-11) : vacances, hors vacances, confinement (les trois confinements
de 2020-2021, vacances comprises).
"""
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from db import requete
from style import COULEUR_77, COULEUR_AUTRES

SEUIL_IFM = 21.3        # seuil du groupe
SEUIL_VACANCES = 11.2   # seuil proposé pendant les vacances scolaires
FEUX_ANNEE_FORTE = 2    # feux dans l'année pour qu'une commune soit au-dessus de la ligne
MIN_ANNEES_FORTES = 2   # années au-dessus de la ligne pour être prioritaire
PLANCHER_TAUX = 3       # feux sur la période sous lesquels un taux par habitant n'est pas lu
SAISONS = {
    "Toute l'année": list(range(1, 13)),
    "Été (juin à septembre)": [6, 7, 8, 9],
    "Hors été": [1, 2, 3, 4, 5, 10, 11, 12],
}
TAILLES = ["Tous les feux", "Moins de 1 ha", "1 ha ou plus"]
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
MOIS_LONG = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
             "novembre", "décembre"]
CAUSES = {
    "Involontaire (particulier)": "Imprudence d'un particulier",
    "Involontaire (travaux)": "Travaux",
    "Accidentelle": "Accident",
    "Malveillance": "Acte volontaire",
}
TRANCHES = ["Nuit (0 h - 7 h)", "Matin (7 h - 13 h)", "Après-midi (13 h - 17 h)", "Soir (17 h - minuit)"]
PRIO, AUTRE = "Communes prioritaires", "Autres communes"
GROUPES = alt.Scale(domain=[PRIO, AUTRE], range=[COULEUR_77, COULEUR_AUTRES])
LEGENDE = alt.Legend(title=None, orient="top", direction="vertical", labelFontSize=14, labelLimit=400)
GRILLE = alt.Axis(gridOpacity=0.3, tickCount=5, format="~d")
MILLIERS = alt.Axis(gridOpacity=0.3, tickCount=4,
                    labelExpr="replace(format(datum.value, ',d'), regexp(',', 'g'), ' ')")


def virgule(valeur: float, decimales: int = 1) -> str:
    return "n.d." if valeur != valeur else f"{valeur:.{decimales}f}".replace(".", ",")


def pct(partie: float, total: float) -> float:
    return 100 * partie / total if total else 0.0


def liste(noms: list[str]) -> str:
    noms = list(noms)
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


def conclusion(texte: str) -> None:
    st.markdown(f'<div class="q1-conclusion"><div class="etiquette">Conclusion</div>{texte}</div>',
                unsafe_allow_html=True)


def lisible(graphique: alt.TopLevelMixin) -> alt.TopLevelMixin:
    """Police plus grande et pas de cadre : lisible sans connaître les graphiques."""
    return (graphique.configure_axis(labelFontSize=13, titleFontSize=13, labelOverlap=False)
            .configure_title(fontSize=16, anchor="start", offset=10)
            .configure_view(stroke=None))


def barres_horizontales(donnees: pd.DataFrame, y: str, x: str, texte: str, titre: str, titre_x: str,
                        couleur, ordre: list[str], hauteur: int, maxi: float | None = None):
    echelle = alt.Scale(domain=[0, maxi]) if maxi else alt.Undefined
    base = alt.Chart(donnees).encode(
        y=alt.Y(f"{y}:N", sort=ordre, title=None, axis=alt.Axis(labelLimit=300, ticks=False, domain=False)))
    return lisible(alt.layer(
        base.mark_bar(cornerRadiusEnd=4, height=22).encode(
            x=alt.X(f"{x}:Q", title=titre_x, scale=echelle, axis=GRILLE), color=couleur,
            tooltip=[alt.Tooltip(f"{y}:N", title=" "), alt.Tooltip(f"{texte}:N", title="Valeur")]),
        base.mark_text(align="left", dx=6, fontWeight=700, fontSize=14).encode(x=f"{x}:Q", text=f"{texte}:N"),
    ).properties(height=hauteur, title=titre))


# ---------------------------------------------------------------- mise en page
st.set_page_config(page_title="Q1 · Où concentrer les moyens", layout="wide")
st.markdown(
    f"""
    <style>
    .q1-sous-titre {{ font-size: 1.1rem; opacity: .75; margin-top: -.6rem; }}
    .q1-conclusion {{ border-left: 5px solid {COULEUR_77}; background: {COULEUR_77}14; border-radius: 0 12px 12px 0;
                      padding: .9rem 1.2rem; margin: .6rem 0 2.4rem; line-height: 1.7; font-size: 1.08rem; }}
    .q1-conclusion .etiquette {{ font-size: .75rem; letter-spacing: .08em; text-transform: uppercase;
                                 font-weight: 700; color: {COULEUR_77}; margin-bottom: .3rem; }}
    .q1-final {{ border: 2px solid {COULEUR_77}; border-radius: 16px; padding: 1.3rem 1.6rem; line-height: 1.7;
                 font-size: 1.08rem; }}
    .q1-final h4 {{ margin: .2rem 0 .5rem; }}
    .q1-final li {{ margin-bottom: .45rem; }}
    .q1-cadre {{ border: 1px solid rgba(128,128,128,.25); border-top: 5px solid {COULEUR_77}; border-radius: 12px;
                 padding: 1rem 1.1rem; height: 100%; }}
    .q1-cadre .theme {{ font-size: .75rem; letter-spacing: .08em; text-transform: uppercase; font-weight: 700;
                        opacity: .7; }}
    .q1-cadre .chiffre {{ font-size: 2.3rem; font-weight: 800; color: {COULEUR_77}; line-height: 1.15;
                          margin: .2rem 0 .4rem; }}
    .q1-cadre .texte {{ font-size: 1rem; line-height: 1.45; }}
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("Où concentrer les moyens en Seine-et-Marne ?")
st.markdown('<p class="q1-sous-titre">Feux de forêt du 77, de 2020 à 2025 : on suit les feux année par année, '
            "on en déduit les communes où agir, puis on regarde pourquoi, où et quand ils partent.</p>",
            unsafe_allow_html=True)
st.subheader("L'essentiel de l'analyse")
st.caption("Tous les feux, toute l'année, 2020-2025. Le détail et la démonstration sont plus bas, étape par étape.")
emplacement_cadres = st.container()

# ---------------------------------------------------------------- données
feux_tous = requete(
    """
    SELECT id_feu, annee, code_insee, nom_commune, date_alerte, heure_alerte, mois_alerte,
           surface_parcourue_ha, coalesce(nature, 'Non renseignée') AS cause, ifm_jour
    FROM marts.fait_feux
    WHERE code_departement = '77'
    """
)
communes = requete(
    """
    SELECT c.code_insee, c.nom_commune, c.population, c.latitude_maille, c.longitude_maille,
           b.taux_boisement_pct AS taux_boisement
    FROM marts.dim_commune c
    LEFT JOIN staging.stg_surface_foret_communes_77 b ON b.code_insee = c.code_insee
    WHERE c.code_departement = '77'
    """
)
jours = requete(
    """
    SELECT d::date AS jour,
           CASE WHEN v.confinement OR v.sorties_limitees_10_km THEN 'confinement'
                WHEN v.vacances_zone_c THEN 'vacances' ELSE 'hors vacances' END AS periode
    FROM generate_series('2020-01-01'::date, '2025-12-31'::date, interval '1 day') AS d
    LEFT JOIN staging.stg_vacances_scolaires v ON v.jour = d::date
    """
)
danger = requete(
    """
    SELECT jour, ifm_max FROM marts.fait_danger_jour WHERE code_departement = '77'
    """
)
ifm_jour = requete(
    """
    SELECT i.jour, i.latitude AS latitude_maille, i.longitude AS longitude_maille, i.ifm
    FROM staging.stg_ifm i
    JOIN (SELECT DISTINCT latitude_maille, longitude_maille FROM marts.dim_commune
          WHERE code_departement = '77') m
      ON m.latitude_maille = i.latitude AND m.longitude_maille = i.longitude
    """
)
jours["vacances"] = jours["periode"] == "vacances"
for table, colonne in [(feux_tous, "date_alerte"), (jours, "jour"), (ifm_jour, "jour"), (danger, "jour")]:
    table[colonne] = pd.to_datetime(table[colonne])
feux_tous = feux_tous.merge(jours.rename(columns={"jour": "date_alerte"}), on="date_alerte", how="left")
# Alerte du jour du feu : IFM du département, maximum de ses mailles (journal D39 ; décision Q1-12)
feux_tous = feux_tous.merge(danger.rename(columns={"jour": "date_alerte", "ifm_max": "ifm_departement"}),
                            on="date_alerte", how="left")
feux_tous["heure"] = pd.to_datetime(feux_tous["heure_alerte"].astype(str), format="%H:%M:%S").dt.hour
annees = [int(a) for a in sorted(feux_tous["annee"].unique())]
nb_annees = len(annees)
noms = communes.set_index("code_insee")["nom_commune"]

# =========================================================================== 1. SUIVI DES FEUX
st.header("1. Les feux au fil des années", divider="orange")
st.caption("Cette étape porte sur tous les feux, toute l'année : c'est elle qui désigne les communes prioritaires.")
totaux_an = feux_tous.groupby("annee").size().reindex(annees, fill_value=0).rename("feux").reset_index()
base_total = alt.Chart(totaux_an).encode(
    x=alt.X("annee:O", title=None, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("feux:Q", title="Feux dans l'année", scale=alt.Scale(domainMin=0), axis=GRILLE),
    tooltip=[alt.Tooltip("annee:O", title="Année"), alt.Tooltip("feux:Q", title="Feux")],
)
st.altair_chart(
    lisible(alt.layer(
        base_total.mark_line(strokeWidth=3, color="#5a5a5a"),
        base_total.mark_point(size=90, filled=True, color="#5a5a5a"),
        base_total.mark_text(dy=-16, fontWeight=700, fontSize=15).encode(text="feux:Q"),
    ).properties(height=280, title="Combien de feux dans le 77 chaque année ?")),
    width="stretch",
)

# Une courbe par commune ayant eu au moins 2 feux une année ; la ligne pointillée marque 2 feux.
par_commune_an = (feux_tous.groupby(["code_insee", "annee"]).size().unstack(fill_value=0)
                  .reindex(columns=annees, fill_value=0))
annees_fortes = (par_commune_an >= FEUX_ANNEE_FORTE).sum(axis=1)
total_commune = par_commune_an.sum(axis=1)
montrees = sorted(annees_fortes[annees_fortes >= 1].index, key=lambda c: (-annees_fortes[c], -total_commune[c]))
codes_prio = [c for c in montrees if annees_fortes[c] >= MIN_ANNEES_FORTES]
noms_prio = [noms[c] for c in codes_prio]

st.subheader("Et commune par commune ?")
st.markdown(f"Une courbe par commune qui a eu **au moins {FEUX_ANNEE_FORTE} feux une année**. La ligne pointillée "
            f"marque {FEUX_ANNEE_FORTE} feux. **En couleur : les communes qui passent cette ligne au moins "
            f"{MIN_ANNEES_FORTES} années.**")
par_ligne = 4
for debut in range(0, len(montrees), par_ligne):
    colonnes = st.columns(par_ligne)
    for colonne, code in zip(colonnes, montrees[debut:debut + par_ligne]):
        serie = par_commune_an.loc[code].rename("feux").rename_axis("annee").reset_index()
        couleur = COULEUR_77 if code in codes_prio else COULEUR_AUTRES
        n = int(annees_fortes[code])
        echelle_y = alt.Scale(domain=[0, max(int(serie["feux"].max()), 4) * 1.25])
        base = alt.Chart(serie).encode(
            x=alt.X("annee:O", title=None, axis=alt.Axis(labelAngle=0, labelExpr="'’' + slice(datum.label, 2)")),
            y=alt.Y("feux:Q", title=None, axis=None, scale=echelle_y),
            tooltip=[alt.Tooltip("annee:O", title="Année"), alt.Tooltip("feux:Q", title="Feux")],
        )
        ligne_2 = alt.Chart(pd.DataFrame({"y": [FEUX_ANNEE_FORTE]})).mark_rule(
            strokeDash=[4, 4], color="#8c8c8c").encode(y=alt.Y("y:Q", axis=None, scale=echelle_y))
        colonne.altair_chart(
            lisible(alt.layer(
                ligne_2,
                base.mark_line(strokeWidth=3, color=couleur),
                base.mark_point(size=60, filled=True, color=couleur),
                base.mark_text(dy=-12, fontWeight=700, fontSize=13).encode(text="feux:Q"),
            ).properties(height=170, title=alt.TitleParams(
                noms[code], subtitle=f"{n} année{'s' if n > 1 else ''} à {FEUX_ANNEE_FORTE} feux ou plus",
                fontSize=15, subtitleFontSize=12))),
            width="stretch",
        )

part_prio = pct(total_commune[codes_prio].sum(), len(feux_tous))
une_seule = len(montrees) - len(codes_prio)
annee_max = int(totaux_an.loc[totaux_an["feux"].idxmax(), "annee"])
annee_min = int(totaux_an.loc[totaux_an["feux"].idxmin(), "annee"])
conclusion(
    f"Le nombre de feux du 77 change beaucoup d'une année à l'autre : <b>{int(totaux_an['feux'].min())} en "
    f"{annee_min}, {int(totaux_an['feux'].max())} en {annee_max}</b>. Mais commune par commune, les mêmes noms "
    f"reviennent. <b>{len(codes_prio)} communes passent la ligne des {FEUX_ANNEE_FORTE} feux au moins "
    f"{MIN_ANNEES_FORTES} années : "
    + ", ".join(f"{noms[c]} ({int(annees_fortes[c])} années)" for c in codes_prio)
    + f".</b> Ce sont les <b>communes prioritaires</b>. Elles font {virgule(part_prio, 0)} % des feux du 77 sur "
    f"2020-2025. Les {une_seule} autres communes ne passent la ligne qu'une seule année."
)

# ---------------------------------------------------------------- l'essentiel (calculé sur tous les feux)
prio_tous = feux_tous[feux_tous["code_insee"].isin(codes_prio)]
autres_tous = feux_tous[~feux_tous["code_insee"].isin(codes_prio)]
connues_tous = prio_tous["cause"].isin(CAUSES)
connues_autres_tous = autres_tous["cause"].isin(CAUSES)
cadre_cause = pct((prio_tous["cause"] == list(CAUSES)[0]).sum(), connues_tous.sum())
cadre_cause_autres = pct((autres_tous["cause"] == list(CAUSES)[0]).sum(), connues_autres_tous.sum())
nb_jours_vac, nb_jours_hors = int(jours["vacances"].sum()), int((jours["periode"] == "hors vacances").sum())
cadre_vac = 100 * prio_tous["vacances"].sum() / nb_jours_vac
cadre_hors = 100 * (prio_tous["periode"] == "hors vacances").sum() / nb_jours_hors
cadre_sans_alerte = pct((prio_tous["ifm_departement"] < SEUIL_IFM).sum(), len(prio_tous))
cadres = [
    ("Où", f"{virgule(part_prio, 0)} %",
     f"des feux du 77 partent dans {len(codes_prio)} communes : {liste(noms_prio)} "
     f"({int(total_commune[codes_prio].sum())} feux sur {len(feux_tous)}, soit "
     f"{virgule(total_commune[codes_prio].sum() / nb_annees)} par an)."),
    ("Qui", f"{virgule(cadre_cause, 0)} %",
     "des feux de ces communes dont la cause est connue viennent de l'imprudence d'un particulier "
     f"(contre {virgule(cadre_cause_autres, 0)} % ailleurs)."),
    ("Quand", f"{virgule(cadre_vac / cadre_hors)} fois plus",
     f"de feux par jour pendant les vacances scolaires dans ces communes ({virgule(cadre_vac)} pour 100 jours, "
     f"contre {virgule(cadre_hors)} hors vacances ; jours de confinement à part)."),
    ("L'alerte", f"{virgule(cadre_sans_alerte / 10, 0)} feux sur 10",
     f"dans ces communes partent un jour où l'alerte actuelle ({virgule(SEUIL_IFM)}) n'est pas déclenchée."),
]
with emplacement_cadres:
    for colonne, (theme, chiffre, texte) in zip(st.columns(4), cadres):
        colonne.markdown(f'<div class="q1-cadre"><div class="theme">{theme}</div><div class="chiffre">{chiffre}</div>'
                         f'<div class="texte">{texte}</div></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- filtres (étapes 2 à 4)
st.markdown("**Pour la suite, vous pouvez choisir la saison et la taille du feu.** Les communes prioritaires ne "
            "changent pas.")
with st.container(border=True):
    f1, f2 = st.columns(2)
    saison = f1.segmented_control("Saison", list(SAISONS), default="Toute l'année") or "Toute l'année"
    taille = f2.segmented_control("Taille du feu", TAILLES, default="Tous les feux") or "Tous les feux"
mois_retenus = SAISONS[saison]
feux = feux_tous[feux_tous["mois_alerte"].isin(mois_retenus)]
if taille == "Moins de 1 ha":
    feux = feux[feux["surface_parcourue_ha"] < 1]
elif taille == "1 ha ou plus":
    feux = feux[feux["surface_parcourue_ha"] >= 1]
if feux.empty:
    st.warning("Aucun feu pour ces filtres.")
    st.stop()
feux = feux.assign(groupe=np.where(feux["code_insee"].isin(codes_prio), PRIO, AUTRE))
prio, autres = feux[feux["groupe"] == PRIO], feux[feux["groupe"] == AUTRE]
jours_retenus = jours[jours["jour"].dt.month.isin(mois_retenus)]
if len(prio) < 20:
    st.warning(f"Avec ces filtres, les communes prioritaires ne comptent que {len(prio)} feux : "
               "les conclusions ne se lisent pas.")

# =========================================================================== 2. CAUSES
st.header("2. Qui allume les feux ?", divider="orange")
connues = feux[feux["cause"].isin(CAUSES)]
causes = connues.groupby(["groupe", "cause"]).size().rename("feux").reset_index()
causes["part"] = 100 * causes["feux"] / causes.groupby("groupe")["feux"].transform("sum")
causes["cause_lue"] = causes["cause"].map(CAUSES)
causes["libelle"] = causes["part"].map(lambda v: f"{virgule(v, 0)} %")
base_c = alt.Chart(causes).encode(
    y=alt.Y("cause_lue:N", sort=list(CAUSES.values()), title=None,
            axis=alt.Axis(labelLimit=300, ticks=False, domain=False)),
    yOffset=alt.YOffset("groupe:N", sort=[PRIO, AUTRE]),
)
st.altair_chart(
    lisible(alt.layer(
        base_c.mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("part:Q", title="Sur 100 feux dont la cause est connue", scale=alt.Scale(domain=[0, 100]),
                    axis=GRILLE),
            color=alt.Color("groupe:N", scale=GROUPES, legend=LEGENDE),
            tooltip=[alt.Tooltip("groupe:N", title="Communes"), alt.Tooltip("cause_lue:N", title="Cause"),
                     alt.Tooltip("feux:Q", title="Feux")]),
        base_c.mark_text(align="left", dx=6, fontWeight=700, fontSize=13).encode(x="part:Q", text="libelle:N"),
    ).properties(height=320, title="La cause des feux, quand elle est connue")),
    width="stretch",
)
connues_prio, connues_autres = int(prio["cause"].isin(CAUSES).sum()), int(autres["cause"].isin(CAUSES).sum())
st.caption(f"Cause connue pour {connues_prio} feux sur {len(prio)} dans les communes prioritaires, "
           f"{connues_autres} sur {len(autres)} ailleurs. Les causes sont données par groupe de communes, pas commune "
           "par commune (spécification, section 7). « Imprudence d'un particulier » : cause « involontaire "
           "(particulier) » de la BDIFF.")
cles = list(CAUSES)
part_particulier_prio = pct((prio["cause"] == cles[0]).sum(), connues_prio)
part_particulier_autres = pct((autres["cause"] == cles[0]).sum(), connues_autres)
part_travaux_autres = pct((autres["cause"] == cles[1]).sum(), connues_autres)
conclusion(
    "Toutes les causes connues sont humaines. Dans les communes prioritaires, <b>"
    f"{virgule(part_particulier_prio, 0)} feux sur 100 viennent de l'imprudence d'un particulier</b>, contre "
    f"{virgule(part_particulier_autres, 0)} ailleurs, où les travaux en font {virgule(part_travaux_autres, 0)}. "
    "Limite : la cause n'est connue que pour un feu sur deux environ."
)

# =========================================================================== 3. OÙ ET QUAND
st.header("3. Où et quand les feux partent", divider="orange")
c1, c2 = st.columns(2)
par_mois = feux.groupby(["mois_alerte", "groupe"]).size().rename("feux").reset_index()
par_mois["mois"] = par_mois["mois_alerte"].map(lambda m: MOIS[m - 1])
mois_max = MOIS_LONG[int((prio if len(prio) else feux).groupby("mois_alerte").size().idxmax()) - 1]
c1.altair_chart(
    lisible(alt.Chart(par_mois).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("mois:N", sort=[MOIS[m - 1] for m in mois_retenus], title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("feux:Q", stack=True, title="Feux, 2020-2025", axis=GRILLE),
        color=alt.Color("groupe:N", scale=GROUPES, legend=LEGENDE), order=alt.Order("groupe:N", sort="descending"),
        tooltip=[alt.Tooltip("mois:N", title="Mois"), alt.Tooltip("groupe:N", title="Communes"),
                 alt.Tooltip("feux:Q", title="Feux")],
    ).properties(height=300, title=f"Quel mois ? Le plus de feux en {mois_max}")),
    width="stretch",
)

tranche = pd.cut(feux["heure"], [0, 7, 13, 17, 24], right=False, labels=TRANCHES)
heures = (feux.assign(tranche=tranche).groupby(["groupe", "tranche"], observed=False).size().rename("feux")
          .reset_index())
heures["part"] = 100 * heures["feux"] / heures.groupby("groupe")["feux"].transform("sum").replace(0, np.nan)
heures["libelle"] = heures["part"].map(lambda v: f"{virgule(v, 0)} %")
base_h = alt.Chart(heures).encode(
    y=alt.Y("tranche:N", sort=TRANCHES, title=None, axis=alt.Axis(labelLimit=300, ticks=False, domain=False)),
    yOffset=alt.YOffset("groupe:N", sort=[PRIO, AUTRE]),
)
aprem_prio = pct(prio["heure"].between(13, 16).sum(), len(prio))
aprem_autres = pct(autres["heure"].between(13, 16).sum(), len(autres))
c2.altair_chart(
    lisible(alt.layer(
        base_h.mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("part:Q", title="Sur 100 feux", scale=alt.Scale(domain=[0, 100]), axis=GRILLE),
            color=alt.Color("groupe:N", scale=GROUPES, legend=LEGENDE),
            tooltip=[alt.Tooltip("groupe:N", title="Communes"), alt.Tooltip("tranche:N", title="Moment"),
                     alt.Tooltip("feux:Q", title="Feux")]),
        base_h.mark_text(align="left", dx=6, fontWeight=700, fontSize=13).encode(x="part:Q", text="libelle:N"),
    ).properties(height=300, title="À quelle heure ?")),
    width="stretch",
)

c3, c4 = st.columns(2)
jours_vac = int(jours_retenus["vacances"].sum())
PERIODES = {"vacances": "Pendant les vacances scolaires", "hors vacances": "Hors vacances",
            "confinement": "Confinement (2020-2021)"}
jours_periode = jours_retenus["periode"].value_counts()
vac = pd.DataFrame([
    {"groupe": g, "periode": libelle, "feux": int((d["periode"] == cle).sum()), "jours": int(jours_periode.get(cle, 0))}
    for g, d in [(PRIO, prio), (AUTRE, autres)]
    for cle, libelle in PERIODES.items()
])
vac = vac[vac["jours"] > 0]
vac["pour_100"] = 100 * vac["feux"] / vac["jours"].replace(0, np.nan)
vac["libelle"] = vac["pour_100"].map(lambda v: virgule(v, 1))
base_v = alt.Chart(vac).encode(
    y=alt.Y("periode:N", sort=list(PERIODES.values()), title=None,
            axis=alt.Axis(labelLimit=300, ticks=False, domain=False)),
    yOffset=alt.YOffset("groupe:N", sort=[PRIO, AUTRE]),
)
c3.altair_chart(
    lisible(alt.layer(
        base_v.mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("pour_100:Q", title="Feux pour 100 jours", axis=GRILLE,
                    scale=alt.Scale(domain=[0, float(vac["pour_100"].max(skipna=True) or 1) * 1.2])),
            color=alt.Color("groupe:N", scale=GROUPES, legend=LEGENDE),
            tooltip=[alt.Tooltip("groupe:N", title="Communes"), alt.Tooltip("periode:N", title="Période"),
                     alt.Tooltip("feux:Q", title="Feux"), alt.Tooltip("jours:Q", title="Jours")]),
        base_v.mark_text(align="left", dx=6, fontWeight=700, fontSize=13).encode(x="pour_100:Q", text="libelle:N"),
    ).properties(height=300, title="Pendant les vacances scolaires ?")),
    width="stretch",
)

touchees = set(feux["code_insee"])
foret = communes.assign(groupe=np.select(
    [communes["code_insee"].isin(codes_prio), communes["code_insee"].isin(touchees)],
    [PRIO, "Autres communes avec des feux"], default="Communes sans feu"))
ordre_foret = [PRIO, "Autres communes avec des feux", "Communes sans feu"]
foret = (foret.groupby("groupe")["taux_boisement"].mean().reindex(ordre_foret).rename("boisement")
         .rename_axis("groupe").reset_index())
foret["libelle"] = foret["boisement"].map(lambda v: f"{virgule(v, 0)} %")
c4.altair_chart(
    barres_horizontales(foret, "groupe", "boisement", "libelle", "Dans quelles communes ? La part de forêt",
                        "Part de la commune couverte de forêt (%)",
                        alt.condition(f"datum.groupe == '{PRIO}'", alt.value(COULEUR_77), alt.value(COULEUR_AUTRES)),
                        ordre_foret, 220, 100),
    width="stretch",
)

ifm_groupes = pd.DataFrame([
    {"groupe": g, "niveau": n, "feux": int(m.sum()), "total": len(d)}
    for g, d in [(PRIO, prio), (AUTRE, autres)]
    for n, m in [(f"Sous {virgule(SEUIL_IFM)} : pas d'alerte", d["ifm_departement"] < SEUIL_IFM),
                 (f"{virgule(SEUIL_IFM)} ou plus : alerte", d["ifm_departement"] >= SEUIL_IFM)]
])
ifm_groupes["sur_10"] = 10 * ifm_groupes["feux"] / ifm_groupes["total"].replace(0, np.nan)
ifm_groupes["libelle"] = ifm_groupes["sur_10"].map(lambda v: virgule(v, 0))
niveaux = list(ifm_groupes["niveau"].unique())
st.altair_chart(
    lisible(alt.layer(
        alt.Chart(ifm_groupes).mark_bar(height=30).encode(
            y=alt.Y("groupe:N", sort=[PRIO, AUTRE], title=None,
                    axis=alt.Axis(labelLimit=300, ticks=False, domain=False)),
            x=alt.X("sur_10:Q", stack="zero", title="Sur 10 feux", scale=alt.Scale(domain=[0, 10]), axis=GRILLE),
            color=alt.Color("niveau:N", sort=niveaux, legend=LEGENDE,
                            scale=alt.Scale(domain=niveaux, range=[COULEUR_77, COULEUR_AUTRES])),
            order=alt.Order("niveau:N", sort="descending"),
            tooltip=[alt.Tooltip("groupe:N", title="Communes"), alt.Tooltip("niveau:N", title="Indice du jour"),
                     alt.Tooltip("feux:Q", title="Feux")]),
        alt.Chart(ifm_groupes).mark_text(color="white", fontWeight=700, fontSize=15).encode(
            y=alt.Y("groupe:N", sort=[PRIO, AUTRE]), x=alt.X("sur_10:Q", stack="zero", bandPosition=0.5),
            detail="niveau:N", order=alt.Order("niveau:N", sort="descending"), text="libelle:N"),
    ).properties(height=alt.Step(48), title=f"Le jour du feu, l'alerte actuelle ({virgule(SEUIL_IFM)}) était-elle "
                                   "déclenchée ?")),
    width="stretch",
)
st.caption(f"Alerte actuelle : indice de danger météo (IFM) de {virgule(SEUIL_IFM)} ou plus. Indice du jour pour le "
           "département : le plus élevé de ses mailles (Copernicus), celui qui déclenche le dispositif.")
sous_seuil = pct((prio["ifm_departement"] < SEUIL_IFM).sum(), len(prio))
vac_feux_prio = pct(prio["vacances"].sum(), len(prio))
part_jours_vac = pct(jours_vac, len(jours_retenus))
v = vac.set_index(["groupe", "periode"])["pour_100"]
boise = foret.set_index("groupe")["boisement"]
conclusion(
    f"<b>Quand</b> : dans les communes prioritaires, surtout en {mois_max}, et <b>l'après-midi</b> : "
    f"{virgule(aprem_prio, 0)} feux sur 100 partent entre 13 h et 17 h (contre {virgule(aprem_autres, 0)} "
    f"ailleurs). <b>Pendant les vacances scolaires</b>, ces communes ont "
    f"{virgule(v.get((PRIO, 'Pendant les vacances scolaires'), np.nan))} feux pour 100 jours, contre "
    f"{virgule(v.get((PRIO, 'Hors vacances'), np.nan))} hors vacances"
    + (f", et {virgule(v.get((PRIO, PERIODES['confinement'])))} pendant les confinements de 2020-2021"
       if (PRIO, PERIODES["confinement"]) in v.index else "")
    + ". "
    f"<b>Où</b> : dans des communes très boisées ({virgule(boise.get(PRIO, np.nan), 0)} % de forêt, contre "
    f"{virgule(boise.get('Autres communes avec des feux', np.nan), 0)} % pour les autres communes avec des feux). "
    f"<b>Alerte</b> : <b>{virgule(sous_seuil / 10, 0)} feux sur 10</b> des communes prioritaires partent un jour où "
    "l'alerte actuelle n'est pas déclenchée."
)

# =========================================================================== 4. POPULATION
st.header("4. Et la population ?", divider="orange")
pop = (feux.groupby("code_insee").size().rename("feux").reset_index()
       .merge(communes[["code_insee", "nom_commune", "population"]], on="code_insee"))
pop["groupe"] = np.where(pop["code_insee"].isin(codes_prio), PRIO, AUTRE)
peuplees = pop.sort_values("population", ascending=False).head(10)
lues = pop[pop["feux"] >= PLANCHER_TAUX].copy()
lues["pour_10000"] = 10000 * lues["feux"] / lues["population"]
ordre_peuplees = list(peuplees.sort_values("population", ascending=False)["nom_commune"])
st.altair_chart(
    lisible(alt.layer(
        alt.Chart(peuplees).mark_bar(cornerRadiusEnd=4).encode(
            y=alt.Y("nom_commune:N", sort=ordre_peuplees, title=None,
                    axis=alt.Axis(labelLimit=300, ticks=False, domain=False)),
            x=alt.X("population:Q", title="Habitants", axis=MILLIERS,
                    scale=alt.Scale(domain=[0, float(peuplees["population"].max()) * 1.12])),
            color=alt.Color("groupe:N", scale=GROUPES, legend=LEGENDE),
            tooltip=[alt.Tooltip("nom_commune:N", title="Commune"), alt.Tooltip("population:Q", title="Habitants"),
                     alt.Tooltip("feux:Q", title="Feux")],
        ),
        alt.Chart(peuplees).transform_calculate(libelle="datum.feux + (datum.feux > 1 ? ' feux' : ' feu')")
        .mark_text(align="left", dx=6, fontWeight=700, fontSize=13).encode(
            y=alt.Y("nom_commune:N", sort=ordre_peuplees), x="population:Q", text="libelle:N"),
    ).properties(height=alt.Step(30), title="Les communes les plus peuplées ont peu de feux")),
    width="stretch",
)
ordre_lues = list(lues.sort_values("pour_10000", ascending=False)["nom_commune"])
st.altair_chart(
    lisible(alt.layer(
        alt.Chart(lues).mark_bar(cornerRadiusEnd=4).encode(
            y=alt.Y("nom_commune:N", sort=ordre_lues, title=None,
                    axis=alt.Axis(labelLimit=300, ticks=False, domain=False)),
            x=alt.X("pour_10000:Q", title="Feux en 6 ans pour 10 000 habitants", axis=GRILLE,
                    scale=alt.Scale(domain=[0, float(lues["pour_10000"].max()) * 1.12 if len(lues) else 1])),
            color=alt.Color("groupe:N", scale=GROUPES, legend=LEGENDE),
            tooltip=[alt.Tooltip("nom_commune:N", title="Commune"), alt.Tooltip("feux:Q", title="Feux"),
                     alt.Tooltip("population:Q", title="Habitants")],
        ),
        alt.Chart(lues).mark_text(align="left", dx=6, fontWeight=700, fontSize=13).encode(
            y=alt.Y("nom_commune:N", sort=ordre_lues), x="pour_10000:Q",
            text=alt.Text("pour_10000:Q", format=".0f")),
    ).properties(height=alt.Step(30), title="Pour 10 000 habitants, combien de feux ?")),
    width="stretch",
)
st.caption(f"Communes d'au moins {PLANCHER_TAUX} feux sur 2020-2025. Population : Admin Express, recensement au "
           "01/01/2023.")
grandes = peuplees.head(6)
taux_prio = lues[lues["groupe"] == PRIO].sort_values("pour_10000", ascending=False)
conclusion(
    f"Les communes avec des feux les plus peuplées n'ont eu que <b>{int(grandes['feux'].min())} à "
    f"{int(grandes['feux'].max())} feux</b> en six ans : ce n'est pas là que les feux se concentrent. Pour 10 000 "
    "habitants, les chiffres les plus hauts sont dans des communes très boisées : "
    + ", ".join(f"{t.nom_commune} ({virgule(t.pour_10000, 0)})" for t in lues.nlargest(3, "pour_10000").itertuples())
    + (" ; pour les communes prioritaires : "
       + ", ".join(f"{t.nom_commune} ({virgule(t.pour_10000, 0)})" for t in taux_prio.itertuples())
       if len(taux_prio) else "")
    + ". Les feux suivent la forêt et ceux qui s'y trouvent, pas le nombre d'habitants "
    "(la fréquentation de la forêt n'est pas mesurée : c'est une hypothèse)."
)

# =========================================================================== CONCLUSION ET RECOMMANDATIONS
st.header("Conclusion et recommandations", divider="orange")
mailles = communes.loc[communes["code_insee"].isin(codes_prio), ["code_insee", "latitude_maille", "longitude_maille"]]
jours_commune = mailles.merge(ifm_jour, on=["latitude_maille", "longitude_maille"])
jours_commune = jours_commune[jours_commune["jour"].dt.month.isin(mois_retenus)].merge(jours, on="jour", how="left")
feux_jour = prio.groupby(["code_insee", "date_alerte"]).size().rename("feux").reset_index()
jours_commune = jours_commune.merge(feux_jour.rename(columns={"date_alerte": "jour"}), on=["code_insee", "jour"],
                                    how="left").fillna({"feux": 0})
ifm_j, vac_j = jours_commune["ifm"], jours_commune["vacances"]
regle_a = ifm_j >= SEUIL_IFM
regle_b = regle_a | (vac_j & (ifm_j >= SEUIL_VACANCES))
feux_a, feux_b = int(jours_commune.loc[regle_a, "feux"].sum()), int(jours_commune.loc[regle_b, "feux"].sum())
jours_en_plus = (int(regle_b.sum()) - int(regle_a.sum())) / nb_annees
total = int(jours_commune["feux"].sum())
regle_actuelle = f"Aujourd'hui : dès {virgule(SEUIL_IFM)}"
regle_reco = f"Proposé : dès {virgule(SEUIL_VACANCES)} en vacances"
couverture = pd.DataFrame({"regle": [regle_actuelle, regle_reco], "feux": [feux_a, feux_b]})
couverture["libelle"] = couverture["feux"].map(lambda f: f"{f} feux sur {total}")
st.altair_chart(
    barres_horizontales(couverture, "regle", "feux", "libelle",
                        "Dans les communes prioritaires, combien de feux auraient eu l'alerte ? (2020-2025)",
                        "Feux partis un jour d'alerte",
                        alt.condition(f"datum.regle == '{regle_reco}'", alt.value(COULEUR_77),
                                      alt.value(COULEUR_AUTRES)),
                        [regle_actuelle, regle_reco], alt.Step(56), max(total, 1)),
    width="stretch",
)
st.markdown(
    f"""
    <div class="q1-final">
      <h4>Ce que disent les analyses</h4>
      <ol>
        <li><b>Suivi</b> : le nombre de feux change beaucoup d'une année à l'autre, mais les mêmes communes
            reviennent : {liste(noms_prio)} ({virgule(part_prio, 0)} % des feux du 77).</li>
        <li><b>Causes</b> : l'imprudence de particuliers, {virgule(part_particulier_prio, 0)} feux sur 100 quand la
            cause est connue.</li>
        <li><b>Où et quand</b> : en forêt, l'après-midi, pendant les vacances scolaires ;
            {virgule(sous_seuil / 10, 0)} feux sur 10 partent un jour sans alerte.</li>
        <li><b>Population</b> : les feux ne suivent pas le nombre d'habitants, mais la forêt.</li>
      </ol>
      <h4>Recommandations au SDIS 77</h4>
      <ol>
        <li><b>Concentrer les moyens sur {liste(noms_prio)}.</b></li>
        <li><b>Y déclencher l'alerte dès un indice de {virgule(SEUIL_VACANCES)} pendant les vacances scolaires</b>,
            au lieu de {virgule(SEUIL_IFM)} : {feux_b} feux sur {total} auraient eu l'alerte au lieu de {feux_a} en
            six ans, pour environ {virgule(jours_en_plus, 0)} jours d'alerte de plus par an (en comptant chaque
            commune séparément).</li>
        <li><b>Patrouiller l'après-midi</b>, de 13 h à 17 h.</li>
        <li><b>Tourner la prévention vers les particuliers</b> qui fréquentent la forêt.</li>
        <li>Partout ailleurs et le reste du temps, garder le seuil de {virgule(SEUIL_IFM)}, que Q3 vérifie et que Q2
            détaille par niveau de danger.</li>
      </ol>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption(
    f"Limites : {len(feux)} feux sur six ans ; cause connue pour un feu sur deux environ ; la fréquentation de la forêt "
    "n'est pas mesurée ; les grandes vacances tombent l'été, la saison la plus sèche ; les jours des trois "
    "confinements de 2020-2021 sont comptés à part. Sources : BDIFF 2020-2025, Admin Express, IFM Copernicus, BD Forêt (source bonus, D27), "
    "calendrier des vacances scolaires (zone C)."
)
