-- Plafond du bénéfice de la recommandation de rang 1 (kpi/04_classement_et_roi.md).
-- Recommandation : dans les communes prioritaires de Q1, alerte dès un IFM de 11,2 pendant les vacances scolaires
-- (zone C), en plus de l'alerte dès 21,3 toute l'année. Baseline : alerte dès 21,3 toute l'année (journal D40).
-- Un jour de confinement ne compte pas comme un jour de vacances (décision Q1-11).
-- Seine-et-Marne, 2020-2025 (journal D36). IFM du jour sur la maille de la commune.
-- Couches lues : marts.fait_feux, marts.dim_commune, staging.stg_ifm, staging.stg_vacances_scolaires (printemps 2021 corrigé, journal D42).
-- Lancement : psql -d warehouse -f kpi/calculs/s4_plafond_benefice.sql

-- Communes prioritaires (décision Q1-2) et jours de chaque commune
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
    select d.code_insee, d.latitude_maille, d.longitude_maille, i.jour, i.ifm,
           coalesce(v.zone_c, false) as vacances,
           (select count(*) from marts.fait_feux f
             where f.code_insee = d.code_insee and f.date_alerte::date = i.jour) as feux,
           (select coalesce(sum(f.surface_parcourue_ha), 0) from marts.fait_feux f
             where f.code_insee = d.code_insee and f.date_alerte::date = i.jour) as surface_ha
    from marts.dim_commune d
    join prioritaires p on p.code_insee = d.code_insee
    join staging.stg_ifm i on i.latitude = d.latitude_maille and i.longitude = d.longitude_maille
    left join vacances v on v.jour = i.jour
),
regles as (
    select *, ifm >= 21.3 as alerte_baseline,
           ifm >= 21.3 or (vacances and ifm >= 11.2) as alerte_recommandee
    from jours
)
select
    count(*) filter (where alerte_baseline)                                   as jours_commune_baseline,
    count(*) filter (where alerte_recommandee)                                as jours_commune_recommandee,
    round((count(*) filter (where alerte_recommandee)
         - count(*) filter (where alerte_baseline)) / 6.0, 1)                 as jours_commune_ajoutes_par_an,
    round((count(distinct (latitude_maille, longitude_maille, jour)) filter (where alerte_recommandee)
         - count(distinct (latitude_maille, longitude_maille, jour)) filter (where alerte_baseline)) / 6.0, 1)
                                                                              as jours_maille_ajoutes_par_an,
    count(distinct (latitude_maille, longitude_maille))                       as mailles,
    sum(feux)                                                                 as feux_communes_prioritaires,
    sum(feux) filter (where alerte_baseline)                                  as feux_couverts_baseline,
    sum(feux) filter (where alerte_recommandee)                               as feux_couverts_recommandee,
    sum(feux) filter (where alerte_recommandee and not alerte_baseline)       as feux_couverts_en_plus,
    round(sum(surface_ha) filter (where alerte_recommandee and not alerte_baseline), 2)
                                                                              as surface_ha_en_plus,
    count(*) filter (where alerte_recommandee and not alerte_baseline and feux = 0)
                                                                              as jours_commune_ajoutes_sans_feu,
    count(*) filter (where alerte_recommandee and not alerte_baseline)        as jours_commune_ajoutes
from regles;
