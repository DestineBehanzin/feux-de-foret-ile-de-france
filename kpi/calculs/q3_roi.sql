-- Q3 · ROI de la recommandation Q3-12 : seuil 21,3 gardé + vigilance de printemps.
-- Auteure : Sandrine YAO. Lancement :
--   Get-Content kpi\calculs\q3_roi.sql | docker compose exec -T postgres psql -U pipeline -d warehouse -v departement=77
--
-- Règle simulée sur 2020-2025 (marts.fait_danger_jour, IFM du département = maximum des mailles, D39) :
-- de mars à mai, on compte les feux partis un jour où l'IFM est entre 11,2 et 21,3 (feux que le seuil rate).
-- Dès que ce compte atteint N dans l'année, la vigilance s'ouvre le lendemain : l'alerte se déclenche dès 11,2
-- jusqu'au 31 mai. Le reste de l'année, seuil 21,3 inchangé.
-- On compare N = 3 et N = 5 à la règle « abaisser à 11,2 chaque printemps » (règle D de q3_residus.sql).
-- Coût = jours d'alerte ajoutés ; gain = feux partis ces jours-là (couverts par l'alerte, pas forcément évités).

\echo '=== 1. Par année : jours d alerte ajoutés et feux couverts en plus'
with printemps as (
    select
        jour,
        extract(year from jour)::int                                   as annee,
        ifm_max,
        nb_feux,
        (ifm_max >= 11.2 and ifm_max < 21.3)                           as jour_moyen
    from marts.fait_danger_jour
    where code_departement = :'departement'
      and extract(month from jour) between 3 and 5
),
cumul as (
    select
        *,
        -- feux « ratés » des jours précédents de la même année (le jour même n'est pas encore connu)
        coalesce(sum(case when jour_moyen then nb_feux else 0 end) over (
            partition by annee order by jour rows between unbounded preceding and 1 preceding), 0) as rates_avant
    from printemps
),
regles as (
    select annee, jour, jour_moyen, nb_feux, 'Vigilance N = 3' as regle, rates_avant >= 3 as active from cumul
    union all
    select annee, jour, jour_moyen, nb_feux, 'Vigilance N = 5', rates_avant >= 5 from cumul
    union all
    select annee, jour, jour_moyen, nb_feux, 'Chaque printemps (règle D)', true from cumul
)
select
    regle,
    annee,
    min(jour) filter (where active)                                    as ouverture,
    count(*) filter (where active and jour_moyen)                      as jours_ajoutes,
    coalesce(sum(nb_feux) filter (where active and jour_moyen), 0)     as feux_couverts_en_plus
from regles
group by regle, annee
order by regle, annee;

\echo '=== 2. Bilan 2020-2025 : coût, gain et condition de rentabilité'
with printemps as (
    select
        jour,
        extract(year from jour)::int                                   as annee,
        nb_feux,
        (ifm_max >= 11.2 and ifm_max < 21.3)                           as jour_moyen
    from marts.fait_danger_jour
    where code_departement = :'departement'
      and extract(month from jour) between 3 and 5
),
cumul as (
    select
        *,
        coalesce(sum(case when jour_moyen then nb_feux else 0 end) over (
            partition by annee order by jour rows between unbounded preceding and 1 preceding), 0) as rates_avant
    from printemps
),
regles as (
    select jour_moyen, nb_feux, 'Vigilance N = 3' as regle, rates_avant >= 3 as active from cumul
    union all
    select jour_moyen, nb_feux, 'Vigilance N = 5', rates_avant >= 5 from cumul
    union all
    select jour_moyen, nb_feux, 'Chaque printemps (règle D)', true from cumul
),
bilan as (
    select
        regle,
        count(*) filter (where active and jour_moyen)                  as jours_ajoutes,
        coalesce(sum(nb_feux) filter (where active and jour_moyen), 0) as feux_couverts_en_plus
    from regles
    group by regle
),
reference as (
    select
        count(*) filter (where ifm_max >= 21.3)                        as jours_alerte_actuels,
        sum(nb_feux) filter (where ifm_max >= 21.3)                    as feux_couverts_actuels,
        sum(nb_feux)                                                   as feux_total
    from marts.fait_danger_jour
    where code_departement = :'departement'
)
select
    b.regle,
    b.jours_ajoutes,
    round(b.jours_ajoutes / 6.0, 1)                                    as jours_ajoutes_par_an,
    b.feux_couverts_en_plus,
    round(100.0 * b.jours_ajoutes / r.jours_alerte_actuels, 0)         as hausse_jours_alerte_pct,
    round(100.0 * r.feux_couverts_actuels / r.feux_total, 1)           as rappel_actuel_pct,
    round(100.0 * (r.feux_couverts_actuels + b.feux_couverts_en_plus) / r.feux_total, 1) as rappel_avec_regle_pct,
    -- condition : un feu couvert en plus « coûte » ce nombre de jours d'alerte
    round(b.jours_ajoutes::numeric / nullif(b.feux_couverts_en_plus, 0), 1) as jours_par_feu_couvert
from bilan b cross join reference r
order by b.jours_ajoutes;
