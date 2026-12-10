-- Plafond du bénéfice de la recommandation de rang 1 (kpi/04_classement_et_roi.md).
-- Recommandation : dans les communes prioritaires de Q1, alerte dès un IFM de 11,2 pendant les vacances scolaires
-- (zone C), en plus de l'alerte dès 21,3 toute l'année. Baseline : alerte dès 21,3 toute l'année (journal D40).
-- Un jour de confinement ne compte pas comme un jour de vacances (décision Q1-11).
-- Seine-et-Marne, 2020-2025 (journal D36). Alerte lue sur l'IFM du département, maximum de ses mailles
-- (journal D39 ; décision Q1-12). Jours de patrouille : jours ajoutés par an × 4 mailles (ou × 5 communes).
-- Couches lues : marts.fait_feux, marts.fait_danger_jour, marts.dim_commune, staging.stg_vacances_scolaires
-- (printemps 2021 corrigé, journal D42).
-- Lancement : psql -d warehouse -f kpi/calculs/s4_plafond_benefice.sql

-- Communes prioritaires (décision Q1-2), jours du département et feux de ces communes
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
vacances as (
    select jour, vacances_zone_c and not (confinement or sorties_limitees_10_km) as zone_c
    from staging.stg_vacances_scolaires
),
jours as (
    select d.jour, d.ifm_max as ifm, coalesce(v.zone_c, false) as vacances,
           (select count(*) from marts.fait_feux f
             join prioritaires p on p.code_insee = f.code_insee
             where f.date_alerte::date = d.jour) as feux,
           (select coalesce(sum(f.surface_parcourue_ha), 0) from marts.fait_feux f
             join prioritaires p on p.code_insee = f.code_insee
             where f.date_alerte::date = d.jour) as surface_ha
    from marts.fait_danger_jour d
    left join vacances v on v.jour = d.jour
    where d.code_departement = '77' and d.jour between '2020-01-01' and '2025-12-31'
),
regles as (
    select *, ifm >= 21.3 as alerte_baseline,
              ifm >= 21.3 or (vacances and ifm >= 11.2) as alerte_recommandee
    from jours
)
select
    count(*)                                                                  as jours,
    count(*) filter (where alerte_baseline)                                   as jours_alerte_baseline,
    count(*) filter (where alerte_recommandee)                                as jours_alerte_recommandee,
    round((count(*) filter (where alerte_recommandee)
         - count(*) filter (where alerte_baseline)) / 6.0, 1)                 as jours_ajoutes_par_an,
    (select count(*) from prioritaires)                                       as communes,
    (select count(distinct (latitude_maille, longitude_maille)) from marts.dim_commune c
      join prioritaires p on p.code_insee = c.code_insee)                     as mailles,
    sum(feux)                                                                 as feux_communes_prioritaires,
    sum(feux) filter (where alerte_baseline)                                  as feux_couverts_baseline,
    sum(feux) filter (where alerte_recommandee)                               as feux_couverts_recommandee,
    sum(feux) filter (where alerte_recommandee and not alerte_baseline)       as feux_couverts_en_plus,
    round(sum(surface_ha) filter (where alerte_recommandee and not alerte_baseline), 2) as surface_ha_en_plus,
    count(*) filter (where alerte_recommandee and not alerte_baseline and feux = 0) as jours_ajoutes_sans_feu,
    count(*) filter (where alerte_recommandee and not alerte_baseline)        as jours_ajoutes
from regles;
