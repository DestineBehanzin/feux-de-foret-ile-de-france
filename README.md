# Feux de forêt en Île-de-France

Aide à la décision pour le **SDIS 77 (Seine-et-Marne)**, saison des feux 2027.

**Application en ligne : [ouvrir le tableau de bord Streamlit](https://feux-de-foret-ile-de-france-tevubrmkauwzcvhzyyvhqd.streamlit.app/)**

Le SDIS prépare la saison 2027 avec un budget qui ne permet pas de renforcer le dispositif partout et tout l'été. Il nous demande :

- **où** concentrer ses moyens humains et financiers contre les départs de feu ;
- **à partir de quel niveau** de l'indice Météo des forêts déclencher le dispositif renforcé (patrouilles, guet).

Pour y répondre, nous étudions les départs de feu et le comportement de l'indice de danger en Seine-et-Marne, de 2020 à 2025.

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

La question Q4 (situer le 77 par rapport au reste du territoire) a été abandonnée par choix du groupe (journal des décisions, D45).

---

## Les sources

Toutes les sources sont **publiques, gratuites et accessibles sans demande particulière**.

Période étudiée : **2020 à 2025**. Les sources **socle** sont chargées, nettoyées et servent à l'analyse ; les sources **bonus** sont chargées, nettoyées dans `staging` et contrôlées par 13 règles « warn » ; les vacances, les jours fériés et la surface boisée servent de variables d'analyse (décision D42, qui complète D27).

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

## Données et conformité

- Aucune source ne contient de donnée personnelle.
- Les colonnes inutiles de la BDIFF (décès, bâtiments détruits) ne sont pas reprises dans la couche nettoyée.
- Les feux sont publiés en agrégé ; la cause n'est publiée qu'au niveau du département.
- Les fichiers de données, le `.env` et les clés API ne sont jamais versionnés.

---

## Le pipeline de données

Pipeline du projet « Feux de forêt en Île-de-France » (SDIS 77, saison 2027). Il charge des sources publiques dans PostgreSQL, contrôle leur qualité, les nettoie, les croise et les prépare pour l'analyse avec dbt, et enchaîne toutes ces étapes avec Dagster, dans Docker.

Le pipeline permet de :

- charger **12 fichiers sources** décrits dans `config/sources.yml` ;
- lire chaque CSV en flux (`.csv` ou `.csv.gz`), avec plusieurs encodages possibles ;
- **trouver automatiquement la ligne d'en-tête**, quel que soit le nombre de lignes de présentation avant elle ;
- valider chaque ligne et conserver les lignes rejetées avec leur motif ;
- **refuser un fichier entier** si trop de lignes sont invalides ;
- ne **jamais recharger** un fichier ou une ligne déjà présents ;
- journaliser chaque chargement et archiver une copie du fichier traité ;
- exécuter une **barrière de qualité** de 39 contrôles (26 règles sur les sources socle, 13 sur les sources bonus), qui arrête le pipeline si une règle bloquante échoue ;
- **nettoyer** les sources socle dans dbt (couche `staging`) et tester le résultat ;
- **croiser** les feux et l'indice de danger (couche `intermediate`) et préparer les tables d'analyse (couche `marts`) lues par la restitution ;
- lancer **toute la chaîne en une seule commande** ;
- présenter les résultats dans une **application Streamlit** (http://localhost:8501).

---

## Contributions

| Partie | Auteure | Pull request |
|---|---|---|
| Socle Docker : PostgreSQL, Dagster, dbt, image Python 3.13 | Audrey MOBOU | #45 |
| Chaîne d'ingestion CSV BDIFF : catalogue, lecture en flux, validateur BDIFF, tables `raw` et `audit`, archivage, asset Dagster | Audrey MOBOU | #30 |
| Corrections de l'ingestion : détection de l'en-tête, taux de rejet, empreinte des fichiers, une transaction par fichier, fichier absent ignoré, `.csv.gz` | Sandrine YAO | #145 |
| 10 sources supplémentaires, validateur générique, scripts IFM et départements | Sandrine YAO | #145 |
| Barrière de qualité (Q01 à Q21) | Sandrine YAO | #145 |
| Nettoyage dbt `staging` et ses tests | Sandrine YAO | #148 |
| Orchestration en une seule commande (`pipeline_complet`) | Sandrine YAO | orchestration |
| Validation de schéma (S01 à S05) | Sandrine YAO | #151 |
| Scripts d'extraction des communes et de la surface de forêt | Sandrine YAO | #153 |
| Jointures feux × IFM × communes (`intermediate`) | Sandrine YAO | #157 |
| Tables d'analyse (`marts`) | Sandrine YAO | #158 |
| Socle de la restitution Streamlit (service Docker, connexion, accueil) | Sandrine YAO | #160 |

---

## Architecture

```text
data/incoming/  (12 fichiers sources)
      ↓
config/sources.yml  (catalogue : fichier, séparateur, en-tête, colonnes obligatoires, taux de rejet)
      ↓
Dagster : ingest_csv_sources
      ├── lignes valides   → raw.csv_records
      ├── lignes invalides → audit.rejected_records
      └── journal du lot   → audit.load_log  (+ copie dans data/archive/)
      ↓
Dagster : rapport_qualite  (39 contrôles S01-S05, Q01-Q21, B01-B13 → audit.quality_results)
      ↓  arrêt si une règle « block » échoue
Dagster : modeles_dbt  (dbt build)
      ↓
staging : stg_bdiff_incendies, stg_ifm, stg_communes, stg_departements, stg_communes_mailles_ifm
      ↓
intermediate : int_feux_ifm, int_danger_jour_departement, int_commune
      ↓
marts : fait_feux, fait_danger_jour, dim_commune, dim_departement  (49 tests dbt en tout)
      ↓
restitution Streamlit
```

Le job `pipeline_complet` enchaîne les trois assets ; chacun ne démarre que si le précédent a réussi.

## Composants du stack

| Composant | Rôle |
|---|---|
| PostgreSQL 17 Alpine | Entrepôt : données brutes, audit, couches dbt |
| Dagster Webserver | Supervision et lancement (http://localhost:3000) |
| Dagster Daemon | Exécutions en arrière-plan |
| Python 3.13 | Lecture, validation et persistance des CSV |
| dbt Core 1.11 et dagster-dbt | Transformations `raw → staging`, pilotées par Dagster |
| Streamlit 1.68 | Restitution : une page par question (http://localhost:8501) |
| Docker Compose | Construction et connexion des services |

---

## Arborescence principale

```text
.
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── workspace.yaml
├── app/                             application Streamlit
│   ├── Accueil.py                   page d'accueil
│   ├── db.py                        connexion partagée à l'entrepôt
│   └── pages/                       une page par question (Q1 à Q3) et qualité
├── config/
│   └── sources.yml                  catalogue des 12 sources
├── dagster_home/
│   └── dagster.yaml
├── data/                            non versionné
│   ├── incoming/                    fichiers à charger
│   ├── archive/                     copies des fichiers chargés
│   └── rejected/
├── dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   ├── macros/
│   │   ├── classe_danger_effis.sql  classes de danger de l'IFM (EFFIS)
│   │   └── generate_schema_name.sql
│   ├── models/
│   │   ├── staging/                 5 modèles, sources et tests génériques
│   │   ├── intermediate/            3 tables de jointure
│   │   └── marts/                   4 tables d'analyse
│   └── tests/                       7 tests personnalisés
├── docs/qualite/regles-qualite.md   détail des règles de qualité
├── scripts/
│   ├── extraire_communes_idf.py
│   ├── extraire_communes_mailles_ifm.py
│   ├── extraire_departements_france.py
│   ├── extraire_surface_foret_77.py
│   └── ifm/
│       ├── telecharger_ifm.py
│       └── convertir_ifm.py
├── sql/init/
│   ├── 010_raw_csv_records.sql
│   ├── 020_audit_load_log.sql
│   ├── 030_audit_rejected_records.sql
│   ├── 040_audit_file_hash.sql
│   └── 050_audit_quality_results.sql
└── src/pipeline/
    ├── definitions.py               assets, ressource dbt, job pipeline_complet
    ├── assets/
    │   ├── csv_assets.py            ingest_csv_sources
    │   ├── quality_assets.py        rapport_qualite
    │   └── dbt_assets.py            modeles_dbt
    ├── config/source_loader.py
    ├── connectors/csv_connector.py
    ├── quality/
    │   ├── regles_schema.sql        S01 à S05
    │   └── regles_qualite.sql       Q01 à Q21
    ├── repositories/csv_repository.py
    └── validators/
        ├── bdiff_validator.py
        └── generic_validator.py
```

---

## Les sources et leur contrat

| Source (`name`) | Fichier dans `data/incoming/` | Séparateur | En-tête commençant par | Validation | Rejet toléré |
|---|---|---|---|---|---|
| `bdiff_incendies` | `Incendies.csv` | `;` | `Année` | Validateur BDIFF, 24 colonnes | 5 % |
| `ifm_idf` | `ifm_idf.csv` | `,` | `date` | `date`, `latitude`, `longitude`, `fwi` | 0 |
| `communes_idf` | `communes_idf.csv` | `,` | `code_insee` | `code_insee`, `code_insee_du_departement`, `population` | 0 |
| `departements_france` | `departements_france.csv` | `,` | `code_departement` | `code_departement`, `nom_departement`, `population` | 0 |
| `communes_mailles_ifm` | `communes_mailles_ifm.csv` | `,` | `code_insee` | `code_insee`, `latitude_maille`, `longitude_maille` | 0 |
| `surface_foret_communes_77` | `surface_foret_par_commune_77.csv` | `,` | `code_insee` | `code_insee`, `surface_foret_ha` | 0 |
| `meteo_des_forets_2024` à `_2026` | `mdf_2024.csv.gz`, `mdf_2025.csv.gz`, `mdf_2026.csv.gz` | `,` (2024-2025), `;` (2026) | `date` | Colonnes obligatoires par nom | 0 |
| `comptes_sdis_ofgl` | `ofgl-base-sdis.csv` | `;` | `Exercice` | Colonnes obligatoires par nom | 0 |
| `jours_feries` | `jours_feries_metropole.csv` | `,` | `date` | Colonnes obligatoires par nom | 0 |
| `vacances_scolaires` | `vacances_scolaires.csv` | `,` | `date` | Colonnes obligatoires par nom | 0 |

Le détail exact de chaque source (encodage, nombre de colonnes, colonnes obligatoires) est dans `config/sources.yml`, qui fait foi.

### Où trouver les fichiers

| Fichier | Provenance |
|---|---|
| `Incendies.csv` | Export manuel sur https://bdiff.agriculture.gouv.fr (France entière, 2020-2025) |
| `ifm_idf.csv` | `scripts/ifm/telecharger_ifm.py` puis `scripts/ifm/convertir_ifm.py` (section 4) |
| `departements_france.csv` | `scripts/extraire_departements_france.py` |
| `communes_idf.csv` | `scripts/extraire_communes_idf.py` |
| `communes_mailles_ifm.csv` | `scripts/extraire_communes_mailles_ifm.py` (maille IFM qui contient le centre de chaque commune) |
| `surface_foret_par_commune_77.csv` | `scripts/extraire_surface_foret_77.py` (BD Forêt V2 : formations forestières, codes F ; landes exclues) |
| `mdf_*.csv.gz` | https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets |
| `ofgl-base-sdis.csv` | https://data.ofgl.fr (jeu `ofgl-base-sdis`, export CSV) |
| `jours_feries_metropole.csv` | https://etalab.github.io/jours-feries-france-data/csv/jours_feries_metropole.csv |
| `vacances_scolaires.csv` | https://raw.githubusercontent.com/AntoineAugusti/vacances-scolaires/master/data.csv |

### BDIFF : le contrat CSV

| Propriété | Valeur |
|---|---|
| Séparateur | `;` |
| Encodage principal | `utf-8-sig` |
| Encodages de secours | `utf-8`, `cp1252`, `latin-1` |
| Ligne d'en-tête | **détectée automatiquement** : première ligne commençant par `Année` (`header_row` ne sert qu'en secours) |
| Nombre de colonnes | 24 |
| Clé d'un feu | (`Année`, `Département`, `Numéro`) |

L'export BDIFF commence par des lignes de présentation (« Nombre d'incendies suivant les critères de sélection… »). Leur nombre varie selon l'export (2 ou 3) : c'est pourquoi l'en-tête est cherché, et non fixé.

Champs obligatoires (règle R1), positions `[1, 2, 3, 4, 6]` : année, numéro, département, code INSEE, date de première alerte. Le nom de la commune n'est pas obligatoire : il se retrouve avec Admin Express.

Le validateur BDIFF contrôle aussi :

- une année comprise entre 1900 et 2100 ;
- le format du département et du code INSEE ;
- le format de la date de première alerte (`2025-01-01 01:08:00`, `2025-01-01 01:08`, `01/01/2025 01:08:00`, `01/01/2025 01:08`) ;
- les surfaces numériques, positives ou nulles ;
- la nature de l'incendie lorsqu'elle est renseignée ;
- la présence des 24 colonnes.

Les autres sources passent par le validateur générique (`generic_validator.py`) : nombre de colonnes attendu, et colonnes obligatoires présentes et non vides, **par nom**.

---

## 1. Prérequis

- Git
- Docker Desktop avec le moteur Linux / WSL2
- PowerShell

```powershell
docker --version
docker compose version
docker info
```

---

## 2. Récupérer le projet

```powershell
git clone https://github.com/DestineBehanzin/feux-de-foret-ile-de-france.git
Set-Location feux-de-foret-ile-de-france
git switch DEV
```

---

## 3. Configuration locale

```powershell
Copy-Item .\.env.example .\.env
notepad .\.env
git check-ignore -v .env
```

`git check-ignore` doit afficher une ligne : le `.env` n'est jamais versionné.

Variables CSV attendues :

```env
CSV_SOURCES_CONFIG=/app/config/sources.yml
CSV_INCOMING_DIR=/app/data/incoming
CSV_ARCHIVE_DIR=/app/data/archive
CSV_REJECTED_DIR=/app/data/rejected
CSV_DEFAULT_BATCH_SIZE=1000
```

`EWDS_API_URL` et `EWDS_API_KEY` ne servent qu'à télécharger l'IFM (section 4). Chacun crée **son propre compte gratuit** : une clé API ne se partage pas.

`/app` est le répertoire interne des conteneurs :

| Dossier du projet | Chemin dans Dagster |
|---|---|
| `./config` | `/app/config` |
| `./data/incoming` | `/app/data/incoming` |
| `./data/archive` | `/app/data/archive` |
| `./data/rejected` | `/app/data/rejected` |
| `./src` | `/app/src` |
| `./dbt` | `/app/dbt` |

---

## 4. Télécharger l'IFM (facultatif)

À faire seulement pour retélécharger l'indice soi-même (compte gratuit sur https://ewds.climate.copernicus.eu, clé dans le `.env`) :

```powershell
python scripts/ifm/telecharger_ifm.py
python scripts/ifm/convertir_ifm.py
```

- `telecharger_ifm.py` demande le jeu `cems-fire-historical-v1` sur l'emprise de l'Île-de-France. Si la file d'attente du service est pleine, il patiente et réessaie ; si la clé est refusée (401), il s'arrête tout de suite.
- `convertir_ifm.py` transforme le NetCDF en `data/incoming/ifm_idf.csv` (`date`, `latitude`, `longitude`, `fwi`).

Attendu : 168 784 lignes = 2 192 jours (2020-2025) × 77 mailles.

---

## 5. Déposer les fichiers sources

Placer les 12 fichiers dans `data/incoming/` avec les noms exacts du tableau des sources.

```powershell
Get-ChildItem .\data\incoming | Select-Object Name, Length
```

Un fichier absent n'empêche pas les autres de se charger : la source est simplement ignorée.

---

## 6. Construire et démarrer le stack

```powershell
docker compose config --quiet
docker compose up -d --build postgres dagster-webserver dagster-daemon streamlit
docker compose ps
```

États attendus : PostgreSQL `healthy`, Dagster Webserver `healthy`, Dagster Daemon `Up`, Streamlit `Up`.

```text
Dagster : http://localhost:3000
Streamlit : http://localhost:8501
PostgreSQL depuis Windows : localhost:5433
PostgreSQL entre conteneurs : postgres:5432
```

---

## 7. Initialiser PostgreSQL

Les scripts de `sql/init/` sont exécutés automatiquement à la création d'un volume PostgreSQL vide. Sur un volume existant, les exécuter dans l'ordre :

```powershell
Get-ChildItem .\sql\init\*.sql | Sort-Object Name | ForEach-Object { Get-Content $_ | docker compose exec -T postgres psql -U pipeline -d warehouse }
```

```powershell
docker compose exec postgres psql -U pipeline -d warehouse -c "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema IN ('raw','audit') ORDER BY 1, 2;"
```

Tables attendues :

| Table | Contenu |
|---|---|
| `raw.csv_records` | Chaque ligne source telle quelle (`payload` JSONB), avec son empreinte SHA-256 |
| `audit.load_log` | Un chargement par ligne : source, fichier, empreinte du fichier, statut, lignes lues, insérées, rejetées |
| `audit.rejected_records` | Chaque ligne refusée, avec son motif |
| `audit.quality_results` | Résultat de chaque règle de qualité, à chaque exécution |

---

## 8. Lancer tout le pipeline en une seule commande

```powershell
docker compose exec dagster-webserver dagster job execute -m pipeline.definitions -j pipeline_complet
```

Le job enchaîne :

1. `ingest_csv_sources` : chargement des fichiers de `data/incoming` dans `raw.csv_records` ;
2. `rapport_qualite` : 39 contrôles de qualité (S01-S05, Q01-Q21, B01-B13) ; une règle « block » en échec arrête le pipeline ;
3. `modeles_dbt` : modèles `staging`, `intermediate` et `marts`, et leurs tests (`dbt build`).

Attendu : `RUN_SUCCESS`. On peut aussi le lancer depuis l'interface : **Jobs** → `pipeline_complet` → **Launchpad** → **Launch run**, ou matérialiser un seul asset depuis **Catalog**.

---

## 9. Vérifier l'ingestion

### Journal d'audit

```powershell
docker compose exec postgres psql -U pipeline -d warehouse -c "SELECT source_name, status, rows_read, rows_inserted, rows_rejected, error_message FROM audit.load_log ORDER BY source_name;"
```

Attendu avec les fichiers de l'équipe : **12 lignes, toutes en `SUCCESS`**.

| Source | Lignes chargées |
|---|---|
| `bdiff_incendies` | 16 356 |
| `ifm_idf` | 168 784 |
| `communes_idf` | 1 266 |
| `departements_france` | 101 |
| `communes_mailles_ifm` | 1 266 |
| `surface_foret_communes_77` | 507 |
| `meteo_des_forets_2024` | 11 520 |
| `meteo_des_forets_2025` | 11 520 |
| `meteo_des_forets_2026` | 12 576 |
| `comptes_sdis_ofgl` | 84 420 |
| `jours_feries` | 286 |
| `vacances_scolaires` | 14 245 |

### Lignes rejetées

```powershell
docker compose exec postgres psql -U pipeline -d warehouse -c "SELECT source_name, source_row_number, reason FROM audit.rejected_records ORDER BY rejected_at DESC LIMIT 20;"
```

### Archivage

```powershell
Get-ChildItem .\data\archive
```

### Règles de chargement

| Situation | Comportement |
|---|---|
| Fichier absent | Source ignorée, les autres se chargent |
| Fichier déjà chargé (même empreinte SHA-256) | Fichier ignoré, rien n'est rechargé |
| Ligne invalide | Rangée dans `audit.rejected_records`, le fichier continue |
| Taux de rejet au-delà de `max_reject_rate` | Fichier refusé (`FAILED`), retour arrière : aucune ligne gardée |
| Erreur pendant le chargement | Une transaction par fichier : tout ou rien |

---

## 10. Idempotence

Relancer la section 8, puis :

```powershell
docker compose exec postgres psql -U pipeline -d warehouse -c "SELECT source_name, count(*) FROM raw.csv_records GROUP BY 1 ORDER BY 1;"
```

Attendu : **les mêmes nombres** qu'à la section 9. Deux protections :

- **par fichier** : l'empreinte SHA-256 du fichier est enregistrée dans `audit.load_log.file_hash` ; un fichier déjà chargé n'est pas relu ;
- **par ligne** : la contrainte unique `source_name + source_file + row_hash` empêche d'insérer deux fois la même ligne.

---

## 11. Barrière de qualité

L'asset `rapport_qualite` exécute `src/pipeline/quality/regles_schema.sql` (S01 à S05), puis `regles_qualite.sql` (Q01 à Q21), puis `regles_bonus.sql` (B01 à B13), soit 39 contrôles. Chaque résultat est enregistré dans `audit.quality_results`, et le rapport est affiché dans Dagster (**Catalog** → `rapport_qualite` → métadonnée **rapport**).

| Règles | Vérifient | Sévérité |
|---|---|---|
| S01 à S04 | Chaque ligne de BDIFF, IFM, communes et départements contient les colonnes dont dbt a besoin | block |
| S05 | Le nombre de colonnes n'a pas changé (BDIFF 24, IFM 4, communes 7, départements 6) | warn |
| Q01 à Q10 | BDIFF : champs remplis, pas de doublon, année cohérente, surfaces, causes, période | block / warn |
| Q11 à Q16 | Admin Express : unicité, format des codes, 507 communes du 77, 8 départements d'IDF | block / warn |
| Q17 à Q21 | IFM : unicité, aucun jour manquant, 77 mailles chaque jour, indice positif, période | block / warn |
| B01 à B04 | Météo des forêts : colonnes utilisées, un bulletin par jour et par département, niveau de 1 à 4, le 77 chaque jour | warn |
| B05 à B08 | Vacances scolaires : une ligne par jour, tous les jours de 2020 à 2025, zone C renseignée, calendrier du printemps 2021 | warn |
| B09 | Jours fériés : 11 jours fériés en métropole chaque année de 2020 à 2025 | warn |
| B10 et B11 | Comptes des SDIS : unicité, budget principal du SDIS 77 pour chaque exercice 2020-2025 | warn |
| B12 et B13 | Surface boisée : les 507 communes du 77, forêt jamais plus grande que la commune | warn |

- **block** en échec : le run échoue et dbt n'est pas lancé ;
- **warn** en échec : alerte dans le journal, le pipeline continue ;
- **NON EXÉCUTABLE** : la source n'est pas chargée.

Les règles bonus sont toutes « warn » : une source bonus n'arrête jamais le chargement des sources socle. Un défaut connu est corrigé dans le modèle `staging`, et la règle continue de le signaler à chaque chargement.

Résultat de la dernière exécution :

```powershell
"select regle, severite, mesure, resultat from audit.quality_results where run_id = (select run_id from audit.quality_results order by executed_at desc limit 1) order by regle;" | docker compose exec -T postgres psql -U pipeline -d warehouse
```

Attendu : **39 lignes, toutes `OK` sauf B08** en `ÉCHEC` (warn) : c'est l'erreur de la source sur les vacances du printemps 2021, corrigée dans `stg_vacances_scolaires` (BO n° 14 du 8 avril 2021, décision D42). Détail des règles socle, seuils et justifications : [`docs/qualite/regles-qualite.md`](docs/qualite/regles-qualite.md) ; règles bonus : `src/pipeline/quality/regles_bonus.sql`.

### Contre-épreuve : une erreur arrête le pipeline

Simuler une colonne `Code INSEE` renommée sur 3 feux (sauvegarde avant, restauration après) :

```powershell
@'
create table public.sauvegarde_contre_epreuve as
  select * from raw.csv_records where source_name like 'bdiff%' order by ingestion_id limit 3;
update raw.csv_records r
   set payload = (r.payload - 'Code INSEE') || jsonb_build_object('Code commune', r.payload->>'Code INSEE')
  from public.sauvegarde_contre_epreuve s
 where r.ingestion_id = s.ingestion_id;
'@ | docker compose exec -T postgres psql -U pipeline -d warehouse

docker compose exec dagster-webserver dagster job execute -m pipeline.definitions -j pipeline_complet 2>&1 | Select-String "RUN_SUCCESS|RUN_FAILURE|Failure:"
```

Attendu : `RUN_FAILURE`, `Failure: Barrière de qualité : S01 (BDIFF, mesure 3, seuil = 0)`, et `modeles_dbt` non lancé.

Restaurer, puis relancer la section 8 (attendu : `RUN_SUCCESS`, avec les mêmes résultats qu'avant la contre-épreuve) :

```powershell
@'
update raw.csv_records r set payload = s.payload
  from public.sauvegarde_contre_epreuve s
 where r.ingestion_id = s.ingestion_id;
drop table public.sauvegarde_contre_epreuve;
'@ | docker compose exec -T postgres psql -U pipeline -d warehouse
```

---

## 12. Transformations dbt : nettoyage, jointures, tables d'analyse

dbt est lancé par `pipeline_complet`. Pour le lancer seul :

```powershell
docker compose exec -w /app/dbt dagster-webserver dbt build --profiles-dir . --profile forest_fire_warehouse
```

Attendu : `PASS=61 WARN=0 ERROR=0` (12 modèles + 49 tests).

### Couche `staging` : une source nettoyée par modèle

| Modèle (schéma `staging`) | Contenu | Attendu |
|---|---|---|
| `stg_bdiff_incendies` | Un feu par ligne : `id_feu`, `date_alerte`, `heure_alerte`, `mois_alerte`, surfaces en hectares ; colonnes décès et bâtiments écartées (conformité) | 16 356 feux, dont 209 dans le 77 |
| `stg_ifm` | Une maille × un jour : `jour`, `latitude`, `longitude`, `ifm` | 168 784 lignes |
| `stg_communes` | Une commune par ligne | 1 266 communes, dont 507 dans le 77 |
| `stg_departements` | Un département par ligne, avec `est_ile_de_france` | 101 départements, dont 8 en IDF |
| `stg_communes_mailles_ifm` | Une commune et la maille IFM qui contient son centre | 1 266 communes, 34 mailles |
| `stg_meteo_des_forets` | Un bulletin par jour et par département (bonus) | 35 616 lignes (2024-2026) |
| `stg_vacances_scolaires` | Un jour par ligne, vacances zone C, printemps 2021 corrigé, confinements et sorties limitées à 10 km (bonus) | 14 245 jours |
| `stg_jours_feries` | Un jour férié par ligne (bonus) | 285 jours |
| `stg_comptes_sdis` | Une ligne par exercice, budget et agrégat des comptes des SDIS (bonus) | 84 420 lignes |
| `stg_surface_foret_communes_77` | Surface de la commune, surface boisée et taux de boisement (bonus) | 507 communes |

Tests personnalisés (`dbt/tests/`) : année cohérente avec la date d'alerte, surface forêt ≤ surface parcourue (avertissement), 507 communes du 77, aucun jour manquant dans l'IFM, 77 mailles chaque jour, aucune jointure qui perd ou duplique un feu.

### Couche `intermediate` : les jointures

Les feux sont rattachés à une **commune**, l'IFM à une **maille** de 0,25° (environ 28 km × 18 km). La correspondance commune → maille permet de relier chaque feu à l'indice de danger de son jour : **feu → commune (`code_insee`) → maille → IFM du jour de l'alerte**.

| Table (schéma `intermediate`) | Grain | Contenu | Attendu |
|---|---|---|---|
| `int_feux_ifm` | un feu d'Île-de-France | Feu avec l'IFM de son jour et de sa maille | 249 feux, tous avec leur IFM |
| `int_danger_jour_departement` | un département × un jour | **IFM maximum** des mailles du département (choix de méthode : le dispositif se déclenche dès qu'une zone est à risque), IFM moyen, feux du jour | 8 départements × 2 192 jours ; le 77 couvre 17 mailles |
| `int_commune` | une commune | Feux de la période, population, superficie, maille | 1 266 communes |

### Couche `marts` : les tables d'analyse lues par Streamlit

| Table (schéma `marts`) | Grain | Contenu | Question |
|---|---|---|---|
| `fait_feux` | un feu | IFM du jour, **classe de danger**, jour de la semaine | Q1, Q2 |
| `fait_danger_jour` | un département × un jour | IFM maximum, **classe de danger**, `jour_avec_feu`, année, mois | Q2, Q3 |
| `dim_commune` | une commune d'Île-de-France | Feux pour 10 000 habitants, feux pour 1 000 ha | Q1 |
| `dim_departement` | un département de France | Feux pour 100 000 habitants, feux pour 1 000 km² | — |

Les classes de danger suivent la classification de l'EFFIS, utilisée par Copernicus (macro `dbt/macros/classe_danger_effis.sql`) : très faible < 5,2 ; faible 5,2-11,2 ; modéré 11,2-21,3 ; élevé 21,3-38 ; très élevé 38-50 ; extrême ≥ 50.

Vérification :

```powershell
@'
select classe_danger, count(*) as jours, sum(nb_feux) as feux
from marts.fait_danger_jour where code_departement = '77'
group by classe_danger order by classe_danger;
'@ | docker exec -i pipeline_postgres sh -c 'psql -U $POSTGRES_USER -d $POSTGRES_DB'
```

Attendu : 6 classes, 2 192 jours et 209 feux au total.

Les sources dbt déclarent `rapport_qualite` comme prérequis (`meta.dagster.asset_key` dans `_sources.yml`) : c'est ce qui place la barrière de qualité avant dbt dans Dagster.

---

## 13. Restitution Streamlit

L'application lit les tables `marts` et présente une page par question. Elle tourne dans le service Docker `streamlit`, construit à partir de la même image que Dagster.

```powershell
docker compose up -d --build streamlit
docker compose ps streamlit
docker logs pipeline_streamlit --tail 10
```

Attendu : `pipeline_streamlit` à l'état `Up`, puis l'application sur **http://localhost:8501**.

Une version en ligne est déployée sur Streamlit Community Cloud : **https://feux-de-foret-ile-de-france-tevubrmkauwzcvhzyyvhqd.streamlit.app/**

| Fichier | Rôle |
|---|---|
| `app/Accueil.py` | Les 3 questions, chiffres clés (feux en Île-de-France et dans le 77, surface parcourue), état des sources et de la qualité |
| `app/db.py` | Connexion partagée à l'entrepôt : `requete(sql, **paramètres)`, résultats gardés en cache 5 minutes, paramètres passés séparément du SQL |
| `app/pages/` | Une page par question (Q1 à Q3), une page de synthèse des recommandations et une page qualité ; chaque membre écrit la sienne (D29) |

Le dossier `app/` est monté en lecture seule dans le conteneur : une page modifiée apparaît en rafraîchissant le navigateur, sans relancer le service.

### Ajouter une page

Créer `app/pages/<numéro>_<Titre>.py` ; le numéro fixe l'ordre dans le menu :

```python
import streamlit as st

from db import requete

st.set_page_config(page_title="Q1 · Où concentrer les moyens", layout="wide")
st.title("Q1 · Où concentrer nos moyens ?")
feux = requete(
    "SELECT * FROM marts.fait_feux WHERE code_departement = :departement",
    departement="77",
)
st.dataframe(feux)
```

Tables disponibles : `marts.fait_feux`, `marts.fait_danger_jour`, `marts.dim_commune`, `marts.dim_departement` (section 12). Chacun ne modifie que sa propre page ; les fichiers communs (`Accueil.py`, `db.py`, `requirements.txt`, `docker-compose.yml`) passent par une seule personne, pour éviter les conflits.

---

## 14. Sécurité et versionnement

Ne pas versionner :

- `.env` et toute clé API ;
- `.venv/` et les caches Python ;
- les journaux et fichiers d'exécution Dagster (`dagster_home/` sauf `dagster.yaml`) ;
- les fichiers de `data/incoming`, `data/archive` et `data/rejected` ;
- `dbt/target`, `dbt/logs`, `dbt/dbt_packages` et `dbt/.user.yml`.

```powershell
git status --short
git check-ignore -v .env
git check-ignore -v .\data\incoming\Incendies.csv
```

---

## 15. Arrêter le stack

Conserver les données PostgreSQL :

```powershell
docker compose down
```

La commande suivante supprime aussi le volume PostgreSQL ; à n'utiliser que volontairement :

```powershell
docker compose down -v
```

---

## 16. En cas de problème

| Symptôme | Cause probable | Solution |
|---|---|---|
| Une source absente de `audit.load_log` | Fichier absent ou mal nommé dans `data/incoming/` | Vérifier le nom exact dans `config/sources.yml` |
| Une source en `FAILED` | Trop de lignes invalides | Lire `error_message` dans `audit.load_log` et `audit.rejected_records` |
| `rapport_qualite` en échec | Une règle bloquante a échoué | Lire le rapport dans Dagster : règle, mesure et seuil |
| Asset « sans définition » dans Dagster | Code modifié pendant que Dagster tournait | **Deployment** → **Reload definitions** |
| `Could not find profile named 'tools'` | `DBT_PROFILE` du `.env` sert aussi au profil Docker Compose | Ajouter `--profile forest_fire_warehouse` à la commande dbt |
| `syntax error at or near "﻿"` dans dbt | Fichier SQL enregistré avec un BOM par PowerShell | Réenregistrer le fichier en UTF-8 sans BOM |
| Croix rouge dans VS Code après une commande `docker exec … 2>&1` | Dagster écrit ses journaux sur le canal d'erreur | Sans conséquence : vérifier `RUN_SUCCESS` ou `$LASTEXITCODE` (0 = succès) |
| Page Streamlit vide ou erreur de connexion | Le conteneur `pipeline_streamlit` n'est pas démarré ou les `marts` n'existent pas encore | `docker compose up -d streamlit`, puis lancer `pipeline_complet` |
| Requête psql vide sous PowerShell 5.1 | Guillemets doubles imbriqués supprimés par PowerShell | Envoyer la requête par le tuyau : `"select …" \| docker compose exec -T postgres psql …` |

---

## 17. Prochaines étapes

- pages Streamlit : Q1 (Destiné BEHANZIN), Q2 (Audrey MOBOU), Q3 et qualité (Sandrine YAO) ; Q4 abandonnée (D45) ; thème et palette de couleurs communs ;
- consigner au journal le choix de méthode « IFM d'un département = maximum de ses mailles » ;
- renommer la variable `DBT_PROFILE` du `.env` (profil Docker Compose), qui entre en conflit avec dbt ;
- utiliser réellement `batch_size` pour les insertions, ou le retirer ;
- définir l'usage de `CSV_REJECTED_DIR` ou retirer cette variable tant qu'elle n'est pas utilisée.
