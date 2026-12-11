"""Couleurs et mise en forme communes à toutes les pages de l'application.

Utilisation dans une page :
    from style import COULEURS_DANGER, COULEUR_77, COULEUR_AUTRES, echelle_danger
    from style import appliquer_theme, bandeau, entonnoir, conclusion, navigation
"""
import random
from html import escape
from urllib.parse import quote

import altair as alt
import streamlit as st

# Classes de danger EFFIS, de la plus faible à la plus forte : une seule teinte (orange),
# du clair au foncé. Palette vérifiée (ordre de luminosité, écarts visibles, contraste
# de la teinte la plus claire sur fond blanc >= 2:1).
CLASSES_DANGER = [
    "1 - très faible",
    "2 - faible",
    "3 - modéré",
    "4 - élevé",
    "5 - très élevé",
    "6 - extrême",
]
COULEURS_DANGER = dict(zip(
    CLASSES_DANGER,
    ["#f4a06a", "#ef8143", "#e06425", "#c14e18", "#963a11", "#66260a"],
))

# Mettre en avant la Seine-et-Marne face aux autres départements.
COULEUR_77 = "#e06425"
COULEUR_AUTRES = "#b3b3b3"


def echelle_danger() -> alt.Scale:
    """Échelle Altair qui donne à chaque classe de danger sa couleur, dans l'ordre."""
    return alt.Scale(domain=CLASSES_DANGER, range=[COULEURS_DANGER[c] for c in CLASSES_DANGER])


def couleur_departement(code_departement: str) -> str:
    """Orange pour le 77, gris pour les autres départements."""
    return COULEUR_77 if code_departement == "77" else COULEUR_AUTRES


# ---------------------------------------------------------------------------- pages et entonnoir
# Ordre de lecture : Q1 (où agir), Q3 (le seuil convient-il), Q2 (quel seuil pour le dispositif),
# puis la synthèse qui réunit les recommandations. Chaque page : (fichier, libellé, adresse).
PAGES = {
    "accueil": ("Accueil.py", "Accueil", ""),
    "q1": ("pages/1_Q1_Ou_concentrer_les_moyens.py", "Les lieux et les moments",
           "Q1_Ou_concentrer_les_moyens"),
    "q3": ("pages/3_Q3_Le_seuil_convient-il.py", "L'alerte actuelle", "Q3_Le_seuil_convient-il"),
    "q2": ("pages/4_Q2_Seuil_du_dispositif_renforcé.py", "Le dispositif renforcé",
           "Q2_Seuil_du_dispositif_renforc%C3%A9"),
    "synthese": ("pages/5_Synthèse_des_recommandations.py", "Nos recommandations",
                 "Synth%C3%A8se_des_recommandations"),
    "qualite": ("pages/6_Qualité_des_données.py", "Qualité des données", "Qualit%C3%A9_des_donn%C3%A9es"),
}
ENTONNOIR = [
    ("q1", "Étape 1", "Les lieux et les moments", "Où et quand partent les feux"),
    ("q3", "Étape 2", "L'alerte actuelle", "Alertes sans feu, feux sans alerte"),
    ("q2", "Étape 3", "Le dispositif renforcé", "Les feux de 1 hectare ou plus"),
    ("synthese", "Étape 4", "Nos recommandations", "Où, quand et comment agir"),
]

ORANGE, ORANGE_FONCE, CHARBON = "#e06425", "#c14e18", "#1f1a17"

# La recommandation finale du groupe (décision S4-6, journal D51) : toutes les pages y mènent.
PHRASE_FINALE = ("Pas plus de moyens, mais mieux placés : d'abord Fontainebleau et les 4 autres communes, "
                 "l'après-midi, les jours d'alerte.")
SOUS_PHRASE = ("L'alerte reste à 21,3. On ne l'avance que là où elle rate des feux : au printemps d'abord, "
               "puis pendant les vacances si le budget le permet.")
FORET, MOUSSE = "#13241a", "#4f7a52"   # univers forêt : vert de nuit et vert mousse


