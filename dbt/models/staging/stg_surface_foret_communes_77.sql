-- Surface boisée des communes du 77, calculée depuis la BD Forêt V2 (source bonus, décision D42).
-- La colonne surface_foret_ha de la source devient surface_boisee_ha : forêt présente dans la
-- commune, à ne pas confondre avec surface_foret_ha de la BDIFF (forêt brûlée par un feu).
with source as (
    select payload as p, ingestion_id
    from {{ source('raw', 'csv_records') }}
    where source_name = 'surface_foret_communes_77'
),

typee as (
    select
        p->>'code_insee'                                    as code_insee,
        p->>'nom_officiel'                                  as nom_commune,
        nullif(p->>'surface_commune_ha', '')::numeric       as surface_commune_ha,
        nullif(p->>'surface_foret_ha', '')::numeric         as surface_boisee_ha,
        nullif(p->>'taux_boisement_pct', '')::numeric       as taux_boisement_pct,
        row_number() over (partition by p->>'code_insee' order by ingestion_id desc) as rang
    from source
)

select code_insee, nom_commune, surface_commune_ha, surface_boisee_ha, taux_boisement_pct
from typee
where rang = 1
