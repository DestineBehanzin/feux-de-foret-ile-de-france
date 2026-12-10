-- Comptes des SDIS (OFGL), exercices 2012 à 2025 (source bonus, décision D42).
-- Format long : une ligne par exercice, budget et agrégat comptable. Montants en euros.
-- CBUDG = 1 : budget principal ; 3 : budget annexe.
with source as (
    select payload as p, ingestion_id
    from {{ source('raw', 'csv_records') }}
    where source_name = 'comptes_sdis_ofgl'
),

typee as (
    select
        (p->>'Exercice')::int                                           as exercice,
        p->>'Code Département'                                          as code_departement,
        p->>'Nom Département'                                           as nom_departement,
        p->>'Siren SDIS'                                                as siren_sdis,
        p->>'SIRET Budget'                                              as siret_budget,
        p->>'Libellé Budget'                                            as libelle_budget,
        case p->>'CBUDG' when '1' then 'principal' when '3' then 'annexe' else p->>'CBUDG' end as type_budget,
        p->>'Agrégat'                                                   as agregat,
        nullif(p->>'Montant', '')::numeric                              as montant_euros,
        nullif(p->>'Montant en € par habitant', '')::numeric            as montant_euros_par_habitant,
        nullif(p->>'Population totale SDIS', '')::int                   as population_sdis,
        row_number() over (
            partition by p->>'Exercice', p->>'SIRET Budget', p->>'Agrégat'
            order by ingestion_id desc
        ) as rang
    from source
)

select
    exercice || '_' || siret_budget || '_' || agregat   as id_compte,
    exercice,
    code_departement,
    nom_departement,
    siren_sdis,
    siret_budget,
    libelle_budget,
    type_budget,
    agregat,
    montant_euros,
    round(montant_euros_par_habitant, 2)                as montant_euros_par_habitant,
    population_sdis
from typee
where rang = 1
