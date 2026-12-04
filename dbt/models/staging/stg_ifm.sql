-- IFM Copernicus (Fire Weather Index) : une valeur par jour et par maille de 0,25° sur l'Île-de-France.
with source as (
    select payload as p, ingestion_id
    from {{ source('raw', 'csv_records') }}
    where source_name = 'ifm_idf'
),

typee as (
    select
        (p->>'date')::date               as jour,
        (p->>'latitude')::numeric(6, 2)  as latitude,
        (p->>'longitude')::numeric(6, 2) as longitude,
        nullif(p->>'fwi', '')::numeric   as ifm,
        row_number() over (
            partition by p->>'date', p->>'latitude', p->>'longitude'
            order by ingestion_id desc
        ) as rang
    from source
)

select
    jour || '_' || latitude || '_' || longitude as id_maille_jour,
    jour,
    latitude,
    longitude,
    ifm
from typee
where rang = 1