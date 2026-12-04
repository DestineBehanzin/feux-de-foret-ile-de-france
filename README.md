# Pipeline de données sur les incendies de forêt

## Branche `feature/ingestion-csv`

Cette branche ajoute au socle Docker une chaîne d'ingestion CSV opérationnelle pour les données historiques BDIFF sur les incendies de forêt.

La **source de référence retenue pour le projet** est l'export historique couvrant la période **2016-2025**, enregistré localement sous le nom `Incendies.csv`.

Le pipeline permet de :

- charger la configuration depuis `config/sources.yml` ;
- lire le CSV en flux avec un séparateur et plusieurs encodages possibles ;
- ignorer les trois lignes de métadonnées précédant l'en-tête ;
- récupérer les données à partir des noms de colonnes présents dans le fichier ;
- appliquer les contrôles de qualité BDIFF ;
- insérer les lignes valides dans PostgreSQL ;
- conserver les lignes rejetées et leur motif ;
- journaliser chaque chargement ;
- éviter la réinsertion des lignes déjà présentes ;
- piloter et superviser l'exécution dans Dagster ;
- archiver une copie du fichier traité.

> L'ingestion des interventions annuelles par API est développée dans un milestone et une branche séparés. Elle n'entre pas dans le périmètre de cette branche CSV.

---

## Source de référence et contrat CSV

Le fichier retenu est :

```text
data/incoming/Incendies.csv
```

Caractéristiques validées :

| Propriété | Valeur |
|---|---|
| Période | 2016-2025 |
| Séparateur | `;` |
| Encodage principal | `utf-8-sig` |
| Encodages de secours | `utf-8`, `cp1252`, `latin-1` |
| Ligne d'en-tête | 4 |
| Nombre de colonnes | 24 |
| Première ligne de données | 5 |
| Nombre de lignes de données du fichier historique testé | 27 444 |

Les trois premières lignes décrivent l'export et ses critères de sélection. La quatrième ligne contient les noms des colonnes.

Les colonnes de surface ayant évolué dans BDIFF, le pipeline conserve le contenu original de chaque ligne dans un `payload JSONB`. Les contrôles techniques s'appuient sur les en-têtes réellement lus dans le fichier. Les transformations métier et l'harmonisation des différentes colonnes de surface seront réalisées dans dbt `staging`.

### Champs obligatoires selon la règle R1

Les positions obligatoires sont :

```yaml
required_positions: [1, 2, 3, 4, 6]
```

Elles correspondent à :

1. année ;
2. numéro de l'incendie ;
3. département ;
4. code INSEE de la commune ;
5. date de première alerte, située en position 6 dans le CSV.

Le nom de la commune n'est pas obligatoire. Lorsqu'il est absent mais que le code INSEE est présent, le nom pourra être enrichi ultérieurement avec le référentiel Admin Express.

---

## Architecture

```text
Incendies.csv
      ↓
config/sources.yml
      ↓
Dagster : ingest_csv_sources
      ↓
Lecture et validation BDIFF
      ├── lignes valides   → raw.csv_records
      ├── lignes invalides → audit.rejected_records
      └── journal du lot   → audit.load_log
                               ↓
                         future couche dbt
                    staging → intermediate → marts
                               ↓
                            Power BI
```

## Composants du stack

| Composant | Rôle |
|---|---|
| PostgreSQL 17 Alpine | Stockage brut et audit |
| Dagster Webserver | Supervision et matérialisation des assets |
| Dagster Daemon | Exécutions et automatisations en arrière-plan |
| Python 3.13 | Lecture, validation et persistance du CSV |
| dbt Core | Futures transformations `raw → staging → marts` |
| Docker Compose | Construction et connexion des services |

---

## Arborescence principale

```text
.
├── .env.example
├── .gitignore
├── Dockerfile
├── README.md
├── docker-compose.yml
├── requirements.txt
├── workspace.yaml
├── config/
│   └── sources.yml
├── dagster_home/
│   └── dagster.yaml
├── data/
│   ├── incoming/
│   │   └── .gitkeep
│   ├── archive/
│   │   └── .gitkeep
│   └── rejected/
│       └── .gitkeep
├── dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── macros/
│       └── generate_schema_name.sql
├── sql/
│   └── init/
│       ├── 010_raw_csv_records.sql
│       ├── 020_audit_load_log.sql
│       └── 030_audit_rejected_records.sql
└── src/
    └── pipeline/
        ├── definitions.py
        ├── assets/
        │   └── csv_assets.py
        ├── config/
        │   └── source_loader.py
        ├── connectors/
        │   └── csv_connector.py
        ├── repositories/
        │   └── csv_repository.py
        └── validators/
            └── bdiff_validator.py
```

---

## 1. Prérequis

Installer et démarrer :

- Git ;
- Docker Desktop avec le moteur Linux/WSL2 ;
- PowerShell ;
- Python 3.13 pour les tests locaux facultatifs.

```powershell
docker --version
docker compose version
docker info
py -3.13 --version
```

---

## 2. Récupérer le projet

