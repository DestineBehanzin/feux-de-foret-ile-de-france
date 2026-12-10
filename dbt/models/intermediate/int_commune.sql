-- Une commune d'Île-de-France : feux de la période, population, superficie, surface boisée, maille IFM
-- et commune prioritaire de Q1.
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
),

-- Communes prioritaires de Q1 (décision Q1-2) : communes du 77 avec au moins 2 feux dans l'année, au moins 2 années sur 2020-2025.
-- Règle fixée une fois, sur tous les feux et toute l'année.
feux_par_annee as (
    select
        code_insee,
        extract(year from date_alerte)  as annee,
        count(*)                        as nb_feux
    from {{ ref('stg_bdiff_incendies') }}
    where est_ile_de_france
      and code_departement = '77'
    group by code_insee, extract(year from date_alerte)
),

prioritaires as (
    select code_insee
    from feux_par_annee
    where nb_feux >= 2
    group by code_insee
    having count(*) >= 2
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
    foret.surface_boisee_ha,
    foret.taux_boisement_pct,
    prioritaires.code_insee is not null         as commune_prioritaire,
    feux.premier_feu,
    feux.dernier_feu
from {{ ref('stg_communes') }} as communes
left join {{ ref('stg_communes_mailles_ifm') }} as mailles
    on mailles.code_insee = communes.code_insee
left join feux
    on feux.code_insee = communes.code_insee
-- Surface boisée (BD Forêt V2, source bonus nettoyée, D42) : communes du 77 seulement, vide ailleurs.
left join {{ ref('stg_surface_foret_communes_77') }} as foret
    on foret.code_insee = communes.code_insee
left join prioritaires
    on prioritaires.code_insee = communes.code_insee