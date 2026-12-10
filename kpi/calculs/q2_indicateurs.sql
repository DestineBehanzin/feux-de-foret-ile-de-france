-- Indicateurs de l'objectif Q2 (kpi/02_fiche_indicateurs_q2.md) : seuil IFM de 21,3 pour le dispositif renforcé.
-- Même calcul que la page Streamlit Q2 (app/pages/4_Q2_Seuil_du_dispositif_renforcé.py), filtres par défaut :
-- seuil 21,3 ; feux d'au moins 1 ha ; 5 communes prioritaires de Q1 (au moins 2 feux dans l'année, au moins
-- 2 années sur 2020-2025, décision Q1-2) ; toute l'année ; 2020-2025 (journal D36).
-- Un feu est couvert si l'IFM du département le jour de son alerte (ifm_max, journal D39) atteint le seuil,
-- comme pour Q1 et Q3. Un jour d'activation est un jour où ce même IFM atteint le seuil.
-- Couches lues : marts.fait_feux, marts.fait_danger_jour.
-- Lancement : psql -d warehouse -f kpi/calculs/q2_indicateurs.sql

-- 1. Feux couverts, feux sous le seuil, surfaces et écart au seuil
with par_commune_annee as (
    select code_insee, annee, count(*) as feux
    from marts.fait_feux where code_departement = '77'
    group by code_insee, annee
),
prioritaires as (
    select code_insee from par_commune_annee
    group by code_insee
    having count(*) filter (where feux >= 2) >= 2
),
feux as (
    select f.*, d.ifm_max, d.ifm_max >= 21.3 as couvert
    from marts.fait_feux f
    join prioritaires p on p.code_insee = f.code_insee
    join marts.fait_danger_jour d on d.code_departement = '77' and d.jour = f.date_alerte
    where f.code_departement = '77' and f.surface_parcourue_ha >= 1
)
select
    count(*)                                                        as feux_analyses,
    count(*) filter (where couvert)                                 as feux_couverts,
    count(*) filter (where not couvert)                             as feux_sous_seuil,
    round(100.0 * count(*) filter (where couvert) / count(*), 1)    as part_feux_couverts_pct,
    round(100.0 * count(*) filter (where not couvert) / count(*), 1) as part_feux_sous_seuil_pct,
    round(sum(surface_parcourue_ha) filter (where couvert), 1)      as surface_feux_couverts_ha,
    round(100.0 * sum(surface_parcourue_ha) filter (where couvert) / sum(surface_parcourue_ha), 1)
                                                                    as part_surface_couverte_pct,
    round(max(surface_parcourue_ha) filter (where couvert), 2)      as surface_max_couverte_ha,
    round(min(surface_parcourue_ha) filter (where not couvert), 2)  as surface_min_sous_seuil_ha,
    round(max(surface_parcourue_ha) filter (where not couvert), 2)  as surface_max_sous_seuil_ha,
    round(min(21.3 - ifm_max) filter (where not couvert), 1)        as ecart_min_au_seuil,
    round(max(21.3 - ifm_max) filter (where not couvert), 1)        as ecart_max_au_seuil
from feux;

-- 2. Jours d'activation et part des couvertures sans feu
with par_commune_annee as (
    select code_insee, annee, count(*) as feux
    from marts.fait_feux where code_departement = '77'
    group by code_insee, annee
),
prioritaires as (
    select code_insee from par_commune_annee
    group by code_insee
    having count(*) filter (where feux >= 2) >= 2
),
dates_avec_feu as (
    select distinct f.date_alerte
    from marts.fait_feux f
    join prioritaires p on p.code_insee = f.code_insee
    where f.code_departement = '77' and f.surface_parcourue_ha >= 1
),
activation as (
    select jour from marts.fait_danger_jour
    where code_departement = '77' and ifm_max >= 21.3
)
select
    count(*)                                                          as jours_activation,
    count(*) filter (where d.date_alerte is null)                     as couvertures_sans_feu,
    round(100.0 * count(*) filter (where d.date_alerte is null) / count(*), 1) as part_couvertures_sans_feu_pct
from activation a
left join dates_avec_feu d on d.date_alerte = a.jour;

-- 3. Détail des feux sous le seuil
with par_commune_annee as (
    select code_insee, annee, count(*) as feux
    from marts.fait_feux where code_departement = '77'
    group by code_insee, annee
),
prioritaires as (
    select code_insee from par_commune_annee
    group by code_insee
    having count(*) filter (where feux >= 2) >= 2
)
select f.date_alerte, f.nom_commune, round(f.surface_parcourue_ha, 2) as surface_ha,
       round(d.ifm_max, 1) as ifm_departement, round(21.3 - d.ifm_max, 1) as ecart_au_seuil
from marts.fait_feux f
join prioritaires p on p.code_insee = f.code_insee
join marts.fait_danger_jour d on d.code_departement = '77' and d.jour = f.date_alerte
where f.code_departement = '77' and f.surface_parcourue_ha >= 1 and d.ifm_max < 21.3
order by d.ifm_max;
