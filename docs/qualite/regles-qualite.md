# Règles de qualité — BDIFF, Admin Express, IFM

Responsable : Sandrine YAO (qualité et conformité) · Tickets QUA-4 (règles en requêtes de test), QUA-7 (exécution), QUA-8 (barrière de qualité) et QUA-9 (rapport) · Version du 2026-12-01

> Périmètre recentré sur les 3 sources demandées par le professeur : **BDIFF, IFM, Admin Express**.
> Requêtes : `src/pipeline/quality/regles_qualite.sql`. Elles s'exécutent sur la couche brute (`raw.csv_records`) et seront reportées sur le staging dès qu'il existe.

## Exécution automatique et rapport

Après chaque ingestion, l'asset Dagster **`rapport_qualite`** (groupe `qualite`) exécute les règles :

- **Rapport (QUA-9)** : le tableau règle, source, dimension, sévérité, mesure, seuil, résultat et décision s'affiche dans les métadonnées du run Dagster. Il est aussi enregistré dans `audit.quality_results`, une ligne par règle et par exécution, ce qui permet de suivre la qualité dans le temps.
- **Barrière de qualité (QUA-8)** : une règle **block** en ÉCHEC fait échouer l'exécution (run rouge, avec la règle, la mesure et le seuil dans le message). Une règle **warn** en ÉCHEC est signalée dans le journal du run, sans arrêter.
- Testé sur un cas d'échec : une commune du 77 supprimée fait échouer le run avec « Barrière de qualité : Q14 (Admin Express, mesure 506, seuil = 507) ».

Consulter l'historique :

```sql
SELECT executed_at, regle, resultat, mesure, seuil
FROM audit.quality_results
ORDER BY executed_at DESC, regle;
```

## Données de référence pour les seuils

| Source | Fichier | Contenu |
|---|---|---|
| BDIFF | `Incendies.csv`, export France entière 2020-2025, type de feu F | 16 356 feux, dont 209 dans le 77 |
| Admin Express | `communes_idf.csv` (WFS IGN, `ADMINEXPRESS-COG.LATEST:commune`) | 1 266 communes d'Île-de-France, dont 507 dans le 77 |
| IFM Copernicus | `ifm_idf.csv` produit par `scripts/ifm/convertir_ifm.py` (EWDS `cems-fire-historical-v1`, FWI, grille 0,25°) | 2024 profilé : 366 jours × 77 mailles, 0 valeur vide ; 2020-2025 en cours de téléchargement |

## Règles

Sévérité : **block** = l'échec doit arrêter le chargement ; **warn** = l'échec déclenche une alerte, le chargement continue.

