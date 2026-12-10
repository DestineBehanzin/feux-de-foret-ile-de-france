# Classement des objectifs et dossier de ROI

Que mener en premier, et est-ce que ça vaut son coût ? Ce fichier classe les trois objectifs retenus, puis chiffre ce qui peut l'être pour l'objectif de rang 1.

Auteur : Destiné BEHANZIN · Rédigé le 10/12/2026 · Calcul : [`calculs/s4_plafond_benefice.sql`](calculs/s4_plafond_benefice.sql)

Statut des chiffres : **établi** (calculé sur nos données ou sourcé), **estimé** (calculé à partir d'un chiffre sourcé et d'une règle écrite), **supposé** (hypothèse).

---

## 1. Le classement

### Étape 1 : la donnée existe-t-elle ?

| Objectif | Question | Situation de référence | Verdict |
|---|---|---|---|
| Q1 · Réduire les départs de feu dans les communes prioritaires | Où concentrer les moyens ? | Mesurée : 21,2 feux par an, 2020-2025 ([objectif Q1](objectif-q1-destine-behanzin.md)) | Classé |
| Q3 · Moins de jours d'alerte sans feu | Le seuil convient-il ? | Mesurée : 70,2 % des jours d'alerte sans feu, saisons 2020-2025 ([objectif Q3](objectif-q3-sandrine-yao.md)) | Classé |
| Q2 · Un seuil qui couvre les feux avec peu de jours d'activation | À partir de quel seuil déclencher ? | « À mesurer » ([objectif Q2](objectif-q2-audrey-mobou.md)) | Classé avec réserve : la référence n'est pas encore mesurée dans le dossier |

Aucun objectif n'est éliminé : les données (BDIFF, IFM, vacances scolaires) existent pour les trois.

### Étape 2 : les recommandations et les objectifs qu'elles servent

Les recommandations de Q1 sortent de l'analyse de la page Streamlit Q1 et de la fiche Q1.

