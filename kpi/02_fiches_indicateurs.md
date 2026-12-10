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

**Lecture.** Les feux que le seuil rate dans ces communes sont surtout de petits feux de printemps, comme sur tout le 77 ; les vacances ne les expliquent pas. Les jours d'alerte sans feu y sont plus nombreux (81,7 %) parce que l'alerte vaut pour tout le département et qu'on ne compte que les feux de 5 communes. Les 63 feux couverts sont aussi la base de la recommandation R1 de Q1, qui lit l'alerte sur l'IFM du département (Q1-12) : 70 feux couverts avec l'alerte dès 11,2 pendant les vacances. Q1 et Q3 donnent le même chiffre pour les mêmes feux. Par commune, les effectifs (4 à 11 feux hors Fontainebleau) sont trop faibles pour conclure.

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

---

## Q1 · Où concentrer les moyens ?

Auteur : Destiné BEHANZIN · Objectif : [`objectif-q1-destine-behanzin.md`](objectif-q1-destine-behanzin.md) · Mesuré le 09/12/2026 · Calcul : [`calculs/q1_indicateurs.sql`](calculs/q1_indicateurs.sql)

| Élément | Contenu |
|---|---|
| Question analytique | Quelle part des feux du 77 part dans les communes les plus touchées, et pour quelles causes ? |
| Objectif SMART | D'ici la fin de l'été 2027, faire passer le nombre de départs de feu d'origine humaine dans les communes prioritaires du 77 de [a] à [b] par an, sans hausse dans les autres communes |
| Décision | Dans quelles communes placer en priorité la prévention et la surveillance |

### Le jeu d'indicateurs de Q1

| Rôle | Indicateur | Pourquoi |
|---|---|---|
| **KPI principal** | **Q1-I1 · Feux par an dans les communes prioritaires**, avec deux sous-totaux : moins de 1 ha, 1 ha ou plus | Mesure directement l'objectif. Les sous-totaux montrent les deux groupes que Q1 analyse (journal D41) |
| **Garde-fou** (contrepoids) | **Q1-G1 · Feux par an dans les autres communes du 77** | C'est la condition « sans hausse dans les autres communes » : il monte si les feux se déplacent |
| **Garde-fou** (règle fixée à l'avance) | Liste des communes, date d'alerte et « tous les feux », fixés une fois sur 2020-2025 | Empêche de recalculer la liste ou le comptage pour obtenir une baisse |
| KPI secondaire | **Q1-S1 · Part des feux du 77 dans les communes prioritaires** | Enlève l'effet de la météo (une année humide fait baisser tout le 77) et dit si la liste est encore la bonne |
| Contexte (noté, pas piloté) | Part des feux des communes prioritaires partis l'été, de juin à septembre | Dit à quelle période la prévention compte le plus dans ces communes (journal D43) ; il ne change pas la liste des communes |
| Contexte (noté, pas piloté) | Feux de 1 ha ou plus, dans les communes prioritaires et dans le 77, lus sur 2020-2025 | 0 à 3 par an dans les communes prioritaires : trop peu pour un suivi annuel. Le jugement du dispositif sur ces feux relève de Q2 et Q3, pas de Q1 (D41) |
| KPI secondaire | **Q1-S2 · Part de l'imprudence d'un particulier dans les causes connues des communes prioritaires** | Dit qui viser : 78 % des causes connues de ces communes, contre 36 % ailleurs. C'est le cadre « Qui » de la page Streamlit Q1 |
| KPI secondaire | **Q1-S3 · Rapport des feux par jour, vacances scolaires et hors vacances, dans les communes prioritaires** | Dit quand viser : 2,1 fois plus de feux par jour pendant les vacances. C'est le cadre « Quand » de la page Streamlit Q1 et la base de la recommandation R1 (alerte dès 11,2 pendant les vacances) |
| KPI secondaire | **Q1-S4 · Part des feux des communes prioritaires partis un jour sans alerte** | Dit si l'alerte actuelle (IFM du département d'au moins 21,3, journal D39 et D40) arrive les jours où les feux partent ; c'est la base de la recommandation de rang 1 (`04_classement_et_roi.md`) |
| **Garde-fou** (volume) | Nombre de feux de cause connue, affiché à côté de Q1-S2 | Avec peu de causes connues, la répartition par cause ne se lit pas |
| Écarté | Jours par an avec un IFM d'au moins 21,3, par maille (ancien Q1-S4) | Il dit où le danger météo est fréquent, pas si l'alerte arrive les jours de feu ; de 24,2 à 32,8 jours selon la maille, des valeurs trop proches pour classer les communes (décision Q1-8) |
| Écarté | Population des communes touchées par un feu (ancien Q1-S3) | Reste une analyse sur la page Streamlit Q1 : les feux suivent la forêt, pas le nombre d'habitants (Pontault-Combault, la plus peuplée des communes touchées, 1 feu). La population ne change pas d'une année à l'autre dans nos données : rien à suivre (décision Q1-10) |
| Écarté | Surface brûlée dans les communes prioritaires | L'objectif porte sur les départs de feu ; si elle doublait, la liste des communes ne changerait pas |

