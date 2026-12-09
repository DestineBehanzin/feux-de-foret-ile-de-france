# Feux de forêt en Île-de-France

Aide à la décision pour le **SDIS 77 (Seine-et-Marne)**, saison des feux 2027.

Le SDIS prépare la saison 2027 avec un budget qui ne permet pas de renforcer le dispositif partout et tout l'été. Il nous demande :

- **où** concentrer ses moyens humains et financiers contre les départs de feu ;
- **à partir de quel niveau** de l'indice Météo des forêts déclencher le dispositif renforcé (patrouilles, guet).

Pour y répondre, nous étudions les départs de feu et le comportement de l'indice de danger en Seine-et-Marne, dans les autres départements de la région et par rapport au reste de la France.

---

## L'équipe

| Rôle | Responsable de | Membre |
|---|---|---|
| Chef de projet | Dépôt, tickets, checkpoints, journal des décisions | Destiné BEHANZIN |
| Responsable sources | Inventaire, fiches d'identité, matrice questions × sources | Destiné BEHANZIN |
| Responsable qualité et conformité | Règles de qualité, tests, données personnelles | Sandrine YAO |
| Responsable pipeline et modèle | Chargement, consolidation, entrepôt | Audrey MOBOU |

---

## Les questions

| N° | Question | Décision qu'elle éclaire |
|---|---|---|
| Q1 | Où faut-il concentrer nos moyens pour lutter au mieux contre les départs de feu ? | Communes et périodes où renforcer prévention, surveillance et intervention |
| Q2 | À partir de quel niveau de la Météo des forêts devons-nous déclencher le dispositif renforcé ? | Seuil de déclenchement des patrouilles et du guet pour 2027 |
| Q3 | Le seuil actuel convient-il (alertes sans feu, feux partis par indice bas) ? | Garder, modifier ou compléter la règle de déclenchement |
| Q4 | Comment le 77 se situe-t-il par rapport au reste du territoire ? | Argumenter une demande de renforts ou de cofinancement |

---

## Les sources

Toutes les sources sont **publiques, gratuites et accessibles sans demande particulière**.

Période étudiée : **2020 à 2025**. Les sources **socle** sont chargées, nettoyées et servent à l'analyse ; les sources **bonus** sont chargées dans la base, sans être nettoyées ni analysées (décisions D26, D27).

| Source | Producteur | Ce qu'elle apporte | Statut |
|---|---|---|---|
| BDIFF | Ministère de l'Agriculture | Un feu par ligne : commune, date et heure d'alerte, surfaces, cause | Socle |
| IFM (Fire Weather Index) | Copernicus (EWDS) | Indice de danger météo par jour et par maille de 0,25° | Socle |
| Admin Express | IGN | Référentiel des communes et départements, population, rattachement de chaque commune à une maille IFM | Socle |
| Météo des forêts | Météo-France | Niveau de danger officiel publié chaque jour en saison | Bonus |
| Comptes des SDIS | OFGL | Dépenses des SDIS par exercice | Bonus |
| BD Forêt V2 | IGN | Surface de forêt par commune du 77 | Bonus |
| Jours fériés | Etalab | Calendrier des jours fériés | Bonus |
| Vacances scolaires | data.gouv.fr | Calendrier des vacances (zone C) | Bonus |

Fiches détaillées : [`docs/sources/`](docs/sources/) · inventaire : [`docs/sources/inventaire.md`](docs/sources/inventaire.md)

---

## Architecture

```text
Fichiers sources (data/incoming/)
        ↓
1. Chargement brut ............ raw.csv_records + audit (journal, rejets)
        ↓
2. Barrière de qualité ........ 26 règles, arrêt si une règle bloquante échoue
        ↓
3. Nettoyage (dbt staging) .... types, unités, tests
        ↓
4. Jointures (intermediate) ... feu → commune → maille → indice de danger du jour
        ↓
5. Tables d'analyse (marts) ... faits et dimensions lus par la restitution
        ↓
6. Restitution (Streamlit) .... une page par question + page qualité
```

Toutes les étapes sont enchaînées par **Dagster** (job `pipeline_complet`) et tournent dans **Docker**. Le détail technique (installation, tests, résultats attendus) est dans le README de la branche `DEV`.

