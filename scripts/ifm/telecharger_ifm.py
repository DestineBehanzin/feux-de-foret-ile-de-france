"""Télécharge l'IFM (Fire Weather Index) Copernicus CEMS depuis l'EWDS, une année par fichier.

Source : https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1
Citation obligatoire : Copernicus Climate Change Service, Climate Data Store, (2019):
Fire danger indices historical data from the Copernicus Emergency Management Service.

Prérequis
---------
1. Compte gratuit EWDS et licence du jeu de données acceptée (onglet Download).
2. Dans le fichier .env (jamais commité) :
       EWDS_API_URL=https://ewds.climate.copernicus.eu/api
       EWDS_API_KEY=<ta clé, page de profil EWDS>
3. pip install cdsapi

Utilisation
-----------
    python scripts/ifm/telecharger_ifm.py 2020 2025

Les fichiers sont écrits dans data/incoming/ifm/ifm_<année>.nc ; une année déjà
téléchargée n'est pas redemandée.
"""
import os
import sys
import time
from pathlib import Path

import cdsapi

DATASET = "cems-fire-historical-v1"
SORTIE = Path("data/incoming/ifm")

# Emprise de l'Île-de-France avec une marge d'une maille (0,25°) : [Nord, Ouest, Sud, Est]
EMPRISE_IDF = [49.5, 1.25, 48.0, 3.75]

MOIS = [f"{m:02d}" for m in range(1, 13)]
JOURS = [f"{j:02d}" for j in range(1, 32)]


def lire_env(chemin=".env") -> dict:
    valeurs = {}
    if Path(chemin).is_file():
        for ligne in Path(chemin).read_text(encoding="utf-8").splitlines():
            if "=" in ligne and not ligne.lstrip().startswith("#"):
                cle, valeur = ligne.split("=", 1)
                valeurs[cle.strip()] = valeur.strip()
    return valeurs


def requete(annee: int, dataset_type: str, avec_emprise: bool) -> dict:
    demande = {
        "product_type": "reanalysis",
        "variable": ["fire_weather_index"],
        "dataset_type": dataset_type,
        "system_version": ["4_1"],
        "year": [str(annee)],
        "month": MOIS,
        "day": JOURS,
        "grid": "0.25/0.25",
        "data_format": "netcdf",
    }
    if avec_emprise:
        demande["area"] = EMPRISE_IDF
    return demande


FILE_PLEINE = "Maximum number queued requests"
ATTENTE_SECONDES = 120
ESSAIS_FILE_PLEINE = 15  # jusqu'à 30 minutes d'attente par variante


def _erreur_authentification(erreur: Exception) -> bool:
    return "401" in str(erreur) or "Authentication" in str(erreur)


def telecharger(client: cdsapi.Client, annee: int) -> Path:
    cible = SORTIE / f"ifm_{annee}.nc"
    if cible.is_file() and cible.stat().st_size > 0:
        print(f"{annee} : déjà téléchargé ({cible})")
        return cible

    # Les années récentes peuvent n'exister qu'en version "intermediate" ;
    # si l'option "area" est refusée, on retente sans (fichier mondial, plus lourd).
    # Une file d'attente pleine n'est PAS une erreur de paramètre : on attend et on
    # redemande la même variante (Copernicus demande des requêtes une par une).
    essais = [
        ("consolidated_dataset", True),
        ("intermediate_dataset", True),
        ("consolidated_dataset", False),
        ("intermediate_dataset", False),
    ]
    derniere_erreur = None
    for dataset_type, avec_emprise in essais:
        for tentative in range(1, ESSAIS_FILE_PLEINE + 1):
            try:
                print(f"{annee} : demande {dataset_type}, emprise IDF={avec_emprise} ...")
                client.retrieve(DATASET, requete(annee, dataset_type, avec_emprise)).download(str(cible))
                print(f"{annee} : OK -> {cible} ({cible.stat().st_size / 1e6:.1f} Mo, {dataset_type})")
                return cible
            except Exception as erreur:  # noqa: BLE001 - on journalise et on décide
                derniere_erreur = erreur
                if _erreur_authentification(erreur):
                    raise RuntimeError(
                        "Clé EWDS refusée (401) : vérifie EWDS_API_KEY dans .env "
                        "(36 caractères, 4 tirets, sans guillemets)."
                    ) from erreur
                if FILE_PLEINE in str(erreur):
                    print(f"{annee} : file d'attente Copernicus pleine, nouvel essai dans "
                          f"{ATTENTE_SECONDES} s ({tentative}/{ESSAIS_FILE_PLEINE})")
                    time.sleep(ATTENTE_SECONDES)
                    continue
                print(f"{annee} : échec ({erreur})")
                break  # erreur de paramètre : variante suivante
        else:
            raise RuntimeError(f"{annee} : file d'attente toujours pleine, réessaie plus tard.")
    raise RuntimeError(f"{annee} : aucune variante n'a abouti : {derniere_erreur}")


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage : python scripts/ifm/telecharger_ifm.py <année début> <année fin>")
    debut, fin = int(sys.argv[1]), int(sys.argv[2])

    env = {**lire_env(), **os.environ}
    url = env.get("EWDS_API_URL", "https://ewds.climate.copernicus.eu/api")
    cle = env.get("EWDS_API_KEY")
    if not cle:
        sys.exit("EWDS_API_KEY manquante : ajoute-la dans le fichier .env (jamais commité).")

    SORTIE.mkdir(parents=True, exist_ok=True)
    client = cdsapi.Client(url=url, key=cle)
    for annee in range(debut, fin + 1):
        telecharger(client, annee)


if __name__ == "__main__":
    main()
