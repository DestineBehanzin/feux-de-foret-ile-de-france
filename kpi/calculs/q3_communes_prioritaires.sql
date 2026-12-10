-- Q3 · Le seuil 21,3 sur les communes prioritaires de Q1 (revue d'Audrey sur la PR #183).
-- Auteure : Sandrine YAO. Lancement :
--   Get-Content -Encoding UTF8 kpi\calculs\q3_communes_prioritaires.sql | docker compose exec -T postgres psql -U pipeline -d warehouse
--
-- Périmètre : les 5 communes prioritaires de Q1 (marts.dim_commune.commune_prioritaire, décision Q1-2),
-- tous les feux 2020-2025 quelle que soit leur surface, toute l'année.
-- Deux lectures de l'alerte, données côte à côte :
--   « département » : IFM maximum des mailles du 77 (D39), la règle de Q3 ;
--   « maille » : IFM de la maille de la commune où part le feu, la lecture de Q1-S4.

\echo '=== 0. Les communes du périmètre'
select nom_commune, code_insee, nb_feux, latitude_maille, longitude_maille
from marts.dim_commune
where commune_prioritaire
order by nb_feux desc;

\echo '=== 1. Feux couverts et non couverts par le seuil 21,3 (tous les feux des communes prioritaires)'
with feux as (
    select f.*, d.ifm_max as ifm_departement
    from marts.fait_feux f
    join marts.dim_commune c on c.code_insee = f.code_insee and c.commune_prioritaire
    left join marts.fait_danger_jour d on d.code_departement = '77' and d.jour = f.date_alerte
)
select
    'Communes prioritaires'                                          as perimetre,
    count(*)                                                        as feux,
    count(*) filter (where ifm_departement >= 21.3)                 as couverts_departement,
    round(100.0 * count(*) filter (where ifm_departement >= 21.3) / count(*), 1) as pct_couverts_departement,
    count(*) filter (where ifm_departement < 21.3)                  as non_couverts_departement,
    count(*) filter (where ifm_jour >= 21.3)                        as couverts_maille,
    round(100.0 * count(*) filter (where ifm_jour >= 21.3) / count(*), 1) as pct_couverts_maille,
    count(*) filter (where surface_parcourue_ha >= 1)               as feux_1ha_ou_plus,
    count(*) filter (where surface_parcourue_ha >= 1 and ifm_departement >= 21.3) as feux_1ha_couverts_departement
from feux
union all
select
    'Tout le 77 (référence Q3)',
    count(*),
    count(*) filter (where d.ifm_max >= 21.3),
    round(100.0 * count(*) filter (where d.ifm_max >= 21.3) / count(*), 1),
    count(*) filter (where d.ifm_max < 21.3),
    count(*) filter (where f.ifm_jour >= 21.3),
    round(100.0 * count(*) filter (where f.ifm_jour >= 21.3) / count(*), 1),
    count(*) filter (where f.surface_parcourue_ha >= 1),
    count(*) filter (where f.surface_parcourue_ha >= 1 and d.ifm_max >= 21.3)
from marts.fait_feux f
left join marts.fait_danger_jour d on d.code_departement = '77' and d.jour = f.date_alerte
where f.code_departement = '77';

\echo '=== 2. Par année (lecture département) : feux, couverts, non couverts'
select
    f.annee,
    count(*)                                                        as feux,
    count(*) filter (where d.ifm_max >= 21.3)                       as couverts,
    count(*) filter (where d.ifm_max < 21.3)                        as non_couverts,
    round(100.0 * count(*) filter (where d.ifm_max >= 21.3) / count(*), 0) as pct_couverts
from marts.fait_feux f
join marts.dim_commune c on c.code_insee = f.code_insee and c.commune_prioritaire
left join marts.fait_danger_jour d on d.code_departement = '77' and d.jour = f.date_alerte
group by f.annee
order by f.annee;

\echo '=== 3. Jours d alerte sans feu dans les communes prioritaires'
-- « département » : jours où l'IFM du 77 atteint 21,3 ; « mailles » : jours où l'une des mailles des 5 communes l'atteint.
with mailles as (
    select distinct latitude_maille, longitude_maille
    from marts.dim_commune
    where commune_prioritaire
),
danger_mailles as (
    select i.jour, max(i.ifm) as ifm_mailles
    from staging.stg_ifm i
    join mailles m on m.latitude_maille = i.latitude and m.longitude_maille = i.longitude
    group by i.jour
),
feux_jour as (
    select f.date_alerte as jour, count(*) as feux
    from marts.fait_feux f
    join marts.dim_commune c on c.code_insee = f.code_insee and c.commune_prioritaire
    group by f.date_alerte
),
jours as (
    select d.jour, d.ifm_max, dm.ifm_mailles, coalesce(fj.feux, 0) as feux,
           extract(month from d.jour) between 6 and 9 as ete
    from marts.fait_danger_jour d
    left join danger_mailles dm on dm.jour = d.jour
    left join feux_jour fj on fj.jour = d.jour
    where d.code_departement = '77'
)
select
    lecture,
    periode,
    count(*)                                                        as jours_alerte,
    count(*) filter (where feux = 0)                                as jours_alerte_sans_feu,
    round(100.0 * count(*) filter (where feux = 0) / nullif(count(*), 0), 1) as pct_sans_feu
from (
    select 'département' as lecture, 'toute l''année' as periode, feux from jours where ifm_max >= 21.3
    union all select 'département', 'été (juin-sept.)', feux from jours where ifm_max >= 21.3 and ete
    union all select 'mailles des 5 communes', 'toute l''année', feux from jours where ifm_mailles >= 21.3
    union all select 'mailles des 5 communes', 'été (juin-sept.)', feux from jours where ifm_mailles >= 21.3 and ete
) t
group by lecture, periode
order by lecture, periode desc;

\echo '=== 4. Ce qu ont en commun les feux sous le seuil (lecture département), comparés aux feux couverts'
with feux as (
    select f.*, d.ifm_max, d.vacances_zone_c, d.jour_ferie, d.confinement, d.sorties_limitees_10_km
    from marts.fait_feux f
    join marts.dim_commune c on c.code_insee = f.code_insee and c.commune_prioritaire
    left join marts.fait_danger_jour d on d.code_departement = '77' and d.jour = f.date_alerte
)
select
    case when ifm_max is null then '0. IFM absent ce jour-là'
         when ifm_max >= 21.3 then '2. couverts (≥ 21,3)'
         when ifm_max >= 11.2 then '1b. sous le seuil, danger moyen (11,2 à 21,3)'
         else '1a. sous le seuil, danger faible (< 11,2)' end      as statut,
    count(*)                                                        as feux,
    round(100.0 * avg((mois_alerte between 3 and 5)::int), 0)       as pct_printemps,
    round(100.0 * avg((mois_alerte between 6 and 9)::int), 0)       as pct_ete,
    round(100.0 * avg(coalesce(vacances_zone_c, false)::int), 0)                     as pct_vacances,
    round(100.0 * avg((coalesce(confinement, false) or coalesce(sorties_limitees_10_km, false))::int), 0) as pct_confinement,
    round(100.0 * avg((jour_semaine >= 6 or coalesce(jour_ferie, false))::int), 0)   as pct_week_end_ferie,
    round(100.0 * avg((extract(hour from heure_alerte) between 14 and 17)::int), 0) as pct_14h_18h,
    round(100.0 * avg((surface_parcourue_ha >= 1)::int), 0)         as pct_1ha_ou_plus,
    round(100.0 * avg((nom_commune = 'Fontainebleau')::int), 0)     as pct_fontainebleau
from feux
group by 1
order by 1;

\echo '=== 5. Feux sous le seuil par commune'
select
    f.nom_commune,
    count(*)                                                        as feux,
    count(*) filter (where d.ifm_max < 21.3)                        as sous_le_seuil,
    round(100.0 * count(*) filter (where d.ifm_max < 21.3) / count(*), 0) as pct_sous_le_seuil
from marts.fait_feux f
join marts.dim_commune c on c.code_insee = f.code_insee and c.commune_prioritaire
left join marts.fait_danger_jour d on d.code_departement = '77' and d.jour = f.date_alerte
group by f.nom_commune
order by feux desc;
