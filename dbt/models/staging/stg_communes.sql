-- Admin Express : communes d'Île-de-France, référentiel des codes INSEE.
with source as (
    select payload as p, ingestion_id
    from {{ source('raw', 'csv_records') }}
    where source_name = 'communes_idf'
),

typee as (
    select
        p->>'code_insee'                              as code_insee,
        p->>'nom_officiel'                            as nom_commune,
        p->>'code_insee_du_departement'               as code_departement,
        p->>'code_insee_de_la_region'                 as code_region,
        nullif(p->>'population', '')::int             as population,
        nullif(p->>'surface_commune_ha', '')::numeric as surface_commune_ha,
        left(p->>'date_du_recensement', 10)::date     as date_recensement,
        row_number() over (
            partition by p->>'code_insee'
            order by ingestion_id desc
        ) as rang
    from source
)

select
    code_insee,
    nom_commune,
    code_departement,
    code_region,
    population,
    surface_commune_ha,
    date_recensement
from typee
where rang = 1
