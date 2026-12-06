-- Une commune d'Île-de-France : feux 2020-2025 en nombre et rapportés à la population et à la superficie.
-- Q1 (où concentrer les moyens).
select
    code_insee,
    nom_commune,
    code_departement,
    population,
    surface_commune_ha,
    latitude_maille,
    longitude_maille,
    nb_feux,
    surface_parcourue_ha,
    surface_foret_ha,
    premier_feu,
    dernier_feu,
    round(10000 * nb_feux / nullif(population, 0), 2)           as feux_pour_10000_habitants,
    round(1000 * nb_feux / nullif(surface_commune_ha, 0), 3)    as feux_pour_1000_ha
from {{ ref('int_commune') }}