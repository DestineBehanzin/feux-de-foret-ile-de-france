-- Une commune d'Île-de-France : feux de la période, population, superficie et maille IFM.
with feux as (
    select
        code_insee,
        count(*)                        as nb_feux,
        sum(surface_parcourue_ha)       as surface_parcourue_ha,
        sum(surface_foret_ha)           as surface_foret_ha,
        min(date_alerte)                as premier_feu,
        max(date_alerte)                as dernier_feu
    from {{ ref('stg_bdiff_incendies') }}
    where est_ile_de_france
    group by code_insee
)

select
    communes.code_insee,
    communes.nom_commune,
    communes.code_departement,
    communes.population,
    communes.surface_commune_ha,
    mailles.latitude_maille,
    mailles.longitude_maille,
    coalesce(feux.nb_feux, 0)                   as nb_feux,
    coalesce(feux.surface_parcourue_ha, 0)      as surface_parcourue_ha,
    coalesce(feux.surface_foret_ha, 0)          as surface_foret_ha,
    feux.premier_feu,
    feux.dernier_feu
from {{ ref('stg_communes') }} as communes
left join {{ ref('stg_communes_mailles_ifm') }} as mailles
    on mailles.code_insee = communes.code_insee
left join feux
    on feux.code_insee = communes.code_insee