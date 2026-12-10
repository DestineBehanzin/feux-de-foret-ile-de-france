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
    "Où, quand et comment agir contre les feux de forêt en 2027",
    "Nous avons étudié les 209 feux de Seine-et-Marne de 2020 à 2025. Voici ce que nous en retenons, "
    "et ce que nous vous conseillons.",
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
st.header("1. Où agir", divider="orange")
st.markdown(
    '<div class="intro">Les feux reviennent toujours aux mêmes endroits. En six ans, <b>5 communes concentrent 6 feux '
    "sur 10 du département</b> : Fontainebleau, Nemours, Le Vaudoué, Arbonne-la-Forêt et Larchant. Ce sont des "
    "communes très boisées. Les grandes villes, elles, ont peu de feux. C'est dans ces 5 communes qu'il faut mettre "
    "les moyens.</div>",
    unsafe_allow_html=True,
)
st.write("")
cartes([
    ("Les 5 communes", "6 feux sur 10", "du département partent dans Fontainebleau, Nemours, Le Vaudoué, "
                                        "Arbonne-la-Forêt et Larchant."),
    ("Chaque année", "21 feux", "en moyenne dans ces 5 communes, sur 2020-2025."),
])
st.write("")
st.page_link(PAGES["q1"][0], label="Voir l'analyse des lieux et des moments")

# ---------------------------------------------------------------------------- 2. quand
st.header("2. Quand agir", divider="orange")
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
    '<div class="intro">Avec une alerte à 21,3, <b>1 feu sur 2 démarre un jour sans alerte</b>, dans les 5 communes '
    "comme dans tout le département. L'indice reste pourtant utile : plus il est haut, plus il y a de feux. Monter "
    "l'alerte ferait rater encore plus de feux. La baisser partout la ferait sonner encore plus souvent pour "
    "rien.</div>",
    unsafe_allow_html=True,
)
st.write("")
st.page_link(PAGES["q3"][0], label="Voir l'analyse de l'alerte actuelle")

# ---------------------------------------------------------------------------- 4. recommandations
st.header("4. Ce que nous recommandons", divider="orange")
gauche, droite = st.columns([1.15, 1], gap="large")
with gauche:
    recommandation(1, "Garder l'alerte à 21,3 toute l'année, partout",
                   "C'est le meilleur équilibre que nous ayons trouvé entre les feux ratés et les alertes pour rien.",
                   ["Partout", "Toute l'année"])
    recommandation(2, "Dans les 5 communes, déclencher le dispositif renforcé dès 21,3",
                   "Il aurait été en place pour <b>6 des 7 feux de 1 hectare ou plus</b>. Il faudra l'appuyer sur "
                   "d'autres repères : la période de l'année et ce qui s'est passé les années d'avant dans la commune.",
                   ["5 communes", "Les jours d'alerte"])
    recommandation(3, "Pendant les vacances scolaires, alerter plus tôt, dès 11,2, dans les 5 communes",
                   "Sur six ans, <b>70 feux sur 127</b> auraient eu l'alerte, au lieu de 63. Cela fait environ "
                   "16 jours d'alerte de plus par an.",
                   ["5 communes", "Vacances scolaires"])
    recommandation(4, "Au printemps, ouvrir une vigilance",
                   "Dès que 3 feux sont partis entre mars et mai avec un danger modéré, alerter dès 11,2 jusqu'au "
                   "31 mai. Sur six ans : <b>15 feux de plus sous alerte</b> pour 34 jours d'alerte en plus, et rien "
                   "en plus les années calmes.",
                   ["Tout le département", "Mars à mai"])
    recommandation(5, "Patrouiller l'après-midi, de 13 h à 17 h",
                   "C'est l'heure où démarre près d'1 feu sur 2 dans ces communes.",
                   ["5 communes", "13 h à 17 h"])
    recommandation(6, "Tourner la prévention vers les particuliers",
                   "Quand la cause est connue, <b>près de 8 feux sur 10</b> de ces communes viennent d'une imprudence "
                   "(46 sur 59).",
                   ["5 communes"])
with droite:
    st.altair_chart(avant_apres(
        pd.DataFrame({"regle": ["Aujourd'hui : alerte dès 21,3", "Avec l'alerte des vacances dès 11,2"],
                      "valeur": [63, 70], "libelle": ["63 feux sur 127", "70 feux sur 127"],
                      "recommandee": [False, True]}),
        "Les 5 communes : feux partis avec l'alerte, 2020-2025", "Feux", 127), width="stretch")
    st.altair_chart(avant_apres(
        pd.DataFrame({"regle": ["Aujourd'hui : alerte dès 21,3", "Avec la vigilance de printemps"],
                      "valeur": [51.2, 58.4], "libelle": ["51 feux sur 100", "58 feux sur 100"],
                      "recommandee": [False, True]}),
        "Tout le département : feux partis avec l'alerte, 2020-2025", "Sur 100 feux", 100), width="stretch")
    st.page_link(PAGES["q2"][0], label="Voir l'analyse du dispositif renforcé")

