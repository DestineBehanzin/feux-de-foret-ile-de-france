-- Indicateurs de l'objectif Q1 (kpi/02_fiches_indicateurs.md, section Q1).
-- Seine-et-Marne, feux de la BDIFF 2020-2025 (journal D36).
-- Proxy : tous les feux comptent comme départs d'origine humaine (aucune cause « Naturelle » sur 2020-2025).
-- Communes prioritaires : déduites du suivi des feux par année (décision Q1-2). Une commune est prioritaire si elle a
-- au moins 2 feux dans l'année, au moins 2 années sur 2020-2025. Règle fixée une fois, sur tous les feux et toute l'année.
-- Couches lues : marts.fait_feux ; staging.stg_vacances_scolaires pour la requête 7 ; marts.fait_danger_jour pour la requête 8.
-- Lancement : psql -d warehouse -f kpi/calculs/q1_indicateurs.sql

-- 1. Suivi des feux par année et par commune, et communes prioritaires
--    (communes qui ont eu au moins 2 feux une année ; années à 2 feux ou plus)
with par_commune_annee as (
    select code_insee, nom_commune, annee, count(*) as feux
    from marts.fait_feux where code_departement = '77'
    group by code_insee, nom_commune, annee
)
select code_insee, nom_commune,
       count(*) filter (where feux >= 2)                    as annees_2_feux_ou_plus,
       sum(feux)                                            as feux_2020_2025,
       string_agg(annee || ' : ' || feux, ', ' order by annee) as feux_par_annee,
       count(*) filter (where feux >= 2) >= 2               as prioritaire
from par_commune_annee
group by code_insee, nom_commune
having count(*) filter (where feux >= 2) >= 1
order by 3 desc, 4 desc, code_insee;

-- 2. Par année : Q1-I1 (KPI principal) et ses deux sous-totaux (journal D41), Q1-S1 (KPI secondaire),
--    Q1-G1 (garde-fou) et contexte : été de juin à septembre (journal D43), feux de 1 ha ou plus du 77, causes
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
select
    f.annee,
    count(*) filter (where p.code_insee is not null)                       as q1_i1,
    count(*) filter (where p.code_insee is not null and f.surface_parcourue_ha < 1)  as q1_i1_moins_1_ha,
    count(*) filter (where p.code_insee is not null and f.surface_parcourue_ha >= 1) as q1_i1_1_ha_ou_plus,
    round(100.0 * count(*) filter (where p.code_insee is not null) / count(*), 1) as q1_s1_pct,
    count(*) filter (where p.code_insee is null)                           as q1_g1,
    count(*) filter (where p.code_insee is not null and f.mois_alerte between 6 and 9) as prioritaires_ete,
    count(*) filter (where f.surface_parcourue_ha >= 1)                    as feux_1_ha_ou_plus_77,
    count(*)                                                               as feux_77,
    count(*) filter (where p.code_insee is not null and f.nature is not null) as feux_prioritaires_cause_connue,
    round(100.0 * count(f.nature) / count(*), 1)                           as pct_cause_remplie
from marts.fait_feux f
left join prioritaires p on p.code_insee = f.code_insee
where f.code_departement = '77'
group by rollup(f.annee)
order by f.annee;

-- 3. Les deux groupes de feux (journal D41), sur 2020-2025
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
select
    case when f.surface_parcourue_ha >= 1 then '1 ha ou plus' else 'moins de 1 ha' end as groupe,
    count(*)                                                    as feux,
    count(*) filter (where p.code_insee is not null)            as feux_prioritaires,
    round(100.0 * count(*) filter (where p.code_insee is not null) / count(*), 1) as pct_prioritaires,
    count(distinct f.code_insee)                                as communes_touchees,
    count(f.nature)                                             as cause_connue,
    round(sum(f.surface_parcourue_ha), 1)                       as surface_ha
from marts.fait_feux f
left join prioritaires p on p.code_insee = f.code_insee
where f.code_departement = '77'
group by 1
order by 1;

-- 4. Communes des feux de 1 ha ou plus
select code_insee, nom_commune, count(*) as feux_1_ha_ou_plus
from marts.fait_feux
where code_departement = '77' and surface_parcourue_ha >= 1
group by code_insee, nom_commune
order by 3 desc, code_insee;

-- 5. Changer un paramètre : nombre d'années à 2 feux ou plus demandé (1, 2 retenu, 3)
with par_commune_annee as (
    select code_insee, annee, count(*) as feux
    from marts.fait_feux where code_departement = '77'
    group by code_insee, annee
),
par_commune as (
    select code_insee, count(*) filter (where feux >= 2) as annees, sum(feux) as feux
    from par_commune_annee group by code_insee
)
select s.annees_demandees,
       count(*)                                            as communes,
       sum(c.feux)                                         as feux,
       round(100.0 * sum(c.feux) / (select sum(feux) from par_commune), 1) as pct
