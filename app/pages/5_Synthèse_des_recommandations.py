"""Nos recommandations au SDIS 77, écrites pour un lecteur non technique.

La page se lit de haut en bas : les constats (où, quand), l'alerte d'aujourd'hui, les recommandations, ce qu'elles
coûtent, ce qu'il faut avant de décider, puis la conclusion. Aucun calcul ici : chaque chiffre est repris du dossier
KPI du groupe (fichiers cités dans l'encadré « D'où viennent les chiffres », en bas de page).
"""
import altair as alt
import pandas as pd
import streamlit as st

from style import (CHARBON, COULEUR_AUTRES, ORANGE, PAGES, appliquer_theme, bandeau, cartes, conclusion, entonnoir,
                   navigation)

st.set_page_config(page_title="Nos recommandations", layout="wide")
appliquer_theme("synthese")

st.markdown(
    """
    <style>
    .intro { font-size: 1.08rem; line-height: 1.75; max-width: 1050px; }
    .reco { position: relative; background: #fff; border: 1px solid #e4dccb; border-radius: 18px;
      padding: 1rem 1.3rem 1.05rem 4rem; margin-bottom: .8rem; box-shadow: 0 12px 28px -24px rgba(19,36,26,.7); }
    .reco::before { content: attr(data-n); position: absolute; left: 1.1rem; top: 1rem; width: 2rem; height: 2rem;
      border-radius: 50%; background: #e06425; color: #fff; font-weight: 800; display: flex; align-items: center;
      justify-content: center; }
    .reco .titre { font-weight: 750; font-size: 1.08rem; color: #13241a; }
    .reco .detail { margin-top: .3rem; line-height: 1.65; }
    .reco .reperes { margin-top: .5rem; display: flex; flex-wrap: wrap; gap: .35rem; }
    .reco .repere { font-size: .78rem; font-weight: 700; color: #13241a; background: #eef1e6; border: 1px solid #dfe5d4;
      border-radius: 999px; padding: .1rem .65rem; }
    table.lisible { width: 100%; border-collapse: separate; border-spacing: 0; background: #fff; font-size: .95rem;
      border: 1px solid #e4dccb; border-radius: 16px; overflow: hidden; margin-bottom: .8rem; }
    table.lisible th { background: #13241a; color: #e8efe6; text-align: left; font-weight: 700; padding: .65rem .8rem;
      font-size: .82rem; letter-spacing: .04em; }
    table.lisible td { padding: .65rem .8rem; border-top: 1px solid #efe9dc; vertical-align: top; line-height: 1.5; }
    table.lisible tr:nth-child(even) td { background: #faf7f0; }
    .resume { border-radius: 22px; padding: 1.6rem 1.9rem; color: #fff; line-height: 1.7; font-size: 1.1rem;
      background: radial-gradient(circle at 90% 100%, rgba(255,140,60,.6), transparent 40%),
                  linear-gradient(120deg, #13241a 0%, #1d3a28 60%, #5b2a12 100%);
      box-shadow: 0 22px 48px -28px rgba(19,36,26,.9); }
    .resume .etiquette { font-size: .76rem; letter-spacing: .16em; text-transform: uppercase; font-weight: 800;
      color: #b9d3b4; }
    .resume .phrase { font-size: 1.6rem; font-weight: 800; line-height: 1.3; margin: .35rem 0 .7rem;
      letter-spacing: -0.02em; }
    </style>
    """,
    unsafe_allow_html=True,
)


def recommandation(numero: int, titre: str, detail: str, reperes: list[str]) -> None:
    st.markdown(
        f'<div class="reco" data-n="{numero}"><div class="titre">{titre}</div><div class="detail">{detail}</div>'
        '<div class="reperes">' + "".join(f'<span class="repere">{r}</span>' for r in reperes) + "</div></div>",
        unsafe_allow_html=True,
    )


def tableau(donnees: pd.DataFrame) -> None:
    """Tableau lisible dont le texte passe à la ligne (plutôt qu'un tableau interactif qui coupe les phrases)."""
    tete = "".join(f"<th>{c}</th>" for c in donnees.columns)
    lignes = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in ligne) + "</tr>" for ligne in donnees.itertuples(index=False))
    st.markdown(f'<table class="lisible"><thead><tr>{tete}</tr></thead><tbody>{lignes}</tbody></table>',
                unsafe_allow_html=True)


