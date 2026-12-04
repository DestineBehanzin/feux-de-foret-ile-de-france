-- Règle Q14 : les 507 communes de Seine-et-Marne sont présentes.
select count(*) as nb_communes_77
from {{ ref('stg_communes') }}
where code_departement = '77'
having count(*) <> 507