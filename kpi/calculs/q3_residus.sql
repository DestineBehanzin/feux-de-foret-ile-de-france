-- Q3 · Analyse des erreurs du seuil (« résidus ») : qu'ont en commun les feux que le seuil rate,
-- et les jours d'alerte sans feu ? Et une information ajoutée au seuil fait-elle mieux que le seuil seul ?
-- Lancement : Get-Content kpi\calculs\q3_residus.sql | docker exec -i pipeline_postgres sh -c 'psql -U $POSTGRES_USER -d $POSTGRES_DB -v departement=77'
-- Sources : marts.fait_danger_jour, marts.fait_feux ; staging.stg_vacances_scolaires (zone C, dates corrigées D42 ;
-- les jours de confinement ou de sorties limitées à 10 km ne comptent pas comme vacances),
-- chargés dans raw comme sources bonus (journal D27).

\echo '=== 1. Feux par jour, à niveau de danger égal : vacances scolaires (zone C) ou non'
with vac as (
    select jour
    from staging.stg_vacances_scolaires
    where vacances_zone_c and not confinement and not sorties_limitees_10_km
)
select case when d.ifm_max < 11.2 then '1. [0 ; 11,2['
            when d.ifm_max < 21.3 then '2. [11,2 ; 21,3['
            else '3. [21,3 ; +inf[' end                    as ifm,
       (v.jour is not null)                                 as vacances,
       count(*)                                             as jours,
       sum(d.nb_feux)                                       as feux,
       round(sum(d.nb_feux)::numeric / count(*), 3)         as feux_par_jour
from marts.fait_danger_jour d
left join vac v on v.jour = d.jour
where d.code_departement = :'departement'
group by 1, 2
order by 1, 2;

\echo '=== 2. Profil des feux selon le niveau de danger du jour (couverts : IFM >= 21,3)'
with vac as (
    select jour
    from staging.stg_vacances_scolaires
    where vacances_zone_c and not confinement and not sorties_limitees_10_km
)
select case when d.ifm_max < 11.2 then '1. danger faible (< 11,2)'
            when d.ifm_max < 21.3 then '2. sous le seuil (11,2 à 21,3)'
            else '3. couvert (>= 21,3)' end                                       as statut,
       count(*)                                                                    as feux,
       round(100.0 * avg((v.jour is not null)::int), 0)                            as pct_vacances,
       round(100.0 * avg((f.mois_alerte between 3 and 5)::int), 0)                 as pct_printemps,
       round(100.0 * avg((extract(isodow from f.date_alerte) in (6, 7))::int), 0)  as pct_week_end,
       round(100.0 * avg((extract(hour from f.heure_alerte) between 14 and 17)::int), 0) as pct_14h_18h,
       round(100.0 * avg((f.surface_parcourue_ha >= 1)::int), 0)                   as pct_1ha_ou_plus,
       round(100.0 * avg((f.nom_commune = 'Fontainebleau')::int), 0)               as pct_fontainebleau
from marts.fait_feux f
join marts.fait_danger_jour d on d.code_departement = f.code_departement and d.jour = f.date_alerte
left join vac v on v.jour = f.date_alerte
where f.code_departement = :'departement'
group by 1
order by 1;

\echo '=== 3. Jours d alerte (IFM >= 21,3) : avec ou sans feu'
with vac as (
    select jour
    from staging.stg_vacances_scolaires
    where vacances_zone_c and not confinement and not sorties_limitees_10_km
)
select d.jour_avec_feu,
       count(*)                                                              as jours,
       round(avg(d.ifm_max), 1)                                              as ifm_moyen,
       round(100.0 * avg((v.jour is not null)::int), 0)                      as pct_vacances,
       round(100.0 * avg((d.jour_semaine in (6, 7))::int), 0)                as pct_week_end,
       round(100.0 * avg((d.mois between 6 and 9)::int), 0)                  as pct_ete
from marts.fait_danger_jour d
left join vac v on v.jour = d.jour
where d.code_departement = :'departement' and d.ifm_max >= 21.3
group by 1
order by 1;

