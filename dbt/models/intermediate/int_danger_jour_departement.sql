-- Un département d'Île-de-France × un jour : indice de danger et feux du jour.
-- IFM du département = maximum des mailles qui contiennent le centre d'au moins une de ses communes
-- (choix du projet : un dispositif se déclenche dès qu'une zone du département est à risque).
with mailles_departement as (
    select distinct
        communes.code_departement,
        mailles.latitude_maille,
        mailles.longitude_maille
    from {{ ref('stg_communes_mailles_ifm') }} as mailles
    join {{ ref('stg_communes') }} as communes
        on communes.code_insee = mailles.code_insee
),

danger as (
    select
        md.code_departement,
        ifm.jour,
        max(ifm.ifm)                as ifm_max,
        round(avg(ifm.ifm), 3)      as ifm_moyen,
        count(*)                    as nb_mailles
    from mailles_departement as md
    join {{ ref('stg_ifm') }} as ifm
        on  ifm.latitude  = md.latitude_maille
        and ifm.longitude = md.longitude_maille
    group by md.code_departement, ifm.jour
),

feux as (
    select
        code_departement,
        date_alerte                             as jour,
        count(*)                                as nb_feux,
        sum(surface_parcourue_ha)               as surface_parcourue_ha,
        sum(surface_foret_ha)                   as surface_foret_ha
    from {{ ref('stg_bdiff_incendies') }}
    where est_ile_de_france
    group by code_departement, date_alerte
)

select
    danger.code_departement || '_' || danger.jour      as id_departement_jour,
    danger.code_departement,
    danger.jour,
    danger.ifm_max,
    danger.ifm_moyen,
    danger.nb_mailles,
    coalesce(feux.nb_feux, 0)                          as nb_feux,
    coalesce(feux.surface_parcourue_ha, 0)             as surface_parcourue_ha,
    coalesce(feux.surface_foret_ha, 0)                 as surface_foret_ha,
    -- Paris et la petite couronne dépendent de la BSPP : pas de feux dans la BDIFF.
    danger.code_departement not in ('75', '92', '93', '94') as couvert_par_bdiff
from danger
left join feux
    on  feux.code_departement = danger.code_departement
    and feux.jour             = danger.jour