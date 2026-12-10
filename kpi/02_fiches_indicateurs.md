# Fiches indicateurs

Une fiche par objectif. Chaque fiche suit les séances 2 et 3 du cours de KPI :

- **S2 (construire un indicateur, le protéger)** : question et objectif, formule, paramètres, périmètre, source, lignes utilisables, proxy et biais, décision éclairée, propriétaire, jugement RACER, détournement et garde-fou, risque résiduel, pre-mortem, rôle de chaque indicateur dans le jeu ;
- **S3 (mesurer un indicateur)** : situation de référence, bruit, seuil d'alerte, plan de mesure.

Les valeurs sont mesurées sur la couche nettoyée du pipeline (schéma `marts`) ; le calcul est commité dans `kpi/calculs/`. La spécification (section Indicateurs) garde une ligne par indicateur et renvoie à ce fichier.

---

## Q3 · Le seuil de déclenchement convient-il ?

Auteure : Sandrine YAO · Objectif : [`objectif-q3-sandrine-yao.md`](objectif-q3-sandrine-yao.md) · Mesuré le 07/12/2026 · Calcul : [`calculs/q3_indicateurs.sql`](calculs/q3_indicateurs.sql)

| Élément | Contenu |
|---|---|
| Question analytique | Quelle part des jours de danger élevé ne voit aucun feu ? |
| Objectif SMART | D'ici la fin de l'été 2027, faire passer de [a %] à [b %] la part des jours de danger élevé où aucun feu ne part, sans augmenter la part des feux qui partent les jours de danger faible |
| Décision | Garder, modifier ou compléter la règle de déclenchement du dispositif renforcé |

### Le jeu d'indicateurs de Q3

| Rôle | Indicateur | Pourquoi |
|---|---|---|
| **KPI principal** | **I1 · Part des jours d'alerte sans feu** | Répond directement à la question : le seuil déclenche-t-il le dispositif pour rien ? |
| **Garde-fou** | **G1 · Part des feux partis un jour de danger faible** | Se dégrade si l'on améliore I1 en relevant le seuil : il ne mesure pas la même chose (des feux, pas des jours) |
| KPI secondaire | **S1 · Nombre de jours d'alerte par saison** | Prépare la décision : c'est la charge du dispositif ; relever le seuil si elle dépasse ce que le budget permet [budget : à demander au SDIS] |
| Contexte (noté, pas piloté) | Nombre de feux de la saison | Volume : avec peu de feux, les taux ne sont pas interprétables ; il explique sans guider l'action |
| Écarté | Niveau de la Météo des forêts (jaune, orange) | Seulement deux saisons publiées, 22 jours d'alerte : aucune référence ni bruit estimable ; source non nettoyée (D27) |
| Écarté | Surface brûlée moyenne par feu | Aucune décision de seuil ne change selon sa valeur ; surfaces presque toutes estimées dans la BDIFF |

Test d'écartement : si la valeur doublait, qui ferait quoi différemment ? Pour les deux indicateurs écartés : personne, pour la décision de seuil.

### I1 · Part des jours d'alerte sans feu (KPI principal)

**Définition opérationnelle**