\echo '=== 4. Seuil seul, seuil + vacances, seuil + printemps : précision, rappel, score F1'
-- précision = part des jours d alerte qui ont vu un feu ; rappel = part des feux couverts ;
-- F1 = 2 × précision × rappel / (précision + rappel) : un seul chiffre qui pèse les deux erreurs.
with vac as (
    select jour
    from staging.stg_vacances_scolaires
    where vacances_zone_c and not confinement and not sorties_limitees_10_km
),
jours as (
    select d.*, (v.jour is not null) as vacances,
           extract(month from d.jour) between 3 and 5 as printemps
    from marts.fait_danger_jour d
    left join vac v on v.jour = d.jour
    where d.code_departement = :'departement'
),
regles as (
    select 'A. IFM >= 21,3 (seuil seul)'                        as regle, j.*, (ifm_max >= 21.3) as alerte from jours j
    union all
    select 'B. IFM >= 11,2 (seuil seul)', j.*, (ifm_max >= 11.2) from jours j
    union all
    select 'C. IFM >= 21,3, ou >= 11,2 en vacances scolaires', j.*,
           (ifm_max >= 21.3 or (ifm_max >= 11.2 and vacances)) from jours j
    union all
    select 'D. IFM >= 21,3, ou >= 11,2 au printemps (mars-mai)', j.*,
           (ifm_max >= 21.3 or (ifm_max >= 11.2 and printemps)) from jours j
    union all
    select 'E. IFM >= 38 (seuil haut seul)', j.*, (ifm_max >= 38) from jours j
),
bilan as (
    select regle,
           count(*) filter (where alerte)                         as jours_alerte,
           count(*) filter (where alerte and jour_avec_feu)       as alertes_avec_feu,
           sum(nb_feux) filter (where alerte)                     as feux_couverts,
           sum(nb_feux)                                           as feux
    from regles
    group by regle
)
select regle, jours_alerte, feux_couverts, feux,
       round(alertes_avec_feu::numeric / nullif(jours_alerte, 0), 3)   as precision,
       round(feux_couverts::numeric / nullif(feux, 0), 3)              as rappel,
       round(2 * (alertes_avec_feu::numeric / nullif(jours_alerte, 0)) * (feux_couverts::numeric / nullif(feux, 0))
             / nullif(alertes_avec_feu::numeric / nullif(jours_alerte, 0) + feux_couverts::numeric / nullif(feux, 0), 0), 3) as f1
from bilan
order by regle;

\echo '=== 5. Feux par jour, à niveau de danger égal : printemps (mars-mai) ou reste de l année'
select case when d.ifm_max < 11.2 then '1. [0 ; 11,2['
            when d.ifm_max < 21.3 then '2. [11,2 ; 21,3['
            else '3. [21,3 ; +inf[' end                               as ifm,
       extract(month from d.jour) between 3 and 5                     as printemps,
       count(*)                                                       as jours,
       sum(d.nb_feux)                                                 as feux,
       round(sum(d.nb_feux)::numeric / count(*), 3)                   as feux_par_jour
from marts.fait_danger_jour d
where d.code_departement = :'departement'
group by 1, 2
order by 1, 2;

\echo '=== 6. Gain de la règle D (printemps) par année : est-il régulier ?'
-- jours_ajoutes / feux_ajoutes : jours de printemps avec 11,2 <= IFM < 21,3, et leurs feux.
-- rappel_A / rappel_D : part des feux de l année couverts par chaque règle.
select extract(year from d.jour)::int                                                       as annee,
       count(*) filter (where d.ifm_max >= 11.2 and d.ifm_max < 21.3
                          and extract(month from d.jour) between 3 and 5)                    as jours_ajoutes,
       coalesce(sum(d.nb_feux) filter (where d.ifm_max >= 11.2 and d.ifm_max < 21.3
                          and extract(month from d.jour) between 3 and 5), 0)                as feux_ajoutes,
       sum(d.nb_feux) filter (where extract(month from d.jour) between 3 and 5)             as feux_printemps,
       sum(d.nb_feux)                                                                        as feux_annee,
       round(100.0 * coalesce(sum(d.nb_feux) filter (where d.ifm_max >= 21.3), 0)
             / nullif(sum(d.nb_feux), 0), 0)                                                 as rappel_a_pct,
       round(100.0 * coalesce(sum(d.nb_feux) filter (where d.ifm_max >= 21.3
                 or (d.ifm_max >= 11.2 and extract(month from d.jour) between 3 and 5)), 0)
             / nullif(sum(d.nb_feux), 0), 0)                                                 as rappel_d_pct
from marts.fait_danger_jour d
where d.code_departement = :'departement'
group by 1
order by 1;
