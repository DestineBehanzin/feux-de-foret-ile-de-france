-- Un feu d'Île-de-France (2020-2025), avec l'indice de danger du jour et sa classe EFFIS.
-- Q1 (où, quand) et Q2 (à quel niveau de danger les feux partent).
select
    id_feu,
    annee,
    code_departement,
    code_insee,
    nom_commune,
    date_alerte,
    heure_alerte,
    mois_alerte,
    extract(isodow from date_alerte)::int           as jour_semaine,
    surface_parcourue_ha,
    surface_foret_ha,
    nature,
    latitude_maille,
    longitude_maille,
    ifm_jour,
    {{ classe_danger_effis('ifm_jour') }}           as classe_danger
from {{ ref('int_feux_ifm') }}