| Recommandation | Q1 | Q2 | Q3 | Ce qui la fonde | Statut |
|---|---|---|---|---|---|
| **R1** · Dans les communes prioritaires, déclencher l'alerte dès un IFM de 11,2 pendant les vacances scolaires, en plus de l'alerte dès 21,3 | oui | oui (seuil, feux couverts) | oui (jours d'alerte) | 1 feu sur 2 de ces communes part un jour sans alerte du département (Q1-S4) ; R1 couvre 70 feux sur 127 au lieu de 63 | Établi (2020-2025) |
| **R2** · Patrouiller l'après-midi, de 13 h à 17 h, dans ces communes | oui | | | 46 feux sur 100 de ces communes partent entre 13 h et 17 h, contre 33 ailleurs | Établi |
| **R3** · Tourner la prévention vers les particuliers | oui | | | 46 des 59 causes connues dans ces communes sont l'imprudence d'un particulier | Établi, sur la moitié des feux (cause connue) |
| **R4** · Ailleurs, garder le seuil de 21,3, que Q3 vérifie et que Q2 détaille | | oui | oui | Seuil de référence du groupe (journal D40) | Établi pour le seuil ; son effet reste à mesurer |

R1 est la seule recommandation qui sert les trois objectifs.

### Étape 3 : impact et effort, lus ensemble

L'impact et l'effort sont lus côte à côte, sans diviser l'un par l'autre.

| Objectif | Impact attendu | Effort et coût | Risque | Dépendances |
|---|---|---|---|---|
| **Q1** | **Fort sur le lieu** : les 5 communes font 60,8 % des feux du 77 (établi). R1 met une alerte sur 7 feux de plus en 6 ans (établi). Le nombre de feux évités n'est pas mesurable (supposé) | **Moyen** : 62,7 jours de patrouille de plus par an (établi) ; coût d'un jour inconnu (section 2) | Moyen : 88 des 94 jours ajoutés n'ont vu aucun feu (établi) | Coût d'un jour de patrouille, à demander au SDIS |
| **Q3** | **Moyen** : 7 jours d'alerte sur 10 sans feu (établi) ; réduire ces jours économiserait des moyens (supposé) | **Faible** : changer une règle de déclenchement | Élevé : relever le seuil peut laisser partir des feux sans alerte (garde-fou G1 de Q3) | Le seuil à tester vient de Q2 |
| **Q2** | **À mesurer** : dépend de la couverture des feux par seuil, non mesurée dans le dossier | **Faible** pour changer la règle ; le coût dépend du nombre de jours d'activation [N] | Non estimable tant que la référence manque | Référence de Q2 ; [b %] et [N] à fixer avec le SDIS |

### Le classement

| Rang | Objectif | Pourquoi ce rang | Réserve |
|---|---|---|---|
| **1** | **Q1** | Référence mesurée, recommandation testée sur 2020-2025, et R1 sert les trois objectifs | Le bénéfice (feux évités) est une hypothèse : voir section 2 |
| 2 | Q3 | Référence mesurée et effort faible, mais le seuil à tester n'est pas encore choisi | Le bénéfice (moins de jours sans feu) est une hypothèse |
| 3 | Q2 | Effort faible, mais la référence n'est pas mesurée | Classé avec réserve tant que la référence manque |

### Ce que l'on reporte, et ce que ça coûte

| Objectif | Décision | Pourquoi | Ce que ça coûte |
|---|---|---|---|
| Q3 | Reporté après Q1 | Il juge un seuil que Q2 doit d'abord choisir | En 2027, le département garde un seuil qui déclenche 7 jours d'alerte sur 10 sans feu |
| Q2 | Reporté après Q1 | Sa référence n'est pas mesurée ; [b %] et [N] se fixent avec le SDIS | Pas de seuil départemental argumenté pour 2027 : R4 garde 21,3 par défaut |

Les deux reports sont inscrits dans [`decisions.md`](decisions.md) (S4-1 et S4-2).

---

## 2. Dossier de ROI de l'objectif de rang 1 (Q1)

### Ce qu'on chiffre

| Élément | Contenu |
|---|---|
| Action évaluée | R1 : dans les 5 communes prioritaires (décision Q1-2), alerte dès un IFM de 11,2 pendant les vacances scolaires (zone C), en plus de l'alerte dès 21,3 toute l'année. Sur 2020-2025, un jour de confinement ne compte pas comme un jour de vacances (décision Q1-11) |
| Baseline (ne rien changer) | Alerte dès 21,3 toute l'année. C'est le seuil de référence du groupe (journal D40) : le vrai seuil du SDIS 77 n'est pas public. Ce qui est déjà payé avec ce seuil n'entre pas dans le ROI |
| Horizon | 3 ans : 2027, 2028, 2029 |
| Indicateurs qui mesureront le bénéfice | Q1-I1 (feux par an dans les communes prioritaires), lu avec Q1-G1 et Q1-S1 ([fiche Q1](02_fiches_indicateurs.md)) |

### Pourquoi le ROI n'est pas chiffré

Un ROI demande un coût et un bénéfice en euros. Ici, les deux chiffres qui le décident ne sont pas sourcés :

- **le coût d'un jour de patrouille** : il est interne au SDIS 77, non public (journal D02). Le seul élément sourcé est l'indemnité horaire des sapeurs-pompiers volontaires ; la taille de l'équipe, la durée et le véhicule ne le sont pas ;
- **la valeur d'un feu évité** : aucune source ne la donne pour un feu de forêt du 77. Le seul chiffre trouvé (environ 1 300 € par intervention) est une moyenne nationale de toutes les interventions, tirée de la presse.

Avec ces deux chiffres supposés, le ROI serait le résultat de nos hypothèses, pas des données : nous ne le calculons pas. Nous écrivons à la place ce qui est établi, et ce qui devrait être vrai pour que R1 vaille son coût.

### Les coûts (ce que R1 ajoute à la baseline)

| Famille | Coût | Valeur | Statut | Source |
|---|---|---|---|---|
| Initial | Adapter la consigne de déclenchement (calendrier des vacances de la zone C) et informer les équipes | Non chiffré | Supposé | — |
| Récurrent | Jours de patrouille en plus : 15,7 jours d'alerte de plus par an, une patrouille par maille IFM (4 mailles couvrent les 5 communes) | **62,7 jours par an** | Établi | `s4_plafond_benefice.sql` |
| Récurrent | Les mêmes, si une patrouille par commune | 78,3 jours par an | Établi | `s4_plafond_benefice.sql` |
| Récurrent | Coût d'un jour de patrouille | Inconnu | — | Donnée interne du SDIS 77 (D02) |
| Récurrent | Élément connu de ce coût : indemnité horaire d'un sapeur-pompier volontaire, au 1er novembre 2026 | Officier 13,21 € ; sous-officier 10,63 € ; caporal 9,42 € ; sapeur 8,77 € | Établi | Arrêté du 29/09/2026, JO du 02/10/2026, cité par la [Banque des Territoires](https://www.banquedesterritoires.fr/sapeurs-pompiers-volontaires-de-nouveaux-montants-dindemnites-horaires) |
| Récurrent | Mesurer l'indicateur : lancer `q1_indicateurs.sql` une fois par an et lire Q1-I1, Q1-G1, Q1-S1 | Non chiffré (le pipeline existe déjà) | Supposé | — |
| Caché | Jours d'alerte sans feu en plus : 88 des 94 jours ajoutés (94 %) n'ont vu aucun feu dans les communes prioritaires sur 2020-2025 | 88 jours en 6 ans | Établi | `s4_plafond_benefice.sql` |
| Caché | Carburant et usure des véhicules, disponibilité des volontaires pendant les vacances | Non chiffré | Supposé | — |

Le coût caché des jours sans feu va contre l'objectif de Q3 (moins de jours d'alerte sans feu). R1 ne se limite donc pas à Q1 : son coût se lit aussi sur l'indicateur I1 de Q3.