**Filtres de lecture** : toute l'année par défaut, avec un filtre sur la saison (été de juin à septembre, hors été ; journal D43) et sur la taille du feu (moins de 1 ha, 1 ha ou plus ; journal D41). La liste des communes prioritaires et les seuils d'alerte restent fixés sur toute l'année et tous les feux.

### Q1-I1 · Feux par an dans les communes prioritaires (KPI principal)

**Définition opérationnelle**

| Élément | Contenu |
|---|---|
| Numérateur | Feux du 77 dont le `code_insee` est celui d'une commune prioritaire |
| Dénominateur | Aucun : c'est un nombre par an |
| Unité | Feux par année civile |
| Paramètre | Communes prioritaires : déduites du suivi des feux par année (décision Q1-2). Une commune est prioritaire si elle a au moins 2 feux dans l'année, au moins 2 années sur 2020-2025. Résultat : Fontainebleau (77186, 6 années), Nemours (77333, 3 années), Le Vaudoué (77485), Arbonne-la-Forêt (77006) et Larchant (77244), 2 années chacune ; 127 feux sur 209 (60,8 %). Les 7 autres communes qui ont eu 2 feux une année ne les ont eus qu'une seule année |
| Périmètre | Seine-et-Marne, 507 communes, dont 64 touchées par au moins un feu sur 2020-2025 |
| Période, granularité | 2020-2025 (journal D36) ; année civile de la date d'alerte, toute l'année |
| Fréquence | Une fois par an, quand la BDIFF publie l'année |

**Changer un paramètre** : avec « au moins 1 année », la liste passe de 5 à 12 communes (150 feux sur 209, 71,8 %) : une seule année forte suffirait, ce que la règle veut éviter. Avec « au moins 3 années », il ne reste que Fontainebleau et Nemours (112 feux, 53,6 %). La formule, la source et les garde-fous ne changent pas.

**Source et faisabilité**

| Élément | Contenu |
|---|---|
| Table | `marts.fait_feux`, construite à partir de la BDIFF (`stg_bdiff_incendies`) |
| Champs | `annee`, `code_departement`, `code_insee`, `nature`, `surface_parcourue_ha` |
| Lignes utilisables | 209 feux sur 209 (100 %) : `annee`, `code_departement`, `code_insee` et `surface_parcourue_ha` toujours remplis. `nature` est remplie pour 98 feux (46,9 %), elle n'entre pas dans le numérateur |

**Proxy et biais**

| Valeur voulue | Proxy | Biais |
|---|---|---|
| Départs de feu d'origine humaine | Tous les feux, cause connue ou non | Les 98 feux de cause connue sont tous d'origine humaine (aucun « Naturelle »). Si des feux sans cause étaient naturels, Q1-I1 serait **surestimé** ; ce biais ne peut pas être chiffré |

**Pourquoi tous les feux** : la part des feux à cause remplie va de 5,6 % (2023) à 74,2 % (2020). Avec les causes connues seulement, 2023 compterait 1 feu au lieu de 12 dans les communes prioritaires : l'indicateur suivrait le remplissage de `nature`, pas les feux.