def avant_apres(donnees: pd.DataFrame, titre: str, titre_x: str, maxi: float) -> alt.Chart:
    """Deux barres : la situation d'aujourd'hui en gris, la recommandation en orange."""
    base = alt.Chart(donnees).encode(
        y=alt.Y("regle:N", sort=list(donnees["regle"]), title=None,
                axis=alt.Axis(labelLimit=320, ticks=False, domain=False, labelFontSize=13)))
    return alt.layer(
        base.mark_bar(cornerRadiusEnd=6, height=30).encode(
            x=alt.X("valeur:Q", title=titre_x, scale=alt.Scale(domain=[0, maxi]),
                    axis=alt.Axis(gridOpacity=0.3, tickCount=5, labelFontSize=12, titleFontSize=12)),
            color=alt.Color("recommandee:N", scale=alt.Scale(domain=[False, True], range=[COULEUR_AUTRES, ORANGE]),
                            legend=None),
            tooltip=[alt.Tooltip("regle:N", title=" "), alt.Tooltip("libelle:N", title="Valeur")]),
        base.mark_text(align="left", dx=8, fontWeight=700, fontSize=14, color=CHARBON).encode(
            x="valeur:Q", text="libelle:N"),
    ).properties(height=alt.Step(52), title=alt.TitleParams(titre, anchor="start", fontSize=15, offset=10)
                 ).configure_view(stroke=None)


bandeau(
    "Nos recommandations au SDIS 77 · saison 2027",
    "Avec le même budget, mieux répartir les moyens",
    "Nous avons étudié les 209 feux de Seine-et-Marne de 2020 à 2025 : où ils partent, quand, et ce que vaut "
    "l'alerte. Voici ce que nous en retenons, et dans quel ordre agir.",
)
entonnoir("synthese")

# ---------------------------------------------------------------------------- l'alerte, en deux mots
conclusion(
    "Chaque jour, un indice de danger météo des forêts est calculé à partir de la température, de l'humidité, du vent "
    "et de la pluie. Nous avons placé l'alerte à <b>21,3</b>, là où commence le danger « élevé ». Le danger "
    "« modéré » commence à <b>11,2</b>. Le seuil réel du SDIS n'est pas public.",
    "Avant tout : l'alerte",
)

# ---------------------------------------------------------------------------- 1. où
st.header("1. Où partent les feux", divider="orange")
st.markdown(
    '<div class="intro">Les feux reviennent toujours aux mêmes endroits. En six ans, <b>5 communes concentrent 6 feux '
    "sur 10 du département</b> : Fontainebleau, Nemours, Le Vaudoué, Arbonne-la-Forêt et Larchant. Ce sont des "
    "communes très boisées. Les grandes villes, elles, ont peu de feux. Et parmi ces 5 communes, "
    "<b>Fontainebleau compte à elle seule près de la moitié des feux du département</b>.</div>",
    unsafe_allow_html=True,
)
st.write("")
gauche, droite = st.columns([1, 1.1], gap="large")
with gauche:
    cartes([
        ("Les 5 communes", "6 feux sur 10", "du département, soit 21 feux par an en moyenne."),
        ("Fontainebleau", "101 feux", "sur 209 dans le département en six ans : près de la moitié."),
    ])
with droite:
    communes = pd.DataFrame({
        "regle": ["Fontainebleau", "Nemours", "Le Vaudoué", "Arbonne-la-Forêt", "Larchant"],
        "valeur": [101, 11, 7, 4, 4],
        "recommandee": [True, False, False, False, False],
    })
    communes["libelle"] = communes["valeur"].map(lambda v: f"{v} feux")
    st.altair_chart(avant_apres(communes, "Les feux des 5 communes, 2020-2025", "Feux", 110), width="stretch")
st.page_link(PAGES["q1"][0], label="Voir l'analyse des lieux et des moments")

# ---------------------------------------------------------------------------- 2. quand
st.header("2. Quand partent les feux", divider="orange")
cartes([
    ("L'après-midi", "13 h - 17 h",
     "Près d'1 feu sur 2 démarre à ces heures dans ces communes, contre 1 sur 3 ailleurs."),
    ("Les vacances scolaires", "2 fois plus",
     "de départs de feu par jour qu'en dehors. Une partie de l'écart vient de la météo, car les grandes vacances "
     "tombent en été."),
    ("Le printemps", "La moitié",
     "des feux que l'alerte ne voit pas venir partent de mars à mai, quand le danger n'est encore que modéré. "
     "Surtout en 2021 et en 2025."),
    ("L'été", "7 jours sur 10",
     "d'alerte se passent sans aucun feu : l'alerte sonne souvent pour rien."),
])
st.write("")

