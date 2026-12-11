"""Extrait les communes d'Île-de-France d'Admin Express (IGN), avec leur population et leur superficie.

Source : Géoplateforme IGN, service WFS https://data.geopf.fr/wfs/ows
  - ADMINEXPRESS-COG.LATEST:commune, filtrée sur la région Île-de-France (code 11)

Sortie : data/incoming/communes_idf.csv
  code_insee, nom_officiel, code_insee_du_departement, code_insee_de_la_region,
  population, date_du_recensement, surface_commune_ha

Utilisation :
    pip install geopandas requests
    python scripts/extraire_communes_idf.py
"""
from pathlib import Path

import geopandas as gpd
import requests

WFS = "https://data.geopf.fr/wfs/ows"
PAGE = 5000
REGION = "11"  # Île-de-France
SORTIE = Path("data/incoming/communes_idf.csv")


def lire_communes() -> list[dict]:
    """Lit les communes de la région, page par page (COUNT / STARTINDEX)."""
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


def main():
    communes = gpd.GeoDataFrame.from_features(lire_communes(), crs="EPSG:2154")
    # Contours demandés en Lambert-93 (EPSG:2154) : les surfaces sont en mètres carrés.
    communes["surface_commune_ha"] = (communes.area / 10_000).round(1)
    table = communes[[
        "code_insee", "nom_officiel", "code_insee_du_departement", "code_insee_de_la_region",
        "population", "date_du_recensement", "surface_commune_ha",
    ]].sort_values("code_insee")
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(SORTIE, index=False, lineterminator="\n")
    nb_77 = int((table["code_insee_du_departement"] == "77").sum())
    population = f"{int(table['population'].sum()):,}".replace(",", " ")
    print(f"-> {SORTIE} : {len(table)} communes, dont {nb_77} en Seine-et-Marne, population totale {population}")


if __name__ == "__main__":
    main()
