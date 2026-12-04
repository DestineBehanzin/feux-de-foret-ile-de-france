-- Règle Q18 : aucun jour manquant entre le premier et le dernier jour de la série IFM.
select (max(jour) - min(jour) + 1) - count(distinct jour) as jours_manquants
from {{ ref('stg_ifm') }}
having (max(jour) - min(jour) + 1) - count(distinct jour) <> 0