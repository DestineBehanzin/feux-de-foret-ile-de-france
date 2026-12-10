# Glossaire des indicateurs

Ce glossaire donne une seule définition à chaque terme utilisé dans les objectifs, les fiches indicateurs et l'application Streamlit, pour que le groupe, le SDIS et le lecteur du dossier parlent de la même chose. Chaque terme renvoie à la colonne ou à la règle qui le calcule.

Le glossaire général du projet (sources, pipeline, qualité) est dans la spécification. Ce fichier ne garde que les termes des indicateurs. Chaque membre ajoute les termes de sa question dans sa section.

---

## Termes de Q3 (Sandrine YAO)

### Le danger

| Terme | Définition | Calcul dans le pipeline |
|---|---|---|
| IFM | Indice forêt météo (*Fire Weather Index*) : danger d'incendie dû à la météo du jour (température, humidité, vent, pluie, avec la mémoire des jours précédents). Il ne mesure pas le risque qu'un feu parte. | Valeur journalière de Copernicus (EWDS), colonne `ifm` de `stg_ifm` |
| Maille | Case de la grille de l'IFM : 0,25° de côté, soit environ 28 km × 18 km en Île-de-France. Chaque commune est rattachée à la maille qui contient son centre. | `stg_communes_mailles_ifm` (`latitude_maille`, `longitude_maille`) |
| IFM du département | IFM le plus élevé parmi les mailles du département, pour un jour donné. Il suffit qu'une zone soit en danger pour que le département le soit. | `ifm_max` de `marts.fait_danger_jour` |
| Classe de danger | Un des six niveaux de l'EFFIS : très faible (< 5,2), faible (5,2 à 11,2), modéré (11,2 à 21,3), élevé (21,3 à 38), très élevé (38 à 50), extrême (≥ 50). La borne haute de chaque classe est exclue. | `classe_danger` (macro `classe_danger_effis` appliquée à `ifm_max`) |
| Danger faible | Classes « très faible » et « faible » : IFM du département inférieur à 11,2. Équivaut au niveau vert de la Météo des forêts. | `ifm_max < 11.2` |

### Les jours et les feux

| Terme | Définition | Calcul dans le pipeline |
|---|---|---|
| Saison | Du 1er juin au 30 septembre d'une année. Les indicateurs de Q3 se comparent saison contre saison. | `mois between 6 and 9` |
| Feu | Un incendie enregistré dans la BDIFF, compté une seule fois, le jour de sa date de première alerte, dans la commune indiquée. | `stg_bdiff_incendies` ; `nb_feux` par département et par jour |
| Jour avec feu | Jour où au moins un feu a été alerté dans le département. | `jour_avec_feu` (`nb_feux > 0`) |
| Seuil de déclenchement (N) | Valeur de l'IFM du département à partir de laquelle le dispositif renforcé est déclenché. Pour Q3 : N = 21,3, début de la classe « élevé », fixé avant de regarder les résultats. | Paramètre de `kpi/calculs/q3_indicateurs.sql` |
| Jour d'alerte | Jour où l'IFM du département atteint ou dépasse le seuil N : le dispositif renforcé aurait été déclenché. | `ifm_max >= 21.3` |
| Jour d'alerte sans feu | Jour d'alerte où aucun feu n'a été alerté dans le département. Ce n'est pas forcément une fausse alerte : le dispositif a pu empêcher un départ. | `ifm_max >= 21.3 and not jour_avec_feu` |
| Feu parti par danger faible | Feu alerté un jour de danger faible : le dispositif n'aurait pas été déclenché. | `nb_feux` les jours où `ifm_max < 11.2` |

### Les indicateurs

| Terme | Définition | Valeur de référence (77, saisons 2020-2025) |
|---|---|---|
| I1 · Part des jours d'alerte sans feu | Jours d'alerte sans feu ÷ jours d'alerte. KPI principal de Q3 : le seuil déclenche-t-il le dispositif pour rien ? | 70,2 % (165 sur 235) |
| G1 · Part des feux partis par danger faible | Feux partis par danger faible ÷ feux de la saison. Garde-fou : il se dégrade si l'on fait baisser I1 en relevant le seuil. | 14,3 % (20 sur 140) |
| S1 · Jours d'alerte par saison | Nombre de jours d'alerte dans une saison : la charge du dispositif. | 39 en moyenne |

### La mesure

| Terme | Définition | Pour Q3 |
|---|---|---|
| Situation de référence ([a %]) | Valeur de l'indicateur avant toute action, sur l'historique retenu. | I1 = 70,2 % |
| Cible ([b %]) | Valeur visée par l'objectif SMART, fixée avec le SDIS une fois [a %] connu. | À fixer avec le SDIS |
| Seuil plancher | Volume minimal pour lire un taux : en dessous, la valeur de la saison est notée « non lu ». | 10 jours d'alerte pour I1, 10 feux pour G1 |
| Bruit | Variation habituelle de l'indicateur d'une saison à l'autre, sans action : la plus forte variation observée entre saisons lisibles. | 31,5 points pour I1, 14,8 points pour G1 |
| Seuil d'alerte | Variation au-delà de laquelle un changement n'est plus du bruit et appelle une décision. | 32 points pour I1, 15 points pour G1 |
| Règle de lecture | Tableau qui associe à chaque valeur de I1 et de G1 l'action à mener. | Fiche indicateurs, section Q3 |
| Témoin | Département voisin, sous la même météo, non concerné par l'action : il sert à séparer l'effet de la météo de l'effet de l'action. | Essonne (91), voir `03_attribution.md` |
| Attribution | Règle, fixée avant l'action, qui dit à quelles conditions un changement de l'indicateur est dû à l'action. | `03_attribution.md` |