| Élément | Contenu |
|---|---|
| Objet | Les jours où le dispositif renforcé serait déclenché et où aucun feu ne part |
| Numérateur | Jours de la saison avec `ifm_max` ≥ 21,3 **et** `nb_feux` = 0 |
| Dénominateur | Jours de la saison avec `ifm_max` ≥ 21,3 |
| Unité | Pourcentage des jours d'alerte |
| Paramètres | Seuil N = 21,3 (début de la classe « élevé » de l'EFFIS), fixé avant de regarder les résultats ; le seuil appliqué par le SDIS 77 n'est pas public |
| Périmètre | Seine-et-Marne (77) ; indice du département = maximum des mailles IFM qui couvrent ses communes |
| Période, granularité | Saison du 1er juin au 30 septembre ; grain : un département × un jour ; une valeur par saison, 2020 à 2025 |
| Fréquence | Une fois par an, après la saison |
| Exclusions | Une saison avec moins de 10 jours d'alerte n'est pas lue (2024 : 3 jours) |

**Changer un paramètre** : avec N = 11,2 (classe « modéré »), les jours d'alerte augmentent (dispositif plus souvent déclenché) et I1 aussi ; la décision évaluée devient « garder un seuil modéré ». La formule, la source, le périmètre et le garde-fou ne changent pas.

**Source et faisabilité**

| Élément | Contenu |
|---|---|
| Table | `marts.fait_danger_jour`, construite par le pipeline à partir de l'IFM Copernicus (`stg_ifm`) et de la BDIFF (`stg_bdiff_incendies`) |
| Champs | `ifm_max`, `nb_feux`, `jour_avec_feu`, `mois`, `annee`, `code_departement` ; BDIFF : `Date de première alerte`, `Code INSEE` |
| Lignes utilisables | 732 jours de saison sur 732 (100 %) : aucun jour ni maille IFM manquant (règles Q18, Q19) ; chaque feu d'Île-de-France a son IFM (249 sur 249) ; date d'alerte renseignée pour tous les feux (règle Q01) |

**Proxy et biais**

| Valeur voulue | Proxy | Biais |
|---|---|---|
| Dispositif déclenché pour rien | Jour d'IFM ≥ N sans feu dans la BDIFF | Un petit feu éteint vite ou non saisi rend le jour « sans feu » : I1 est **surestimé** |
| Jour du feu | Date de première alerte | Un feu qui dure plusieurs jours n'est compté que le jour de l'alerte : I1 est légèrement **surestimé** les jours suivants |
| Danger du département | Maximum des mailles IFM du département | Un pic local suffit à déclencher l'alerte pour tout le département : plus de jours d'alerte, I1 **surestimé** par rapport à un dispositif zoné |

**Décision éclairée**

- I1 élevé : le seuil déclenche souvent pour rien → le relever, ou le compléter par une zone (massif de Fontainebleau), **à condition que G1 ne se dégrade pas**.
- I1 faible : le seuil est bien ciblé → le garder.

**Propriétaire** : calcul par Sandrine YAO (responsable qualité) ; relecture par un autre membre du groupe.

**Jugement RACER**

| Critère | Jugement |
|---|---|
| Relevant | Il mesure directement les alertes inutiles, que contestent les chefs de centre |
| Accepted | À confirmer avec le SDIS : la notion de « jour d'alerte » dépend d'un seuil d'IFM qu'il n'utilise pas tel quel |
| Credible | Oui, car la fiche fixe N, la saison, la définition d'un feu (date de première alerte) et le minimum de 10 jours |
| Easy | Oui : une requête sur `marts`, relancée après chaque saison avec le pipeline |
| Robust | Fragile seul (on le fait baisser en relevant N) : protégé par le garde-fou G1 |

### G1 · Part des feux partis un jour de danger faible (garde-fou)

| Élément | Contenu |
|---|---|
| Numérateur | Feux de la saison partis un jour avec `ifm_max` < 11,2 (classes « très faible » et « faible ») |
| Dénominateur | Tous les feux de la saison |
| Unité | Pourcentage des feux |
| Périmètre, période, fréquence, source | Identiques à I1 |
| Exclusions | Une saison avec moins de 10 feux n'est pas lue (2021 : 8 ; 2024 : 6) |
| Lignes utilisables | 140 feux de saison sur 140 (100 %) avec leur IFM |
| Proxy et biais | Un feu dont la date d'alerte est fausse est rattaché au mauvais jour ; la règle Q03 (année cohérente) ne le détecte qu'en partie |
| Décision éclairée | Si G1 monte alors que I1 baisse, la baisse de I1 n'est pas un succès : le seuil laisse partir des feux sans dispositif |

### Règle de lecture : quelle valeur, quelle action

I1 et G1 se lisent ensemble. Les bornes de G1 sont celles qui jugent l'hypothèse Q3 (sous 10 % : peu de feux manqués ; au-dessus de 25 % : trop de feux manqués). La cible [b %] de I1 est fixée avec le SDIS (voir le seuil d'alerte).

| I1 (alertes sans feu) | G1 (feux par danger faible) | Lecture | Action |
|---|---|---|---|
| Au-dessus de [b %] | Sous 10 % | Le seuil déclenche trop souvent, et il ne rate presque pas de feux | Relever le seuil ou le réserver à des zones |
| Au-dessus de [b %] | Entre 10 et 25 % | Le seuil déclenche trop souvent, mais le relever ferait rater plus de feux | Ne pas relever le seuil partout : le compléter par une zone (massif de Fontainebleau) |
| Au-dessus de [b %] | Au-dessus de 25 % | Le seuil déclenche pour rien **et** rate des feux : il est mal placé | Revoir la règle : seuil plus bas sur les zones à feux, plus haut ailleurs |
| À [b %] ou en dessous | Sous 25 % | L'objectif est atteint sans dégrader le garde-fou | Garder le seuil |
| À [b %] ou en dessous | Au-dessus de 25 % | I1 a baissé au prix de feux manqués : ce n'est pas un succès | Abaisser le seuil |