```powershell
git clone URL_DU_DEPOT
Set-Location feux-de-foret-ile-de-france
git switch feature/ingestion-csv
```

Si la branche existe uniquement sur le dépôt distant :

```powershell
git fetch origin
git switch --track origin/feature/ingestion-csv
```

---

## 3. Configuration locale

Créer le vrai `.env` à partir de l'exemple :

```powershell
Copy-Item .\.env.example .\.env
notepad .\.env
```

Vérifier que le vrai `.env` n'est pas versionné :

```powershell
git check-ignore -v .env
```

Variables CSV attendues :

```env
CSV_SOURCES_CONFIG=/app/config/sources.yml
CSV_INCOMING_DIR=/app/data/incoming
CSV_ARCHIVE_DIR=/app/data/archive
CSV_REJECTED_DIR=/app/data/rejected
CSV_DEFAULT_BATCH_SIZE=1000
```

`/app` est le répertoire interne du conteneur Docker :

| Dossier du projet | Chemin dans Dagster |
|---|---|
| `./config` | `/app/config` |
| `./data/incoming` | `/app/data/incoming` |
| `./data/archive` | `/app/data/archive` |
| `./data/rejected` | `/app/data/rejected` |
| `./src` | `/app/src` |

---

## 4. Configurer la source BDIFF

Le fichier `config/sources.yml` doit contenir :

```yaml
csv_sources:
  - name: bdiff_incendies_2016_2025
    enabled: true
    file_name: Incendies.csv
    delimiter: ";"
    encoding: "utf-8-sig"
    fallback_encodings:
      - "utf-8"
      - "cp1252"
      - "latin-1"
    header_row: 4
    skip_blank_rows: true
    batch_size: 1000
    archive_after_success: true
    domain: bdiff
    expected_column_count: 24
    required_positions:
      - 1
      - 2
      - 3
      - 4
      - 6
```

Le vrai fichier doit être placé ici :

```text
data/incoming/Incendies.csv
```

Le CSV réel n'est pas versionné dans Git.

---

## 5. Contrôles de qualité BDIFF

Le validateur contrôle notamment :

- la présence des champs obligatoires de la règle R1 ;
- une année comprise entre 1900 et 2100 ;
- le format du département ;
- le format du code INSEE ;
- le format de la date de première alerte ;
- les surfaces numériques, positives ou nulles ;
- la nature de l'incendie lorsqu'elle est renseignée ;
- les compteurs de décès et de bâtiments détruits ;
- la présence des 24 colonnes du contrat retenu.

Formats de date acceptés :

```text
2025-01-01 01:08:00
2025-01-01 01:08
01/01/2025 01:08:00
01/01/2025 01:08
```

Une ligne invalide n'interrompt pas le fichier complet. Elle est enregistrée dans `audit.rejected_records`.

---

## 6. Valider Docker Compose

```powershell
docker compose config --quiet
docker compose config --services
```

Services attendus :

```text
postgres
dagster-webserver
dagster-daemon
```

---

## 7. Construire et démarrer le stack

```powershell
docker compose build --no-cache
docker compose up -d postgres dagster-webserver dagster-daemon
docker compose ps
```

États attendus :

- PostgreSQL : `healthy` ;
- Dagster Webserver : `healthy` ;
- Dagster Daemon : `Up`.

Interfaces et ports :

```text
Dagster : http://localhost:3000
PostgreSQL depuis Windows : localhost:5433
PostgreSQL entre conteneurs : postgres:5432
```

---

## 8. Initialiser PostgreSQL

Les scripts de `/docker-entrypoint-initdb.d` sont exécutés automatiquement uniquement lors de la création d'un volume PostgreSQL vide.

Sur un volume existant :

```powershell
Get-Content .\sql\init\010_raw_csv_records.sql | docker compose exec -T postgres psql -U pipeline -d warehouse
Get-Content .\sql\init\020_audit_load_log.sql | docker compose exec -T postgres psql -U pipeline -d warehouse
Get-Content .\sql\init\030_audit_rejected_records.sql | docker compose exec -T postgres psql -U pipeline -d warehouse
```

Tables attendues :

```text
raw.csv_records
audit.load_log
audit.rejected_records
```

Vérification :

```powershell
docker compose exec postgres psql -U pipeline -d warehouse -c "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema IN ('raw','audit') ORDER BY table_schema, table_name;"
```

---

## 9. Tester le fichier avant matérialisation

Vérifier la configuration :

```powershell
docker compose exec dagster-webserver sh -c "cat /app/config/sources.yml"
```

Vérifier la source chargée :

```powershell
docker compose exec dagster-webserver python -c "from pipeline.config.source_loader import load_csv_sources; print(load_csv_sources())"
```

Vérifier le fichier :

```powershell
docker compose exec dagster-webserver ls -l /app/data/incoming/Incendies.csv
```

Vérifier la structure :