# ---------------------------------------------------------------------------- 3. l'alerte d'aujourd'hui
st.header("3. Ce que vaut l'alerte d'aujourd'hui", divider="orange")
st.markdown(
    '<div class="intro">L\'indice est utile : plus il est haut, plus il y a de feux. Mais il ne suffit pas.'
    "<ul>"
    "<li><b>Il rate des feux</b> : avec une alerte à 21,3, 1 feu sur 2 démarre un jour sans alerte, dans les "
    "5 communes comme dans tout le département. Ces feux ratés partent surtout au printemps.</li>"
    "<li><b>Il sonne souvent pour rien</b> : l'été, 7 jours d'alerte sur 10 passent sans feu. Dans les 5 communes, "
    "98 jours de renfort sur 100 passent sans feu de 1 hectare ou plus.</li>"
    "<li><b>Il couvre bien les grands feux</b> : dans les 5 communes, le renfort aurait été en place pour 6 des "
    "7 feux de 1 hectare ou plus.</li>"
    "</ul>"
    "Monter l'alerte ferait rater encore plus de feux. La baisser partout la ferait sonner encore plus souvent pour "
    "rien, et coûterait cher. <b>On garde donc 21,3, et c'est sur le lieu, l'heure et la période que l'on "
    "gagne.</b></div>",
    unsafe_allow_html=True,
)
st.page_link(PAGES["q3"][0], label="Voir l'analyse de l'alerte actuelle")

# ---------------------------------------------------------------------------- 4. recommandations par priorité
st.header("4. Ce que nous recommandons, par ordre de priorité", divider="orange")
st.markdown(
    '<div class="intro">L\'alerte dit <b>quand</b> mobiliser ; les lieux et les heures disent <b>où</b> mettre les '
    "moyens. Les quatre premières priorités ne demandent pas de moyens en plus : elles déplacent ceux qui existent. "
    "Les deux dernières en ajoutent un peu, de la moins chère à la plus chère.</div>",
    unsafe_allow_html=True,
)
st.write("")
gauche, droite = st.columns([1.15, 1], gap="large")
with gauche:
    recommandation(1, "Les patrouilles d'abord dans les 5 communes, et d'abord à Fontainebleau",
                   "Fontainebleau concentre près de la moitié des feux du département (101 sur 209). Viennent "
                   "ensuite Nemours (11 feux), Le Vaudoué (7), Arbonne-la-Forêt (4) et Larchant (4).",
                   ["Mêmes moyens", "5 communes"])
    recommandation(2, "Aux bonnes heures : l'après-midi, de 13 h à 17 h",
                   "On y place les patrouilles qui existent déjà : c'est l'heure où démarre près d'1 feu sur 2 dans "
                   "ces communes.",
                   ["Mêmes moyens", "13 h à 17 h"])
    recommandation(3, "Aux bons jours : dès que l'alerte atteint 21,3, le renfort va d'abord dans ces communes",
                   "L'alerte reste à 21,3 toute l'année. Ces jours-là, plutôt que d'étaler le renfort sur tout le "
                   "département, on l'envoie d'abord dans les 5 communes : il aurait été en place pour <b>6 des 7 feux "
                   "de 1 hectare ou plus</b>. Comme la plupart des jours d'alerte passent sans feu, on s'appuie aussi "
                   "sur la période de l'année et sur ce qui s'est passé les années d'avant dans la commune.",
                   ["Mêmes moyens", "Jours d'alerte"])
    recommandation(4, "La prévention vers les particuliers, dans ces communes",
                   "Quand la cause est connue, <b>près de 8 feux sur 10</b> de ces communes viennent d'une imprudence "
                   "(46 sur 59).",
                   ["Peu de moyens", "5 communes"])
    recommandation(5, "S'il reste des moyens : la vigilance de printemps",
                   "Dès que 3 feux sont partis entre mars et mai avec un danger modéré, alerter dès 11,2 jusqu'au "
                   "31 mai. Sur six ans : <b>15 feux de plus sous alerte</b> pour 34 jours d'alerte en plus, soit "
                   "2,3 jours par feu gagné, et rien en plus les années calmes. C'est l'ajout le moins cher.",
                   ["Petit ajout", "Mars à mai"])
    recommandation(6, "En dernier, si le budget le permet : l'alerte des vacances",
                   "Pendant les vacances scolaires, dans les 5 communes, alerter dès 11,2. Sur six ans : 70 feux sur "
                   "127 sous alerte au lieu de 63, pour environ 16 jours d'alerte de plus par an, soit environ "
                   "13 jours d'alerte par feu gagné. Elle ne vaut son coût que si éviter un feu vaut plus de "
                   "54 journées de patrouille.",
                   ["Ajout cher", "Vacances scolaires"])
