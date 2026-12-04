-- Règle Q03 : l'année du feu correspond à l'année de sa date de première alerte.
-- Le test échoue s'il renvoie au moins une ligne.
select id_feu, annee, date_alerte
from {{ ref('stg_bdiff_incendies') }}
where annee <> extract(year from date_alerte)