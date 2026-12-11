-- Règle Q19 : les 77 mailles de l'emprise Île-de-France sont présentes chaque jour.
select jour, count(*) as nb_mailles
from {{ ref('stg_ifm') }}
group by jour
having count(*) <> 77