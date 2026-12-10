-- Un département d'Île-de-France × un jour (2020-2025) : indice de danger (maximum des mailles),
-- classe EFFIS, feux du jour et calendrier (vacances, jours fériés, confinement ; D42).
-- Q2 (seuil), Q3 (alertes sans feu, feux par indice bas), Q4.
select
    id_departement_jour,
    code_departement,
    jour,
    extract(year from jour)::int                    as annee,
    extract(month from jour)::int                   as mois,
    extract(isodow from jour)::int                  as jour_semaine,
    ifm_max,
    ifm_moyen,
    {{ classe_danger_effis('ifm_max') }}            as classe_danger,
    nb_mailles,
    nb_feux,
    nb_feux > 0                                     as jour_avec_feu,
    surface_parcourue_ha,
    surface_foret_ha,
    vacances_zone_c,
    jour_ferie,
    confinement,
    sorties_limitees_10_km,
    couvert_par_bdiff
from {{ ref('int_danger_jour_departement') }}