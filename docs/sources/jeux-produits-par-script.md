# Jeux de données produits par script

> Fiche rédigée le 08/12/2026 par Sandrine YAO. Elle complète les fiches des sources d'origine : une fiche source décrit ce que publie le producteur ; cette fiche décrit les fichiers que nos scripts en tirent, et ce qu'ils deviennent dans le pipeline.

## Pourquoi des scripts

Admin Express, la BD Forêt et l'IFM ne se téléchargent pas sous la forme d'un CSV prêt à charger : ce sont des services (WFS de la Géoplateforme IGN, API de Copernicus) qui renvoient des couches géographiques ou des fichiers NetCDF. Un script :

- **filtre à la collecte** ce dont le projet a besoin (Île-de-France, colonnes utiles), pour ne pas entasser des données inutilisables ;
- **fixe les unités** (hectares, km², degrés) et la projection de calcul des surfaces ;
- **se relance à l'identique** : n'importe quel membre du groupe obtient le même fichier, avec les mêmes colonnes, depuis une source publique et sans demande particulière (journal D02).

## Le chemin d'une donnée

```
Source publique (WFS IGN, API Copernicus)
   │  script Python (scripts/)
   ▼
data/incoming/<fichier>.csv          ← jamais commité (data/ est ignoré par Git)
   │  ingestion CSV, déclarée dans config/sources.yml
   ▼
raw.csv_records (une ligne JSON par enregistrement)
   │  barrière qualité : règles S01 à S05 et Q01 à Q21
   ▼
staging (vues typées) → intermediate → marts
```

## Vue d'ensemble

| Fichier produit | Script | Source d'origine | Grain | Colonnes | Table de staging |
|---|---|---|---|---|---|
| `communes_idf.csv` | `scripts/extraire_communes_idf.py` | Admin Express ([fiche](fiche-admin-express.md)) | une commune d'Île-de-France | 7 | `stg_communes` |
| `departements_france.csv` | `scripts/extraire_departements_france.py` | Admin Express ([fiche](fiche-admin-express.md)) | un département de France | 6 | `stg_departements` |
| `surface_foret_par_commune_77.csv` | `scripts/extraire_surface_foret_77.py` | BD Forêt V2 ([fiche](fiche-bd-foret-v2.md)) et Admin Express | une commune du 77 | 6 | aucune pour l'instant |
| `communes_mailles_ifm.csv` | `scripts/extraire_communes_mailles_ifm.py` | Admin Express ([fiche](fiche-admin-express.md)) | une commune d'Île-de-France | 5 | `stg_communes_mailles_ifm` |
| `ifm_idf.csv` | `scripts/ifm/telecharger_ifm.py` puis `scripts/ifm/convertir_ifm.py` | IFM Copernicus ([fiche](fiche-ifm-copernicus.md)) | une maille × un jour | 4 | `stg_ifm` |

Tous les fichiers sont écrits dans `data/incoming/`. Chaque source est déclarée dans `config/sources.yml` avec un taux de rejet toléré de 0 % : une ligne refusée à l'ingestion bloque la source.

---

## communes_idf.csv

| Rubrique | Valeur |
|:---|:---|
| Source | Admin Express (IGN), couche `ADMINEXPRESS-COG.LATEST:commune` du service WFS `https://data.geopf.fr/wfs/ows`, sans compte |
| Filtre | Région Île-de-France (`code_insee_de_la_region = '11'`) |
| Méthode | Contours demandés en Lambert-93 (EPSG:2154) ; superficie = aire du contour, convertie en hectares et arrondie à 0,1 ha |
| Colonnes | `code_insee`, `nom_officiel`, `code_insee_du_departement`, `code_insee_de_la_region`, `population`, `date_du_recensement`, `surface_commune_ha` |
| Unités | population en habitants (recensement indiqué dans `date_du_recensement`) ; surface en hectares |
| Volume | 1 266 communes, dont 507 en Seine-et-Marne |
| Commande | `pip install geopandas requests` puis `python scripts/extraire_communes_idf.py` |
| Chargement | Source `communes_idf` ; colonnes obligatoires : `code_insee`, `code_insee_du_departement`, `population` |
| Contrôles | S03 (colonnes présentes), S05 (nombre de colonnes inchangé), Q11 (un code INSEE unique), Q12 (code sur 5 chiffres), Q13 (département cohérent avec le code), Q14 (les 507 communes du 77), Q15 (les 8 départements de la région présents), Q16 (population positive) |
| Utilisé pour | Rattacher les feux aux communes (clé `code_insee`), populations et superficies des ratios de Q1 et Q4 (`int_commune`, `dim_commune`) |

## departements_france.csv