**Décision éclairée**

- Q1-I1 baisse et Q1-G1 ne monte pas : la prévention marche, la garder.
- Q1-I1 ne baisse pas : changer ou renforcer la prévention dans les communes prioritaires.
- Q1-I1 baisse mais Q1-G1 monte, ou Q1-S1 varie de plus de 16 points : les feux se déplacent, revoir la liste.
- Q1-I1 baisse, mais seul le sous-total « moins de 1 ha » baisse : la prévention agit sur les petits départs. On le note, sans conclure sur les feux de 1 ha ou plus, trop peu nombreux.

**Propriétaire** : calcul par Destiné BEHANZIN (responsable sources) ; relecture par Sandrine YAO (responsable qualité).

**Jugement RACER**

| Critère | Jugement |
|---|---|
| Relevant | Il compte les départs de feu là où l'objectif veut les réduire |
| Accepted | À confirmer avec le SDIS : « tous les feux » doit être accepté comme proxy des feux humains |
| Credible | Oui : règle des communes, date d'alerte et comptage fixés dans la fiche |
| Easy | Oui : un comptage sur `marts`, une fois par an |
| Robust | Ne dépend plus du remplissage de `nature`. Très sensible à la météo (voir bruit) : protégé par Q1-G1 et Q1-S1 |

### Q1-G1 · Garde-fou

| Élément | Contenu |
|---|---|
| Formule | Feux du 77 hors communes prioritaires, par an |
| Périmètre, période, source | Identiques à Q1-I1 |
| Ce qu'il détecte | Un déplacement des feux vers les communes voisines |

### Q1-S2, Q1-S3, Q1-S4 · Qui, quand, feux partis sans alerte (KPI secondaires)

| Élément | Q1-S2 · Part de l'imprudence d'un particulier | Q1-S3 · Feux par jour, vacances et hors vacances | Q1-S4 · Feux partis un jour sans alerte |
|---|---|---|---|
| Formule | Feux des communes prioritaires de cause « Involontaire (particulier) », divisés par leurs feux de cause connue ; par an et sur 2020-2025. Même calcul pour les autres communes, en comparaison | (Feux des communes prioritaires partis un jour de vacances scolaires ÷ jours de vacances) ÷ (feux partis hors vacances ÷ jours hors vacances) ; par an et sur 2020-2025. Les jours des trois confinements forment une troisième catégorie, comptée à part, vacances comprises (décision Q1-11) | Feux des communes prioritaires partis un jour où l'IFM du département est sous 21,3, divisés par les feux de ces communes ; par an et sur 2020-2025 |
| Source et champs | `marts.fait_feux` : `code_insee`, `nature` | `marts.fait_feux` : `code_insee`, `date_alerte` ; `staging.stg_vacances_scolaires` (calendrier data.gouv.fr, zone C, celle du 77 ; source bonus nettoyée, printemps 2021 corrigé au 10-25 avril, journal D42) : `jour`, `vacances_zone_c`, `confinement`, `sorties_limitees_10_km` | `marts.fait_feux` : `code_insee`, `annee`, `date_alerte` ; `marts.fait_danger_jour` : `ifm_max` (IFM du département, maximum de ses mailles, D39) |
| Lignes utilisables | 59 feux sur 127 des communes prioritaires ont une cause (46,5 %) ; 98 sur 209 dans le 77 | 2 192 jours sur 2 192 (2020-2025) dans le calendrier ; 209 feux sur 209 ont une date d'alerte | 127 feux sur 127 des communes prioritaires ont l'IFM du département le jour de leur alerte |
| Décision éclairée | Une part élevée : orienter la prévention des communes prioritaires vers les particuliers | Un rapport au-dessus de 1 : les vacances pèsent, avancer le déclenchement de l'alerte pendant les vacances dans ces communes (recommandation R1) | Une part élevée dit que l'alerte arrive trop tard pour ces communes : avancer leur déclenchement (recommandation R1) |
| Limite | Plus de la moitié des feux n'ont pas de cause. La spécification (section 7) publie la cause au niveau du département seulement : le détail se limite aux deux groupes de communes | Les grandes vacances tombent l'été, la saison la plus sèche : une partie de l'écart vient de la météo. Hors juin à septembre, le rapport tombe à 1,15 (10 feux sur 365 jours de vacances, 23 sur 964 hors vacances) : l'écart vient surtout des grandes vacances d'été, qu'on ne peut pas séparer de la météo. La fréquentation de la forêt n'est pas mesurée : que les vacances amènent plus de monde reste une hypothèse | Un feu couvert par l'alerte n'est pas un feu évité. L'alerte est lue sur l'IFM du département, celui qui déclenche le dispositif et que lit Q3 (D39) ; sur la maille de la commune, la part monte à 59,8 % (76 feux) |