with droite:
    st.markdown("#### Concrètement, selon le danger du jour")
    tableau(pd.DataFrame([
        ("Élevé (21,3 ou plus)", "Toute l'année", "Renfort et patrouilles d'abord à Fontainebleau, puis dans les "
         "4 autres communes, l'après-midi"),
        ("Modéré (11,2 à 21,3)", "Printemps, après 3 feux", "Vigilance : alerte jusqu'au 31 mai (priorité 5)"),
        ("Modéré (11,2 à 21,3)", "Vacances scolaires", "Alerte dans les 5 communes, si le budget le permet "
         "(priorité 6)"),
        ("Tous les jours", "Toute l'année", "Prévention vers les particuliers dans les 5 communes"),
    ], columns=["Danger du jour", "Quand", "Ce qu'on fait"]))
    st.altair_chart(avant_apres(
        pd.DataFrame({"regle": ["Vigilance de printemps", "Alerte des vacances"], "valeur": [2.3, 13.4],
                      "libelle": ["2,3 jours", "environ 13 jours"], "recommandee": [True, False]}),
        "Jours d'alerte ajoutés pour chaque feu gagné", "Jours d'alerte par feu gagné", 16), width="stretch")
    st.page_link(PAGES["q2"][0], label="Voir l'analyse du dispositif renforcé")

# ---------------------------------------------------------------------------- 5. le budget
st.header("5. Ce que ça change pour le budget", divider="orange")
cartes([
    ("Priorités 1 à 4", "Mêmes moyens",
     "On déplace les patrouilles et le renfort vers les 5 communes et l'après-midi ; la prévention coûte peu."),
    ("Priorité 5", "6 jours par an",
     "d'alerte en moyenne pour la vigilance de printemps (34 en six ans), et aucun les années calmes."),
    ("Priorité 6", "16 jours par an",
     "d'alerte pour l'alerte des vacances, soit environ 63 jours de patrouille ; 88 des 94 jours ajoutés en six ans "
     "sont passés sans feu."),
])
st.write("")
conclusion("Nous ne pouvons pas chiffrer ce que libère le fait de concentrer les moyens sur les 5 communes : on ne "
           "sait pas où et quand le dispositif est déployé aujourd'hui. C'est la première chose à demander au SDIS.",
           "Ce que nous ne savons pas")

# ---------------------------------------------------------------------------- 6. avant de décider
st.header("6. Avant de décider", divider="orange")
gauche, droite = st.columns(2, gap="large")
with gauche:
    st.markdown("#### Ce qu'il faut demander au SDIS")
    st.markdown(
        "- **Où et quand le dispositif est déployé aujourd'hui**, pour vérifier que la nouvelle répartition tient "
        "dans le budget.\n"
        "- **Le coût d'une journée de patrouille**, pour décider des priorités 5 et 6.\n"
        "- **La validation du niveau de 21,3**, et le contenu du renfort."
    )
with droite:
    st.markdown("#### Ce qu'il faut compter chaque année")
    st.markdown(
        "- Les feux des 5 communes, et ceux de Fontainebleau à part.\n"
        "- La part des feux de ces communes partis un jour d'alerte : 5 sur 10 aujourd'hui ; l'analyse du dispositif "
        "renforcé propose d'en viser au moins 6 sur 10.\n"
        "- Les jours d'alerte sans feu.\n"
        "- Les feux de printemps partis sans alerte."
    )
conclusion("La vigilance de printemps et l'alerte des vacances se recoupent pendant les vacances de printemps. "
           "Nous n'avons pas calculé leur effet ensemble.", "Limite")