### Les bénéfices

| Famille | Bénéfice | Valeur | Statut | Indicateur qui le mesurera |
|---|---|---|---|---|
| Direct | Feux partis un jour d'alerte, dans les communes prioritaires | 70 feux sur 127 au lieu de 63, sur 2020-2025 | Établi | Part des feux des communes prioritaires partis un jour d'alerte (calcul `s4_plafond_benefice.sql`, à relancer chaque année) |
| Évité | Feux évités grâce aux patrouilles | Non mesurable : un feu couvert par l'alerte n'est pas un feu évité | Supposé | Q1-I1, lu avec Q1-G1 et Q1-S1 selon le plan d'attribution |
| Évité | Coût des interventions évitées | Non chiffré : aucune source pour le coût d'une intervention feu de forêt dans le 77 | — | Q1-I1 × coût d'une intervention, si le SDIS le fournit |
| Non monétaire | Surface de forêt protégée | Au plus 0,28 ha en 6 ans | Établi (plafond) | Surface des feux des communes prioritaires (`surface_parcourue_ha`) |
| Non monétaire | Sécurité du public en forêt pendant les vacances | Non chiffré | Supposé | — |

### Le plafond du bénéfice (établi)

Calculé sur la couche que lisent nos indicateurs (`marts`, alerte lue sur l'IFM du département, D39 et décision Q1-12), sur 2020-2025 :

| Mesure | Valeur |
|---|---|
| Feux couverts en plus par R1 | **7 feux en 6 ans, soit 1,2 par an** |
| Surface de ces 7 feux | **0,28 ha en 6 ans, soit 0,05 ha par an** |
| Jours de patrouille ajoutés | 62,7 par an (par maille) ou 78,3 par an (par commune), pour 15,7 jours d'alerte de plus |

Même si chaque feu couvert en plus était évité, R1 éviterait au plus 1,2 feu et 0,05 ha par an.

### Ce qui doit être vrai pour que R1 vaille son coût

Sur une année, R1 vaut son coût si :

> feux évités par an × valeur d'un feu évité ≥ 62,7 jours × coût d'un jour de patrouille

Avec le plafond (1,17 feu évité par an au plus : 7 ÷ 6), un feu évité doit valoir **plus d'environ 54 jours de patrouille** (62,7 ÷ 1,17 = 53,7). Si un feu sur deux seulement est évité, plus d'environ 107 jours.

Phrase de synthèse : **à trois ans, R1 ne vaut son coût que si un feu évité dans le massif vaut plus de 54 jours de patrouille environ. Aucune source publique ne permet de le vérifier : c'est le chiffre à obtenir du SDIS avant de décider.**

### Échéancier, scénarios et hypothèse critique

| Élément | Ce qu'on peut dire |
|---|---|
| Échéancier | Non chiffré en euros. Ce qui est établi : 62,7 jours de patrouille de plus chaque année, dès 2027. Le bénéfice ne peut pas être plein en 2027 : les patrouilles commencent aux vacances de printemps, et l'effet sur les départs de feu demande du temps |
| Délai de retour | Non calculable sans coût ni bénéfice en euros |
| Scénarios | Les trois scénarios feraient varier : le nombre de jours (62,7 par maille ou 78,3 par commune, établis), la part des feux couverts réellement évités (supposée) et le coût d'un jour (inconnu). Deux paramètres sur trois ne sont pas sourcés : les scénarios ne montreraient que nos hypothèses |
| Hypothèse critique | **La valeur d'un feu évité**, avec la part des feux évités. Le plafond le montre : même avec tous les feux couverts évités, le bénéfice porte sur 1,2 feu par an, contre 62,7 jours de coût. C'est le terme le moins sourcé et celui qui décide |

### Lien avec l'attribution

Le [plan d'attribution de Q1](03_attribution.md) fixe la règle : une baisse est attribuée à l'action si Q1-S1 baisse de plus de 16 points sur une année, ou reste sous 60,8 % plusieurs années, sans hausse de Q1-G1 de plus de 22 feux.

Le plafond de R1 (1,2 feu par an) est bien plus petit que le bruit de Q1-I1 (23 feux d'une année à l'autre). Un effet de R1 ne se verra donc **pas sur une seule année** : il faudra lire Q1-I1 et Q1-S1 sur plusieurs années (2027 à 2029) avant de confirmer un bénéfice. C'est une raison de plus pour ne pas annoncer de ROI.

### Ce qu'il faut obtenir pour calculer un vrai ROI

| Donnée | Auprès de | Décision |
|---|---|---|
| Coût d'un jour de patrouille (agents, heures, véhicule) | SDIS 77 | Collecter (S4-3) |
| Seuil de déclenchement actuel du SDIS 77, pour remplacer la baseline à 21,3 | SDIS 77 | Collecter (D40) |
| Coût moyen d'une intervention feu de forêt dans le 77 | SDIS 77 | Collecter (S4-3) |
| Valeur d'un feu évité (forêt, sécurité) | Aucune source publique | Renoncer à la chiffrer ; garder la condition ci-dessus (S4-4) |

### Limites

- La baseline (21,3) n'est pas le seuil réel du SDIS 77 : les jours ajoutés sont comptés par rapport à un seuil de référence, pas au dispositif actuel.
- Le plafond repose sur 7 feux : un feu de plus ou de moins le change de 14 %.
- Le bénéfice porte surtout sur de petits feux : les 7 feux couverts en plus font 0,28 ha au total.

---

## 3. La recommandation finale : une priorisation à budget constant

La commande exclut un budget en hausse : « notre budget ne nous permet pas de renforcer le dispositif sur tout le département pendant tout l'été ». La recommandation finale range donc les actions par priorité : d'abord celles qui déplacent les moyens existants, puis les ajouts, du moins cher au plus cher (décision S4-6). Le classement des objectifs (section 1) et le ROI de R1 (section 2) ne changent pas.

L'alerte dit quand mobiliser ; Q1 dit où et à quelle heure. Les jours d'alerte passent surtout sans feu (165 sur 235 l'été, diagnostic ; 97,8 % sans feu de 1 ha ou plus dans les communes prioritaires, Q2) : le renfort ne s'étale pas sur tout le département, il va d'abord là où les feux partent. Le seuil de 21,3 est gardé (Q3-12) ; il n'est avancé que là où il rate des feux.

| Priorité | Action | Ce qui la fonde | Moyens | Statut |
|---|---|---|---|---|
| 1 | Patrouilles d'abord dans les 5 communes prioritaires, d'abord à Fontainebleau, puis Nemours, Le Vaudoué, Arbonne-la-Forêt et Larchant | 60,8 % des feux du 77 ; Fontainebleau : 101 des 209 feux, Nemours 11, Le Vaudoué 7, Arbonne-la-Forêt 4, Larchant 4 (`marts.fait_feux`) | Mêmes moyens, déplacés | Établi |
| 2 | Patrouilles l'après-midi, de 13 h à 17 h (R2) | 46 feux sur 100 de ces communes partent entre 13 h et 17 h, contre 33 ailleurs | Mêmes moyens, à d'autres heures | Établi |
| 3 | Dès 21,3, le renfort va d'abord dans ces communes (Q2-D05, R4) | 6 des 7 feux de 1 ha ou plus couverts ; repères complémentaires de Q2 : période de l'année, historique de la commune | Mêmes moyens, mieux placés | Établi pour la couverture ; le gain de la concentration n'est pas chiffré |
| 4 | Prévention vers les particuliers (R3) | 46 des 59 causes connues | Peu de moyens, non chiffré | Établi, sur la moitié des feux (cause connue) |
| 5 | Vigilance de printemps (Q3-13) | 15 feux couverts en plus pour 34 jours d'alerte en six ans, soit 2,3 jours par feu ; aucun jour ajouté les années calmes ([05_roi_q3.md](05_roi_q3.md)) | Petit ajout : 5,7 jours d'alerte par an en moyenne | Établi |
| 6 | R1, seulement si le budget le permet | 70 feux sur 127 au lieu de 63, pour 94 jours d'alerte ajoutés en six ans, soit environ 13 jours par feu gagné (94 ÷ 7) ; 88 de ces jours sans feu | Ajout le plus cher : 15,7 jours d'alerte et 62,7 jours de patrouille par an | Établi ; vaut son coût seulement si un feu évité vaut plus d'environ 54 jours de patrouille (S4-4) |

**Ce qui reste à obtenir du SDIS 77** : où et quand le dispositif est déployé aujourd'hui, pour vérifier que la nouvelle répartition tient dans le budget ; puis le coût d'un jour de patrouille (S4-3), pour décider des priorités 5 et 6.

**Limite** : la vigilance de printemps et R1 se recoupent pendant les vacances de printemps ; leur effet combiné n'est pas calculé.
