-- Indicateurs de l'objectif Q3 (kpi/02_fiches_indicateurs.md), mesurés sur la couche marts.
-- I1 : part des jours d'alerte (IFM maximum >= 21,3, classe « élevé » de l'EFFIS) sans feu.
-- G1 : part des feux partis un jour de danger faible (IFM maximum < 11,2).
-- Périmètre : saison du 1er juin au 30 septembre, une ligne par saison, puis 2020-2025 réunies.
-- Paramètre :departement (77 pour l'objectif, autre code pour le groupe de comparaison).
--
-- Lancement :
--   Get-Content kpi\calculs\q3_indicateurs.sql | docker exec -i pipeline_postgres sh -c 'psql -U $POSTGRES_USER -d $POSTGRES_DB -v departement=77'
select
    annee,
    count(*) filter (where ifm_max >= 21.3)                                    as jours_alerte,
    count(*) filter (where ifm_max >= 21.3 and not jour_avec_feu)              as alertes_sans_feu,
    round(100.0 * count(*) filter (where ifm_max >= 21.3 and not jour_avec_feu)
          / nullif(count(*) filter (where ifm_max >= 21.3), 0), 1)             as i1_pct,
    sum(nb_feux)                                                                as feux,
    coalesce(sum(nb_feux) filter (where ifm_max < 11.2), 0)                    as feux_danger_faible,
    round(100.0 * coalesce(sum(nb_feux) filter (where ifm_max < 11.2), 0)
          / nullif(sum(nb_feux), 0), 1)                                         as g1_pct
from marts.fait_danger_jour
where code_departement = :'departement'
  and mois between 6 and 9
group by rollup (annee)
order by annee;
