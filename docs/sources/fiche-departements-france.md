# Fiche source : departements_france

> Fiche rédigée le 08/12/2026 par Sandrine YAO, mise à jour le 10/12/2026. **Jeu produit par script** à partir de Admin Express ([fiche](fiche-admin-express.md)) : la fiche de la source d'origine décrit ce que publie le producteur ; celle-ci décrit le fichier que notre script en tire et ce qu'il devient dans le pipeline.

**Départements de France** · fichier `departements_france.csv` · script `scripts/extraire_departements_france.py`

Le producteur ne publie pas de CSV prêt à charger : le script filtre à la collecte ce dont le projet a besoin, fixe les unités et se relance à l'identique, depuis une source publique et sans demande particulière (journal D02).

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

## Chemin dans le pipeline

```
Admin Express (WFS IGN)
   │  script Python : scripts/extraire_departements_france.py
   ▼
data/incoming/departements_france.csv       ← jamais commité (data/ est ignoré par Git)
   │  ingestion CSV, source `departements_france` dans config/sources.yml (taux de rejet toléré : 0 %)
   ▼
raw.csv_records → barrière qualité → staging → intermediate → marts
```

## Relancer

Depuis la racine du dépôt :

```
python scripts/extraire_departements_france.py
```

Puis lancer le job `pipeline_complet` dans Dagster.

Les autres jeux produits par script : [communes_idf](fiche-communes-idf.md), [surface_foret_communes_77](fiche-surface-foret-communes-77.md), [communes_mailles_ifm](fiche-communes-mailles-ifm.md), [ifm_idf](fiche-ifm-idf.md).