def _silhouette_foret() -> str:
    """Ligne de sapins dessinée en SVG (deux plans), utilisée en fond du bandeau. Tirage fixe : même dessin partout."""
    alea = random.Random(77)
    plans = []
    for couleur, base, hauteur, pas in [("rgba(10,22,15,.45)", 120, (35, 70), 26), ("rgba(6,14,9,.8)", 120, (20, 48), 18)]:
        points, x = [f"0,{base}"], 0
        while x < 1240:
            h, l = alea.randint(*hauteur), alea.randint(pas - 6, pas + 6)
            points += [f"{x},{base - h * .35}", f"{x + l / 2},{base - h}", f"{x + l},{base - h * .35}"]
            x += l * .8
        points.append(f"1240,{base}")
        plans.append(f'<polygon fill="{couleur}" points="{" ".join(points)}"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 120" preserveAspectRatio="none">{"".join(plans)}</svg>'
    return "data:image/svg+xml," + quote(svg)


FORET_SVG = _silhouette_foret()

_CSS = f"""
<style>
/* ---------- cadre général ---------- */
.block-container {{ max-width: 1320px; padding-top: 2.4rem; padding-bottom: 5rem; }}
[data-testid="stHeader"] {{ background: transparent; }}
h1, h2, h3 {{ letter-spacing: -0.02em; }}
h2, h3, h4 {{ color: {FORET}; }}
[data-testid="stMarkdownContainer"] p {{ line-height: 1.65; }}

/* ---------- bandeau de page ---------- */
.bandeau {{
  position: relative; overflow: hidden; border-radius: 24px; padding: 2.3rem 2.6rem 2.1rem;
  margin: 0 0 1.3rem; color: #fff;
  padding-bottom: 4.2rem;
  background:
    url("{FORET_SVG}") bottom / 100% 70px no-repeat,
    radial-gradient(circle at 86% 92%, rgba(255,140,60,.75), transparent 34%),
    radial-gradient(circle at 60% 110%, rgba(224,100,37,.5), transparent 40%),
    linear-gradient(120deg, {FORET} 0%, #1d3a28 50%, #5b2a12 85%, #8a3a12 100%);
  box-shadow: 0 22px 48px -28px rgba(19,36,26,.9);
}}
.bandeau .surtitre {{ font-size: .78rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase;
  color: #b9d3b4; }}
.bandeau .titre {{ font-size: 2.55rem; font-weight: 800; line-height: 1.12; letter-spacing: -0.03em;
  margin: .45rem 0 .65rem; max-width: 1000px; }}
.bandeau .texte {{ font-size: 1.07rem; line-height: 1.6; color: rgba(255,255,255,.84); max-width: 980px; }}
.bandeau .pastilles {{ margin-top: 1.1rem; display: flex; flex-wrap: wrap; gap: .45rem; }}
.bandeau .pastille {{ font-size: .8rem; padding: .28rem .75rem; border-radius: 999px;
  background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.18); color: #fff; }}

/* ---------- fil de l'entonnoir ---------- */
.entonnoir {{ display: flex; gap: .55rem; margin: 0 0 2rem; }}
.entonnoir a {{ text-decoration: none !important; flex: 1; }}
.entonnoir .etape {{ height: 100%; border-radius: 16px; padding: .75rem 1rem; background: #eef1e6;
  border: 1px solid #dfe5d4; color: #5b6b57; transition: transform .15s ease, box-shadow .15s ease; }}
.entonnoir a:hover .etape {{ transform: translateY(-2px); border-color: {MOUSSE};
  box-shadow: 0 10px 22px -16px rgba(19,36,26,.7); }}
.entonnoir .num {{ font-size: .72rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; }}
.entonnoir .nom {{ font-size: .98rem; font-weight: 700; color: {FORET}; margin-top: .1rem; }}
.entonnoir .aide {{ font-size: .8rem; margin-top: .1rem; }}
.entonnoir .etape.active {{ background: linear-gradient(135deg, {ORANGE}, {ORANGE_FONCE}); border-color: {ORANGE};
  color: #ffe6d6; box-shadow: 0 12px 26px -16px rgba(193,78,24,.9); }}
.entonnoir .etape.active .nom {{ color: #fff; }}

/* ---------- cartes d'indicateurs ---------- */
[data-testid="stMetric"] {{
  background: #fff; border: 1px solid #ece4dc; border-top: 4px solid {ORANGE}; border-radius: 16px;
  padding: 1rem 1.15rem; height: 100%;
  box-shadow: 0 1px 2px rgba(31,26,23,.04), 0 10px 26px -20px rgba(31,26,23,.45);
}}
[data-testid="stMetricLabel"] {{ font-weight: 600; color: #5d524b; }}
[data-testid="stMetricLabel"] * {{ white-space: normal !important; overflow: visible !important;
  text-overflow: clip !important; }}
[data-testid="stMetricValue"] {{ color: {CHARBON}; }}

.carte {{ background: #fff; border: 1px solid #ece4dc; border-top: 5px solid {ORANGE}; border-radius: 18px;
  padding: 1.1rem 1.2rem 1.15rem; height: 100%;
  box-shadow: 0 1px 2px rgba(31,26,23,.04), 0 14px 30px -22px rgba(31,26,23,.5); }}
.carte .theme {{ font-size: .74rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; color: #8a7d74; }}
.carte .chiffre {{ font-size: 2.2rem; font-weight: 800; color: {ORANGE}; line-height: 1.12; margin: .25rem 0 .45rem;
  letter-spacing: -0.02em; }}
.carte .texte {{ font-size: .98rem; line-height: 1.5; }}

/* ---------- encadrés de conclusion ---------- */
.conclusion {{ position: relative; border-radius: 16px; padding: 1rem 1.3rem 1.05rem 1.45rem; margin: .7rem 0 2.2rem;
  background: linear-gradient(90deg, rgba(224,100,37,.10), rgba(224,100,37,.035));
  border: 1px solid rgba(224,100,37,.22); line-height: 1.7; font-size: 1.04rem; }}
.conclusion::before {{ content: ""; position: absolute; left: 0; top: 12px; bottom: 12px; width: 5px;
  border-radius: 0 6px 6px 0; background: {ORANGE}; }}
.conclusion .etiquette {{ font-size: .72rem; letter-spacing: .12em; text-transform: uppercase; font-weight: 800;
  color: {ORANGE_FONCE}; margin-bottom: .25rem; }}

.encadre {{ border-radius: 20px; padding: 1.4rem 1.7rem; line-height: 1.7; font-size: 1.04rem; background: #fff;
  border: 2px solid {ORANGE}; box-shadow: 0 18px 40px -30px rgba(193,78,24,.8); }}
.encadre h4 {{ margin: .3rem 0 .5rem; }}
.encadre li {{ margin-bottom: .45rem; }}

/* ---------- filtres ---------- */
.st-key-filtres {{ background: #fff; border: 1px solid #ece4dc; border-radius: 18px; padding: 1rem 1.2rem .5rem;
  box-shadow: 0 10px 26px -22px rgba(31,26,23,.5); margin-bottom: 1rem; }}
.filtres-titre {{ font-size: .74rem; letter-spacing: .12em; text-transform: uppercase; font-weight: 800;
  color: {MOUSSE}; }}

/* ---------- onglets en pastilles ---------- */
.stTabs [role="tablist"] {{ gap: .3rem; background: #e9e6d8; padding: .35rem; border-radius: 22px;
  width: fit-content; max-width: 100%; flex-wrap: wrap; margin-bottom: 1.1rem; border: none; box-shadow: none; }}
.stTabs [data-testid="stTab"] {{ border-radius: 999px; padding: .5rem 1.15rem; height: auto; font-weight: 600;
  color: #6f625a; background: transparent; border: none; transition: background .15s ease; }}
.stTabs [data-testid="stTab"]:hover {{ background: rgba(255,255,255,.6); }}
.stTabs [data-testid="stTab"] p {{ font-size: .95rem; font-weight: 600; color: inherit; }}
.stTabs [data-testid="stTab"][aria-selected="true"] {{ background: {MOUSSE}; color: #fff;
  box-shadow: 0 6px 16px -10px rgba(31,26,23,.55); }}
.stTabs .react-aria-SelectionIndicator {{ display: none; }}

/* ---------- liens vers les pages, en boutons ---------- */
[data-testid="stPageLink-NavLink"] {{ border: 1.5px solid {ORANGE}; border-radius: 999px; padding: .35rem 1rem;
  width: fit-content; background: #fff; transition: all .15s ease; }}
[data-testid="stPageLink-NavLink"] p {{ color: {ORANGE_FONCE}; font-weight: 700; }}
[data-testid="stPageLink-NavLink"], [data-testid="stPageLink-NavLink"] * {{ text-decoration: none !important; }}
[data-testid="stPageLink-NavLink"]:hover {{ background: {ORANGE}; }}
[data-testid="stPageLink-NavLink"]:hover p {{ color: #fff; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {{ border: none; background: transparent;
  width: 100%; border-radius: 10px; padding: .35rem .7rem; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] p {{ color: #e8efe6; font-weight: 500; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {{ background: #1d3326; }}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover p {{ color: #fff; }}
.st-key-menu-actif [data-testid="stPageLink-NavLink"] {{ background: #284232 !important; }}
.st-key-menu-actif [data-testid="stPageLink-NavLink"] p {{ color: #fff !important; font-weight: 750 !important; }}

/* ---------- boutons de navigation ---------- */
.st-key-navigation {{ border-top: 1px solid #ece4dc; padding-top: 1.2rem; margin-top: 1.5rem; }}
.st-key-navigation [data-testid="stPageLink-NavLink"] {{ border-radius: 16px; padding: .8rem 1.2rem;
  border: 1px solid #ece4dc; box-shadow: 0 10px 24px -20px rgba(31,26,23,.55); }}
.st-key-navigation [data-testid="stPageLink-NavLink"] p {{ color: {CHARBON}; font-size: 1rem; }}
.st-key-navigation [data-testid="stPageLink-NavLink"]:hover {{ background: {ORANGE}; border-color: {ORANGE};
  transform: translateY(-2px); }}
.st-key-navigation [data-testid="stPageLink-NavLink"]:hover p {{ color: #fff; }}
.nav-sens {{ font-size: .72rem; letter-spacing: .12em; text-transform: uppercase; font-weight: 800; color: #8a7d74;
  margin: 0 0 .3rem .2rem; }}

/* ---------- vers la recommandation finale ---------- */
.vers-reco {{ border-radius: 22px; padding: 1.4rem 1.8rem; color: #fff; line-height: 1.65; margin-top: 1.5rem;
  background: radial-gradient(circle at 92% 100%, rgba(255,140,60,.6), transparent 40%),
              linear-gradient(120deg, {FORET} 0%, #1d3a28 60%, #5b2a12 100%);
  box-shadow: 0 22px 48px -28px rgba(19,36,26,.9); }}
.vers-reco .etiquette {{ font-size: .74rem; letter-spacing: .16em; text-transform: uppercase; font-weight: 800;
  color: #b9d3b4; }}
.vers-reco .phrase {{ font-size: 1.35rem; font-weight: 800; line-height: 1.3; margin: .3rem 0 .6rem; }}
.vers-reco .apport {{ color: rgba(255,255,255,.88); }}

/* ---------- menu de gauche ---------- */
[data-testid="stSidebarNav"] a {{ border-radius: 10px; }}
.marque {{ padding: .2rem .2rem 1rem; }}
.marque .nom {{ font-weight: 800; font-size: 1.05rem; color: #fff; letter-spacing: -0.01em; }}
.marque .sous {{ font-size: .8rem; color: #a9c2a5; }}

/* ---------- tableaux et graphiques ---------- */
[data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; }}
[data-testid="stVegaLiteChart"] {{ background: #fff; border: 1px solid #f0e9e2; border-radius: 16px;
  padding: .6rem .4rem .2rem; }}
[data-testid="stExpander"] details {{ border-radius: 14px; background: #fff; }}
</style>
"""


def appliquer_theme(page: str = "") -> None:
    """Feuille de style commune, rappel du projet et menu de gauche ; `page` : clé de PAGES de la page ouverte."""
    st.markdown(_CSS, unsafe_allow_html=True)
    st.sidebar.markdown(
        '<div class="marque"><div class="nom">Feux de forêt · Seine-et-Marne</div>'
        '<div class="sous">Aide à la décision pour le SDIS 77 · données 2020-2025</div></div>',
        unsafe_allow_html=True,
    )
    # Menu : les pages dans l'ordre de lecture, avec des noms simples (les fichiers gardent leur nom)
    for cle in ["accueil", "q1", "q3", "q2", "synthese", "qualite"]:
        if cle == page:
            st.sidebar.container(key="menu-actif").page_link(PAGES[cle][0], label=PAGES[cle][1])
        else:
            st.sidebar.page_link(PAGES[cle][0], label=PAGES[cle][1])


def bandeau(surtitre: str, titre: str, texte: str = "", pastilles: list[str] | None = None) -> None:
    """Grand bandeau en haut de page : la question, le titre et une phrase d'explication."""
    html_pastilles = ""
    if pastilles:
        html_pastilles = '<div class="pastilles">' + "".join(
            f'<span class="pastille">{escape(p)}</span>' for p in pastilles) + "</div>"
    st.markdown(
        f'<div class="bandeau"><div class="surtitre">{escape(surtitre)}</div>'
        f'<div class="titre">{escape(titre)}</div>'
        + (f'<div class="texte">{texte}</div>' if texte else "")
        + html_pastilles + "</div>",
        unsafe_allow_html=True,
    )


def entonnoir(actif: str) -> None:
    """Fil de lecture Q1 -> Q3 -> Q2 -> synthèse ; chaque étape ouvre sa page."""
    blocs = []
    for cle, court, nom, aide in ENTONNOIR:
        classe = "etape active" if cle == actif else "etape"
        blocs.append(
            f'<a href="/{PAGES[cle][2]}" target="_self"><div class="{classe}">'
            f'<div class="num">{court}</div><div class="nom">{escape(nom)}</div>'
            f'<div class="aide">{escape(aide)}</div></div></a>'
        )
    st.markdown('<div class="entonnoir">' + "".join(blocs) + "</div>", unsafe_allow_html=True)


def conclusion(texte: str, etiquette: str = "Conclusion") -> None:
    """Encadré orange qui conclut une étape. Le texte peut contenir du HTML simple (<b>)."""
    st.markdown(f'<div class="conclusion"><div class="etiquette">{escape(etiquette)}</div>{texte}</div>',
                unsafe_allow_html=True)


def cartes(elements: list[tuple[str, str, str]]) -> None:
    """Rangée de cartes : (thème, chiffre mis en avant, phrase)."""
    for colonne, (theme, chiffre, texte) in zip(st.columns(len(elements)), elements):
        colonne.markdown(f'<div class="carte"><div class="theme">{theme}</div><div class="chiffre">{chiffre}</div>'
                         f'<div class="texte">{texte}</div></div>', unsafe_allow_html=True)


def vers_recommandation(apport: str) -> None:
    """Encadré de fin de page : la recommandation finale, et ce que cette page y apporte."""
    st.markdown(
        f'<div class="vers-reco"><div class="etiquette">Vers notre recommandation</div>'
        f'<div class="phrase">{escape(PHRASE_FINALE)}</div><div class="apport">{apport}</div></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    st.page_link(PAGES["synthese"][0], label="Voir nos recommandations")


def titre_filtres(texte: str = "Filtres") -> None:
    st.markdown(f'<div class="filtres-titre">{escape(texte)}</div>', unsafe_allow_html=True)


def navigation(actuelle: str) -> None:
    """Boutons « étape précédente » et « étape suivante », en bas de page."""
    ordre = ["accueil"] + [cle for cle, _, _, _ in ENTONNOIR] + ["qualite"]
    i = ordre.index(actuelle)
    st.write("")
    with st.container(key="navigation"):
        gauche, _, droite = st.columns([1, 1, 1])
        if i > 0:
            precedente = ordre[i - 1]
            gauche.markdown('<div class="nav-sens">Étape précédente</div>', unsafe_allow_html=True)
            gauche.page_link(PAGES[precedente][0], label=PAGES[precedente][1])
        if i < len(ordre) - 1:
            suivante = ordre[i + 1]
            droite.markdown('<div class="nav-sens">Étape suivante</div>', unsafe_allow_html=True)
            droite.page_link(PAGES[suivante][0], label=PAGES[suivante][1])