---

## Termes de Q1 (Destiné BEHANZIN)

### Les feux et les communes

| Terme | Définition | Calcul dans le pipeline |
|---|---|---|
| Commune prioritaire | Commune du 77 qui a eu au moins 2 feux dans l'année, au moins 2 années sur 2020-2025 (décision Q1-2). Liste fixée une fois : Fontainebleau (77186), Nemours (77333), Le Vaudoué (77485), Arbonne-la-Forêt (77006) et Larchant (77244). | Requête 1 de `kpi/calculs/q1_indicateurs.sql` sur `marts.fait_feux` |
| Feu de 1 ha ou plus | Feu dont la surface parcourue atteint au moins 1 hectare. Q1 les lit en sous-total de Q1-I1 ; Q2 et Q3 jugent le dispositif sur ces feux (journal D41). | `surface_parcourue_ha >= 1` |
| Cause connue | Feu dont la nature est renseignée dans la BDIFF. Sur 2020-2025, toutes les causes connues du 77 sont d'origine humaine. | `nature is not null` |

### Les indicateurs

| Terme | Définition | Valeur de référence (77, 2020-2025) |
|---|---|---|
| Q1-I1 · Feux par an dans les communes prioritaires | KPI principal de Q1 : tous les feux, proxy des départs de feu d'origine humaine. Donné avec deux sous-totaux : moins de 1 ha, 1 ha ou plus. | 21,2 feux par an (127 sur six ans), dont 20,0 de moins de 1 ha et 1,2 de 1 ha ou plus ; alerte au-delà d'une hausse de 23 feux |
| Q1-G1 · Feux par an dans les autres communes | Garde-fou : il monte si les feux se déplacent hors des communes prioritaires. | 13,7 feux par an (82 sur six ans) ; alerte au-delà d'une hausse de 22 feux |
| Q1-S1 · Part des feux du 77 dans les communes prioritaires | KPI secondaire : enlève l'effet de la météo et dit si la liste est encore la bonne. | 60,8 % ; alerte au-delà d'une variation de 16 points |
| Q1-S2 · Part de l'imprudence d'un particulier | KPI secondaire : feux des communes prioritaires de cause « Involontaire (particulier) », divisés par leurs feux de cause connue. Dit qui viser. | 78 % (46 sur 59 causes connues), contre 36 % dans les autres communes ; seuil non fixé (bruit non estimable) |
| Q1-S3 · Rapport des feux par jour, vacances et hors vacances | KPI secondaire : feux des communes prioritaires par jour de vacances scolaires (zone C), divisés par leurs feux par jour hors vacances. Les jours des trois confinements de 2020-2021 sont comptés à part. Dit quand viser. | 2,07 (8,3 feux pour 100 jours de vacances, 4,0 hors vacances ; 10,7 pendant les confinements) ; alerte au-delà d'une hausse de 3,2 |
| Part de l'été dans les communes prioritaires | Contexte : part des feux de Q1-I1 partis pendant la saison (voir « Saison »), journal D43. Noté, pas piloté. | 63,0 % (80 feux sur 127) |
| Q1-S4 · Part des feux partis un jour sans alerte | KPI secondaire : feux des communes prioritaires dont l'IFM du jour, sur la maille de la commune, est sous 21,3, divisés par les feux de ces communes. Un feu parti sans alerte n'est pas un échec du dispositif : il dit que l'alerte n'était pas déclenchée ce jour-là. | 59,8 % (76 feux sur 127) |

---

## Termes du classement et du ROI (S4, Destiné BEHANZIN)

| Terme | Définition | Dans le dossier |
|---|---|---|
| Baseline | Ce qui se passe si l'on ne change rien. Seul ce que la recommandation ajoute à la baseline entre dans le ROI. | Alerte dès 21,3 toute l'année (journal D40) |
| ROI | (bénéfices − coûts) ÷ coûts, sur un horizon écrit, avec le statut de chaque chiffre. | Non chiffré pour R1 : coût et bénéfice non sourcés (`04_classement_et_roi.md`) |
| Horizon | Nombre d'années sur lequel le ROI est calculé. | 3 ans, 2027 à 2029 |
| Plafond du bénéfice | Bénéfice maximal possible, calculé sur nos données, si l'action produisait tout son effet. | 10 feux couverts en plus en 6 ans (1,7 par an), 1,68 ha |
| Hypothèse critique | Paramètre qui fait basculer la décision pour la plus petite variation ; c'est souvent le chiffre le moins sourcé. | Valeur d'un feu évité, avec la part des feux évités |
| Feu couvert | Feu parti un jour où l'alerte est déclenchée dans sa commune. Ce n'est pas un feu évité. | 61 feux sur 127 avec R1, 51 avec la baseline |
| Feu évité | Feu qui ne part pas grâce à l'action. Il ne s'observe pas : il se lit sur Q1-I1 selon le plan d'attribution. | Non mesurable avant 2027 |
| Jour de patrouille ajouté | Jour où R1 déclenche l'alerte alors que la baseline ne le fait pas, compté une fois par maille IFM. | 60,7 par an (76,3 par commune) |
| Statut d'un chiffre | Établi (calculé sur nos données ou sourcé), estimé (calculé à partir d'un chiffre sourcé et d'une règle écrite) ou supposé (hypothèse). | Indiqué pour chaque chiffre du dossier |
