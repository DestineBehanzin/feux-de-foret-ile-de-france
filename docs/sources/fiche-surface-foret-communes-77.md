# Fiche source : surface_foret_communes_77

> Fiche rédigée le 08/12/2026 par Sandrine YAO, mise à jour le 10/12/2026. **Jeu produit par script** à partir de BD Forêt V2 ([fiche](fiche-bd-foret-v2.md)) et Admin Express ([fiche](fiche-admin-express.md)) : la fiche de la source d'origine décrit ce que publie le producteur ; celle-ci décrit le fichier que notre script en tire et ce qu'il devient dans le pipeline.

**Surface boisée des communes du 77** · fichier `surface_foret_par_commune_77.csv` · script `scripts/extraire_surface_foret_77.py`

Le producteur ne publie pas de CSV prêt à charger : le script filtre à la collecte ce dont le projet a besoin, fixe les unités et se relance à l'identique, depuis une source publique et sans demande particulière (journal D02).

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
| Contrôles | Contrôles de l'ingestion (colonnes, rejets) ; règles B12 (les 507 communes du 77) et B13 (forêt au plus égale à la surface de la commune), en « warn » (journal D42) |
| Utilisé pour | Nettoyé dans `stg_surface_foret_communes_77` (colonne renommée `surface_boisee_ha`, journal D42), puis joint à `int_commune` et `dim_commune` : surface boisée, taux de boisement, feux pour 1 000 ha boisés et rang des communes prioritaires (Q1) |

Attention : la colonne `surface_foret_ha` de la BDIFF (surface de forêt **brûlée** par un feu) n'a pas le même sens que `surface_foret_ha` de ce fichier (surface de forêt **présente** dans la commune). Le fichier garde le nom produit par le script ; le modèle de staging la renomme `surface_boisee_ha` (voir le [glossaire](../glossaire.md) : « Surface de forêt brûlée » et « Surface boisée »).

## Chemin dans le pipeline

```
BD Forêt V2 et Admin Express (WFS IGN)
   │  script Python : scripts/extraire_surface_foret_77.py
   ▼
data/incoming/surface_foret_par_commune_77.csv       ← jamais commité (data/ est ignoré par Git)
   │  ingestion CSV, source `surface_foret_communes_77` dans config/sources.yml (taux de rejet toléré : 0 %)
   ▼
raw.csv_records → barrière qualité → staging → intermediate → marts
```

## Relancer

Depuis la racine du dépôt :

```
python scripts/extraire_surface_foret_77.py
```

Puis lancer le job `pipeline_complet` dans Dagster.

Les autres jeux produits par script : [communes_idf](fiche-communes-idf.md), [departements_france](fiche-departements-france.md), [communes_mailles_ifm](fiche-communes-mailles-ifm.md), [ifm_idf](fiche-ifm-idf.md).
