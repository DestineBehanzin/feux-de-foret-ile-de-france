-- Les feux comptés par département et par jour doivent égaler les feux de la période de l'IFM :
-- aucun feu perdu ni compté deux fois par l'agrégation.
with par_jour as (
    select sum(nb_feux) as total from {{ ref('int_danger_jour_departement') }}
),
attendu as (
    select count(*) as total
    from {{ ref('stg_bdiff_incendies') }}
    where est_ile_de_france
      and date_alerte between (select min(jour) from {{ ref('stg_ifm') }})
                          and (select max(jour) from {{ ref('stg_ifm') }})
)
select par_jour.total as feux_agreges, attendu.total as feux_attendus
from par_jour, attendu
where par_jour.total <> attendu.total