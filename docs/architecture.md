# Architecture — Feux de forêt en Île-de-France

Groupe : Destiné BEHANZIN · Sandrine YAO · Audrey MOBOU · Version du 2026-11-20, mise à jour le 2026-12-05 avec le pipeline réalisé (à valider par Audrey MOBOU, responsable pipeline)

> Ce schéma détaille la section 10 de `docs/specification.md`. Les couches `raw`, `audit` et `staging` sont réalisées ; les noms des tables `intermediate` et `marts` restent des propositions.

## Schéma

```mermaid
flowchart LR
    subgraph S["Sources publiques"]
        subgraph SP["Socle : chargées, nettoyées, analysées (D26, D27)"]
            S1[BDIFF<br/>CSV export manuel]
            S2[IFM Copernicus<br/>NetCDF converti en CSV]
            S5[Admin Express<br/>WFS IGN]
        end
        subgraph SB["Bonus : chargées seulement (D27)"]
            S3[Météo des forêts<br/>CSV.gz]
            S4[BD Forêt V2<br/>WFS IGN]
            S6[Comptes des SDIS<br/>CSV OFGL]
            S7[Jours fériés<br/>Vacances scolaires<br/>CSV]
        end
    end

    subgraph I["data/incoming + data/archive"]
        F[11 fichiers sources<br/>copie archivée]
    end

    subgraph PG["PostgreSQL"]
        R[(raw<br/>csv_records JSONB)]
        A[(audit<br/>load_log, rejected_records,<br/>quality_results)]
        Q{{Barrière de qualité<br/>26 règles S01-S05, Q01-Q21}}
        ST[(staging<br/>4 modèles, 21 tests)]
        IN[(intermediate<br/>à construire)]
        M[(marts<br/>à construire)]
    end

    V[Restitution<br/>Streamlit]

    S1 & S3 & S6 & S7 -->|téléchargement| F
    S2 & S4 & S5 -->|scripts Python| F
    F -->|ingest_csv_sources| R
    R -.->|journal, rejets| A
    R --> Q
    Q -.->|résultats| A
    Q -->|si aucune règle bloquante en échec| ST
    ST -->|dbt| IN
    IN -->|dbt| M
    M --> V
```

Toutes les étapes de `raw` à `staging` sont enchaînées par le job Dagster `pipeline_complet` : `ingest_csv_sources` → `rapport_qualite` → `modeles_dbt`. Chacune ne démarre que si la précédente a réussi.

## Rôle de chaque couche

| Couche | Ce qui s'y passe | Outil | État |
|---|---|---|---|
| `data/incoming`, `data/archive` | Dépôt des 11 fichiers tels que reçus ; copie archivée de chaque fichier chargé, pour retraiter sans rappeler les sources | Scripts Python (`scripts/`), dépôt manuel | Réalisé |
| `raw` | Une ligne par enregistrement source, contenu brut en JSONB, nom du fichier, date de chargement, empreinte SHA-256 de la ligne | PostgreSQL, Dagster (`ingest_csv_sources`) | Réalisé |
| `audit` | Traçabilité : chargements (`load_log`, avec l'empreinte du fichier), lignes rejetées et leur motif (`rejected_records`), résultats des règles de qualité (`quality_results`) | PostgreSQL | Réalisé |
| Barrière de qualité | 26 règles exécutées après le chargement : une règle bloquante en échec arrête le pipeline avant `staging` | SQL, Dagster (`rapport_qualite`) | Réalisé |
| `staging` | Sources socle seulement (D27) : typage, surfaces en hectares, identifiant unique (feu, maille × jour), dédoublonnage, repérage des départements d'Île-de-France ; colonnes décès et bâtiments écartées | dbt (`modeles_dbt`) | Réalisé |
| `intermediate` | Croisement des sources au même grain : jour × département, commune, département × année | dbt | À construire |
| `marts` | Tables stables lues par les indicateurs et la restitution | dbt | À construire |
| Restitution | Une page par question (Q1 à Q4) et une page qualité | Streamlit (D28) | En cours |

## Modèles de la couche `staging`

| Modèle | Grain | Source | Clé |
|---|---|---|---|
| `stg_bdiff_incendies` | un feu | BDIFF (`bdiff_incendies`) | `id_feu` (année, département, numéro) |
| `stg_ifm` | une maille × un jour | IFM (`ifm_idf`) | `id_maille_jour` (jour, latitude, longitude) |
| `stg_communes` | une commune | Admin Express (`communes_idf`) | `code_insee` |
| `stg_departements` | un département | Admin Express (`departements_france`) | `code_departement` |

## Grains et clés de jointure (proposition)

Les sources bonus ne sont pas nettoyées (D27) : les tables consolidées ne croisent que les sources socle.

| Table `intermediate` | Grain | Sources croisées | Clés |
|---|---|---|---|
| `int_danger_feux_jour_dep` | un département × un jour | IFM, BDIFF, Admin Express | `code_departement`, `date` (date d'alerte pour la BDIFF ; IFM ramené au département) |
| `int_commune` | une commune | BDIFF, Admin Express | `code_insee` |
| `int_departement_annee` | un département × une année | BDIFF, Admin Express | `code_departement`, `annee` |

## Questions servies

| Question | Tables `marts` lues |
|---|---|
| Q1 — où concentrer les moyens | `fait_feux`, `dim_commune`, `dim_calendrier` |
| Q2 — à partir de quel niveau déclencher | `fait_danger_jour`, `fait_feux`, `dim_calendrier` |
| Q3 — le seuil actuel convient-il | `fait_danger_jour`, `fait_feux` |
| Q4 — position du 77 | `fait_feux`, `fait_danger_jour`, `dim_departement` |
