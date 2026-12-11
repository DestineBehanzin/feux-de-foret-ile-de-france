-- BDIFF : un feu par ligne, colonnes typées.
-- Nettoyage : texte vide -> NULL ; date et heure d'alerte séparées ; surfaces m² -> hectares ;
-- une ligne par feu (clé : année, département, numéro), la plus récente si le feu a été rechargé.
-- Colonnes sur les décès et les bâtiments écartées (aucune question ne les utilise : conformité, section 7).
with source as (
    select payload as p, ingestion_id
    from {{ source('raw', 'csv_records') }}
    where source_name like 'bdiff%'
),

typee as (
    select
        (p->>'Année')::int                                        as annee,
        p->>'Numéro'                                              as numero,
        p->>'Département'                                         as code_departement,
        p->>'Code INSEE'                                          as code_insee,
        nullif(p->>'Nom de la commune', '')                       as nom_commune,
        (p->>'Date de première alerte')::timestamp                as date_heure_alerte,
        round(nullif(p->>'Surface parcourue (m2)', '')::numeric / 10000, 4) as surface_parcourue_ha,
        round(nullif(p->>'Surface forêt (m2)', '')::numeric / 10000, 4) as surface_foret_ha,
        nullif(p->>'Nature', '')                                  as nature,
        nullif(p->>'Précision des surfaces', '')                  as precision_surfaces,
        nullif(p->>'Précision de la donnée', '')                  as precision_donnee,
        row_number() over (
            partition by p->>'Année', p->>'Département', p->>'Numéro'
            order by ingestion_id desc
        ) as rang
    from source
)

select
    annee || '-' || code_departement || '-' || numero     as id_feu,
    annee,
    numero,
    code_departement,
    code_insee,
    nom_commune,
    date_heure_alerte,
    date_heure_alerte::date                                as date_alerte,
    date_heure_alerte::time                                as heure_alerte,
    extract(month from date_heure_alerte)::int             as mois_alerte,
    surface_parcourue_ha,
    surface_foret_ha,
    nature,
    precision_surfaces,
    precision_donnee,
    code_departement in ('75', '77', '78', '91', '92', '93', '94', '95') as est_ile_de_france
from typee
where rang = 1