-- Météo des forêts (Météo-France), saisons 2024 à 2026 (source bonus, décision D42).
-- Une ligne par jour concerné et par département.
-- La date de la source est l'heure de publication (UTC, en fin d'après-midi) : niveau_j1 vaut pour
-- le lendemain de la publication, niveau_j2 pour le surlendemain. Le nom de la colonne du
-- département change selon l'année (nom_dep / dep_nom) et le code n'a pas toujours ses deux
-- chiffres (« 1 » ou « 01 ») : on l'harmonise sur deux caractères (« 01 », « 2A », « 77 »).
with source as (
    select payload as p, source_name, ingestion_id
    from {{ source('raw', 'csv_records') }}
    where source_name like 'meteo_des_forets%'
),

typee as (
    select
        (p->>'date')::timestamptz                                           as publie_le,
        ((p->>'date')::timestamptz at time zone 'Europe/Paris')::date       as jour_publication,
        lpad(p->>'num_dep', 2, '0')                                         as code_departement,
        coalesce(p->>'nom_dep', p->>'dep_nom')                              as nom_departement,
        nullif(p->>'niveau_j1', '')::int                                    as niveau_j1,
        nullif(p->>'niveau_j2', '')::int                                    as niveau_j2,
        source_name,
        ingestion_id
    from source
),

unique_par_jour as (
    select
        *,
        row_number() over (
            partition by jour_publication, code_departement
            order by publie_le desc, ingestion_id desc
        ) as rang
    from typee
)

select
    (jour_publication + 1) || '_' || code_departement   as id_departement_jour,
    jour_publication + 1                                as jour,
    code_departement,
    nom_departement,
    niveau_j1                                           as niveau,
    niveau_j2                                           as niveau_prevu_j2,
    jour_publication,
    publie_le,
    source_name
from unique_par_jour
where rang = 1
