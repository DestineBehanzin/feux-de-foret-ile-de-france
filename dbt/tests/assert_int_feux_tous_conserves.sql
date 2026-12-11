-- La jointure avec l'IFM ne doit ni perdre ni dupliquer de feu :
-- int_feux_ifm contient exactement les feux d'Île-de-France de stg_bdiff_incendies.
select
    (select count(*) from {{ ref('stg_bdiff_incendies') }} where est_ile_de_france) as feux_staging,
    (select count(*) from {{ ref('int_feux_ifm') }})                                as feux_intermediate
where (select count(*) from {{ ref('stg_bdiff_incendies') }} where est_ile_de_france)
   <> (select count(*) from {{ ref('int_feux_ifm') }})