Calcul : requêtes 6 à 8 de [`calculs/q1_indicateurs.sql`](calculs/q1_indicateurs.sql).

**Q1-S2, détail des causes (2020-2025, contexte)**

| Cause | Communes prioritaires | Autres communes | 77 |
|---|---|---|---|
| Involontaire (particulier) | 46 | 14 | 60 |
| Involontaire (travaux) | 5 | 15 | 20 |
| Accidentelle | 5 | 7 | 12 |
| Malveillance | 3 | 3 | 6 |
| Non renseignée | 68 | 43 | 111 |
| **Cause connue** | **59 sur 127** | **39 sur 82** | **98 sur 209** |

**Établi** : dans les communes prioritaires, 46 des 59 causes connues sont « Involontaire (particulier) », soit 78 %. Dans les autres communes, les causes connues sont plus partagées : 14 « particulier » (36 %) et 15 « travaux » sur 39.

**Q1-S3, vacances scolaires** : dans les communes prioritaires, 59 feux partent sur 711 jours de vacances (8,3 pour 100 jours) et 54 sur 1 350 jours hors vacances (4,0 pour 100 jours) : 2,1 fois plus de feux par jour pendant les vacances. Les jours des trois confinements sont comptés à part : 14 feux sur 131 jours (10,7 pour 100 jours). Ils ne se ressemblent pas : 4 feux en 101 jours pendant les deux confinements de 2020, 10 feux en 30 jours pendant celui d'avril 2021, où les sorties à moins de 10 km restaient permises.

**Q1-S4, feux partis sans alerte** : 64 des 127 feux des communes prioritaires (50,4 %) partent un jour où l'IFM du département est sous 21,3, soit 1 feu sur 2. Sur la maille de la commune, c'est 76 feux (59,8 %). Sur les 64 feux, 7 partent pendant les vacances scolaires, hors confinement, avec un IFM du département d'au moins 11,2 : ce sont ceux que la recommandation R1 couvrirait en plus (`calculs/s4_plafond_benefice.sql`).

### Détournement et garde-fous

| Détournement | Par qui, comment | Effet | Garde-fou |
|---|---|---|---|
| Lire la météo comme un succès | Le décideur attribue à la prévention la baisse d'une année humide | Un dispositif utile est réduit | **Q1-S1**, peu sensible à la météo |
| Déplacer le problème | Les feux baissent à Fontainebleau et montent dans les communes voisines | Q1-I1 baisse sans que les feux baissent | **Q1-G1** |
| Ne réduire que les petits feux | La prévention vise les départs faciles à éviter | Q1-I1 baisse, les feux de 1 ha ou plus restent | Sous-totaux de Q1-I1, lus sur plusieurs années : risque résiduel (voir ci-dessous) |
| Recalculer la liste chaque année | Garder les communes où les feux ont baissé | Une baisse flatteuse | **Règle fixée à l'avance** |

**Risque résiduel** : la BDIFF n'impose la saisie que des feux de plus de 1 ha (ordre départemental de l'Ain, section 10.4 ; celui du 77 n'a pas été trouvé). Si le SDIS saisit moins de petits feux, Q1-I1 baisse sans qu'il y ait moins de feux. La part des petits feux ne permet pas de le voir : elle varie déjà de 83,3 % à 100 % selon l'année. Avec 0 à 3 feux de 1 ha ou plus par an dans les communes prioritaires, une baisse qui ne porterait que sur les petits feux ne se voit pas sur une seule année.