# ---------------------------------------------------------------------------- 5. le coût
st.header("5. Ce que ça coûte", divider="orange")
cartes([
    ("Alertes pour rien", "88 sur 94",
     "jours ajoutés en six ans par l'alerte des vacances se sont passés sans feu."),
    ("Patrouilles en plus", "63 jours", "par an environ."),
    ("Le gain", "7 feux", "de plus sous alerte en six ans, pour moins d'un tiers d'hectare au total."),
])
st.write("")
st.markdown(
    '<div class="intro">Chaque alerte en plus mobilise des équipes, souvent pour rien. C\'est pour cela que nous '
    "visons des lieux et des périodes précises, plutôt que de baisser l'alerte partout.</div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------- 6. avant de décider
st.header("6. Avant de décider", divider="orange")
gauche, droite = st.columns(2, gap="large")
with gauche:
    st.markdown("#### Ce qu'il faut demander au SDIS")
    st.markdown(
        "- **Le coût d'une journée de patrouille.** L'alerte des vacances ne vaut son coût que si éviter un feu vaut "
        "plus d'environ 54 journées de patrouille.\n"
        "- **La validation du niveau de 21,3**, et le contenu du dispositif renforcé."
    )
with droite:
    st.markdown("#### Ce qu'il faut compter chaque année")
    st.markdown(
        "- Les feux des 5 communes.\n"
        "- Les jours d'alerte sans feu.\n"
        "- Les feux de printemps partis sans alerte."
    )
conclusion("L'alerte des vacances et la vigilance de printemps se recoupent pendant les vacances de printemps. "
           "Nous n'avons pas calculé leur effet ensemble.", "Limite")

# ---------------------------------------------------------------------------- le plan d'action
st.header("Le plan d'action", divider="orange")
plan = pd.DataFrame([
    ("Garder l'alerte à 21,3", "Partout", "Toute l'année",
     "Le meilleur équilibre entre feux ratés et alertes pour rien", "Aucun changement"),
    ("Dispositif renforcé dès 21,3", "Les 5 communes", "Les jours d'alerte",
     "En place pour 6 des 7 feux de 1 hectare ou plus", "Beaucoup de jours de renfort sans feu (98 sur 100)"),
    ("Alerte plus tôt, dès 11,2", "Les 5 communes", "Vacances scolaires",
     "70 feux sur 127 sous alerte au lieu de 63", "Environ 16 jours d'alerte et 63 jours de patrouille de plus par an"),
    ("Vigilance de printemps", "Tout le département", "Mars à mai, après 3 feux",
     "15 feux de plus sous alerte en six ans", "34 jours d'alerte en six ans, rien les années calmes"),
    ("Patrouilles", "Les 5 communes", "De 13 h à 17 h", "Près d'1 feu sur 2 démarre à ces heures",
     "Coût d'une journée à demander au SDIS"),
    ("Prévention vers les particuliers", "Les 5 communes", "—",
     "Près de 8 feux sur 10 de cause connue viennent d'une imprudence", "Non chiffré"),
], columns=["Quoi", "Où", "Quand", "Ce que ça apporte", "Ce que ça coûte"])
st.dataframe(plan, hide_index=True, width="stretch",
             column_config={"Ce que ça apporte": st.column_config.TextColumn(width="large"),
                            "Ce que ça coûte": st.column_config.TextColumn(width="large")})
st.download_button("Télécharger le plan d'action (CSV)", plan.to_csv(index=False).encode("utf-8-sig"),
                   "plan_d_action_sdis77.csv", "text/csv")

# ---------------------------------------------------------------------------- conclusion
st.write("")
st.markdown(
    '<div class="resume"><div class="etiquette">En résumé</div>'
    '<div class="phrase">Agir là où les feux reviennent, au moment où l\'alerte les rate, en gardant l\'alerte '
    "à 21,3.</div>"
    "<b>Par où commencer :</b> par les 5 communes et l'alerte des vacances. Ce sont les recommandations les mieux "
    "appuyées par les chiffres. Le réglage de l'alerte vient ensuite.</div>",
    unsafe_allow_html=True,
)
st.write("")

with st.expander("D'où viennent les chiffres"):
    st.markdown(
        "Tous les chiffres de cette page sont repris du dossier KPI du groupe (dossier `kpi/`), sans nouveau calcul :\n"
        "- `04_classement_et_roi.md` : les 5 communes (60,8 % des feux, 21,2 feux par an), l'après-midi (46 feux "
        "sur 100 contre 33), les causes (46 sur 59), l'alerte des vacances (70 feux sur 127 au lieu de 63, "
        "15,7 jours d'alerte et 62,7 jours de patrouille de plus par an, 88 jours sans feu sur 94, 7 feux et "
        "0,28 ha en six ans, condition des 54 jours), l'ordre de priorité et ce qu'il faut demander au SDIS ;\n"
        "- `02_fiches_indicateurs.md` : les vacances (8,3 feux pour 100 jours contre 4,0, soit 2,1 fois plus), "
        "le printemps (la moitié des feux sous le seuil, années 2021 et 2025), 1 feu sur 2 sans alerte ;\n"
        "- `diagnostic-et-objectifs-retenus.md` : l'été (165 jours d'alerte sans feu sur 235) ;\n"
        "- `05_roi_q3.md` et `decisions.md` : la vigilance de printemps (15 feux pour 34 jours, part des feux "
        "sous alerte de 51,2 % à 58,4 %) ;\n"
        "- `decision_q2.md` : le dispositif renforcé (6 feux de 1 ha ou plus sur 7, 97,8 % de jours sans feu, "
        "repères complémentaires) ;\n"
        "- `glossaire.md` : l'indice de danger météo et ses niveaux (11,2 et 21,3)."
    )

navigation("synthese")
