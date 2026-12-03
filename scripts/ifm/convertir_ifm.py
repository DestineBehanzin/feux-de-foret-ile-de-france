"""Convertit les fichiers NetCDF de l'IFM en un CSV « jour × maille » sur l'Île-de-France.

Entrée  : data/incoming/ifm/ifm_<année>.nc   (scripts/ifm/telecharger_ifm.py)
Sortie  : data/incoming/ifm_idf.csv          colonnes : date, latitude, longitude, fwi

Le CSV produit est ensuite chargé par l'ingestion CSV (source « ifm_idf » de config/sources.yml).

Utilisation
-----------
    pip install xarray netCDF4 pandas
    python scripts/ifm/convertir_ifm.py
"""
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import pandas as pd
import xarray as xr

ENTREE = Path("data/incoming/ifm")
SORTIE = Path("data/incoming/ifm_idf.csv")

# Emprise de l'Île-de-France avec une marge d'une maille (0,25°)
LAT_MIN, LAT_MAX = 48.0, 49.5
LON_MIN, LON_MAX = 1.25, 3.75


def _nom(ds: xr.Dataset, candidats: list[str]) -> str:
    for nom in candidats:
        if nom in ds.coords or nom in ds.dims:
            return nom
    raise KeyError(f"Aucune des coordonnées {candidats} dans le fichier : {list(ds.coords)}")


def _ouvrir(chemin: Path, dossier_temp: Path) -> xr.Dataset:
    """Ouvre un NetCDF en contournant deux pièges.

    1. Sous Windows, la librairie netCDF4 n'ouvre pas un chemin qui contient un accent
       (ex. « Modélisation ») : le fichier est copié dans un dossier temporaire sans accent.
    2. L'EWDS livre parfois un .zip sous l'extension .nc : le NetCDF est alors extrait.
    """
    if zipfile.is_zipfile(chemin):
        with zipfile.ZipFile(chemin) as archive:
            membres = [m for m in archive.namelist() if m.endswith(".nc")]
            if len(membres) != 1:
                raise ValueError(f"{chemin.name} : archive zip, un seul .nc attendu, trouvé {membres}")
            copie = dossier_temp / f"{chemin.stem}.nc"
            copie.write_bytes(archive.read(membres[0]))
    else:
        copie = dossier_temp / chemin.name
        shutil.copyfile(chemin, copie)
    return xr.open_dataset(copie).load()


def convertir_fichier(chemin: Path, dossier_temp: Path) -> pd.DataFrame:
    ds = _ouvrir(chemin, dossier_temp)
    variables = [v for v in ds.data_vars if ds[v].ndim >= 3]
    if len(variables) != 1:
        raise ValueError(f"{chemin.name} : une seule variable IFM attendue, trouvé {variables}")
    variable = variables[0]

    temps = _nom(ds, ["valid_time", "time"])
    lat = _nom(ds, ["latitude", "lat"])
    lon = _nom(ds, ["longitude", "lon"])

    # Longitudes 0..360 -> -180..180
    if float(ds[lon].max()) > 180:
        ds = ds.assign_coords({lon: (((ds[lon] + 180) % 360) - 180)}).sortby(lon)

    ds = ds.where(
        (ds[lat] >= LAT_MIN) & (ds[lat] <= LAT_MAX) & (ds[lon] >= LON_MIN) & (ds[lon] <= LON_MAX),
        drop=True,
    )
    table = ds[variable].to_dataframe().reset_index()[[temps, lat, lon, variable]]
    table.columns = ["date", "latitude", "longitude", "fwi"]
    table["date"] = pd.to_datetime(table["date"]).dt.date
    print(f"{chemin.name} : variable '{variable}', {table['date'].nunique()} jours, "
          f"{table[['latitude', 'longitude']].drop_duplicates().shape[0]} mailles, "
          f"{table['fwi'].isna().sum()} valeurs vides")
    return table


def main():
    fichiers = sorted(ENTREE.glob("ifm_*.nc"))
    if not fichiers:
        sys.exit(f"Aucun fichier ifm_*.nc dans {ENTREE} : lance d'abord telecharger_ifm.py")
    with tempfile.TemporaryDirectory(prefix="ifm_") as dossier:
        table = pd.concat([convertir_fichier(f, Path(dossier)) for f in fichiers], ignore_index=True)
    table = table.sort_values(["date", "latitude", "longitude"])
    table["latitude"] = table["latitude"].round(2)
    table["longitude"] = table["longitude"].round(2)
    table["fwi"] = table["fwi"].round(3)
    table.to_csv(SORTIE, index=False)
    print(f"-> {SORTIE} : {len(table)} lignes, du {table['date'].min()} au {table['date'].max()}")


if __name__ == "__main__":
    main()