| N° | Source | Dimension | Sélecteur | Prédicat | Seuil | Justification du seuil (profil) | Sévérité | Décision |
|---|---|---|---|---|---|---|---|---|
| Q01 | BDIFF | Complétude (champ) | Toutes les lignes | `Année`, `Numéro`, `Département`, `Code INSEE`, `Date de première alerte` non vides | 0 ligne en défaut | 0 vide sur 16 356 ; sans ces champs, un feu ne se rattache ni à un lieu ni à un jour (règle R1) | block | Rejeter la ligne |
| Q02 | BDIFF | Unicité | Toutes les lignes | Une seule ligne par (`Année`, `Département`, `Numéro`) | 0 doublon | 0 doublon ; **sans l'année, 166 doublons** : le numéro est réutilisé d'une année à l'autre | block | Arrêter le chargement |
| Q03 | BDIFF | Validité | Toutes les lignes | `Année` = année de `Date de première alerte` | 0 | 0 incohérence | block | Rejeter la ligne |
| Q04 | BDIFF | Validité | Toutes les lignes | 0 ≤ `Surface forêt (m2)` ≤ `Surface parcourue (m2)` | 0 | 0 ; la forêt brûlée est une partie de la surface parcourue | warn | Alerter, garder la ligne |
| Q05 | BDIFF | Complétude (champ) | Feux du 77, toute la période | Part de `Nature` renseignée | ≥ 40 % | 46,9 % sur 2020-2025 ; par année, de 5,6 % (2023) à 74,2 % (2020) : seuil sur la période, pas par année | warn | Alerter : causes non interprétables |
| Q06 | BDIFF × Admin Express | Intégrité référentielle | Feux des départements 75, 77, 78, 91, 92, 93, 94, 95 | `Code INSEE` présent dans Admin Express | 0 absent | 0 absent ; un code absent signale une commune fusionnée | warn | Alerter, rattacher via la table de passage du COG |
| Q07 | BDIFF | Complétude (population) | Départements 77, 78, 91, 95 | Au moins un feu sur la période | 0 département absent | 77 : 209, 91 : 35, 78 : 4, 95 : 1. 75, 92, 93, 94 exclus : territoire de la BSPP, absent de la BDIFF | warn | Alerter : département absent |
| Q08 | BDIFF | Complétude (population) | Feux du 77, par année | Au moins un feu chaque année de l'export | 0 année sans feu | minimum 10 feux (2024) | warn | Alerter : vérifier l'export |
| Q09 | BDIFF | Complétude (période) | Toutes les lignes | Jour de l'année du dernier feu de l'export | ≥ 335 (1er décembre) | dernier feu le 31/12/2025 ; chaque année se termine après le 24/12 | warn | Alerter : export tronqué |
| Q10 | BDIFF | Exactitude | Feux du 77 | Part de « Données partielles ou non valides » | ≤ 5 % | 2,4 % (5 feux sur 209) | warn | Alerter, signaler la limite |
| Q11 | Admin Express | Unicité | Toutes les communes | Un seul enregistrement par `code_insee` | 0 doublon | 0 doublon | block | Arrêter le chargement |
| Q12 | Admin Express | Validité | Toutes les communes | `code_insee` sur 5 chiffres | 0 | 0 | block | Arrêter le chargement |
| Q13 | Admin Express | Cohérence | Toutes les communes | `code_insee_du_departement` = 2 premiers caractères du `code_insee` | 0 | 0 | block | Arrêter le chargement |
| Q14 | Admin Express | Complétude (population) | Communes du 77 | Nombre de communes | = 507 | 507 ; une commune manquante ferait perdre ses feux à la jointure | block | Arrêter : fusion ou extraction incomplète |
| Q15 | Admin Express | Complétude (population) | Toutes les communes | Nombre de départements | = 8 | 8 (75, 77, 78, 91, 92, 93, 94, 95) | block | Arrêter : département manquant |
| Q16 | Admin Express | Validité | Toutes les communes | `population` > 0 | 0 | 0 ; population 2023 (2022 pour 46 communes) | warn | Alerter : ratio par habitant impossible |

### Règles IFM

| N° | Source | Dimension | Sélecteur | Prédicat | Seuil | Justification du seuil (profil) | Sévérité | Décision |
|---|---|---|---|---|---|---|---|---|
| Q17 | IFM | Unicité | Toutes les lignes | Une seule valeur par (jour, latitude, longitude) | 0 doublon | 0 doublon en 2024 ; un doublon fausserait la moyenne départementale | block | Arrêter le chargement |
| Q18 | IFM | Complétude (période) | Toutes les lignes | Nombre de jours manquants entre le premier et le dernier jour | 0 | 366 jours sur 366 en 2024 ; un trou fausserait le compte des jours de danger | block | Arrêter : série incomplète |
| Q19 | IFM | Complétude (population) | Chaque jour | Nombre de mailles présentes | 77 chaque jour | 77 mailles (7 latitudes × 11 longitudes) sur l'emprise 48,0-49,5° N × 1,25-3,75° E | block | Arrêter : maille disparue |
| Q20 | IFM | Validité | Toutes les lignes | `fwi` renseigné et ≥ 0 | 0 | 0 valeur vide en 2024 ; le FWI est positif par construction | warn | Alerter, exclure la valeur |
| Q21 | IFM | Complétude (période) | Toutes les lignes | Le fichier couvre du 01/01/2020 au 31/12/2025 | couvert | période de l'export BDIFF retenu | warn | Alerter : période plus courte que la BDIFF |