### Pre-mortem

| Rang | Raison | Probabilité | Gravité | Garde-fou |
|---|---|---|---|---|
| 1 | Une année humide fait baisser les feux, et le SDIS croit que la prévention marche | Élevée : Q1-I1 va de 7 à 35 selon l'année | Élevée | Q1-S1 |
| 2 | Les feux baissent à Fontainebleau mais montent dans les communes voisines | Moyenne : jamais observé, Q1-S1 reste entre 54,5 % et 70,0 % | Élevée | Q1-G1 |
| 3 | Seuls les petits feux baissent, pas les feux de 1 ha ou plus | Moyenne | Moyenne | Sous-totaux de Q1-I1, lus sur plusieurs années |

### Les deux groupes de feux (journal D41)

| Groupe | Feux 2020-2025 | Dans les communes prioritaires | Communes touchées | Cause connue | Surface |
|---|---|---|---|---|---|
| 1 ha ou plus | 15 | 7 (46,7 %) | 10 | 7 | 34,4 ha |
| Moins de 1 ha | 194 | 120 (61,9 %) | 60 | 91 | 14,6 ha |

**Établi** : la part des feux de 1 ha ou plus dans les communes prioritaires (46,7 %) est plus basse que celle des feux de moins de 1 ha (61,9 %). Feux de 1 ha ou plus par commune : Fontainebleau 5, Donnemarie-Dontilly 2 (non prioritaire), 8 autres communes avec 1 feu chacune, dont Nemours et Le Vaudoué.

**Supposé** : les feux de 1 ha ou plus seraient plus dispersés. Avec 15 feux, un feu de plus ou de moins à Fontainebleau change la part d'environ 7 points : ce n'est pas démontré.

**Conséquence** : concentrer la prévention sur les communes prioritaires couvre surtout les petits feux : 120 des 127 feux de ces communes font moins de 1 ha. Les feux de 1 ha ou plus restent en contexte, lus sur la période.

### Mesure : référence, bruit, seuil d'alerte (S3)

| Année | **Q1-I1** | dont moins de 1 ha | dont 1 ha ou plus | **Q1-S1** | **Q1-G1** | Été (communes prioritaires) | Feux du 77 | Cause connue (communes prioritaires) | Cause remplie (77) |
|---|---|---|---|---|---|---|---|---|---|
| 2020 | 35 | 33 | 2 | 56,5 % | 27 | 28 | 62 | 23 | 74,2 % |
| 2021 | 19 | 19 | 0 | 65,5 % | 10 | 5 | 29 | 11 | 44,8 % |
| 2022 | 24 | 23 | 1 | 68,6 % | 11 | 20 | 35 | 6 | 28,6 % |
| 2023 | 12 | 9 | 3 | 66,7 % | 6 | 7 | 18 | 1 | 5,6 % |
| 2024 | 7 | 7 | 0 | 70,0 % | 3 | 3 | 10 | 3 | 30,0 % |
| 2025 | 30 | 29 | 1 | 54,5 % | 25 | 17 | 55 | 15 | 45,5 % |
| **2020-2025** | **127** | **120** | **7** | **60,8 %** | **82** | **80 (63,0 %)** | **209** | **59** | **46,9 %** |

**Situation de référence** : année civile entière contre moyenne 2020-2025, choisie avant de lire les résultats ; comparer des années entières neutralise la saisonnalité. [a] = **21,2 feux par an** (127 sur 6 ans), dont 20,0 de moins de 1 ha et 1,2 de 1 ha ou plus. Q1-S1 : 60,8 %. Q1-G1 : 13,7 par an.

**Tendance** : Q1-I1 vaut 26,0 feux par an sur 2020-2022 et 16,3 sur 2023-2025. L'écart (9,7) est plus petit que la plus forte variation d'une année à l'autre (23) : pas de tendance démontrable.

**Bruit et seuils d'alerte** : le bruit est la plus forte variation d'une année à la précédente ; le seuil d'alerte est placé au-delà.