Situation 2020-2025 : I1 = 70,2 % (au-dessus de toute cible lisible, [b %] < 38,7 %) et G1 = 14,3 % : deuxième ligne. La lecture oriente vers un seuil complété par une zone plutôt que relevé partout.

### Couplage du seuil à une autre variable : résidus et saisonnalité

Consigne du 08/12 : le seuil Copernicus seul est « léger » ; il faut le coupler à une autre variable, trouvée par la décomposition STL (bibliothèque statsmodels) et l'analyse des résidus. Périmètre : Seine-et-Marne, toute l'année, 2020-2025, 209 feux. Vacances scolaires corrigées (journal D42). Scripts : `calculs/q3_residus.sql`, `calculs/q3_decomposition.py`, `calculs/q3_saisonnalite.py`.

Chaque règle est jugée sur un seul chiffre, le score F1, qui combine les deux erreurs : la précision (part des jours d'alerte qui ont vu un feu) et le rappel (part des feux tombés un jour d'alerte).

| Règle | Jours d'alerte | Feux couverts | Précision | Rappel | F1 |
|---|---|---|---|---|---|
| A. IFM ≥ 21,3 | 273 | 107 / 209 | 28,2 % | 51,2 % | **0,364** |
| B. IFM ≥ 11,2 | 560 | 155 / 209 | 21,3 % | 74,2 % | 0,330 |
| C. ≥ 21,3, ou ≥ 11,2 en vacances scolaires | 367 | 122 / 209 | 24,3 % | 58,4 % | 0,343 |
| D. ≥ 21,3, ou ≥ 11,2 au printemps (mars-mai) | 378 | 131 / 209 | 25,4 % | 62,7 % | 0,361 |
| E. IFM ≥ 38 | 42 | 33 / 209 | 52,4 % | 15,8 % | 0,243 |

**Vacances : non retenues.** À IFM égal, les vacances changent peu le nombre de feux par jour (0,171 hors vacances contre 0,160 en vacances entre 11,2 et 21,3). L'écart vu sans tenir compte de l'IFM venait de la saison : les grandes vacances tombent en été.

**Printemps : la variable qui explique les feux manqués.** La moitié des feux sous le seuil (50 %) et 41 % des feux de danger faible partent de mars à mai, contre 10 % des feux couverts. À IFM égal (11,2 à 21,3), un jour de printemps compte 0,229 feu, contre 0,132 le reste de l'année.

**Mais l'effet n'est pas régulier.** 22 des 24 feux gagnés par la règle D viennent de 2021 (7) et 2025 (15). Les quatre autres années, la règle D ajoute 59 jours d'alerte pour 2 feux.

**Saisonnalité de chaque année** (`calculs/q3_saisonnalite.png`, `calculs/q3_saisonnalite_annees.png`) :

| Année | Feux | Printemps | Été | Mois du pic |
|---|---|---|---|---|
| 2020 | 62 | 11 % | 85 % | août (18) |
| 2021 | 29 | 66 % | 28 % | avril (16) |
| 2022 | 35 | 14 % | 86 % | juillet (13) |
| 2023 | 18 | 28 % | 61 % | mai (4) |
| 2024 | 10 | 10 % | 60 % | juillet (3) |
| 2025 | 55 | 36 % | 58 % | juin (13) |

Les années se rangent en années d'été (2020, 2022), bien suivies par l'IFM, et années de printemps (2021, 2025), où les feux partent alors que l'IFM est encore modéré : en avril 2021, 16 feux pour un IFM moyen de 10. La composante saisonnière STL avance : de 2020 à 2025, mai passe de −3,9 à +4,1 feux par rapport à la moyenne de l'année, et août de +10,4 à +1,0. Sur six ans, ce décalage est porté par quelques saisons : c'est une tendance observée, à confirmer.