# ---------------------------------------------------------------------------- le plan d'action
st.header("Le plan d'action", divider="orange")
plan = pd.DataFrame([
    (1, "Patrouilles d'abord dans les 5 communes, d'abord à Fontainebleau", "Fontainebleau, puis Nemours, "
     "Le Vaudoué, Arbonne-la-Forêt, Larchant", "Toute l'année", "6 feux sur 10 du département y partent",
     "Mêmes moyens, déplacés"),
    (2, "Patrouilles l'après-midi", "Les 5 communes", "De 13 h à 17 h", "Près d'1 feu sur 2 démarre à ces heures",
     "Mêmes moyens, à d'autres heures"),
    (3, "Renfort d'abord dans ces communes les jours d'alerte", "Les 5 communes", "Dès 21,3, toute l'année",
     "En place pour 6 des 7 feux de 1 hectare ou plus", "Mêmes moyens, mieux placés"),
    (4, "Prévention vers les particuliers", "Les 5 communes", "Toute l'année",
     "Près de 8 feux sur 10 de cause connue viennent d'une imprudence", "Peu de moyens, non chiffré"),
    (5, "Vigilance de printemps", "Tout le département", "Mars à mai, après 3 feux",
     "15 feux de plus sous alerte en six ans", "34 jours d'alerte en six ans, rien les années calmes"),
    (6, "Alerte des vacances", "Les 5 communes", "Vacances scolaires", "70 feux sur 127 sous alerte au lieu de 63",
     "Environ 16 jours d'alerte et 63 jours de patrouille de plus par an"),
], columns=["Priorité", "Quoi", "Où", "Quand", "Ce que ça apporte", "Ce que ça coûte"])
tableau(plan)
st.download_button("Télécharger le plan d'action (CSV)", plan.to_csv(index=False).encode("utf-8-sig"),
                   "plan_d_action_sdis77.csv", "text/csv")

# ---------------------------------------------------------------------------- conclusion
st.write("")
st.markdown(
    '<div class="resume"><div class="etiquette">En résumé</div>'
    '<div class="phrase">Pas plus de moyens, mais mieux placés : d\'abord Fontainebleau et les 4 autres communes, '
    "l'après-midi, les jours d'alerte.</div>"
    "L'alerte reste à 21,3. On ne l'avance que là où elle rate des feux : au printemps d'abord, puis pendant les "
    "vacances si le budget le permet.</div>",
    unsafe_allow_html=True,
)
st.write("")

with st.expander("D'où viennent les chiffres"):
    st.markdown(
        "Les chiffres de cette page sont repris du dossier KPI du groupe (dossier `kpi/`) et de nos données "
        "nettoyées :\n"
        "- `04_classement_et_roi.md` : les 5 communes (60,8 % des feux, 21,2 feux par an), l'après-midi (46 feux "
        "sur 100 contre 33), les causes (46 sur 59), l'alerte des vacances (70 feux sur 127 au lieu de 63, "
        "15,7 jours d'alerte et 62,7 jours de patrouille de plus par an, 88 jours sans feu sur 94, 7 feux en six ans, "
        "condition des 54 jours) et ce qu'il faut demander au SDIS ;\n"
        "- `02_fiches_indicateurs.md` : les vacances (8,3 feux pour 100 jours contre 4,0, soit 2,1 fois plus), "
        "le printemps (la moitié des feux sous le seuil, années 2021 et 2025), 1 feu sur 2 sans alerte, 5 feux sur 10 "
        "des 5 communes partis un jour d'alerte (63 sur 127) ;\n"
        "- `diagnostic-et-objectifs-retenus.md` : l'été (165 jours d'alerte sans feu sur 235) ;\n"
        "- `05_roi_q3.md` et `decisions.md` : la vigilance de printemps (15 feux pour 34 jours, 2,3 jours par feu) ;\n"
        "- `decision_q2.md` : le renfort dans les 5 communes (6 feux de 1 ha ou plus sur 7, 97,8 % de jours sans feu, "
        "repères complémentaires, objectif d'au moins 60 % de feux couverts) ;\n"
        "- `glossaire.md` : l'indice de danger météo et ses niveaux (11,2 et 21,3) ;\n"
        "- `marts.fait_feux` et `marts.dim_commune` (données nettoyées, comme la page sur les lieux) : les feux par "
        "commune (Fontainebleau 101, Nemours 11, Le Vaudoué 7, Arbonne-la-Forêt 4, Larchant 4).\n\n"
        "Calcul simple fait pour cette page : jours d'alerte par feu gagné pour l'alerte des vacances, 94 jours ÷ "
        "7 feux = 13,4."
    )

navigation("synthese")
