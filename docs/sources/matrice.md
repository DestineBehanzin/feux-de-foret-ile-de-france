# Matrice questions × sources

Les questions du groupe sont numérotées dans `docs/specification.md` (section 2). Une colonne par source de l'inventaire. Chaque degré cite la colonne du fichier ou la rubrique de la fiche qui le justifie.

Degrés : **complet**, **partiel**, **absent**, **inconnu** (pas vérifié dans le fichier ou sa documentation).

## 1. Nos questions individuelles et les questions du groupe

Quand deux membres ont posé la même question, on les fusionne et on garde les deux auteurs.

| Question individuelle | Auteur | Fusionnée avec | Devient | Journal |
|---|---|---|---|---|
| Quels sont les moyens dont dispose le SDIS de Seine-et-Marne pour lutter au mieux contre les départs de feu ? | Destiné, Q1 | Sandrine, Q2 | **Q1** | D19 |
| Où sont concentrés ces moyens à ce jour ? | Destiné, Q2 | — | **Q1** | D19 |
| Quels sont les moyens mis en place pour mieux lutter contre les départs de feu ? | Sandrine, Q2 | Destiné, Q1 | **Q1** | D14, D19 |
| Quels sont les impacts des moyens utilisés par le SDIS pour lutter contre les feux de forêt ? | Audrey, Q1 | — | **Q1** pour les moyens ; l'impact est écarté | D21 |
| Quels sont les indicateurs de feux de forêt ? | Sandrine, Q1 | — | **Q1** et **Q4** | D14 |
| Quel est le seuil actuel de la Météo des forêts à partir duquel sont déclenchés les dispositifs ? | Audrey, Q3 | Destiné, Q4 | **Q2** et **Q3** | D15, D19 |
| Quelle est la marge de l'indice actuel ? | Destiné, Q4 | Audrey, Q3 | **Q3** | D15, D19 |
| Comment calcule-t-on l'indice ? | Destiné, Q3 | Audrey, Q4 | **Q4** ; la méthode va au glossaire | D22 |
| Qu'est-ce qui influence l'indice qui permet de déterminer l'apparition ou non d'un feu de forêt ? | Audrey, Q4 | Destiné, Q3 | **Q4** | D22 |
| Quels sont les niveaux de la Météo des forêts ? | Audrey, Q2 | Sandrine, Q3 | Écartée : on connaît déjà la réponse (niveaux 1 à 4) | D14 |
| Quels sont les niveaux d'indice disponibles ? Y a-t-il des données disponibles ? | Sandrine, Q3 | Audrey, Q2 | Écartée : même raison | D14 |
| Où peut-on avoir les données sur les indices ? | Sandrine, Q4 | — | Écartée : archives data.gouv.fr et API Météo-France | D14 |

La comparaison du 77 avec la région et la France (Q4) vient de la commande. Aucune question individuelle ne la pose, mais nos sections 4 la demandent.

## 2. Sources prioritaires

BDIFF, IFM et Admin Express, sur conseil de la prof (D26).

| Question | BDIFF | IFM Copernicus | Admin Express |
|---|---|---|---|
| Q1 | **Partiel** : `Code INSEE`, `Date de première alerte`, `Nature` disent où, quand et pourquoi partent les feux. Rien sur les moyens, pas de 2026 | **Absent** : fiche, « Grain » : maille de 0,25°, ne localise pas les feux | **Partiel** : `code_insee`, `population` : les communes, sans feux ni moyens |
| Q2 | **Partiel** : `Date de première alerte` date chaque feu, mais un seul jour orange dans le 77 en 2024-2025, et pas de 2026 | **Partiel** : `Fire weather index` chaque jour depuis 1940 : un seuil sur 20 ans est possible, mais c'est un IFM, pas un niveau. Pas encore téléchargé | **Absent** : `code_insee`, `population` : pas de date |
| Q3 | **Partiel** : `Date de première alerte`, `Code INSEE` : feux datés et localisés, mais pas le seuil appliqué | **Partiel** : `Fire weather index` toute l'année : seule source qui couvre le printemps | **Partiel** : `code_insee` : délimiter le massif par communes |
| Q4 | **Complet** : `Département`, `Date de première alerte`, `Surface parcourue (m2)` pour toute la France (2 541 feux en 2025) | **Partiel** : fiche, « Emprise » : monde, mais pas encore téléchargé | **Partiel** : `population`, `geometrie` pour les ratios |

