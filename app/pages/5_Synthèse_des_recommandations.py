"""Synthèse : les recommandations du groupe réunies, en entonnoir (Q1, puis Q3, puis Q2).

Aucun calcul ici : chaque chiffre est repris du dossier KPI, dont le fichier est cité sous chaque bloc.
- kpi/diagnostic-et-objectifs-retenus.md : verdict de l'hypothèse (saisons 2020-2025) ;
- kpi/04_classement_et_roi.md : recommandations R1 à R4, classement, ROI de Q1 ;
- kpi/05_roi_q3.md et kpi/decisions.md (Q3-12, Q3-13) : vigilance de printemps ;
- kpi/decision_q2.md : seuil du dispositif renforcé.
"""
import altair as alt
import pandas as pd
import streamlit as st

from style import (CHARBON, COULEUR_AUTRES, ORANGE, PAGES, appliquer_theme, bandeau, cartes, conclusion, entonnoir,
                   navigation)

st.set_page_config(page_title="Synthèse des recommandations", layout="wide")
appliquer_theme()


def source(texte: str) -> None:
    st.caption(f"Source : {texte}")


def avant_apres(donnees: pd.DataFrame, titre: str, titre_x: str, maxi: float, format_texte: str) -> alt.Chart:
    """Deux barres : la règle actuelle en gris, la règle recommandée en orange."""
    base = alt.Chart(donnees).encode(
        y=alt.Y("regle:N", sort=list(donnees["regle"]), title=None,
                axis=alt.Axis(labelLimit=320, ticks=False, domain=False, labelFontSize=13)))
    return alt.layer(
        base.mark_bar(cornerRadiusEnd=6, height=30).encode(
            x=alt.X("valeur:Q", title=titre_x, scale=alt.Scale(domain=[0, maxi]),
                    axis=alt.Axis(gridOpacity=0.3, tickCount=5, labelFontSize=12, titleFontSize=12)),
            color=alt.Color("recommandee:N", scale=alt.Scale(domain=[False, True], range=[COULEUR_AUTRES, ORANGE]),
                            legend=None),
            tooltip=[alt.Tooltip("regle:N", title="Règle"), alt.Tooltip("libelle:N", title="Valeur")]),
        base.mark_text(align="left", dx=8, fontWeight=700, fontSize=14, color=CHARBON).encode(
            x="valeur:Q", text="libelle:N"),
    ).properties(height=alt.Step(52), title=alt.TitleParams(titre, anchor="start", fontSize=15, offset=10)
                 ).configure_view(stroke=None)


st.markdown(
    """
    <style>
    .entonnoir-visuel { display: flex; flex-direction: column; align-items: center; gap: .45rem; margin: .4rem 0 2rem; }
    .entonnoir-visuel .tranche { color: #fff; border-radius: 18px; padding: 1rem 1.6rem; text-align: center;
      box-shadow: 0 16px 34px -26px rgba(31,26,23,.9); }
    .entonnoir-visuel .tranche .q { font-size: .74rem; letter-spacing: .14em; text-transform: uppercase; font-weight: 800;
      opacity: .85; }
    .entonnoir-visuel .tranche .grand { font-size: 1.55rem; font-weight: 800; letter-spacing: -0.02em; margin: .1rem 0; }
    .entonnoir-visuel .tranche .petit { font-size: .95rem; opacity: .9; }
    .entonnoir-visuel .fleche { width: 0; height: 0; border-left: 12px solid transparent; border-right: 12px solid transparent;
      border-top: 12px solid #d8cfc7; }
    .reco { background: #fff; border: 1px solid #ece4dc; border-radius: 16px; padding: .95rem 1.15rem; margin-bottom: .7rem;
      box-shadow: 0 10px 24px -22px rgba(31,26,23,.55); }
    .reco .code { display: inline-block; font-size: .74rem; font-weight: 800; letter-spacing: .08em; color: #fff;
      background: #c14e18; border-radius: 999px; padding: .12rem .6rem; margin-right: .5rem; }
    .reco .titre { font-weight: 700; font-size: 1.04rem; }
    .reco .detail { color: #5d524b; margin-top: .35rem; line-height: 1.55; }
    </style>
    """,
    unsafe_allow_html=True,
)

