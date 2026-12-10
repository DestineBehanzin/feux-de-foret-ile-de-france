-- Verdict de l'hypothèse stratégique (kpi/diagnostic-et-objectifs-retenus.md, section 3).
-- Mesure sur l'IFM 2020-2025, Seine-et-Marne, saisons de juin à septembre.
-- Jour d'alerte : ifm_max >= 21,3 (journal D39 et D40). Un feu compte le jour de sa date de première alerte.
-- Couche lue : marts.fait_danger_jour et marts.fait_feux.
-- Lancement : psql -d warehouse -f kpi/calculs/verdict_hypothese.sql

-- 1. Jours d'alerte sans feu, et feux partis hors alerte, sur 2020-2025
with jours as (
    select * from marts.fait_danger_jour
    where code_departement = '77' and mois between 6 and 9
)
select
    count(*) filter (where ifm_max >= 21.3)                    as jours_alerte,
    count(*) filter (where ifm_max >= 21.3 and nb_feux = 0)    as jours_alerte_sans_feu,
    round(100.0 * count(*) filter (where ifm_max >= 21.3 and nb_feux = 0)
          / count(*) filter (where ifm_max >= 21.3), 1)        as pct_alerte_sans_feu,
    sum(nb_feux)                                               as feux_saison,
    sum(nb_feux) filter (where ifm_max < 21.3)                 as feux_hors_alerte,
    round(100.0 * sum(nb_feux) filter (where ifm_max < 21.3) / sum(nb_feux), 1) as pct_feux_hors_alerte
from jours;

-- 2. Par saison (une saison sous 10 jours d'alerte n'est pas lisible)
with jours as (
    select * from marts.fait_danger_jour
    where code_departement = '77' and mois between 6 and 9
)
select
    annee,
    count(*) filter (where ifm_max >= 21.3)                    as jours_alerte,
    count(*) filter (where ifm_max >= 21.3 and nb_feux = 0)    as jours_alerte_sans_feu,
    sum(nb_feux)                                               as feux,
    sum(nb_feux) filter (where ifm_max < 21.3)                 as feux_hors_alerte
from jours
group by annee
order by annee;

-- 3. Feux de 1 ha ou plus (journal D41) : combien sont partis hors alerte
select
    count(*)                                   as feux_1_ha_ou_plus,
    count(*) filter (where d.ifm_max < 21.3)   as hors_alerte
from marts.fait_feux as f
join marts.fait_danger_jour as d
    on d.code_departement = f.code_departement and d.jour = f.date_alerte
where f.code_departement = '77'
  and f.mois_alerte between 6 and 9
  and f.surface_parcourue_ha >= 1;
