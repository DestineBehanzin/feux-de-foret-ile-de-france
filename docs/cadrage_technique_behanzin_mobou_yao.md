# Cadrage technique · Feux de forêt en Île-de-France

Projet commandé par le SDIS 77 (Seine-et-Marne), saison des feux 2027.

## La question du client

La direction du SDIS 77 prépare la saison des feux 2027. Son budget ne lui permet pas de renforcer le dispositif sur tout le département pendant tout l'été. Elle pose deux questions :

1. **Où faut-il concentrer nos moyens, humains comme financiers, pour lutter au mieux contre les départs de feu ?**
2. **À partir de quel niveau de la Météo des forêts devons-nous déclencher le dispositif renforcé ?**

## Membres du projet

| Rôle | Membre |
|---|---|
| Chef de projet | Destiné BEHANZIN |
| Responsable sources | Destiné BEHANZIN |
| Responsable qualité et conformité | Sandrine YAO |
| Responsable pipeline et modèle | Audrey MOBOU |
| Accès au dépôt | Public |
| Lien du GitHub |https://github.com/DestineBehanzin/feux-de-foret-ile-de-france |

## Sources prévues

Les sources prioritaires sont la BDIFF, l'IFM et Admin Express (journal D26). Toutes les sources sont chargées, mais seules les sources prioritaires sont nettoyées et servent à l'analyse (D27). La période d'étude est 2016-2025 (D30).

