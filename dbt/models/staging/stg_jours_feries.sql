-- Jours fériés de France métropolitaine (source bonus, décision D42) : une ligne par jour.
-- Deux fêtes peuvent tomber le même jour (ex. 1er mai et Ascension en 2008) : leurs noms sont réunis.
with source as (
    select payload as p
    from {{ source('raw', 'csv_records') }}
    where source_name = 'jours_feries'
),

typee as (
    select
        (p->>'date')::date      as jour,
        p->>'nom_jour_ferie'    as nom_jour_ferie,
        p->>'zone'              as zone
    from source
)

select
    jour,
    string_agg(distinct nom_jour_ferie, ' / ' order by nom_jour_ferie) as nom_jour_ferie
from typee
where zone = 'Métropole'
group by jour