from (values (1), (2), (3)) as s(annees_demandees)
join par_commune c on c.annees >= s.annees_demandees
group by s.annees_demandees
order by 1;

-- 6. Q1-S2 : part de l'imprudence d'un particulier dans les causes connues, communes prioritaires et autres
--    communes, par année et sur 2020-2025 ; puis, en contexte, le détail des causes et les 15 premières communes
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
select case when code_insee in (select code_insee from prioritaires) then 'communes prioritaires' else 'autres communes' end as groupe,
       annee,
       count(nature)                                                as cause_connue,
       count(*) filter (where nature = 'Involontaire (particulier)') as involontaire_particulier,
       round(100.0 * count(*) filter (where nature = 'Involontaire (particulier)') / nullif(count(nature), 0), 1) as q1_s2_pct
from marts.fait_feux
where code_departement = '77'
group by 1, rollup(annee)
order by 1 desc, 2;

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
select case when code_insee in (select code_insee from prioritaires) then 'communes prioritaires' else 'autres communes' end as groupe,
       coalesce(nature, 'Non renseignée') as cause,
       count(*) as feux
from marts.fait_feux
where code_departement = '77'
group by 1, 2
order by 1 desc, 3 desc;

select nom_commune,
       count(*) as feux,
       count(nature) as cause_connue,
       count(*) filter (where nature = 'Involontaire (particulier)') as involontaire_particulier,
       count(*) filter (where nature = 'Involontaire (travaux)')     as involontaire_travaux,
       count(*) filter (where nature = 'Accidentelle')               as accidentelle,
       count(*) filter (where nature = 'Malveillance')               as malveillance
from marts.fait_feux
where code_departement = '77'
group by code_insee, nom_commune
order by 2 desc, code_insee
limit 15;

-- 7. Q1-S3 : feux par jour pendant les vacances scolaires (zone C) divisés par les feux par jour hors vacances,
--    communes prioritaires, par année et sur 2020-2025. Trois catégories de jours (décision Q1-11) : vacances,
--    hors vacances, confinement (les trois confinements, vacances comprises, comptés à part).
--    Calendrier nettoyé : staging.stg_vacances_scolaires (printemps 2021 corrigé, journal D42).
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
jours as (
    select d::date as jour, extract(year from d)::int as annee,
           case when v.confinement or v.sorties_limitees_10_km then 'confinement'
                when v.vacances_zone_c then 'vacances'
                else 'hors vacances' end as periode
    from generate_series('2020-01-01'::date, '2025-12-31'::date, interval '1 day') as d
    left join staging.stg_vacances_scolaires v on v.jour = d::date
),
feux_jour as (
    select j.annee, j.periode, count(f.id_feu) as feux, count(distinct j.jour) as jours
    from jours j
    left join marts.fait_feux f on f.date_alerte = j.jour and f.code_insee in (select code_insee from prioritaires)
    group by rollup(j.annee), j.periode
)
select annee,
       sum(feux) filter (where periode = 'vacances')       as feux_vacances,
       sum(jours) filter (where periode = 'vacances')      as jours_vacances,
       sum(feux) filter (where periode = 'hors vacances')  as feux_hors_vacances,
       sum(jours) filter (where periode = 'hors vacances') as jours_hors_vacances,
       sum(feux) filter (where periode = 'confinement')    as feux_confinement,
       sum(jours) filter (where periode = 'confinement')   as jours_confinement,
       round((sum(feux) filter (where periode = 'vacances') / sum(jours) filter (where periode = 'vacances'))
           / (sum(feux) filter (where periode = 'hors vacances') / sum(jours) filter (where periode = 'hors vacances')), 2) as q1_s3
from feux_jour
group by annee
order by annee;

-- 8. Q1-S4 : part des feux des communes prioritaires partis un jour sans alerte (IFM du département sous 21,3,
--    journal D39 et D40 ; décision Q1-12), par année et sur 2020-2025. En contexte : la même part sur l'IFM de la
--    maille de la commune (ancienne mesure, décision Q1-8)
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
select f.annee,
       count(*)                                         as feux_prioritaires,
       count(*) filter (where d.ifm_max < 21.3)         as feux_sans_alerte,
       round(100.0 * count(*) filter (where d.ifm_max < 21.3) / count(*), 1) as q1_s4_pct,
       round(100.0 * count(*) filter (where f.ifm_jour < 21.3) / count(*), 1) as pct_sans_alerte_maille
from marts.fait_feux f
join prioritaires p on p.code_insee = f.code_insee
join marts.fait_danger_jour d on d.code_departement = '77' and d.jour = f.date_alerte
group by rollup(f.annee)
order by f.annee;
