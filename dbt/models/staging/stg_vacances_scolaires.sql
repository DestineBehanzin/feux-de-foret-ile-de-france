-- Vacances scolaires de la zone C (Île-de-France) et périodes de restriction sanitaire
-- (source bonus, décision D42) : une ligne par jour.
--
-- Corrections de la source (contrôlées par les règles B07 et B08) :
-- 1. Printemps 2021 : la source garde le calendrier initial de la zone C (17 avril - 2 mai 2021).
--    Les vacances ont été avancées et unifiées pour toutes les zones du 10 au 25 avril 2021
--    (Éducation nationale, Bulletin officiel n° 14 du 8 avril 2021).
-- 2. Périodes où la fréquentation des forêts était limitée, quelles que soient les vacances
--    (Insee Références 2021, « La crise sanitaire en quelques dates » ; info.gouv.fr) :
--    confinement du 17 mars au 10 mai 2020, confinement du 30 octobre au 14 décembre 2020,
--    sorties limitées à 10 km du 3 avril au 2 mai 2021.
with source as (
    select payload as p
    from {{ source('raw', 'csv_records') }}
    where source_name = 'vacances_scolaires'
),

typee as (
    select
        (p->>'date')::date                  as jour,
        nullif(p->>'nom_vacances', '')      as nom_vacances,
        p->>'vacances_zone_c' = 'True'      as vacances_zone_c_source
    from source
),

-- Une seule ligne par jour (règle B05) ; en cas de doublon, on garde la plus favorable aux vacances.
par_jour as (
    select
        jour,
        max(nom_vacances)                   as nom_vacances,
        bool_or(vacances_zone_c_source)     as vacances_zone_c_source
    from typee
    group by jour
),

printemps_2021 as (
    select
        jour,
        case
            when jour between date '2021-04-10' and date '2021-04-25' then true
            when jour between date '2021-04-26' and date '2021-05-02' then false
            else vacances_zone_c_source
        end as vacances_zone_c,
        case
            when jour between date '2021-04-10' and date '2021-04-25' then 'Vacances de printemps'
            when jour between date '2021-04-26' and date '2021-05-02' then null
            else nom_vacances
        end as nom_vacances,
        jour between date '2021-04-10' and date '2021-05-02' as date_corrigee,
        vacances_zone_c_source
    from par_jour
)

select
    jour,
    vacances_zone_c,
    case when vacances_zone_c then nom_vacances end                 as nom_vacances,
    vacances_zone_c_source,
    date_corrigee,
    (jour between date '2020-03-17' and date '2020-05-10'
        or jour between date '2020-10-30' and date '2020-12-14')     as confinement,
    jour between date '2021-04-03' and date '2021-05-02'            as sorties_limitees_10_km
from printemps_2021
