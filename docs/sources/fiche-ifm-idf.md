# Fiche source : ifm_idf

> Fiche rédigée le 08/12/2026 par Sandrine YAO, mise à jour le 10/12/2026. **Jeu produit par script** à partir de IFM Copernicus ([fiche](fiche-ifm-copernicus.md)) : la fiche de la source d'origine décrit ce que publie le producteur ; celle-ci décrit le fichier que notre script en tire et ce qu'il devient dans le pipeline.

**Indice forêt météo (IFM) de l'Île-de-France** · fichier `ifm_idf.csv` · script `scripts/ifm/telecharger_ifm.py puis scripts/ifm/convertir_ifm.py`

Le producteur ne publie pas de CSV prêt à charger : le script filtre à la collecte ce dont le projet a besoin, fixe les unités et se relance à l'identique, depuis une source publique et sans demande particulière (journal D02).

| Rubrique | Valeur |
|:---|:---|
| Source | IFM Copernicus, jeu `cems-fire-historical-v1` de l'EWDS, produit « Reanalysis », version `4_1`, grille 0,25° |
| Prérequis | Compte gratuit EWDS, licence du jeu acceptée, clé d'API dans `.env` (`EWDS_API_URL`, `EWDS_API_KEY`) ; le fichier `.env` n'est jamais commité ni partagé |
| Étape 1 : téléchargement | `pip install cdsapi` puis `python scripts/ifm/telecharger_ifm.py 2020 2025` : une année par fichier, `data/incoming/ifm/ifm_<année>.nc` ; une année déjà téléchargée n'est pas redemandée ; la version « intermediate » est demandée si la version « consolidated » est refusée ; le script attend quand la file de Copernicus est pleine |
| Étape 2 : conversion | `pip install xarray netCDF4 pandas` puis `python scripts/ifm/convertir_ifm.py` : lit tous les `ifm_*.nc`, garde l'emprise de l'Île-de-France, écrit un CSV « jour × maille » |
| Emprise | Île-de-France avec une marge d'une maille : latitudes 48,0 à 49,5, longitudes 1,25 à 3,75 (77 mailles) |
| Colonnes | `date`, `latitude`, `longitude`, `fwi` |
| Unités | date du jour ; degrés décimaux arrondis à 0,01 ; IFM sans unité, arrondi à 0,001 |
| Pièges traités par le script | Sous Windows, la librairie NetCDF n'ouvre pas un chemin avec un accent (« Modélisation ») : le fichier est copié dans un dossier temporaire ; l'EWDS livre parfois une archive zip sous l'extension `.nc` : elle est décompressée |
| Chargement | Source `ifm_idf` ; les quatre colonnes sont obligatoires |
| Contrôles | S02 (colonnes présentes), S05 (nombre de colonnes inchangé), Q17 (une valeur par jour et par maille), Q18 (aucun jour manquant), Q19 (77 mailles chaque jour), Q20 (indice renseigné et positif), Q21 (période de la BDIFF couverte) |
| Utilisé pour | Le danger de chaque feu et de chaque jour par département : Q2 (seuil), Q3 (alertes sans feu), classes de danger de l'EFFIS |
| Citation | *Copernicus Climate Change Service, Climate Data Store, (2019): Fire danger indices historical data from the Copernicus Emergency Management Service* |

## Chemin dans le pipeline

```
API EWDS de Copernicus
   │  script Python : scripts/ifm/telecharger_ifm.py puis scripts/ifm/convertir_ifm.py
   ▼
data/incoming/ifm_idf.csv       ← jamais commité (data/ est ignoré par Git)
   │  ingestion CSV, source `ifm_idf` dans config/sources.yml (taux de rejet toléré : 0 %)
   ▼
raw.csv_records → barrière qualité → staging → intermediate → marts
```

## Relancer

Depuis la racine du dépôt, avec le fichier `.env` en place :

```
python scripts/ifm/telecharger_ifm.py 2020 2025
python scripts/ifm/convertir_ifm.py
```

Puis lancer le job `pipeline_complet` dans Dagster.

Les autres jeux produits par script : [communes_idf](fiche-communes-idf.md), [departements_france](fiche-departements-france.md), [surface_foret_communes_77](fiche-surface-foret-communes-77.md), [communes_mailles_ifm](fiche-communes-mailles-ifm.md).
