# Fiche source : communes_idf

> Fiche rédigée le 08/12/2026 par Sandrine YAO, mise à jour le 10/12/2026. **Jeu produit par script** à partir de Admin Express ([fiche](fiche-admin-express.md)) : la fiche de la source d'origine décrit ce que publie le producteur ; celle-ci décrit le fichier que notre script en tire et ce qu'il devient dans le pipeline.

**Communes d'Île-de-France** · fichier `communes_idf.csv` · script `scripts/extraire_communes_idf.py`

Le producteur ne publie pas de CSV prêt à charger : le script filtre à la collecte ce dont le projet a besoin, fixe les unités et se relance à l'identique, depuis une source publique et sans demande particulière (journal D02).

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

## Chemin dans le pipeline

```
Admin Express (WFS IGN)
   │  script Python : scripts/extraire_communes_idf.py
   ▼
data/incoming/communes_idf.csv       ← jamais commité (data/ est ignoré par Git)
   │  ingestion CSV, source `communes_idf` dans config/sources.yml (taux de rejet toléré : 0 %)
   ▼
raw.csv_records → barrière qualité → staging → intermediate → marts
```

## Relancer

Depuis la racine du dépôt :

```
python scripts/extraire_communes_idf.py
```

Puis lancer le job `pipeline_complet` dans Dagster.

Les autres jeux produits par script : [departements_france](fiche-departements-france.md), [surface_foret_communes_77](fiche-surface-foret-communes-77.md), [communes_mailles_ifm](fiche-communes-mailles-ifm.md), [ifm_idf](fiche-ifm-idf.md).
