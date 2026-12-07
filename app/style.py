"""Couleurs communes à toutes les pages de l'application.

Utilisation dans une page :
    from style import COULEURS_DANGER, COULEUR_77, COULEUR_AUTRES, echelle_danger
"""
import altair as alt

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