bandeau(
    "Synthèse · Q1, puis Q3, puis Q2",
    "Synthèse des recommandations",
    "On part du lieu (Q1 : où agir ?), on vérifie le seuil d'alerte (Q3 : le seuil convient-il ?), puis on fixe le "
    "seuil du dispositif renforcé (Q2). Chaque chiffre de cette page est repris du dossier KPI du groupe ; le fichier "
    "est cité sous chaque bloc.",
    ["Seine-et-Marne", "2020-2025", "Seuil de référence : IFM 21,3 (journal D40)", "IFM du département (D39)"],
)
entonnoir("synthese")

# ---------------------------------------------------------------------------- l'entonnoir en un coup d'œil
TRANCHES = [
    ("Q1 · Où agir ?", "5 communes", "font 60,8 % des feux du 77", "100%", "#1d3a28"),
    ("Q3 · Le seuil convient-il ?", "7 jours d'alerte sur 10 sans feu",
     "et 44 feux sur 140 partis un jour sans alerte (saisons 2020-2025)", "84%", "#4f7a52"),
    ("Q2 · Quel seuil pour le dispositif renforcé ?", "IFM 21,3",
     "couvre 6 des 7 feux de 1 ha ou plus des communes prioritaires", "68%", "#a3421a"),
    ("Objectif du SDIS 77", "Mettre le dispositif renforcé là et quand le risque est réel",
     "R1 à R4, vigilance de printemps, seuil de 21,3", "52%", "#e06425"),
]
html = ['<div class="entonnoir-visuel">']
for i, (q, grand, petit, largeur, couleur) in enumerate(TRANCHES):
    if i:
        html.append('<div class="fleche"></div>')
    html.append(f'<div class="tranche" style="width:{largeur};background:{couleur}"><div class="q">{q}</div>'
                f'<div class="grand">{grand}</div><div class="petit">{petit}</div></div>')
html.append("</div>")
st.markdown("".join(html), unsafe_allow_html=True)
source("04_classement_et_roi.md (5 communes, 60,8 %) ; diagnostic-et-objectifs-retenus.md, section 1 (objectif) ; diagnostic-et-objectifs-retenus.md, section 3 (165 jours "
       "d'alerte sans feu sur 235, soit 70,2 % ; 44 feux sur 140) ; decision_q2.md (6 feux sur 7).")

onglets = st.tabs(["La recommandation globale", "1 · Q1 Où agir", "2 · Q3 Le seuil", "3 · Q2 Le dispositif renforcé", "4 · Plan d'action",
                   "5 · Classement et ROI", "6 · À obtenir du SDIS"])

