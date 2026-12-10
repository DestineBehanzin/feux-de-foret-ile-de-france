# Fiche source : communes_mailles_ifm

> Fiche rédigée le 08/12/2026 par Sandrine YAO, mise à jour le 10/12/2026. **Jeu produit par script** à partir de Admin Express ([fiche](fiche-admin-express.md)) : la fiche de la source d'origine décrit ce que publie le producteur ; celle-ci décrit le fichier que notre script en tire et ce qu'il devient dans le pipeline.

**Rattachement des communes aux mailles de l'IFM** · fichier `communes_mailles_ifm.csv` · script `scripts/extraire_communes_mailles_ifm.py`

Le producteur ne publie pas de CSV prêt à charger : le script filtre à la collecte ce dont le projet a besoin, fixe les unités et se relance à l'identique, depuis une source publique et sans demande particulière (journal D02).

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

## Chemin dans le pipeline

```
Admin Express (WFS IGN)
   │  script Python : scripts/extraire_communes_mailles_ifm.py
   ▼
data/incoming/communes_mailles_ifm.csv       ← jamais commité (data/ est ignoré par Git)
   │  ingestion CSV, source `communes_mailles_ifm` dans config/sources.yml (taux de rejet toléré : 0 %)
   ▼
raw.csv_records → barrière qualité → staging → intermediate → marts
```

## Relancer

Depuis la racine du dépôt :

```
python scripts/extraire_communes_mailles_ifm.py
```

Puis lancer le job `pipeline_complet` dans Dagster.

Les autres jeux produits par script : [communes_idf](fiche-communes-idf.md), [departements_france](fiche-departements-france.md), [surface_foret_communes_77](fiche-surface-foret-communes-77.md), [ifm_idf](fiche-ifm-idf.md).
