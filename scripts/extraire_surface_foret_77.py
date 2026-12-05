"""Calcule la surface de forêt de chaque commune de Seine-et-Marne (77) avec la BD Forêt V2 (IGN).

Source : Géoplateforme IGN, service WFS https://data.geopf.fr/wfs/ows
  - LANDCOVER.FORESTINVENTORY.V2:formation_vegetale : polygones de végétation (code_tfv)
  - ADMINEXPRESS-COG.LATEST:commune                  : contours et population des communes du 77

Méthode :
  - on garde les formations forestières : code_tfv commençant par « F »
    (FF forêt fermée, FO forêt ouverte, FP peupleraie) ; les landes (LA) sont exclues ;
  - chaque polygone est découpé par les contours des communes (intersection) ;
  - les surfaces sont calculées en Lambert-93 (EPSG:2154) et additionnées par commune.

Sortie : data/incoming/surface_foret_par_commune_77.csv
  code_insee, nom_officiel, population, surface_commune_ha, surface_foret_ha, taux_boisement_pct

Utilisation :
    pip install geopandas requests
    python scripts/extraire_surface_foret_77.py
"""
from pathlib import Path

import geopandas as gpd
import requests

WFS = "https://data.geopf.fr/wfs/ows"
PAGE = 5000
# Emprise de la Seine-et-Marne, un peu élargie (lat min, lon min, lat max, lon max)
EMPRISE_77 = "48.12,2.39,49.12,3.56,urn:ogc:def:crs:EPSG::4326"
SORTIE = Path("data/incoming/surface_foret_par_commune_77.csv")


def lire_couche(couche: str, filtre: dict, tri: str) -> gpd.GeoDataFrame:
    """Lit toute une couche WFS en Lambert-93, page par page (COUNT / STARTINDEX)."""
    entites, debut = [], 0
    while True:
        parametres = {
            "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
            "TYPENAMES": couche, "OUTPUTFORMAT": "application/json", "SRSNAME": "EPSG:2154",
            "COUNT": PAGE, "STARTINDEX": debut, "SORTBY": tri, **filtre,
        }
        reponse = requests.get(WFS, params=parametres, timeout=300)
        reponse.raise_for_status()
        page = reponse.json()["features"]
        entites.extend(page)
        print(f"{couche} : {len(entites)} entités lues")
        if len(page) < PAGE:
            return gpd.GeoDataFrame.from_features(entites, crs="EPSG:2154")
        debut += PAGE


def main():
    communes = lire_couche(
        "ADMINEXPRESS-COG.LATEST:commune", {"CQL_FILTER": "code_insee_du_departement='77'"}, "code_insee"
    )
    vegetation = lire_couche(
        "LANDCOVER.FORESTINVENTORY.V2:formation_vegetale", {"BBOX": EMPRISE_77}, "id"
    )
    foret = vegetation[vegetation["code_tfv"].str.startswith("F")]

    morceaux = gpd.overlay(foret[["geometry"]], communes[["code_insee", "geometry"]], how="intersection")
    morceaux["surface_foret_ha"] = morceaux.area / 10_000
    foret_par_commune = morceaux.groupby("code_insee")["surface_foret_ha"].sum()

    table = communes[["code_insee", "nom_officiel", "population"]].copy()
    table["surface_commune_ha"] = (communes.area / 10_000).round(1)
    foret_exacte = table["code_insee"].map(foret_par_commune).fillna(0)
    table["surface_foret_ha"] = foret_exacte.round(1)
    table["taux_boisement_pct"] = (100 * table["surface_foret_ha"] / table["surface_commune_ha"]).round(1)
    # Communes les plus boisées en premier (tri sur la surface exacte, avant arrondi)
    table = table.assign(_tri=foret_exacte).sort_values(["_tri", "code_insee"], ascending=[False, True]).drop(columns="_tri")

    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(SORTIE, index=False, lineterminator="\n")
    total = f"{table['surface_foret_ha'].sum():,.0f}".replace(",", " ")
    print(f"-> {SORTIE} : {len(table)} communes, {int((table['surface_foret_ha'] > 0).sum())} avec de la forêt, "
          f"{total} ha de forêt")


if __name__ == "__main__":
    main()
