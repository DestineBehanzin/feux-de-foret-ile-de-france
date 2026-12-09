-- Indicateurs de l'objectif Q1 (kpi/02_fiches_indicateurs.md, section Q1).
-- Seine-et-Marne, feux de la BDIFF 2020-2025 (journal D36).
-- Proxy : tous les feux comptent comme départs d'origine humaine (aucune cause « Naturelle » sur 2020-2025).
-- Communes prioritaires : le plus petit groupe de communes qui fait au moins la moitié des feux du 77 sur 2020-2025
-- (objectif Q1, critère Spécifique). Les communes sont classées par nombre de feux décroissant.
-- Couche lue : marts.fait_feux.
-- Lancement : psql -d warehouse -f kpi/calculs/q1_indicateurs.sql

-- 1. Classement des communes et communes prioritaires
with par_commune as (
    select code_insee, nom_commune, count(*) as feux
    from marts.fait_feux
    where code_departement = '77'
    group by code_insee, nom_commune
),
cumul as (
    select *,
        sum(feux) over (order by feux desc, code_insee rows unbounded preceding) as feux_cumules,
        sum(feux) over () as feux_77
    from par_commune
)
select code_insee, nom_commune, feux,
       round(100.0 * feux_cumules / feux_77, 1) as pct_cumule,
       (feux_cumules - feux) < feux_77 / 2.0  as prioritaire
from cumul
order by feux desc, code_insee
limit 10;

-- 2. Par année : Q1-I1 (KPI principal) et ses deux sous-totaux (journal D41), Q1-S1 (KPI secondaire),
--    Q1-G1 (garde-fou) et contexte : été de juin à septembre (journal D43), feux de 1 ha ou plus du 77, causes
with par_commune as (
    select code_insee, count(*) as feux
    from marts.fait_feux where code_departement = '77'
    group by code_insee
),
prioritaires as (
    select code_insee from (
        select code_insee, feux,
            sum(feux) over (order by feux desc, code_insee rows unbounded preceding) as feux_cumules,
            sum(feux) over () as feux_77
        from par_commune
    ) c
    where feux_cumules - feux < feux_77 / 2.0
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
with par_commune as (
    select code_insee, count(*) as feux
    from marts.fait_feux where code_departement = '77'
    group by code_insee
),
prioritaires as (
    select code_insee from (
        select code_insee, feux,
            sum(feux) over (order by feux desc, code_insee rows unbounded preceding) as feux_cumules,
            sum(feux) over () as feux_77
        from par_commune
    ) c
    where feux_cumules - feux < feux_77 / 2.0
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

-- 5. Changer un paramètre : communes prioritaires avec la règle des trois quarts des feux
with par_commune as (
    select code_insee, count(*) as feux
    from marts.fait_feux where code_departement = '77'
    group by code_insee
),
cumul as (
    select *,
        sum(feux) over (order by feux desc, code_insee rows unbounded preceding) as feux_cumules,
        sum(feux) over () as feux_77
    from par_commune
)
select count(*)          as communes,
       max(feux_cumules) as feux,
       round(100.0 * max(feux_cumules) / max(feux_77), 1) as pct
from cumul
where feux_cumules - feux < feux_77 * 0.75;
