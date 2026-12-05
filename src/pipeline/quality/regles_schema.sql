-- =============================================================================
-- Validation de schéma juste après le chargement (ticket #86, QUA-5)
-- Auteure : Sandrine YAO (responsable qualité et conformité)
--
-- S01 à S04 (block) : chaque enregistrement contient toutes les colonnes dont la couche
--   staging a besoin. Une colonne renommée ou supprimée dans un nouvel export arrête le pipeline.
-- S05 (warn) : le nombre de colonnes d'une source socle a changé (colonne ajoutée ou retirée).
-- Mesure = nombre d'enregistrements en défaut ; NULL (non exécutable) si la source est absente.
-- =============================================================================

WITH
cles AS (
    SELECT source_name, payload,
           (SELECT count(*) FROM jsonb_object_keys(payload)) AS nb_colonnes
    FROM raw.csv_records
    WHERE source_name LIKE 'bdiff%'
       OR source_name IN ('ifm_idf', 'communes_idf', 'departements_france')
),
attendu (source, nb_colonnes) AS (
    VALUES ('bdiff', 24), ('ifm_idf', 4), ('communes_idf', 7), ('departements_france', 6)
),
regles AS (

    -- S01 · BDIFF : colonnes utilisées par stg_bdiff_incendies
    SELECT 'S01' AS regle, 'BDIFF' AS source, 'Schéma' AS dimension, 'block' AS severite,
           COUNT(*) FILTER (WHERE NOT payload ?& ARRAY[
               'Année', 'Numéro', 'Département', 'Code INSEE', 'Nom de la commune',
               'Date de première alerte', 'Surface parcourue (m2)', 'Surface forêt (m2)',
               'Nature', 'Précision des surfaces', 'Précision de la donnée'])::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END AS mesure,
           0::numeric AS seuil, '=' AS operateur,
           'Arrêter : colonne attendue absente ou renommée' AS decision
    FROM cles WHERE source_name LIKE 'bdiff%'

    UNION ALL
    -- S02 · IFM : colonnes utilisées par stg_ifm
    SELECT 'S02', 'IFM', 'Schéma', 'block',
           COUNT(*) FILTER (WHERE NOT payload ?& ARRAY['date', 'latitude', 'longitude', 'fwi'])::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Arrêter : colonne attendue absente ou renommée'
    FROM cles WHERE source_name = 'ifm_idf'

    UNION ALL
    -- S03 · Admin Express (communes) : colonnes utilisées par stg_communes
    SELECT 'S03', 'Admin Express', 'Schéma', 'block',
           COUNT(*) FILTER (WHERE NOT payload ?& ARRAY[
               'code_insee', 'nom_officiel', 'code_insee_du_departement', 'code_insee_de_la_region',
               'population', 'surface_commune_ha', 'date_du_recensement'])::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Arrêter : colonne attendue absente ou renommée'
    FROM cles WHERE source_name = 'communes_idf'

    UNION ALL
    -- S04 · Admin Express (départements) : colonnes utilisées par stg_departements
    SELECT 'S04', 'Admin Express', 'Schéma', 'block',
           COUNT(*) FILTER (WHERE NOT payload ?& ARRAY[
               'code_departement', 'nom_departement', 'code_region', 'nb_communes',
               'population', 'superficie_km2'])::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Arrêter : colonne attendue absente ou renommée'
    FROM cles WHERE source_name = 'departements_france'

    UNION ALL
    -- S05 · Sources socle : nombre de colonnes inchangé (BDIFF 24, IFM 4, communes 7, départements 6)
    SELECT 'S05', 'Sources socle', 'Schéma', 'warn',
           COUNT(*) FILTER (WHERE c.nb_colonnes <> a.nb_colonnes)::numeric
           + CASE WHEN COUNT(*) > 0 THEN 0 END,
           0, '=', 'Alerter : colonne ajoutée ou retirée, vérifier le nouvel export'
    FROM cles c
    JOIN attendu a
      ON a.source = CASE WHEN c.source_name LIKE 'bdiff%' THEN 'bdiff' ELSE c.source_name END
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
