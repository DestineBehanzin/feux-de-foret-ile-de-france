-- =============================================================================
-- Règles de qualité — BDIFF, Admin Express et IFM (tickets QUA-4 et QUA-7)
-- Auteur : Sandrine YAO (responsable qualité et conformité)
--
-- Exécution sur la couche brute (raw.csv_records), en attendant le staging :
--   docker cp tests/qualite/regles_qualite.sql pipeline_postgres:/tmp/regles_qualite.sql
--   docker exec pipeline_postgres psql -U pipeline -d warehouse -f /tmp/regles_qualite.sql
--
-- Une ligne par règle : règle, source, dimension, sévérité, mesure, seuil, résultat, décision.
--   block = l'échec doit arrêter le chargement ; warn = l'échec déclenche une alerte.
-- Seuils justifiés par le profil de l'export BDIFF 2020-2025 (16 356 feux)
-- et de communes_idf.csv (1 266 communes) : voir docs/qualite/regles-qualite.md.
-- =============================================================================

WITH
bdiff AS (
    SELECT payload AS p
    FROM raw.csv_records
    WHERE source_name LIKE 'bdiff%'
),
communes AS (
    SELECT payload AS p
    FROM raw.csv_records
    WHERE source_name = 'communes_idf'
),
ifm AS (
    SELECT (payload->>'date')::date AS jour,
           (payload->>'latitude')::numeric AS lat,
           (payload->>'longitude')::numeric AS lon,
           NULLIF(payload->>'fwi', '')::numeric AS fwi
    FROM raw.csv_records
    WHERE source_name = 'ifm_idf'
),
bdiff_77 AS (
    SELECT p FROM bdiff WHERE p->>'Département' = '77'
),
regles AS (

    -- Q01 · BDIFF · Complétude (champ) : champs requis non vides
    SELECT 'Q01' AS regle, 'BDIFF' AS source, 'Complétude (champ)' AS dimension, 'block' AS severite,
           COUNT(*) FILTER (WHERE COALESCE(p->>'Année', '') = ''
                               OR COALESCE(p->>'Numéro', '') = ''
                               OR COALESCE(p->>'Département', '') = ''
                               OR COALESCE(p->>'Code INSEE', '') = ''
                               OR COALESCE(p->>'Date de première alerte', '') = '')::numeric AS mesure,
           0::numeric AS seuil, '=' AS operateur,
           'Rejeter la ligne' AS decision
    FROM bdiff

    UNION ALL
    -- Q02 · BDIFF · Unicité : un seul feu par (Année, Département, Numéro)
    SELECT 'Q02', 'BDIFF', 'Unicité', 'block',
           COUNT(*)::numeric, 0, '=',
           'Arrêter le chargement : clé en double'
    FROM (
        SELECT p->>'Année', p->>'Département', p->>'Numéro'
        FROM bdiff
        GROUP BY 1, 2, 3
        HAVING COUNT(*) > 1
    ) doublons

    UNION ALL
    -- Q03 · BDIFF · Validité : l'année correspond à la date de première alerte
    SELECT 'Q03', 'BDIFF', 'Validité', 'block',
           COUNT(*) FILTER (WHERE LEFT(p->>'Date de première alerte', 4) <> p->>'Année')::numeric,
           0, '=', 'Rejeter la ligne'
    FROM bdiff

    UNION ALL
    -- Q04 · BDIFF · Validité : 0 <= surface forêt <= surface parcourue
    SELECT 'Q04', 'BDIFF', 'Validité', 'warn',
           COUNT(*) FILTER (
               WHERE NULLIF(p->>'Surface forêt (m2)', '')::numeric < 0
                  OR NULLIF(p->>'Surface forêt (m2)', '')::numeric
                     > NULLIF(p->>'Surface parcourue (m2)', '')::numeric
           )::numeric,
           0, '=', 'Alerter, garder la ligne'
    FROM bdiff

    UNION ALL
    -- Q05 · BDIFF · Complétude (champ) : cause renseignée dans le 77, sur la période
    SELECT 'Q05', 'BDIFF', 'Complétude (champ)', 'warn',
           ROUND(100.0 * COUNT(*) FILTER (WHERE COALESCE(p->>'Nature', '') <> '')
                 / NULLIF(COUNT(*), 0), 1),
           40, '>=', 'Alerter : répartition des causes non interprétable'
    FROM bdiff_77

    UNION ALL
    -- Q06 · BDIFF × Admin Express · Cohérence : code INSEE des feux d'IDF connu du référentiel
    SELECT 'Q06', 'BDIFF × Admin Express', 'Intégrité référentielle', 'warn',
           COUNT(*) FILTER (WHERE c.p IS NULL)::numeric,
           0, '=', 'Alerter, rattacher via la table de passage COG'
    FROM bdiff b
    LEFT JOIN communes c ON c.p->>'code_insee' = b.p->>'Code INSEE'
    WHERE b.p->>'Département' IN ('75', '77', '78', '91', '92', '93', '94', '95')

    UNION ALL
    -- Q07 · BDIFF · Complétude (population) : départements de la région hors BSPP présents
    -- (75, 92, 93, 94 relèvent de la BSPP : absents de la BDIFF, absence attendue)
    SELECT 'Q07', 'BDIFF', 'Complétude (population)', 'warn',
           (SELECT COUNT(*) FROM (VALUES ('77'), ('78'), ('91'), ('95')) AS attendus(dep)
            WHERE NOT EXISTS (SELECT 1 FROM bdiff WHERE p->>'Département' = attendus.dep))::numeric,
           0, '=', 'Alerter : département absent des feux'

    UNION ALL
    -- Q08 · BDIFF · Complétude (population) : au moins un feu dans le 77 chaque année
    SELECT 'Q08', 'BDIFF', 'Complétude (population)', 'warn',
           COUNT(*)::numeric, 0, '=',
           'Alerter : année sans feu dans le 77 (vérifier l''export)'
    FROM (
        SELECT annees.a
        FROM (SELECT DISTINCT p->>'Année' AS a FROM bdiff) annees
        WHERE NOT EXISTS (SELECT 1 FROM bdiff_77 WHERE p->>'Année' = annees.a)
    ) annees_sans_feu_77

    UNION ALL
    -- Q09 · BDIFF · Complétude (période) : l'export ne s'arrête pas avant la fin de l'année
    SELECT 'Q09', 'BDIFF', 'Complétude (période)', 'warn',
           (EXTRACT(DOY FROM MAX((p->>'Date de première alerte')::timestamp)))::numeric,
           335, '>=', 'Alerter : export tronqué (dernier feu avant le 1er décembre)'
    FROM bdiff

    UNION ALL
    -- Q10 · BDIFF · Exactitude : part des feux du 77 marqués "Données partielles ou non valides"
    SELECT 'Q10', 'BDIFF', 'Exactitude', 'warn',
           ROUND(100.0 * COUNT(*) FILTER (WHERE p->>'Précision de la donnée' = 'Données partielles ou non valides')
                 / NULLIF(COUNT(*), 0), 1),
           5, '<=', 'Alerter : signaler la limite dans le rapport'
    FROM bdiff_77

    UNION ALL
    -- Q11 · Admin Express · Unicité : un seul enregistrement par code INSEE
    SELECT 'Q11', 'Admin Express', 'Unicité', 'block',
           (COUNT(*) - COUNT(DISTINCT p->>'code_insee'))::numeric,
           0, '=', 'Arrêter le chargement'
    FROM communes

    UNION ALL
    -- Q12 · Admin Express · Validité : code INSEE sur 5 chiffres
    SELECT 'Q12', 'Admin Express', 'Validité', 'block',
           COUNT(*) FILTER (WHERE p->>'code_insee' !~ '^[0-9]{5}$')::numeric,
           0, '=', 'Arrêter le chargement'
    FROM communes

    UNION ALL
    -- Q13 · Admin Express · Cohérence : le département correspond au code INSEE
    SELECT 'Q13', 'Admin Express', 'Cohérence', 'block',
           COUNT(*) FILTER (WHERE p->>'code_insee_du_departement' <> LEFT(p->>'code_insee', 2))::numeric,
           0, '=', 'Arrêter le chargement'
    FROM communes

    UNION ALL
    -- Q14 · Admin Express · Complétude (population) : les 507 communes du 77
    SELECT 'Q14', 'Admin Express', 'Complétude (population)', 'block',
           COUNT(*) FILTER (WHERE p->>'code_insee_du_departement' = '77')::numeric,
           507, '=', 'Arrêter : communes manquantes ou en trop (fusion ?)'
    FROM communes

    UNION ALL
    -- Q15 · Admin Express · Complétude (population) : les 8 départements de la région
    SELECT 'Q15', 'Admin Express', 'Complétude (population)', 'block',
           COUNT(DISTINCT p->>'code_insee_du_departement')::numeric,
           8, '=', 'Arrêter : département manquant'
    FROM communes

    UNION ALL
    -- Q16 · Admin Express · Validité : population strictement positive
    SELECT 'Q16', 'Admin Express', 'Validité', 'warn',
           COUNT(*) FILTER (WHERE COALESCE(NULLIF(p->>'population', ''), '0')::numeric <= 0)::numeric,
           0, '=', 'Alerter : ratio par habitant impossible'
    FROM communes

    UNION ALL
    -- Q17 · IFM · Unicité : une seule valeur par (jour, maille)
    SELECT 'Q17', 'IFM', 'Unicité', 'block',
           (SELECT COUNT(*) FROM (SELECT jour, lat, lon FROM ifm GROUP BY 1, 2, 3 HAVING COUNT(*) > 1) d)::numeric
           + CASE WHEN EXISTS (SELECT 1 FROM ifm) THEN 0 END,
           0, '=', 'Arrêter le chargement'

    UNION ALL
    -- Q18 · IFM · Complétude (période) : aucun jour manquant entre le premier et le dernier jour
    SELECT 'Q18', 'IFM', 'Complétude (période)', 'block',
           ((MAX(jour) - MIN(jour) + 1) - COUNT(DISTINCT jour))::numeric,
           0, '=', 'Arrêter : série incomplète'
    FROM ifm

    UNION ALL
    -- Q19 · IFM · Complétude (population) : chaque jour a toutes les mailles (77 sur l'emprise IDF)
    SELECT 'Q19', 'IFM', 'Complétude (population)', 'block',
           COUNT(*) FILTER (WHERE n < 77)::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Arrêter : maille disparue'
    FROM (SELECT jour, COUNT(*) AS n FROM ifm GROUP BY jour) par_jour

    UNION ALL
    -- Q20 · IFM · Validité : FWI renseigné et >= 0
    SELECT 'Q20', 'IFM', 'Validité', 'warn',
           COUNT(*) FILTER (WHERE fwi IS NULL OR fwi < 0)::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Alerter, exclure la valeur'
    FROM ifm

    UNION ALL
    -- Q21 · IFM · Complétude (période) : couvre au moins la période de la BDIFF (2020-2025)
    SELECT 'Q21', 'IFM', 'Complétude (période)', 'warn',
           (CASE WHEN MIN(jour) <= DATE '2020-01-01' AND MAX(jour) >= DATE '2025-12-31' THEN 1 ELSE 0 END)::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           1, '=', 'Alerter : période plus courte que la BDIFF'
    FROM ifm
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
