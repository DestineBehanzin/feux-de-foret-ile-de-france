-- Un feu d'Île-de-France avec l'indice de danger (IFM) du jour et de la maille de sa commune.
-- Jointures : feu → commune (code_insee) → maille IFM → IFM du jour de l'alerte.
with feux as (
    select * from {{ ref('stg_bdiff_incendies') }}
    where est_ile_de_france
),

mailles as (
    select code_insee, latitude_maille, longitude_maille
    from {{ ref('stg_communes_mailles_ifm') }}
),

ifm as (
    select jour, latitude, longitude, ifm
    from {{ ref('stg_ifm') }}
)

select
    feux.id_feu,
    feux.annee,
    feux.code_departement,
    feux.code_insee,
    feux.nom_commune,
    feux.date_alerte,
    feux.heure_alerte,
    feux.mois_alerte,
    feux.surface_parcourue_ha,
    feux.surface_foret_ha,
    feux.nature,
    mailles.latitude_maille,
    mailles.longitude_maille,
    ifm.ifm as ifm_jour
from feux
left join mailles
    on mailles.code_insee = feux.code_insee
left join ifm
    on  ifm.latitude  = mailles.latitude_maille
    and ifm.longitude = mailles.longitude_maille
    and ifm.jour      = feux.date_alerte