## 3. Sources en bonus

Utiles, mais traitées seulement s'il reste du temps (D26).

| Question | Météo des forêts | BD Forêt V2 | Comptes des SDIS (OFGL) | Jours fériés | Vacances scolaires | Arrêtés préfectoraux 77 |
|---|---|---|---|---|---|---|
| Q1 | **Absent** : un seul niveau par département (`num_dep`) | **Partiel** : `code_tfv`, `geom` donnent la surface de forêt par commune | **Partiel** : `Agrégat` et `Montant` : les moyens financiers du SDIS, pas leur répartition dans le 77 | **Partiel** : `date` : jours de forte fréquentation | **Partiel** : `date`, `vacances_zone_c` : jours de forte fréquentation | **Inconnu** : fiche, « Période » et « Volumétrie » non vérifiées, table pas encore relevée |
| Q2 | **Partiel** : `niveau_j1` complet pour le 77, mais un seul jour orange en 2024-2025 | **Absent** : `code_tfv`, `geom` : pas de date | **Absent** : `Exercice` : un compte par an | **Partiel** : `date` : tester « niveau + jour férié » | **Partiel** : `date`, `vacances_zone_c` : tester « niveau + vacances » | **Inconnu** : fiche, « Période » et « Volumétrie » non vérifiées, table pas encore relevée |
| Q3 | **Partiel** : `niveau_j1`, `niveau_j2` disent ce qui était annoncé, pas le seuil du SDIS ; juin à septembre seulement | **Partiel** : `code_tfv`, `geom` : poids du massif de Fontainebleau | **Absent** : `Exercice` : un compte par an | **Partiel** : `date` : feux par indice bas un jour férié | **Partiel** : `date`, `vacances_zone_c` : feux par indice bas pendant les vacances | **Inconnu** : fiche, « Période » et « Volumétrie » non vérifiées, table pas encore relevée |
| Q4 | **Complet** : `num_dep`, `niveau_j1` pour les 96 départements, chaque jour des saisons 2024 à 2026 | **Partiel** : `code_tfv`, `essence` : la végétation, extraite pour le 77 seulement | **Partiel** : `Montant en € par habitant` pour 97 départements ; pas la BSPP | **Absent** : `date`, `nom_jour_ferie` : même calendrier partout, rien à comparer | **Absent** : `vacances_zone_c` : des zones scolaires, pas de feux ni d'indice | **Absent** : fiche, « Emprise » : 77 seulement |

## 4. Sources de l'inventaire écartées

| Question | Interventions SDIS | Statistiques nationales des SDIS | Forêts publiques | PPFCI / PDPFCI | Stratégie nationale | Pyronear | EFFIS |
|---|---|---|---|---|---|---|---|
| Q1 | **Partiel** : `Feux de végétations`, `Total interventions` par département et par an : l'activité, pas les moyens | **Partiel** : `Effectif SPP-SPM`, `Effectif SPV-SPR` par département, 2024 seulement, en PDF | **Inconnu** : fiche, « Grain : Inconnu » | **Inconnu** : fiche, « Grain : non vérifiée » | **Partiel** : fiche, « Mode d'accès » : page web, moyens décrits pour toute la France | **Partiel** : `partner` = « SDIS 77 » et `camera` : des caméras, pas la liste des moyens | **Inconnu** : pas téléchargeable (D06) |
| Q2 | **Absent** : fiche, « Grain » : un département par an | **Absent** : annexes : `Interventions` et effectifs, rien sur le niveau de danger | **Inconnu** : fiche, « Grain : Inconnu » | **Inconnu** : fiche, « Grain : non vérifiée » | **Inconnu** : fiche, « Grain : à compléter » | **Absent** : fiche, « Grain » : une ligne = une image | **Inconnu** : pas téléchargeable (D06) |
| Q3 | **Absent** : fiche, « Grain » : un département par an | **Absent** : annexes : `Interventions` et effectifs, rien sur le niveau de danger | **Inconnu** : fiche, « Grain : Inconnu » | **Inconnu** : fiche, « Grain : non vérifiée » | **Inconnu** : fiche, « Grain : à compléter » | **Absent** : fiche, « Grain » : une ligne = une image | **Inconnu** : pas téléchargeable (D06) |
| Q4 | **Partiel** : `Feux de végétations` comparable entre départements, mais végétation ≠ forêt | **Partiel** : `Effectif SPP-SPM`, `Effectif SPV-SPR` comparables, 2024 seulement | **Inconnu** : fiche, « Grain : Inconnu » | **Inconnu** : fiche, « Grain : non vérifiée » | **Inconnu** : fiche, « Grain : à compléter » | **Absent** : fiche, « Grain : une ligne = une image » | **Inconnu** : pas téléchargeable (D06) |