# ---------------------------------------------------------------------------- 0. le fil conducteur
# Texte validé par le groupe le 10/12 : il relie les recommandations de Q1, Q3 et Q2 (chiffres repris de kpi/ et des pages).
FIL = [
    ("Où", ["Q1"],
     "Les feux du 77 reviennent dans 5 communes : Fontainebleau, Nemours, Le Vaudoué, Arbonne-la-Forêt et Larchant. "
     "Elles font <b>60,8 % des feux</b> (Q1). C'est le périmètre de tout ce qui suit : Q3 y vérifie le seuil, et Q2 y "
     "mesure le dispositif renforcé."),
    ("Avec quel seuil", ["R4", "Q3-12", "Q2-D05"],
     "Q3 montre que <b>21,3</b> est le meilleur compromis testé (score F1 de 0,364) : on le garde toute l'année et "
     "partout. Q2 retient le même seuil pour déclencher le dispositif renforcé dans les 5 communes. Il y couvre "
     "<b>6 des 7 feux de 1 ha ou plus</b>."),
    ("Quand ajouter une alerte", ["R1", "Q3-13", "Q2"],
     "Le seuil rate des feux à deux moments. Pendant les vacances scolaires, 1 feu sur 2 des 5 communes part un jour "
     "sans alerte : R1 y ajoute une alerte dès 11,2, soit <b>70 feux couverts sur 127 au lieu de 63</b>. Au printemps "
     "partent près de la moitié des feux sous le seuil : la vigilance de printemps ajoute une alerte dès 11,2 les "
     "années où 3 feux sont déjà partis, soit <b>15 feux couverts en plus pour 34 jours d'alerte</b>. C'est ce que "
     "demande aussi Q2 : associer le seuil à des critères complémentaires, dont la période de l'année et "
     "l'historique de la commune."),
    ("À quelle heure et envers qui", ["R2", "R3"],
     "Dans ces communes, on patrouille <b>de 13 h à 17 h</b> (R2), et on tourne la prévention vers les "
     "<b>particuliers</b>, à l'origine de 46 des 59 causes connues (R3)."),
    ("Le prix", ["R1", "Q3-12", "Q2-D07"],
     "Chaque alerte ajoutée crée des jours sans feu : <b>88 des 94 jours</b> ajoutés par R1 n'ont vu aucun feu, et Q2 "
     "compte déjà <b>97,8 % d'activations sans feu</b> à 21,3. Les ajouts restent donc ciblés sur des lieux et des "
     "périodes, plutôt qu'un seuil abaissé partout."),
    ("Mesurer, puis décider", ["Q1-I1", "Q3", "S4-3"],
     "Chaque année, on suit les feux des 5 communes (Q1-I1), les jours d'alerte sans feu, les feux partis par danger "
     "faible et les feux de printemps sous le seuil (Q3). Avant de décider, il faut obtenir du SDIS le coût d'un jour "
     "de patrouille : R1 ne vaut son coût que si un feu évité vaut <b>plus d'environ 54 jours de patrouille</b>."),
]
with onglets[0]:
    st.markdown(
        """
        <style>
        .fil-titre { font-size: 1.6rem; font-weight: 800; color: #13241a; letter-spacing: -0.02em; line-height: 1.3;
          margin: .2rem 0 1.4rem; max-width: 980px; }
        .fil { position: relative; margin-left: .6rem; padding-left: 2.2rem; }
        .fil::before { content: ""; position: absolute; left: .55rem; top: .6rem; bottom: .6rem; width: 3px;
          border-radius: 3px; background: linear-gradient(180deg, #4f7a52, #e06425); }
        .fil .pas { position: relative; background: #fff; border: 1px solid #e4dccb; border-radius: 18px;
          padding: 1rem 1.3rem 1.05rem; margin-bottom: .9rem; box-shadow: 0 12px 28px -24px rgba(19,36,26,.7); }
        .fil .pas::before { content: attr(data-n); position: absolute; left: -2.2rem; top: 1rem; width: 1.75rem;
          height: 1.75rem; border-radius: 50%; background: #e06425; color: #fff; font-weight: 800; font-size: .85rem;
          display: flex; align-items: center; justify-content: center; box-shadow: 0 0 0 4px #faf7f0; }
        .fil .tete { display: flex; flex-wrap: wrap; align-items: center; gap: .4rem; margin-bottom: .35rem; }
        .fil .quoi { font-size: .78rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase;
          color: #4f7a52; margin-right: .4rem; }
        .fil .ref { font-size: .72rem; font-weight: 700; color: #13241a; background: #eef1e6; border: 1px solid #dfe5d4;
          border-radius: 999px; padding: .08rem .55rem; }
        .fil .texte { line-height: 1.65; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="fil-titre">Agir là où les feux reviennent, au moment où le seuil les rate, '
                "avec un seuil vérifié.</div>", unsafe_allow_html=True)
    etapes_fil = "".join(
        f'<div class="pas" data-n="{i}"><div class="tete"><span class="quoi">{quoi}</span>'
        + "".join(f'<span class="ref">{ref}</span>' for ref in refs)
        + f'</div><div class="texte">{texte}</div></div>'
        for i, (quoi, refs, texte) in enumerate(FIL, start=1)
    )
    st.markdown(f'<div class="fil">{etapes_fil}</div>', unsafe_allow_html=True)
    conclusion("R1 et la vigilance de printemps se recoupent pendant les vacances de printemps. Leur effet combiné "
               "n'a pas été calculé.", "Limite")
    source("04_classement_et_roi.md ; 05_roi_q3.md ; decisions.md (Q3-12, Q3-13) ; decision_q2.md (Q2-D05, Q2-D07) ; "
           "page Q3 (score F1, feux de printemps sous le seuil). Le détail de chaque recommandation est dans les onglets "
           "suivants.")

# ---------------------------------------------------------------------------- 1. Q1
with onglets[1]:
    st.subheader("Où concentrer les moyens ?")
    cartes([
        ("Où", "60,8 %", "des feux du 77 partent dans 5 communes prioritaires."),
        ("Qui", "46 sur 59", "causes connues dans ces communes : l'imprudence d'un particulier."),
        ("Quand", "46 sur 100", "feux de ces communes partent entre 13 h et 17 h, contre 33 ailleurs."),
        ("L'alerte", "1 feu sur 2", "de ces communes part un jour sans alerte du département (Q1-S4)."),
    ])
    st.write("")
    gauche, droite = st.columns([1.05, 1])
    with gauche:
        for code, titre, detail in [
            ("R1", "Dans les communes prioritaires, déclencher l'alerte dès un IFM de 11,2 pendant les vacances "
                   "scolaires, en plus de l'alerte dès 21,3",
             "R1 couvre 70 feux sur 127 au lieu de 63. C'est la seule recommandation qui sert les trois objectifs."),
            ("R2", "Patrouiller l'après-midi, de 13 h à 17 h, dans ces communes",
             "46 feux sur 100 de ces communes partent entre 13 h et 17 h, contre 33 ailleurs."),
            ("R3", "Tourner la prévention vers les particuliers",
             "46 des 59 causes connues dans ces communes sont l'imprudence d'un particulier."),
            ("R4", "Ailleurs, garder le seuil de 21,3, que Q3 vérifie et que Q2 détaille",
             "Seuil de référence du groupe (journal D40)."),
        ]:
            st.markdown(f'<div class="reco"><span class="code">{code}</span><span class="titre">{titre}</span>'
                        f'<div class="detail">{detail}</div></div>', unsafe_allow_html=True)
    with droite:
        st.altair_chart(avant_apres(
            pd.DataFrame({"regle": ["Aujourd'hui : dès 21,3", "R1 : dès 11,2 en vacances"], "valeur": [63, 70],
                          "libelle": ["63 feux sur 127", "70 feux sur 127"], "recommandee": [False, True]}),
            "Communes prioritaires : feux partis un jour d'alerte", "Feux, 2020-2025", 127, ""), width="stretch")
        cartes([("Coût de R1", "15,7 jours", "d'alerte de plus par an, soit 62,7 jours de patrouille (une par maille)."),
                ("Jours sans feu", "88 sur 94", "jours ajoutés en six ans n'ont vu aucun feu.")])
    source("04_classement_et_roi.md, section 1 (étape 2) et section 2 ; calcul calculs/s4_plafond_benefice.sql.")
    st.page_link(PAGES["q1"][0], label="Voir la démonstration complète : page Q1")

# ---------------------------------------------------------------------------- 2. Q3
with onglets[2]:
    st.subheader("Le seuil de 21,3 convient-il ?")
    cartes([
        ("Alertes sans feu", "70,2 %", "des jours d'alerte des saisons 2020-2025 n'ont vu aucun feu (165 sur 235)."),
        ("Feux sans alerte", "44 sur 140", "feux des saisons 2020-2025 partis un jour où l'IFM était sous 21,3."),
        ("Toute l'année", "51,2 %", "des feux couverts par l'alerte dès 21,3 (107 sur 209)."),
    ])
    st.write("")
    gauche, droite = st.columns([1.05, 1])
    with gauche:
        st.markdown(
            '<div class="reco"><span class="code">Q3-12</span><span class="titre">Garder le seuil de 21,3 toute '
            "l'année, sans seuil abaissé chaque printemps, mais avec une vigilance de printemps</span>"
            '<div class="detail">22 des 24 feux que gagnerait un seuil abaissé chaque printemps viennent de 2021 et '
            "2025.</div></div>"
            '<div class="reco"><span class="code">Q3-13</span><span class="titre">La vigilance s\'ouvre après 3 feux '
            "partis de mars à mai un jour d'IFM entre 11,2 et 21,3 ; l'alerte se déclenche alors dès 11,2 jusqu'au "
            "31 mai</span><div class=\"detail\">15 feux couverts en plus pour 34 jours d'alerte en six ans, soit 2,3 "
            "jours par feu couvert. Ouverte en 2021 et en 2025 ; aucun jour ajouté les années calmes.</div></div>",
            unsafe_allow_html=True)
    with droite:
        regles = pd.DataFrame({
            "regle": ["Aujourd'hui : dès 21,3", "Seuil abaissé chaque printemps", "Vigilance après 5 feux",
                      "Vigilance après 3 feux (retenue)"],
            "valeur": [51.2, 62.7, 56.5, 58.4],
            "jours": [0, 105, 31, 34],
            "recommandee": [False, False, False, True],
        })
        regles["libelle"] = [f"{v:.1f} %".replace(".", ",") + (f" · +{j} jours" if j else "")
                             for v, j in zip(regles["valeur"], regles["jours"])]
        st.altair_chart(avant_apres(regles, "Part des feux couverts, et jours d'alerte ajoutés en six ans",
                                    "Part des feux couverts (%)", 100, ""), width="stretch")
    source("diagnostic-et-objectifs-retenus.md, section 3 ; 05_roi_q3.md, sections 1 et 2 ; decisions.md (Q3-12, "
           "Q3-13) ; calcul calculs/q3_roi.sql.")
    st.page_link(PAGES["q3"][0], label="Voir l'analyse complète : page Q3")

# ---------------------------------------------------------------------------- 3. Q2
with onglets[3]:
    st.subheader("À partir de quel seuil déclencher le dispositif renforcé ?")
    cartes([
        ("Feux de 1 ha ou plus couverts", "6 sur 7", "soit 85,7 %, dans les communes prioritaires, au seuil de 21,3."),
        ("Surface", "89,1 %", "de la surface des feux analysés revient aux feux couverts."),
        ("Activations sans feu", "97,8 %", "des jours d'activation sans feu observé."),
    ])
    st.write("")
    gauche, droite = st.columns([1.05, 1])
    with gauche:
        st.markdown(
            '<div class="reco"><span class="code">Q2-D05</span><span class="titre">Retenir un seuil IFM de 21,3 pour '
            "déclencher le dispositif préventif renforcé dans les communes prioritaires identifiées en Q1</span>"
            '<div class="detail">21,3 correspond à l\'entrée dans la classe EFFIS « Élevé ». Décision finale à '
            "valider avec le SDIS 77.</div></div>"
            '<div class="reco"><span class="code">Q2</span><span class="titre">L\'associer à des critères '
            "complémentaires</span><div class=\"detail\">Période de l'année, historique communal des départs de feu "
            "et conditions météorologiques disponibles, parce que le seuil génère 97,8 % d'activations sans feu "
            "observé.</div></div>"
            '<div class="reco"><span class="code">Q2</span><span class="titre">Avant de le généraliser, refaire '
            "l'évaluation sur tous les feux des communes prioritaires</span><div class=\"detail\">Le maintien du "
            "seuil pourrait être conditionné à un objectif minimal de 60 % de feux couverts.</div></div>",
            unsafe_allow_html=True)
    with droite:
        st.altair_chart(avant_apres(
            pd.DataFrame({"regle": ["Feux couverts (IFM 21,3 ou plus)", "Feu sous le seuil"], "valeur": [6, 1],
                          "libelle": ["6 feux sur 7", "1 feu sur 7"], "recommandee": [True, False]}),
            "Feux de 1 ha ou plus des communes prioritaires, 2020-2025", "Feux", 7, ""), width="stretch")
        conclusion("Le seul feu sous le seuil : Fontainebleau, le 23 mars 2020, 1,5 ha, IFM du département de 7,5, "
                   "soit 13,8 points sous le seuil.", "Le feu non couvert")
    source("decision_q2.md (Q2-D05, Q2-D06, résultats au seuil de 21,3 et recommandation finale) ; "
           "02_fiche_indicateurs_q2.md ; calcul calculs/q2_indicateurs.sql.")
    st.page_link(PAGES["q2"][0], label="Voir l'analyse complète : page Q2")

# ---------------------------------------------------------------------------- 4. plan d'action
with onglets[4]:
    st.subheader("Toutes les recommandations, et les objectifs qu'elles servent")
    plan = pd.DataFrame([
        ("R1", "Alerte dès 11,2 pendant les vacances scolaires, en plus de 21,3, dans les communes prioritaires",
         "Q1, Q2, Q3", "70 feux sur 127 couverts au lieu de 63", "Établi (2020-2025)", "04_classement_et_roi.md"),
        ("R2", "Patrouiller de 13 h à 17 h dans les communes prioritaires", "Q1",
         "46 feux sur 100 partent entre 13 h et 17 h, contre 33 ailleurs", "Établi", "04_classement_et_roi.md"),
        ("R3", "Tourner la prévention vers les particuliers", "Q1",
         "46 des 59 causes connues : imprudence d'un particulier", "Établi, sur la moitié des feux (cause connue)",
         "04_classement_et_roi.md"),
        ("R4", "Ailleurs, garder le seuil de 21,3", "Q2, Q3", "Seuil de référence du groupe (D40)",
         "Établi pour le seuil ; son effet reste à mesurer", "04_classement_et_roi.md"),
        ("Q3-12, Q3-13", "Garder 21,3 toute l'année et ouvrir une vigilance de printemps après 3 feux", "Q3",
         "15 feux couverts en plus pour 34 jours d'alerte (51,2 % → 58,4 %)", "Établi", "05_roi_q3.md"),
        ("Q2-D05", "Seuil IFM de 21,3 pour le dispositif renforcé, avec des critères complémentaires", "Q2",
         "6 feux de 1 ha ou plus sur 7 couverts ; 97,8 % d'activations sans feu", "Décision finale à valider métier",
         "decision_q2.md"),
    ], columns=["Code", "Recommandation", "Objectifs servis", "Ce qui la fonde", "Statut", "Source"])
    choix = st.pills("Afficher les recommandations qui servent l'objectif", ["Q1", "Q3", "Q2"],
                     selection_mode="multi", default=["Q1", "Q3", "Q2"])
    vues = plan[plan["Objectifs servis"].apply(lambda s: any(q in s for q in (choix or [])))]
    st.dataframe(vues, hide_index=True, width="stretch",
                 column_config={"Recommandation": st.column_config.TextColumn(width="large"),
                                "Ce qui la fonde": st.column_config.TextColumn(width="large")})
    st.download_button("Télécharger le plan d'action (CSV)", vues.to_csv(index=False).encode("utf-8-sig"),
                       "plan_d_action_sdis77.csv", "text/csv")
    conclusion("R1 est la seule recommandation qui sert les trois objectifs.", "À retenir")
    source("04_classement_et_roi.md (étape 2) ; 05_roi_q3.md ; decisions.md ; decision_q2.md.")

# ---------------------------------------------------------------------------- 5. classement et ROI
with onglets[5]:
    st.subheader("Que mener en premier, et est-ce que ça vaut son coût ?")
    for colonne, (rang, objectif, pourquoi, reserve) in zip(st.columns(3), [
        ("Rang 1", "Q1", "Référence mesurée, recommandation testée sur 2020-2025, et R1 sert les trois objectifs",
         "Le bénéfice (feux évités) est une hypothèse"),
        ("Rang 2", "Q3", "Référence mesurée et effort faible, mais le seuil à tester n'est pas encore choisi",
         "Le bénéfice (moins de jours sans feu) est une hypothèse"),
        ("Rang 3", "Q2", "Effort faible, mais la référence n'est pas mesurée",
         "Classé avec réserve tant que la référence manque"),
    ]):
        colonne.markdown(f'<div class="carte"><div class="theme">{rang}</div><div class="chiffre">{objectif}</div>'
                         f'<div class="texte">{pourquoi}.<br><span style="color:#8a7d74">Réserve : {reserve}.</span>'
                         "</div></div>", unsafe_allow_html=True)
    st.write("")
    st.markdown("##### Le ROI de R1 (rang 1)")
    cartes([
        ("Plafond du bénéfice", "7 feux", "couverts en plus en 6 ans, soit 1,2 par an, pour 0,28 ha au total."),
        ("Coût", "62,7 jours", "de patrouille de plus par an (78,3 si une patrouille par commune)."),
        ("Condition", "54 jours", "de patrouille : ce que doit valoir un feu évité pour que R1 vaille son coût."),
    ])
    conclusion("À trois ans, R1 ne vaut son coût que si un feu évité dans le massif vaut plus de 54 jours de "
               "patrouille environ. Aucune source publique ne permet de le vérifier : c'est le chiffre à obtenir du "
               "SDIS avant de décider.", "Phrase de synthèse du ROI")
    st.markdown("##### Le ROI de la vigilance de printemps (Q3)")
    cartes([
        ("Feux couverts en plus", "15", "en six ans, pour 34 jours d'alerte ajoutés."),
        ("Efficacité", "2,3 jours", "d'alerte par feu couvert en plus."),
        ("Années calmes", "0 jour", "ajouté en 2020, 2022, 2023 et 2024."),
    ])
    source("04_classement_et_roi.md, sections 1 et 2 (ROI de R1) ; 05_roi_q3.md (ROI de la vigilance de printemps).")

# ---------------------------------------------------------------------------- 6. à obtenir
with onglets[6]:
    st.subheader("Ce qu'il faut obtenir du SDIS 77 avant de décider")
    st.dataframe(pd.DataFrame([
        ("Coût d'un jour de patrouille (agents, heures, véhicule)", "Calculer un vrai ROI de R1", "S4-3"),
        ("Seuil de déclenchement actuel du SDIS 77", "Remplacer la baseline à 21,3", "D40"),
        ("Coût moyen d'une intervention feu de forêt dans le 77", "Chiffrer les interventions évitées", "S4-3"),
        ("Validation du seuil de référence de 21,3", "Décision finale de Q2", "decision_q2.md"),
        ("Contenu opérationnel et coût du dispositif renforcé", "Dimensionner le dispositif de Q2", "decision_q2.md"),
    ], columns=["Donnée", "Pour quoi faire", "Décision"]), hide_index=True, width="stretch")
    conclusion("La valeur d'un feu évité n'a aucune source publique : le groupe renonce à la chiffrer et garde la "
               "condition des 54 jours de patrouille (S4-4).", "Ce que l'on ne chiffrera pas")
    source("04_classement_et_roi.md, « Ce qu'il faut obtenir pour calculer un vrai ROI » ; decision_q2.md, "
           "« Prochaines décisions nécessaires ».")

navigation("synthese")
