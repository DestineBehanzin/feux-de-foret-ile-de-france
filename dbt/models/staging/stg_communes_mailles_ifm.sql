-- Correspondance commune → maille IFM (script scripts/extraire_communes_mailles_ifm.py).
-- Chaque commune d'Île-de-France est rattachée à la maille IFM qui contient son centre.
with source as (
    select payload as p, ingestion_id
    from {{ source('raw', 'csv_records') }}
    where source_name = 'communes_mailles_ifm'
),

typee as (
    select
        p->>'code_insee'                            as code_insee,
        (p->>'latitude_centre')::numeric(8, 5)      as latitude_centre,
        (p->>'longitude_centre')::numeric(8, 5)     as longitude_centre,
        (p->>'latitude_maille')::numeric(6, 2)      as latitude_maille,
        (p->>'longitude_maille')::numeric(6, 2)     as longitude_maille,
        row_number() over (partition by p->>'code_insee' order by ingestion_id desc) as rang
    from source
)

select code_insee, latitude_centre, longitude_centre, latitude_maille, longitude_maille
from typee
where rang = 1