Tant que l'IFM n'est pas chargé, les règles Q17 à Q21 affichent **NON EXÉCUTABLE**.

> Limite : Copernicus annonce qu'à partir du 16/11/2026 ce jeu de données n'est plus mis à jour « jusqu'à nouvel ordre » (nouvelle configuration MARS nécessaire). La fin de l'année 2026 risque de manquer.

## Validation de schéma juste après le chargement (QUA-5)

Avant les règles Q01 à Q21, le rapport de qualité exécute `src/pipeline/quality/regles_schema.sql`. Ces règles vérifient que chaque enregistrement chargé contient **les colonnes dont la couche staging a besoin**. Un export dont une colonne a été renommée ou supprimée arrête le pipeline avant le nettoyage, avec la cause exacte.

| N° | Source | Prédicat | Seuil | Sévérité | Décision |
|---|---|---|---|---|---|
| S01 | BDIFF | Chaque feu contient les 11 colonnes utilisées par `stg_bdiff_incendies` (Année, Numéro, Département, Code INSEE, Nom de la commune, Date de première alerte, Surface parcourue (m2), Surface forêt (m2), Nature, Précision des surfaces, Précision de la donnée) | 0 | block | Arrêter : colonne attendue absente ou renommée |
| S02 | IFM | Chaque ligne contient `date`, `latitude`, `longitude`, `fwi` | 0 | block | Arrêter : colonne attendue absente ou renommée |
| S03 | Admin Express (communes) | Chaque commune contient les 7 colonnes utilisées par `stg_communes` | 0 | block | Arrêter : colonne attendue absente ou renommée |
| S04 | Admin Express (départements) | Chaque département contient les 6 colonnes utilisées par `stg_departements` | 0 | block | Arrêter : colonne attendue absente ou renommée |
| S05 | Sources socle | Nombre de colonnes inchangé : BDIFF 24, IFM 4, communes 7, départements 6 | 0 | warn | Alerter : colonne ajoutée ou retirée, vérifier le nouvel export |

S05 n'est qu'une alerte : une colonne **ajoutée** ne casse pas le nettoyage, qui l'ignore, mais elle doit être examinée. Une colonne **manquante** casse le nettoyage, d'où le blocage par S01 à S04.

Exécution du 05/12/2026 : **26 règles exécutées (S01 à S05 et Q01 à Q21), 26 OK**. Contre-épreuve : la colonne `Code INSEE` a été renommée en `Code commune` sur 3 feux. Résultat : **S01 en ÉCHEC (mesure 3), exécution arrêtée, dbt non lancé**. Les données ont ensuite été restaurées et l'exécution suivante est repassée à 26 OK.
## Résultat de l'exécution (QUA-7)

Exécution du 01/12/2026 sur l'export BDIFF 2020-2025 et `communes_idf.csv` : **16 règles BDIFF et Admin Express exécutées, 16 OK, 0 échec**. Règles IFM testées sur un jeu d'essai (2024) : Q17 à Q20 OK, Q21 en échec attendu (une seule année).

Test des règles sur des erreurs injectées (transaction annulée) : code INSEE vidé, clé en double, année incohérente, surface forêt trop grande, commune du 77 supprimée, population à 0. **Q01, Q02, Q03, Q04, Q06, Q14 et Q16 passent bien en ÉCHEC.** Pour l'IFM (jour supprimé, maille supprimée, FWI négatif, doublon) : **Q17, Q18, Q19 et Q20 passent en ÉCHEC.**

## Ce que ces règles ne permettent pas d'affirmer

- Que **tous les feux** sont dans la BDIFF : un feu jamais saisi est invisible. Exemple : 4 feux dans le 78 contre 209 dans le 77 sur six ans. Est-ce une différence réelle ou une saisie inégale ?
- Que les **surfaces** sont exactes : elles sont presque toutes estimées.
- Que la **cause** est juste : elle est déclarative, et absente pour plus de la moitié des feux certaines années.
- Que les départements 75, 92, 93, 94 n'ont **aucun feu** : ils ne sont simplement pas couverts par la BDIFF (BSPP).