**Conclusion.** Le seuil 21,3 reste la règle (meilleur F1). Le printemps devient un point de vigilance plutôt qu'une règle fixe. Suivi proposé à partir de 2027 : nombre de feux de mars à mai partis un jour où l'IFM est entre 11,2 et 21,3 (7 en 2021, 15 en 2025, 0 ou 1 les autres années). La vigilance s'ouvre après 3 feux (décision Q3-13) : 15 feux couverts en plus pour 34 jours d'alerte en six ans, aucun les années calmes (ROI : `05_roi_q3.md`).

### Zoom sur les communes prioritaires de Q1

Dans les 5 communes où Q1 concentre les moyens, le seuil 21,3 se comporte comme sur tout le département : il couvre un feu sur deux et 6 grands feux sur 7. Q3 reste lu au niveau du département, où le seuil se déclenche (D39, D44) ; ce zoom applique la même analyse aux 5 communes prioritaires de Q1 (décision Q1-2 : Fontainebleau, Nemours, Le Vaudoué, Arbonne-la-Forêt, Larchant), sur tous leurs feux 2020-2025, quelle que soit leur surface, toute l'année. Calcul : `calculs/q3_communes_prioritaires.sql` ; page Q3 de l'application, choix « 5 communes prioritaires de Q1 ».

| Indicateur | 5 communes prioritaires | Tout le 77 |
|---|---|---|
| Feux | 127 | 209 |
| Feux couverts, alerte du département (≥ 21,3) | 63 (49,6 %) | 107 (51,2 %) |
| Feux couverts, alerte de la maille de la commune (lecture de Q1-S4) | 51 (40,2 %) | 89 (42,6 %) |
| Feux de 1 ha ou plus couverts | 6 sur 7 | 11 sur 15 |
| Jours d'alerte sans feu dans le périmètre, toute l'année | 223 sur 273 (81,7 %) | — |
| Jours d'alerte sans feu dans le périmètre, été | 190 sur 235 (80,9 %) | 165 sur 235 (70,2 %, I1) |

Par année, la part des feux couverts va de 71 % (2020) à 21 % (2021) et 0 % (2024, 7 feux) : elle baisse les années de printemps à feux, comme sur le département.

| Feux des 5 communes | Nombre | Printemps | Confinement ou sorties limitées | Vacances | 1 ha ou plus |
|---|---|---|---|---|---|
| Danger faible (< 11,2) | 35 | 46 % | 17 % | 49 % | 3 % |
| Danger moyen (11,2 à 21,3) | 29 | 52 % | 17 % | 34 % | 0 % |
| Couverts (≥ 21,3) | 63 | 13 % | 5 % | 63 % | 10 % |

**Lecture.** Les feux que le seuil rate dans ces communes sont surtout de petits feux de printemps, comme sur tout le 77 ; les vacances ne les expliquent pas. Les jours d'alerte sans feu y sont plus nombreux (81,7 %) parce que l'alerte vaut pour tout le département et qu'on ne compte que les feux de 5 communes. Les 51 feux couverts en lecture « maille » sont la base de la recommandation R1 de Q1 (61 avec l'alerte dès 11,2 pendant les vacances) : Q1 et Q3 portent sur le même périmètre et les mêmes feux. Par commune, les effectifs (4 à 11 feux hors Fontainebleau) sont trop faibles pour conclure.

### Détournement et garde-fous

