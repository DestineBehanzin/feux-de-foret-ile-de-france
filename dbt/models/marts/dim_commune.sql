-- Une commune d'Île-de-France : feux 2020-2025 en nombre et rapportés à la population, à la superficie
-- et à la surface boisée (77 seulement, BD Forêt V2, D42). Q1 (où concentrer les moyens).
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
    surface_boisee_ha,
    taux_boisement_pct,
    commune_prioritaire,
    premier_feu,
    dernier_feu,
    round(10000 * nb_feux / nullif(population, 0), 2)           as feux_pour_10000_habitants,
    round(1000 * nb_feux / nullif(surface_commune_ha, 0), 3)    as feux_pour_1000_ha,
    round(1000 * nb_feux / nullif(surface_boisee_ha, 0), 3)     as feux_pour_1000_ha_boises,
    -- Classement par hectare boisé, lu seulement sur les communes prioritaires (Q1-2) : ailleurs, 1 ou 2 feux
    -- sur une petite forêt suffiraient à placer une commune en tête par hasard.
    case when commune_prioritaire and surface_boisee_ha > 0 then
        rank() over (
            partition by (commune_prioritaire and surface_boisee_ha > 0)
            order by nb_feux / nullif(surface_boisee_ha, 0) desc
        )
    end                                                         as rang_feux_par_foret
from {{ ref('int_commune') }}