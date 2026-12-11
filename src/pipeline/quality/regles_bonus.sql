-- =============================================================================
-- Règles de qualité des sources bonus (décision D42, complète D27)
-- Auteure : Sandrine YAO (responsable qualité et conformité)
--
-- Sources : Météo des forêts 2024-2026, vacances scolaires, jours fériés, comptes des SDIS (OFGL),
-- surface boisée des communes du 77 (BD Forêt V2).
-- Toutes les règles sont « warn » : une source bonus enrichit l'analyse, elle n'arrête jamais
-- le chargement des sources socle (BDIFF, IFM, Admin Express). Un défaut connu est corrigé
-- dans le modèle de staging, et la règle le signale à chaque chargement.
-- Mesure = nombre d'éléments en défaut ; NULL (non exécutable) si la source est absente.
-- =============================================================================

WITH
mdf AS (
    SELECT (payload->>'date')::timestamptz AS publie_le,
           ((payload->>'date')::timestamptz AT TIME ZONE 'Europe/Paris')::date AS jour_publication,
           lpad(payload->>'num_dep', 2, '0') AS code_departement,
           payload->>'niveau_j1' AS niveau_j1,
           payload
    FROM raw.csv_records
    WHERE source_name LIKE 'meteo_des_forets%'
),
vacances AS (
    SELECT (payload->>'date')::date AS jour, payload->>'vacances_zone_c' AS zone_c
    FROM raw.csv_records
    WHERE source_name = 'vacances_scolaires'
),
feries AS (
    SELECT (payload->>'date')::date AS jour, payload->>'zone' AS zone
    FROM raw.csv_records
    WHERE source_name = 'jours_feries'
),
ofgl AS (
    SELECT payload AS p
    FROM raw.csv_records
    WHERE source_name = 'comptes_sdis_ofgl'
),
foret AS (
    SELECT payload->>'code_insee' AS code_insee,
           NULLIF(payload->>'surface_foret_ha', '')::numeric AS surface_boisee_ha,
           NULLIF(payload->>'surface_commune_ha', '')::numeric AS surface_commune_ha
    FROM raw.csv_records
    WHERE source_name = 'surface_foret_communes_77'
),
regles AS (

    -- B01 · Météo des forêts · Schéma : colonnes utilisées par stg_meteo_des_forets
    SELECT 'B01' AS regle, 'Météo des forêts' AS source, 'Schéma' AS dimension, 'warn' AS severite,
           COUNT(*) FILTER (WHERE NOT payload ?& ARRAY['date', 'num_dep', 'niveau_j1', 'niveau_j2']
                               OR NOT (payload ? 'nom_dep' OR payload ? 'dep_nom'))::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END AS mesure,
           0::numeric AS seuil, '=' AS operateur,
           'Alerter : colonne attendue absente ou renommée' AS decision
    FROM mdf

    UNION ALL
    -- B02 · Météo des forêts · Unicité : un seul bulletin par jour de publication et par département
    SELECT 'B02', 'Météo des forêts', 'Unicité', 'warn',
           (SELECT COUNT(*) FROM (
                SELECT 1 FROM mdf GROUP BY jour_publication, code_departement HAVING COUNT(*) > 1) d)::numeric
           + CASE WHEN EXISTS (SELECT 1 FROM mdf) THEN 0 END,
           0, '=', 'Alerter, garder le dernier bulletin publié'

    UNION ALL
    -- B03 · Météo des forêts · Validité : niveau J+1 parmi 1 (faible) à 4 (très élevé)
    SELECT 'B03', 'Météo des forêts', 'Validité', 'warn',
           COUNT(*) FILTER (WHERE niveau_j1 IS NULL OR niveau_j1 NOT IN ('1', '2', '3', '4'))::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Alerter : niveau hors échelle'
    FROM mdf

    UNION ALL
    -- B04 · Météo des forêts · Complétude : le 77 a un bulletin chaque jour de publication
    SELECT 'B04', 'Météo des forêts', 'Complétude (population)', 'warn',
           (SELECT COUNT(*) FROM (SELECT DISTINCT jour_publication FROM mdf) j
            WHERE NOT EXISTS (SELECT 1 FROM mdf m
                              WHERE m.jour_publication = j.jour_publication AND m.code_departement = '77'))::numeric
           + CASE WHEN EXISTS (SELECT 1 FROM mdf) THEN 0 END,
           0, '=', 'Alerter : jour sans niveau pour le 77'

    UNION ALL
    -- B05 · Vacances scolaires · Unicité : une ligne par jour
    SELECT 'B05', 'Vacances scolaires', 'Unicité', 'warn',
           (SELECT COUNT(*) FROM (SELECT 1 FROM vacances GROUP BY jour HAVING COUNT(*) > 1) d)::numeric
           + CASE WHEN EXISTS (SELECT 1 FROM vacances) THEN 0 END,
           0, '=', 'Alerter, réunir les lignes du jour'

    UNION ALL
    -- B06 · Vacances scolaires · Complétude (période) : tous les jours de 2020 à 2025
    SELECT 'B06', 'Vacances scolaires', 'Complétude (période)', 'warn',
           (SELECT COUNT(*) FROM generate_series(DATE '2020-01-01', DATE '2025-12-31', INTERVAL '1 day') g(jour)
            WHERE NOT EXISTS (SELECT 1 FROM vacances v WHERE v.jour = g.jour::date))::numeric
           + CASE WHEN EXISTS (SELECT 1 FROM vacances) THEN 0 END,
           0, '=', 'Alerter : jours absents de la période d''étude'

    UNION ALL
    -- B07 · Vacances scolaires · Validité : zone C renseignée par True ou False
    SELECT 'B07', 'Vacances scolaires', 'Validité', 'warn',
           COUNT(*) FILTER (WHERE zone_c IS NULL OR zone_c NOT IN ('True', 'False'))::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Alerter : valeur de zone C invalide'
    FROM vacances

    UNION ALL
    -- B08 · Vacances scolaires · Exactitude : printemps 2021, calendrier modifié (10-25 avril, toutes zones)
    -- Jours du 10 au 25 avril 2021 non marqués en vacances dans la zone C. La source garde le
    -- calendrier initial (17 avril - 2 mai) : la correction est faite dans stg_vacances_scolaires.
    SELECT 'B08', 'Vacances scolaires', 'Exactitude', 'warn',
           COUNT(*) FILTER (WHERE jour BETWEEN DATE '2021-04-10' AND DATE '2021-04-25'
                              AND zone_c <> 'True')::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Corrigé dans stg_vacances_scolaires (BO n° 14 du 8 avril 2021)'
    FROM vacances

    UNION ALL
    -- B09 · Jours fériés · Complétude : 11 jours fériés en métropole chaque année de 2020 à 2025
    SELECT 'B09', 'Jours fériés', 'Complétude (population)', 'warn',
           (SELECT COUNT(*) FROM generate_series(2020, 2025) a(annee)
            WHERE (SELECT COUNT(DISTINCT jour) FROM feries f
                   WHERE f.zone = 'Métropole' AND EXTRACT(YEAR FROM f.jour) = a.annee) < 11)::numeric
           + CASE WHEN EXISTS (SELECT 1 FROM feries) THEN 0 END,
           0, '=', 'Alerter : année incomplète'

    UNION ALL
    -- B10 · Comptes des SDIS · Unicité : une ligne par exercice, budget et agrégat
    SELECT 'B10', 'Comptes des SDIS', 'Unicité', 'warn',
           (SELECT COUNT(*) FROM (
                SELECT 1 FROM ofgl GROUP BY p->>'Exercice', p->>'SIRET Budget', p->>'Agrégat'
                HAVING COUNT(*) > 1) d)::numeric
           + CASE WHEN EXISTS (SELECT 1 FROM ofgl) THEN 0 END,
           0, '=', 'Alerter, garder la dernière version chargée'

    UNION ALL
    -- B11 · Comptes des SDIS · Complétude : budget principal du SDIS 77 pour chaque exercice 2020-2025
    SELECT 'B11', 'Comptes des SDIS', 'Complétude (période)', 'warn',
           (SELECT COUNT(*) FROM generate_series(2020, 2025) a(annee)
            WHERE NOT EXISTS (SELECT 1 FROM ofgl
                              WHERE p->>'Code Département' = '77' AND p->>'CBUDG' = '1'
                                AND p->>'Exercice' = a.annee::text))::numeric
           + CASE WHEN EXISTS (SELECT 1 FROM ofgl) THEN 0 END,
           0, '=', 'Alerter : exercice manquant pour le SDIS 77'

    UNION ALL
    -- B12 · Surface boisée (BD Forêt) · Complétude : les 507 communes du 77
    SELECT 'B12', 'Surface boisée', 'Complétude (population)', 'warn',
           COUNT(DISTINCT code_insee)::numeric + CASE WHEN COUNT(*) > 0 THEN 0 END,
           507, '=', 'Alerter : communes manquantes ou en trop'
    FROM foret

    UNION ALL
    -- B13 · Surface boisée (BD Forêt) · Cohérence : la forêt ne dépasse pas la surface de la commune
    SELECT 'B13', 'Surface boisée', 'Cohérence', 'warn',
           COUNT(*) FILTER (WHERE surface_boisee_ha IS NULL OR surface_boisee_ha < 0
                              OR surface_boisee_ha > surface_commune_ha + 0.1)::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Alerter : surface boisée impossible'
    FROM foret
)
SELECT regle,
       source,
       dimension,
       severite,
       mesure,
       operateur || ' ' || seuil AS seuil,
       CASE
           WHEN mesure IS NULL THEN 'NON EXÉCUTABLE'
           WHEN (operateur = '='  AND mesure =  seuil)
             OR (operateur = '>=' AND mesure >= seuil)
             OR (operateur = '<=' AND mesure <= seuil) THEN 'OK'
           ELSE 'ÉCHEC'
       END AS resultat,
       decision
FROM regles
ORDER BY regle;
