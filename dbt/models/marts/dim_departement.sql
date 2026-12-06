-- Un département de France : feux 2020-2025 de la BDIFF, population et superficie.
-- Q4 (situer le 77 par rapport à l'Île-de-France et au reste du territoire).
with feux as (
    select
        code_departement,
        count(*)                        as nb_feux,
        sum(surface_parcourue_ha)       as surface_parcourue_ha,
        sum(surface_foret_ha)           as surface_foret_ha
    from {{ ref('stg_bdiff_incendies') }}
    group by code_departement
)

select
    departements.code_departement,
    departements.nom_departement,
    departements.code_region,
    departements.est_ile_de_france,
    -- Paris et la petite couronne dépendent de la BSPP : pas de feux dans la BDIFF.
    departements.code_departement not in ('75', '92', '93', '94')   as couvert_par_bdiff,
    departements.population,
    departements.superficie_km2,
    coalesce(feux.nb_feux, 0)                                       as nb_feux,
    coalesce(feux.surface_parcourue_ha, 0)                          as surface_parcourue_ha,
    coalesce(feux.surface_foret_ha, 0)                              as surface_foret_ha,
    round(100000.0 * coalesce(feux.nb_feux, 0) / nullif(departements.population, 0), 2)  as feux_pour_100000_habitants,
    round(1000.0 * coalesce(feux.nb_feux, 0) / nullif(departements.superficie_km2, 0), 3) as feux_pour_1000_km2
from {{ ref('stg_departements') }} as departements
left join feux
    on feux.code_departement = departements.code_departement