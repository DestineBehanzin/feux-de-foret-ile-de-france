-- Admin Express : départements de France (population = somme des communes ; superficie en km²).
with source as (
    select payload as p, ingestion_id
    from {{ source('raw', 'csv_records') }}
    where source_name = 'departements_france'
),

typee as (
    select
        p->>'code_departement'                    as code_departement,
        p->>'nom_departement'                     as nom_departement,
        p->>'code_region'                         as code_region,
        nullif(p->>'nb_communes', '')::int        as nb_communes,
        nullif(p->>'population', '')::int         as population,
        nullif(p->>'superficie_km2', '')::numeric as superficie_km2,
        row_number() over (
            partition by p->>'code_departement'
            order by ingestion_id desc
        ) as rang
    from source
)

select
    code_departement,
    nom_departement,
    code_region,
    nb_communes,
    population,
    superficie_km2,
    code_departement in ('75', '77', '78', '91', '92', '93', '94', '95') as est_ile_de_france
from typee
where rang = 1