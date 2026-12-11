"""Rattache chaque commune d'Île-de-France à la maille IFM qui contient son centre.

L'IFM Copernicus est donné sur une grille de 0,25° : chaque point de grille (latitude, longitude)
est le centre d'une maille d'environ 25 km. Une commune est rattachée à la maille dont le centre
est le plus proche de son propre centre (centroïde calculé en Lambert-93), c'est-à-dire la maille
qui contient le centre de la commune.

Source : Géoplateforme IGN, service WFS https://data.geopf.fr/wfs/ows
  - ADMINEXPRESS-COG.LATEST:commune, filtrée sur la région Île-de-France (code 11)

Sortie : data/incoming/communes_mailles_ifm.csv
  code_insee, latitude_centre, longitude_centre, latitude_maille, longitude_maille

Utilisation :
    pip install geopandas requests
    python scripts/extraire_communes_mailles_ifm.py
"""
from pathlib import Path

import geopandas as gpd
import requests

WFS = "https://data.geopf.fr/wfs/ows"
PAGE = 5000
REGION = "11"  # Île-de-France
PAS_GRILLE = 0.25  # pas de la grille IFM, en degrés
SORTIE = Path("data/incoming/communes_mailles_ifm.csv")


def lire_communes() -> list[dict]:
    """Lit les communes de la région en Lambert-93, page par page (COUNT / STARTINDEX)."""
    entites, debut = [], 0
    while True:
        reponse = requests.get(WFS, params={
            "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
            "TYPENAMES": "ADMINEXPRESS-COG.LATEST:commune", "OUTPUTFORMAT": "application/json",
            "SRSNAME": "EPSG:2154",
            "CQL_FILTER": f"code_insee_de_la_region='{REGION}'",
            "COUNT": PAGE, "STARTINDEX": debut, "SORTBY": "code_insee",
        }, timeout=300)
        reponse.raise_for_status()
        page = reponse.json()["features"]
        entites.extend(page)
        print(f"communes : {len(entites)} entités lues")
        if len(page) < PAGE:
            return entites
        debut += PAGE


def point_de_grille(valeur):
    """Arrondit une coordonnée au point de grille IFM le plus proche (pas de 0,25°)."""
    return (valeur / PAS_GRILLE).round() * PAS_GRILLE


def main():
    communes = gpd.GeoDataFrame.from_features(lire_communes(), crs="EPSG:2154")
    # Centre de la commune calculé en Lambert-93 (mètres), puis converti en degrés (WGS84).
    centres = communes.geometry.centroid.to_crs("EPSG:4326")
    table = communes[["code_insee"]].copy()
    table["latitude_centre"] = centres.y.round(5)
    table["longitude_centre"] = centres.x.round(5)
    table["latitude_maille"] = point_de_grille(centres.y).round(2)
    table["longitude_maille"] = point_de_grille(centres.x).round(2)
    table = table.sort_values("code_insee")

    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(SORTIE, index=False, lineterminator="\n")
    nb_mailles = len(table[["latitude_maille", "longitude_maille"]].drop_duplicates())
    print(f"-> {SORTIE} : {len(table)} communes rattachées à {nb_mailles} mailles IFM")


if __name__ == "__main__":
    main()