```powershell
docker compose exec dagster-webserver python -c "import csv; p='/app/data/incoming/Incendies.csv'; rows=list(csv.reader(open(p,encoding='utf-8-sig',newline=''),delimiter=';')); print('Lignes physiques:',len(rows)); print('Colonnes en-tete:',len(rows[3])); print('Lignes de donnees:',len(rows)-4); print('En-tete:',rows[3])"
```

Résultats attendus pour le fichier historique testé :

```text
Lignes physiques : 27 448
Colonnes en-tête : 24
Lignes de données : 27 444
```

Prétester la première ligne avec le pipeline :

```powershell
docker compose exec dagster-webserver python -c "from pathlib import Path; from pipeline.connectors.csv_connector import iter_csv_rows; from pipeline.validators.bdiff_validator import validate_bdiff; row=next(iter_csv_rows(Path('/app/data/incoming/Incendies.csv'),delimiter=';',encoding='utf-8-sig',fallback_encodings=['utf-8','cp1252','latin-1'],header_row=4)); print(validate_bdiff(row[1],24,[1,2,3,4,6]))"
```

Résultat attendu :

```text
[]
```

---

## 10. Lancer l'ingestion

Dans Dagster :

1. ouvrir [Dagster](http://localhost:3000) ;
2. ouvrir l'asset `ingest_csv_sources` ;
3. cliquer sur **Materialize** ;
4. suivre l'exécution dans **Events**.

Les métadonnées indiquent :

```text
files
rows_read
rows_inserted
rows_rejected
```

Lors d'une relance, `rows_inserted` peut être inférieur à `rows_read` : les lignes déjà présentes sont ignorées grâce à l'idempotence.

---

## 11. Vérifier le résultat

### Journal d'audit

```powershell
docker compose exec postgres psql -U pipeline -d warehouse -c "SELECT pipeline_name, source_name, source_file, status, rows_read, rows_inserted, rows_rejected, started_at, completed_at, error_message FROM audit.load_log ORDER BY started_at DESC LIMIT 3;"
```

### Lignes valides

```powershell
docker compose exec postgres psql -U pipeline -d warehouse -c "SELECT source_name, COUNT(*) FROM raw.csv_records GROUP BY source_name ORDER BY source_name;"
```

### Lignes rejetées

```powershell
docker compose exec postgres psql -U pipeline -d warehouse -c "SELECT source_file, source_row_number, reason FROM audit.rejected_records ORDER BY rejected_at DESC LIMIT 20;"
```

### Archivage

```powershell
Get-ChildItem .\data\archive
```

---

## 12. Idempotence

Chaque ligne reçoit un hash SHA-256 calculé à partir de son contenu normalisé.

La contrainte logique est :

```text
source_name + source_file + row_hash
```

Une seconde matérialisation lit le fichier mais ne réinsère pas les lignes strictement identiques.

---

## 13. Sécurité et versionnement

Ne pas versionner :

- `.env` ;
- `.venv/` ;
- les caches Python ;
- les journaux et fichiers d'exécution Dagster ;
- les CSV réels dans `data/incoming` ;
- les fichiers générés dans `data/archive` et `data/rejected` ;
- `dbt/target`, `dbt/logs` et `dbt/dbt_packages`.

Conserver uniquement les `.gitkeep` dans les dossiers de données.

```powershell
git status --short
git check-ignore -v .env
git check-ignore -v .\data\incoming\Incendies.csv
```

---

## 14. Arrêter le stack

Conserver les données PostgreSQL :

```powershell
docker compose down
```

La commande suivante supprime également le volume PostgreSQL et ne doit être utilisée que volontairement :

```powershell
docker compose down -v
```

---

## 15. Prochaines étapes

- créer `staging.stg_bdiff_incendies` dans dbt ;
- typer et harmoniser les colonnes de surface ;
- construire les dimensions et la table de faits dans `marts` ;
- ajouter les tests unitaires, d'intégration et de bout en bout ;
- utiliser réellement `batch_size` pour les insertions PostgreSQL ;
- gérer l'absence d'une source sans interrompre les autres ;
- définir l'usage de `CSV_REJECTED_DIR` ou retirer cette variable tant qu'elle n'est pas utilisée ;
- connecter Power BI aux tables du schéma `marts`.

## Lancer tout le pipeline en une seule commande

Le job Dagster `pipeline_complet` enchaîne, dans l'ordre :

1. `ingest_csv_sources` : chargement des fichiers de `data/incoming` dans `raw.csv_records` ;
2. `rapport_qualite` : 21 règles de qualité ; une règle « block » en échec arrête le pipeline ;
3. modèles dbt de la couche staging (`stg_bdiff_incendies`, `stg_ifm`, `stg_communes`, `stg_departements`) et leurs 21 tests.

```powershell
docker compose up -d
docker exec pipeline_dagster_webserver dagster job execute -m pipeline.definitions -j pipeline_complet
```

Le run apparaît dans l'interface Dagster (http://localhost:3000, menu Runs). On peut aussi le lancer depuis l'interface : Jobs → `pipeline_complet` → Launchpad → Launch run.

Si une règle « block » échoue, le run est rouge et les modèles dbt ne sont pas construits : on ne nettoie pas des données jugées mauvaises.