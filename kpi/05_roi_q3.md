# Dossier de ROI de la recommandation Q3

La vigilance de printemps couvre 15 feux de plus pour 34 jours d'alerte en six ans, soit 2,3 jours par feu couvert, et ne coûte rien les années sans printemps à feux. Ce fichier chiffre ce qui peut l'être pour la recommandation de Q3 (décision Q3-12), au même format que le ROI de l'objectif de rang 1 ([`04_classement_et_roi.md`](04_classement_et_roi.md)).

Auteure : Sandrine YAO · Rédigé le 10/12/2026 · Calcul : [`calculs/q3_roi.sql`](calculs/q3_roi.sql) · Seine-et-Marne, 2020-2025, IFM du département = maximum des mailles (D39)

Statut des chiffres : **établi** (calculé sur nos données ou sourcé), **estimé** (calculé à partir d'un chiffre sourcé et d'une règle écrite), **supposé** (hypothèse).

---

## 1. L'action évaluée

| Élément | Contenu |
|---|---|
| Baseline | Alerte dès un IFM de 21,3, toute l'année (D40) : 273 jours d'alerte en six ans, 107 feux sur 209 couverts (51,2 %) |
| Action | **Vigilance de printemps** : de mars à mai, on compte les feux partis un jour où l'IFM est entre 11,2 et 21,3 (feux que le seuil rate). Dès que ce compte atteint **3** dans l'année, l'alerte se déclenche dès 11,2 à partir du lendemain et jusqu'au 31 mai |
| Variantes comparées | Vigilance après 5 feux ; seuil abaissé à 11,2 chaque printemps, sans condition (règle D de [`calculs/q3_residus.sql`](calculs/q3_residus.sql)) |
| Pourquoi cette action | La moitié des feux sous le seuil partent au printemps, mais 22 des 24 feux que gagnerait un seuil abaissé chaque printemps viennent de 2021 et 2025 (décision Q3-12). La vigilance ne s'ouvre que les années où les feux de printemps arrivent |

## 2. Ce qu'on chiffre

| Règle (en plus du seuil 21,3) | Jours d'alerte ajoutés | Par an | Hausse des jours d'alerte | Feux couverts en plus | Part des feux couverts | Jours par feu couvert | Statut |
|---|---|---|---|---|---|---|---|
| Seuil abaissé chaque printemps | 105 | 17,5 | +38 % | 24 | 51,2 % → 62,7 % | 4,4 | Établi |
| **Vigilance après 3 feux** | **34** | **5,7** | **+12 %** | **15** | **51,2 % → 58,4 %** | **2,3** | Établi |
| Vigilance après 5 feux | 31 | 5,2 | +11 % | 11 | 51,2 % → 56,5 % | 2,8 | Établi |

**Par année** (vigilance après 3 feux) : ouverte le 24 avril 2021 (8 jours, 3 feux) et le 10 avril 2025 (26 jours, 12 feux). Jamais ouverte en 2020, 2022, 2023 et 2024 : aucun jour d'alerte ajouté ces années-là (établi).

**Lecture** : la vigilance obtient 15 des 24 feux de la règle « chaque printemps » (62 %) avec un tiers de ses jours d'alerte (34 sur 105). Le seuil de 3 feux couvre 4 feux de plus que celui de 5 pour 3 jours de plus : il est retenu.

## 3. Les coûts

| Coût | Valeur | Statut |
|---|---|---|
| Jours d'alerte ajoutés | 34 en six ans, 5,7 par an en moyenne ; 0 les années calmes, 26 en 2025 | Établi |
| Coût d'un jour d'alerte (patrouilles, personnels mobilisés) | Inconnu : donnée interne du SDIS 77, non publique (D02) | À demander au SDIS (décision S4-3) |
| Effort de mise en œuvre | Faible : une règle de déclenchement et un compte des feux de printemps, déjà calculable avec le pipeline | Estimé |

## 4. Les bénéfices

| Bénéfice | Valeur | Statut |
|---|---|---|
| Feux partis un jour d'alerte en plus | 15 en six ans | Établi |
| Feux évités | Non mesurable : un feu couvert par l'alerte n'est pas forcément un feu évité | Supposé |
| Valeur d'un feu évité | Aucune source publique pour un feu de forêt du 77 (décision S4-4) | Non chiffré |

## 5. La condition pour que la vigilance vaille son coût

Sans le coût d'un jour d'alerte ni la valeur d'un feu évité, le ROI serait le résultat de nos hypothèses : nous ne le calculons pas. Nous écrivons ce qui devrait être vrai.

- **Établi** : un feu couvert en plus coûte 2,3 jours d'alerte, contre 4,4 avec un seuil abaissé chaque printemps.
- **Condition** : la vigilance vaut son coût si un feu couvert vaut plus de 2,3 jours d'alerte. Si seule une partie des feux couverts est réellement évitée (part p), la condition devient : un feu évité vaut plus de 2,3 ÷ p jours d'alerte (par exemple 4,6 jours si un feu couvert sur deux est évité).
- **Comparaison** : pour le même effort de règle, la vigilance est la variante la moins coûteuse par feu couvert, et la seule qui ne coûte rien les années sans printemps à feux.

## 6. Limites

| Limite | Conséquence |
|---|---|
| Le seuil de 3 feux est choisi sur les six années qui servent à l'évaluer | Le résultat est optimiste : à vérifier sur 2026 et les années suivantes avec le même calcul |
| Deux années seulement ouvrent la vigilance (2021, 2025) | Les chiffres reposent sur 15 feux : une seule saison de plus peut les changer nettement |
| Le compte des feux suppose qu'ils sont connus au jour le jour | Le SDIS dispose de ses interventions en temps réel ; la BDIFF est publiée plus tard |
| IFM du département (maximum des mailles, D39) | Q1 lit l'alerte sur la maille de la commune : les deux chiffres ne s'additionnent pas |

## 7. Ce qu'il faut demander au SDIS 77

1. Le coût d'un jour d'alerte (moyens prépositionnés, patrouilles).
2. Le coût moyen d'une intervention sur un feu de forêt.
3. S'il peut compter ses départs de feu de printemps au fil de l'eau, pour ouvrir la vigilance au bon moment.