| Détournement | Par qui, comment | Effet | Garde-fou |
|---|---|---|---|
| Optimiser l'indicateur contre l'objectif | Le décideur relève N au maximum | Moins de jours d'alerte, I1 baisse, mais plus de feux sans dispositif | **G1** (contrepoids) |
| Tricher sur la mesure | Retenir la date d'extinction au lieu de la date d'alerte | Les feux changent de jour, I1 change | **Règle fixée à l'avance** : date de première alerte, écrite dans la fiche |
| Choisir les saisons favorables | Ne garder que les saisons où I1 est bas | Une référence flatteuse | **Règle fixée à l'avance** : toutes les saisons 2020-2025, sauf celles sous le seuil plancher |
| Lire un taux sur trop peu de jours | Conclure sur 2024 (3 jours d'alerte) | Un taux de 100 % sans valeur | **Seuil plancher** (10 jours, 10 feux) et **volume** affiché à côté du taux |

**Risque résiduel** : un jour d'alerte sans feu n'est pas forcément une fausse alerte : le dispositif a pu empêcher un départ, ce qui ne se mesure pas. Les petits feux non saisis dans la BDIFF restent invisibles.

### Pre-mortem

Dans un an, l'indicateur a conduit le SDIS à une mauvaise décision. Trois raisons plausibles :

| Rang | Raison | Probabilité | Gravité | Garde-fou |
|---|---|---|---|---|
| 1 | Le SDIS relève le seuil parce que I1 est élevé, et des feux partent sans dispositif | Moyenne | Élevée | G1 suivi en même temps que I1, avec son seuil d'alerte (+15 points) |
| 2 | Une saison 2027 avec peu de jours d'alerte donne un I1 extrême, lu comme un vrai changement | Élevée | Moyenne | Seuil plancher (10 jours) et seuil d'alerte fondé sur le bruit (32 points) |
| 3 | L'export BDIFF 2027 est incomplet au moment du calcul : des jours paraissent sans feu | Moyenne | Moyenne | Règles de qualité Q08 et Q09 (années et export complets) avant tout calcul |

### Mesure : référence, bruit, seuil d'alerte (S3)

**Valeurs mesurées**

| Saison | Jours d'alerte (S1) | Dont sans feu | **I1** | Feux | Dont danger faible | **G1** |
|---|---|---|---|---|---|---|
| 2020 | 75 | 42 | 56,0 % | 53 | 4 | 7,5 % |
| 2021 | 24 | 21 | 87,5 % | 8 | 2 | non lu |
| 2022 | 61 | 44 | 72,1 % | 30 | 1 | 3,3 % |
| 2023 | 40 | 34 | 85,0 % | 11 | 2 | 18,2 % |
| 2024 | 3 | 3 | non lu | 6 | 4 | non lu |
| 2025 | 32 | 21 | 65,6 % | 32 | 7 | 21,9 % |
| **2020-2025** | **235** | **165** | **70,2 %** | **140** | **20** | **14,3 %** |

**Situation de référence** : saison contre saison (juin à septembre), pour neutraliser la saisonnalité. [a %] = **70,2 %** pour I1 (165 jours sans feu sur 235 jours d'alerte) ; **14,3 %** pour G1 (20 feux sur 140) ; S1 : 39 jours d'alerte par saison en moyenne.

**Tendance** : I1 vaut 66,9 % sur 2020-2022 et 77,3 % sur 2023-2025 (jours réunis). Deux blocs, dont un qui contient la saison 2024 presque vide : pas de tendance démontrable.

**Bruit** (historique retenu : 2020-2025, saisons lisibles seulement)

| Indicateur | Écarts d'une saison lisible à la précédente | Plus forte variation habituelle |
|---|---|---|
| I1 | +31,5 ; −15,4 ; +12,9 ; −19,4 points | **31,5 points** |
| G1 | −4,2 ; +14,8 ; +3,7 points | **14,8 points** |

**Seuils d'alerte**

| Indicateur | Seuil | Décision |
|---|---|---|
| I1 | Variation de plus de **32 points** d'une saison à l'autre | Hausse : réexaminer le seuil avec le SDIS (le relever ou le zoner). Baisse : vérifier la mesure, puis l'attribuer (`03_attribution.md`) |
| G1 | Hausse de plus de **15 points** d'une saison à l'autre | Le garde-fou est franchi : une baisse de I1 obtenue en même temps ne compte pas comme un succès |

**L'écart visé dépasse-t-il le bruit ?** Sur une seule saison, une baisse de I1 n'est lisible qu'au-delà de 32 points : [b %] < 38,7 %. Une cible moins ambitieuse se juge sur plusieurs saisons réunies. [b %] est fixé avec le SDIS en tenant compte de cette contrainte.

**Ce que ces chiffres disent de l'hypothèse Q3** : les alertes sans feu sont fréquentes (70,2 %) ; les feux par danger faible (14,3 %) ne sont ni au-dessus de 25 % (confirmation) ni sous 10 % (infirmation). L'hypothèse « le seuil se trompe dans les deux sens » est confirmée pour les alertes inutiles, pas démontrée pour les feux manqués.

### Plan de mesure (une fois la recommandation appliquée)

| Élément | Contenu |
|---|---|
| Quand | Après chaque saison, à partir de 2027 |
| Comment | Recharger l'export BDIFF et l'IFM de la saison, lancer `pipeline_complet`, puis `kpi/calculs/q3_indicateurs.sql` |
| Où le lire | Application Streamlit, page Q3 |
| Lecture | Comparer à la référence 2020-2025 et aux seuils d'alerte ; attribuer selon `03_attribution.md` |