| Indicateur | Écarts d'une année à la précédente | Plus forte variation | Seuil d'alerte | Décision |
|---|---|---|---|---|
| Q1-I1 | −16, +5, −12, −5, +23 feux | **23 feux** | Hausse de plus de **23 feux** | Revoir la prévention dans les communes prioritaires avant l'été suivant |
| Q1-S1 | +9,0 ; +3,1 ; −1,9 ; +3,3 ; −15,5 points | **15,5 points** | Variation de plus de **16 points** | Les feux se déplacent : revoir la liste des communes |
| Q1-G1 | −17, +1, −5, −3, +22 feux | **22 feux** | Hausse de plus de **22 feux** | Une baisse de Q1-I1 la même année ne compte pas comme un succès |

**KPI secondaires Q1-S2 à Q1-S4**

| Indicateur | Valeurs par année (2020 à 2025) | Référence 2020-2025 | Bruit | Seuil d'alerte | Décision |
|---|---|---|---|---|---|
| Q1-S2 · Part de l'imprudence d'un particulier | 87,0 % (23 causes connues) ; 72,7 % (11) ; 83,3 % (6) ; 100 % (1) ; 100 % (3) ; 60,0 % (15) | **78 %** (46 sur 59 causes connues) | **Non estimable** : moins de 10 causes connues en 2022, 2023 et 2024 | Non fixé | Lire la répartition sur plusieurs années, avec le nombre de causes connues (garde-fou de volume) |
| Q1-S3 · Feux par jour, vacances et hors vacances | 3,44 ; 1,01 ; 3,84 ; 0,70 ; non lu (7 feux) ; 1,31 | **2,07** (8,3 feux pour 100 jours de vacances, 4,0 hors vacances ; confinements à part) | **3,14** (écarts : −2,43 ; +2,83 ; −3,14 ; +0,61 entre années lisibles) | Hausse de plus de **3,2** (au-dessus de 5,3) | Une hausse au-delà : les vacances pèsent encore plus, revoir l'alerte des vacances (recommandation R1) |
| Q1-S4 · Feux partis sans alerte | 28,6 % ; 78,9 % ; 33,3 % ; 41,7 % ; non lu (7 feux) ; 63,3 % | **50,4 %** (64 feux sur 127) | **50,3 points** (écarts : +50,3 ; −45,6 ; +8,4 ; +21,6 entre années lisibles) | Variation de plus de **51 points** | Une hausse au-delà : l'alerte arrive moins souvent les jours de feu, revoir le déclenchement des communes prioritaires (recommandation R1) |

Q1-S3 et Q1-S4 ne sont pas lus sous 10 feux dans l'année (2024 : 7 feux ; décision Q1-9). Leur bruit est fort : sur une seule année, seule une variation de plus de 3,2 pour Q1-S3 et de plus de 51 points pour Q1-S4 se distingue du hasard. Une baisse de Q1-S3 de plus de 3,2 le ferait passer sous zéro : sur une seule année, seule une hausse peut dépasser le bruit. Les deux se lisent surtout sur plusieurs années réunies.

**L'écart visé dépasse-t-il le bruit ?** Non, sur une seule année : le bruit (23 feux) dépasse la référence (21,2). [b] est fixé avec le SDIS ; pour qu'il soit lisible, l'objectif se juge sur la moyenne de plusieurs années, ou sur Q1-S1, moins bruité.

**Ce que ces chiffres disent de l'hypothèse Q1** : les 98 causes connues sont toutes humaines (au moins 80 % demandés), et 60,8 % des feux partent dans 5 communes sur 507 (au moins 50 % dans 25 communes demandés). L'hypothèse est confirmée sur 2020-2025.

### Plan de mesure

| Élément | Contenu |
|---|---|
| Quand | Chaque année, quand la BDIFF publie l'année, à partir de 2027 |
| Comment | Recharger l'export BDIFF, lancer `pipeline_complet`, puis `kpi/calculs/q1_indicateurs.sql` |
| Où le lire | Application Streamlit, page Q1, avec les filtres de saison et de taille du feu |
| Lecture | Comparer à la référence 2020-2025 et aux seuils d'alerte |
