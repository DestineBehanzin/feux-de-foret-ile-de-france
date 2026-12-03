"""Extrait les 101 départements d'Admin Express (IGN) avec leur population et leur superficie.

Source : Géoplateforme IGN, service WFS https://data.geopf.fr/wfs/ows
  - ADMINEXPRESS-COG.LATEST:departement : code, nom, région, contour
  - ADMINEXPRESS-COG.LATEST:commune     : population de chaque commune
La couche « departement » ne contient pas de population : elle est obtenue en
additionnant la population des communes du département.

Sortie : data/incoming/departements_france.csv
  code_departement, nom_departement, code_region, nb_communes, population, superficie_km2

Utilisation :
    pip install geopandas requests
    python scripts/extraire_departements_france.py
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

WFS = "https://data.geopf.fr/wfs/ows"
PAGE = 5000
SORTIE = Path("data/incoming/departements_france.csv")


def lire_couche(couche: str, proprietes: str, avec_geometrie: bool) -> list[dict]:
    """Lit toute une couche WFS, page par page (COUNT / STARTINDEX)."""
    entites, debut = [], 0
    while True:
        parametres = {
            "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
            "TYPENAMES": couche, "OUTPUTFORMAT": "application/json",
            "COUNT": PAGE, "STARTINDEX": debut, "SORTBY": "code_insee",
        }
        if not avec_geometrie:
            parametres["PROPERTYNAME"] = proprietes
        reponse = requests.get(WFS, params=parametres, timeout=300)
        reponse.raise_for_status()
        page = reponse.json()["features"]
        entites.extend(page)
        print(f"{couche} : {len(entites)} entités lues")
        if len(page) < PAGE:
            return entites
        debut += PAGE


def main():
    communes = pd.DataFrame(
        [f["properties"] for f in lire_couche(
            "ADMINEXPRESS-COG.LATEST:commune",
            "code_insee,code_insee_du_departement,population",
            avec_geometrie=False,
        )]
    )
    population = (
        communes.groupby("code_insee_du_departement")
        .agg(nb_communes=("code_insee", "count"), population=("population", "sum"))
        .reset_index()
        .rename(columns={"code_insee_du_departement": "code_departement"})
    )

    departements = gpd.GeoDataFrame.from_features(
        lire_couche("ADMINEXPRESS-COG.LATEST:departement", "", avec_geometrie=True),
        crs="EPSG:4326",
    )
    # Superficie calculée en projection Lambert-93 (EPSG:2154), adaptée à la métropole.
    # Pour l'outre-mer, cette projection déforme : superficie donnée à titre indicatif.
    departements["superficie_km2"] = (departements.to_crs(2154).area / 1e6).round(1)
    table = (
        departements[["code_insee", "nom_officiel", "code_insee_de_la_region", "superficie_km2"]]
        .rename(columns={
            "code_insee": "code_departement",
            "nom_officiel": "nom_departement",
            "code_insee_de_la_region": "code_region",
        })
        .merge(population, on="code_departement", how="left")
        .sort_values("code_departement")
    )
    table = table[["code_departement", "nom_departement", "code_region",
                   "nb_communes", "population", "superficie_km2"]]
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(SORTIE, index=False)
    print(f"-> {SORTIE} : {len(table)} départements, {int(table['nb_communes'].sum())} communes, "
          f"population totale {int(table['population'].sum()):,}".replace(",", " "))


if __name__ == "__main__":
    main()