| Rubrique | Valeur |
|:---|:---|
| Source | Admin Express (IGN), couches `ADMINEXPRESS-COG.LATEST:departement` (code, nom, région, contour) et `:commune` (population) |
| Filtre | Aucun : les 101 départements |
| Méthode | La couche des départements n'a pas de population : elle est la somme des populations des communes du département. Superficie calculée en Lambert-93, en km², arrondie à 0,1 km² ; pour l'outre-mer, cette projection déforme : superficie indicative |
| Colonnes | `code_departement`, `nom_departement`, `code_region`, `nb_communes`, `population`, `superficie_km2` |
| Unités | population en habitants ; superficie en km² |
| Volume | 101 départements |
| Commande | `python scripts/extraire_departements_france.py` |
| Chargement | Source `departements_france` ; colonnes obligatoires : `code_departement`, `nom_departement`, `population` |
| Contrôles | S04 (colonnes présentes), S05 (nombre de colonnes inchangé) |
| Utilisé pour | Situer le 77 parmi les départements (Q4) : feux pour 100 000 habitants et pour 1 000 km² (`dim_departement`) |

## surface_foret_par_commune_77.csv

| Rubrique | Valeur |
|:---|:---|
| Source | BD Forêt V2 (IGN), couche `LANDCOVER.FORESTINVENTORY.V2:formation_vegetale` ; contours des communes d'Admin Express |
| Filtre | Formations forestières seulement : `code_tfv` commençant par « F » (forêt fermée, forêt ouverte, peupleraie) ; les landes sont exclues. Communes du 77 |
| Méthode | Chaque polygone de forêt est découpé par les contours des communes ; les morceaux sont mesurés en Lambert-93 et additionnés par commune |
| Colonnes | `code_insee`, `nom_officiel`, `population`, `surface_commune_ha`, `surface_foret_ha`, `taux_boisement_pct` |
| Unités | surfaces en hectares ; taux de boisement en % de la surface de la commune |
| Volume | 507 communes ; 151 101 ha de forêt dans le 77 |
| Commande | `python scripts/extraire_surface_foret_77.py` |
| Chargement | Source `surface_foret_communes_77` ; colonnes obligatoires : `code_insee`, `surface_foret_ha` |
| Contrôles | Contrôles de l'ingestion (colonnes, rejets) ; pas encore de règle de qualité propre |
| Utilisé pour | Chargé dans `raw`, pas encore transformé par dbt (source bonus, journal D27). Utile pour rapporter les feux à la surface boisée (Q1, recommandation de zonage R2), si le groupe décide de l'intégrer |

Attention : la colonne `surface_foret_ha` de la BDIFF (surface de forêt **brûlée** par un feu) n'a pas le même sens que `surface_foret_ha` de ce fichier (surface de forêt **présente** dans la commune). Le fichier garde le nom produit par le script ; le futur modèle de staging la renommera `surface_boisee_ha` (voir le [glossaire](../glossaire.md) : « Surface de forêt brûlée » et « Surface boisée »). Son intégration dans dbt est une décision du groupe, car la BD Forêt est une source bonus (journal D27).

## communes_mailles_ifm.csv

| Rubrique | Valeur |
|:---|:---|
| Source | Admin Express (IGN), couche `ADMINEXPRESS-COG.LATEST:commune`, région Île-de-France |
| Méthode | Centre de chaque commune calculé en Lambert-93, converti en degrés (WGS84), puis arrondi au point de grille IFM le plus proche : arrondi(coordonnée / 0,25) × 0,25. La maille retenue est celle qui contient le centre de la commune |
| Colonnes | `code_insee`, `latitude_centre`, `longitude_centre`, `latitude_maille`, `longitude_maille` |
| Unités | degrés décimaux (WGS84) ; centre à 5 décimales, maille à 2 décimales, au format des coordonnées de l'IFM |
| Volume | 1 266 communes, rattachées à 34 mailles, dont 17 pour le 77 |
| Commande | `python scripts/extraire_communes_mailles_ifm.py` |
| Chargement | Source `communes_mailles_ifm` ; colonnes obligatoires : `code_insee`, `latitude_maille`, `longitude_maille` |
| Contrôles | Contrôles de l'ingestion ; tests dbt de `stg_communes_mailles_ifm` dans `_staging.yml` |
| Utilisé pour | Relier l'IFM aux communes et aux départements : `int_feux_ifm` (l'IFM du jour et de la maille de chaque feu) et `int_danger_jour_departement` (IFM maximum du département, journal D39) |

## ifm_idf.csv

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

## Relancer tout

Depuis la racine du dépôt, avec le fichier `.env` en place :

```
python scripts/extraire_communes_idf.py
python scripts/extraire_departements_france.py
python scripts/extraire_surface_foret_77.py
python scripts/extraire_communes_mailles_ifm.py
python scripts/ifm/telecharger_ifm.py 2020 2025
python scripts/ifm/convertir_ifm.py
```

Puis lancer le job `pipeline_complet` dans Dagster : ingestion, barrière qualité, staging, intermediate et marts.