| # | Priorité | Source | Producteur | Lien | Période | Champs utilisés |
|---|---|---|---|---|---|---|
| 1 | Prioritaire | BDIFF – Base de données sur les incendies de forêt (export « Incendies ») | Ministère de l'Agriculture / IGN | https://bdiff.agriculture.gouv.fr/ | 2016 à 2025 (période retenue, D30) ; pas de données 2026 | `Numéro`, `Année`, `Département`, `Code INSEE`, `Nom de la commune`, `Date de première alerte`, `Surface parcourue (m2)`, `Surface forêt (m2)`, `Nature`, `Précision des surfaces`, `Précision de la donnée` |
| 2 | Prioritaire | Indice Forêt Météo (IFM) – Fire danger indices historical data (`cems-fire-historical-v1`) | Copernicus Emergency Management Service (ECMWF) | https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1 | Disponible de 1940 à aujourd'hui, quotidien, grille de 0,25° ; on utilise 2016 à 2025 (D30) | Temps, latitude, longitude, `Fire weather index` ; en option `Fine fuel moisture code` (noms exacts à confirmer dans le fichier) |
| 3 | Bonus | Archives de la Météo des forêts | Météo-France | https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets | 3 juin 2024 au 5 octobre 2026, saisons seulement | `date`, `num_dep`, `niveau_j1`, `niveau_j2` |
| 4 | Bonus | BD Forêt V2 (couche formation végétale) | IGN | https://www.data.gouv.fr/datasets/bd-foret-r | 2006 à 2022 selon les départements | `code_tfv`, `tfv`, `tfv_g11`, `geom` (noms à vérifier dans les fichiers téléchargés) |
| 5 | Prioritaire | Admin Express (couche commune) | IGN | https://www.data.gouv.fr/datasets/admin-express/ | Éditions depuis 2017, mises à jour mensuelles | `code_insee`, `nom_officiel`, `code_insee_du_departement`, `population`, `date_du_recensement`, `geometrie` (noms à vérifier dans les fichiers téléchargés) |
| 6 | Bonus | Comptes des SDIS | OFGL | https://www.data.gouv.fr/datasets/comptes-des-sdis-2012-2025 | 2012 à 2025 | `Exercice`, `Code Département`, `Code Région`, `CBUDG`, `Agrégat`, `Montant`, `Montant en € par habitant`, `Population totale SDIS`, `Catégorie population du SDIS`, `Département rural` |
| 7a | Bonus | Jours fériés en France | data.gouv.fr (Etalab) | https://www.data.gouv.fr/datasets/jours-feries-en-france | 1950 à 2050 | `date`, `nom_jour_ferie` |
| 7b | Bonus | Vacances scolaires par zones | Antoine Augusti (d'après le calendrier officiel) | https://www.data.gouv.fr/datasets/5aeb1610c751df5402613fae | 1990 à 2030 | `date`, `vacances_zone_c`, `nom_vacances` |
| 8 | Bonus | Arrêtés préfectoraux du 77 | Préfecture de Seine-et-Marne | https://www.seine-et-marne.gouv.fr/Actualites/Incendies-points-de-situation-et-arretes-prefectoraux | 2024 à 2026 (à collecter) | Pas de fichier de données : table à construire à partir des arrêtés (`id_arrete`, `date_signature`, `date_debut`, `date_fin`, `perimetre`, `type_mesure`, `plage_horaire`, `url_source`) |
| 9 | Écartée (D06) | EFFIS – base des surfaces brûlées | Commission européenne (JRC) – Copernicus | https://forest-fire.emergency.copernicus.eu/applications/data-and-services | Mise à jour en temps réel ; feux d'environ 30 ha ou plus, hors feux uniquement agricoles | Surface brûlée en hectares, localisation (pays, province, commune), dates de début et de fin ; noms à confirmer au téléchargement (`firedate`, `area_ha`, `province`, `commune` d'après une réutilisation) |

Remarques utiles :

- La BDIFF s'arrête en 2025 : l'été 2026 est traité en étude de cas (D05). EFFIS est écartée : téléchargement indisponible (D06).
- Dans la Météo des forêts, `date` est la date de publication du bulletin et `niveau_j1` concerne le lendemain. Le format change en 2026 (séparateur `;`, `num_dep` sur 2 caractères).
- Le 77 dépend de l'académie de Créteil, donc de la zone C pour les vacances scolaires.
- Pour les comptes des SDIS, on garde `CBUDG` = `1` (budget principal). La BSPP (75, 92, 93, 94) et le BMPM n'y figurent pas.

## Stack technique

Architecture en couches : les fichiers CSV et les API arrivent dans `data/incoming/`, Python et Dagster les ingèrent dans PostgreSQL (schémas `raw` et `audit`), dbt les transforme (`staging`, `intermediate`, `marts`), puis les outils d'exploitation lisent uniquement le schéma `marts`.

| Usage | Outil | Détail |
|---|---|---|
| Langage | Python | Code de production dans `src/pipeline/` : connecteurs (lecture des CSV avec encodage et séparateur configurés ; pour une API, authentification, pagination, nouvelles tentatives), repositories (insertion par lots, idempotence, transactions, journal d'audit), ressources, utilitaires (hash SHA-256, validation) |
| Configuration | YAML (`config/sources.yml`) | Une source se déclare par configuration : type, chemin, séparateur, encodage, en-tête, taille des lots, activation, table brute cible. Les secrets passent par des variables d'environnement (`.env` hors Git, modèle `env-stack.example`) |
| Validation | Pydantic (ou dataclasses) | Modèles internes du pipeline : configuration d'une source, résultat d'ingestion, ligne normalisée, erreur de validation, statistiques d'un lot |
| Orchestration | Dagster | Assets (CSV, API, dbt), ressources, jobs, schedules et sensors ; webserver et daemon ; point d'entrée `definitions.py`, chargé via `workspace.yaml`, configuration locale dans `dagster_home/` |
| Base de données | PostgreSQL | `raw` : copie fidèle des données (table générique `raw.csv_records`, payload JSONB). `audit` : lots, erreurs et rejets. `staging`, `intermediate`, `marts` : couches produites par dbt. Scripts d'initialisation dans `sql/init/` |
| Transformation | dbt | `staging` : extraction des champs JSONB, renommage, typage, normalisation des valeurs nulles, un modèle par source. `intermediate` : jointures, déduplication, harmonisation des identifiants territoriaux, rattachement des incendies aux communes, rapprochement météo et événements. `marts` : dimensions, faits et indicateurs finaux, qui forment le contrat stable pour l'exploitation. Macros, seeds et snapshots selon les besoins |
| Tests | pytest, tests dbt | pytest : tests unitaires (sans PostgreSQL), d'intégration (insertion réelle, audit, idempotence, asset Dagster) et de bout en bout (du dépôt du CSV jusqu'aux `marts` et à l'archivage), avec des fixtures. dbt : tests standards (`not_null`, `unique`, `relationships`, `accepted_values`) et tests SQL singuliers |
| Conteneurisation | Docker, Docker Compose | Services PostgreSQL, webserver Dagster et daemon Dagster, avec volumes, réseau, vérifications de santé et variables d'environnement ; `Dockerfile` pour l'image Python |
| Dataviz | Streamlit | Choisi le 03/12 (journal D28) : en Python comme le pipeline, et plus facile à manier |
| Versionnement | Git, GitHub | `.gitignore` excluant notamment `.env`, les données réelles de `data/`, `dbt/target/` et `dbt/logs/` |

Pistes envisagées, non tranchées :

- API FastAPI pour exposer les données du schéma `marts` en JSON, avec filtrage par date, commune ou département.
- Notebooks Jupyter pour l'exploration ponctuelle, hors production.