## 5. Degrés différents entre nos matrices, et arbitrage

Quand nos degrés n'étaient pas les mêmes, on est retourné au fichier ou à la fiche (D20).

| Case | Degrés proposés | Arbitrage | Ce qui tranche |
|---|---|---|---|
| Interventions SDIS × Q1 | complet / partiel | **Partiel** | `interventions2024.csv` : une ligne par département et par an ; on compte des interventions, pas des moyens |
| PPFCI / PDPFCI × Q1 | complet / inconnu | **Inconnu** | Fiche : « Grain : non vérifiée », le plan du 77 n'a pas été lu |
| Statistiques nationales des SDIS × Q1 | complet / partiel | **Partiel** | Annexes de l'édition 2025 (p. 68-69) : effectifs 2024 seulement, ni engins ni casernes |
| BD Forêt V2 × Q4 | complet / partiel | **Partiel** | Fiche : `code_tfv`, `tfv_g11`, `essence` décrivent la végétation, pas l'indice |
| Météo des forêts × Q3 | inconnu / partiel | **Partiel** | Colonnes `date`, `num_dep`, `niveau_j1`, `niveau_j2` : le niveau, sans seuil ni marge |

## 6. Lecture dans les deux sens

**Questions sans source « complet »** : Q1, Q2 et Q3. Leurs décisions sont dans la section 7.

**Sources sans question** :

- **Pyronear** : ne répond à aucune de nos questions (D12). Elle pourrait servir une question qu'on n'a pas posée : les caméras du SDIS 77 couvrent-elles les communes où partent les feux ?
- **Interventions SDIS** : gardée comme contexte (D11). Elle pourrait dire quelle part de l'activité du SDIS 77 représentent les feux de végétation.
- **EFFIS** : inaccessible (D06).
- **Forêts publiques, PPFCI / PDPFCI, Stratégie nationale** : cases « inconnu », à vérifier avant de décider (D10).

## 7. Manques et décisions

| Question | Ce qui manque | Décision | Journal |
|---|---|---|---|
| Q1 | Où sont les moyens (casernes, engins) et ce qu'ils coûtent | **Approximer** : « où » avec BDIFF, BD Forêt et Admin Express ; « moyens » avec l'OFGL (en euros) | D07, D08 |
| Q1 | L'impact des moyens utilisés | **Renoncer** : pas mesurable avec des données publiques | D21 |
| Q2 | Assez de jours orange avec des feux | **Approximer** : seuil cherché sur l'IFM 2006-2025, puis traduit en niveau avec la Météo des forêts | D04 |
| Q2 | Les dates d'activation et le coût du dispositif actuel | **Renoncer** : données internes du SDIS ; le coût est compté en jours d'activation | D02 |
| Q3 | Le seuil appliqué aujourd'hui par le SDIS 77, et sa marge | **Renoncer** à le connaître : on teste tous les seuils possibles | D15 |
| Q4 | La méthode de calcul de l'indice | **Collecter** : documentation de Météo-France, reprise au glossaire | D22 |
| Q2, Q3 | Les feux de l'été 2026 | **Approximer** : étude de cas (Météo des forêts, arrêtés préfectoraux) | D05 |
| Q1, Q2, Q3 | Le contenu des arrêtés préfectoraux | **Collecter** : relevé à la main, 2024-2026 | D09 |

Cases « inconnu » à vérifier d'abord : Forêts publiques, PPFCI / PDPFCI, Stratégie nationale, EFFIS (D06, D10).