| Étape | État | Réalisé par |
|---|---|---|
| Socle Docker (PostgreSQL, Dagster, dbt) | Fusionné dans `DEV` (PR #45) | Audrey MOBOU |
| Chargement brut BDIFF | Fusionné dans `DEV` (PR #30) | Audrey MOBOU |
| Chargement des sources et corrections de l'ingestion | Fusionné dans `DEV` (PR #145) | Sandrine YAO |
| Barrière de qualité (Q01 à Q21) | Fusionné dans `DEV` (PR #145) | Sandrine YAO |
| Nettoyage dbt staging | Fusionné dans `DEV` (PR #148) | Sandrine YAO |
| Orchestration en une seule commande | Fusionné dans `DEV` | Sandrine YAO |
| Validation de schéma (S01 à S05) | Fusionné dans `DEV` (PR #151) | Sandrine YAO |
| README technique | Fusionné dans `DEV` | Sandrine YAO |
| Scripts d'extraction des communes et de la surface de forêt | Fusionné dans `DEV` (PR #153) | Sandrine YAO |
| Jointures feux × indice de danger (intermediate) | Fusionné dans `DEV` (PR #157) | Sandrine YAO |
| Tables d'analyse (marts) | Fusionné dans `DEV` (PR #158) | Sandrine YAO |
| Restitution Streamlit : socle, page Q3, page Qualité | Fusionné dans `DEV` (PR #160, #164, #168) | Sandrine YAO |
| Restitution Streamlit : page Q2 | En revue (PR #175) | Audrey MOBOU |

---

## Le socle technique (Audrey MOBOU)

### Les services Docker

| Composant | Rôle |
|---|---|
| PostgreSQL 17 Alpine | Entrepôt : données brutes, audit, couches dbt |
| Dagster Webserver | Interface de supervision et de lancement (http://localhost:3000) |
| Dagster Daemon | Exécutions en arrière-plan |
| Image Python 3.13 | Code du pipeline, partagée par Dagster et dbt |
| dbt Core | Transformations `raw → staging → marts` |
| Docker Compose | Construction et connexion des services |

Toute la configuration (noms des conteneurs, ports, mots de passe) est lue dans le fichier `.env`, créé à partir de `.env.example` et **jamais versionné**. Les métadonnées de Dagster sont stockées dans PostgreSQL (`dagster_home/dagster.yaml`). Le projet dbt est initialisé avec ses couches et une macro qui place chaque couche dans son propre schéma (`dbt/macros/generate_schema_name.sql`).

### La chaîne d'ingestion CSV

| Élément | Fichier | Rôle |
|---|---|---|
| Catalogue des sources | `config/sources.yml` | Décrit chaque source : fichier, séparateur, encodages, colonnes obligatoires |
| Lecture en flux | `src/pipeline/connectors/csv_connector.py` | Lit le CSV ligne par ligne, avec plusieurs encodages possibles |
| Validation BDIFF | `src/pipeline/validators/bdiff_validator.py` | Contrôle les champs obligatoires de chaque feu |
| Persistance | `src/pipeline/repositories/csv_repository.py` | Écrit les lignes valides, les rejets et le journal |
| Asset Dagster | `src/pipeline/assets/csv_assets.py` | `ingest_csv_sources`, lancé et suivi dans Dagster |

Tables créées au démarrage de PostgreSQL (`sql/init/`) :

| Table | Contenu |
|---|---|
| `raw.csv_records` | Chaque ligne source, telle quelle, au format JSONB, avec son empreinte SHA-256 |
| `audit.load_log` | Un lot de chargement par ligne : source, fichier, statut, lignes lues, insérées, rejetées |
| `audit.rejected_records` | Chaque ligne refusée, avec son motif |

Principes :

- les données brutes sont conservées **sans modification** ; les transformations se font dans dbt ;
- une ligne déjà chargée n'est **jamais réinsérée** (empreinte de ligne unique) ;
- une copie de chaque fichier traité est **archivée** dans `data/archive/`.

---

## Démarrer le projet

Prérequis : Git, Docker Desktop (moteur Linux / WSL2), PowerShell.

```powershell
git clone https://github.com/DestineBehanzin/feux-de-foret-ile-de-france.git
Set-Location feux-de-foret-ile-de-france
git switch DEV
Copy-Item .\.env.example .\.env
docker compose up -d --build postgres dagster-webserver dagster-daemon
docker compose ps
```

Déposer les fichiers sources dans `data/incoming/` (noms exacts dans `config/sources.yml`), puis dans Dagster (http://localhost:3000) : **Catalog** → `ingest_csv_sources` → **Materialize**.

Lancer toute la chaîne en une commande :

```powershell
docker compose exec dagster-webserver dagster job execute -m pipeline.definitions -j pipeline_complet
```

Le mode d'emploi complet, avec les commandes et les résultats attendus à chaque étape, est dans le README technique de la branche `DEV`.

---

## Organisation du dépôt

| Branche | Contenu |
|---|---|
| `main` | Documentation : analyses, sources, spécification, KPI |
| `DEV` | Code du pipeline |

Une branche par sujet, une pull request par sujet, fusionnée après relecture. Les décisions sont consignées dans le journal des décisions.

```text
.
├── app/                      application Streamlit (restitution)
├── config/sources.yml        catalogue des sources
├── dagster_home/             configuration de Dagster
├── data/                     fichiers sources, archives, rejets (non versionnés)
├── dbt/                      transformations SQL (staging, intermediate, marts)
├── docs/                     analyses, fiches sources, qualité
├── kpi/                      dossier KPI (objectifs, fiches, calculs)
├── scripts/                  téléchargement et extraction des sources
├── sql/init/                 création des tables raw et audit
├── src/pipeline/             code Python du pipeline (assets Dagster)
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## Données et conformité

- Aucune source ne contient de donnée personnelle.
- Les colonnes inutiles de la BDIFF (décès, bâtiments détruits) ne sont pas reprises dans la couche nettoyée.
- Les feux sont publiés en agrégé ; la cause n'est publiée qu'au niveau du département.
- Les fichiers de données, le `.env` et les clés API ne sont jamais versionnés.
