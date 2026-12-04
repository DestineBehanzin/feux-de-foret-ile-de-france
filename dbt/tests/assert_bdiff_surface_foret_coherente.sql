-- Règle Q04 : 0 <= surface forêt <= surface parcourue.
{{ config(severity='warn') }}
select id_feu, surface_parcourue_ha, surface_foret_ha
from {{ ref('stg_bdiff_incendies') }}
where surface_foret_ha < 0
   or surface_foret_ha > surface_parcourue_ha