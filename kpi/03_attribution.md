# Plan d'attribution

Quand un indicateur bouge après une action, il faut savoir si c'est l'action ou autre chose. Ce fichier fixe, avant toute action, comment on fera la différence.

---

## Q3 · Le seuil de déclenchement convient-il ?

Auteure : Sandrine YAO · Fiche : [`02_fiches_indicateurs.md`](02_fiches_indicateurs.md) (section Q3) · Mesuré le 08/12/2026 · Calcul : [`calculs/q3_indicateurs.sql`](calculs/q3_indicateurs.sql), lancé avec `-v departement=77` puis `-v departement=91`

### Ce qui peut faire bouger I1 en dehors de l'action

| Cause concurrente | Effet sur I1 | Comment on la contrôle |
|---|---|---|
| Météo de la saison (plus ou moins de jours de danger élevé) | Change le nombre de jours d'alerte, donc le dénominateur de I1 | Département témoin (91) : ses jours d'alerte suivent la même météo |
| Nombre de feux de la saison (fréquentation, comportements) | Plus de feux, moins de jours d'alerte sans feu : I1 baisse sans que le seuil soit meilleur | Nombre de feux de la saison noté à côté de I1 (indicateur de contexte) |
| Saisie incomplète de la BDIFF | Des feux manquent, des jours paraissent sans feu : I1 monte | Règles de qualité Q08 et Q09 (années et export complets) avant tout calcul |
| Autre action du SDIS la même saison (campagne de prévention, travaux) | Moins de départs de feu, I1 change | Liste des actions de la saison demandée au SDIS avant de conclure |
| Peu de jours d'alerte dans la saison | Un taux sur quelques jours varie fortement par hasard | Seuil plancher (10 jours) et seuil d'alerte fondé sur le bruit (32 points) |

### Le département témoin : l'Essonne (91)

Le 91 est voisin du 77, couvert par la BDIFF, sous la même météo et hors de l'action recommandée au SDIS 77 (il dépend du SDIS 91).

| Saison | Jours d'alerte 77 | Jours d'alerte 91 | I1 77 | I1 91 | Feux 77 | Feux 91 |
|---|---|---|---|---|---|---|
| 2020 | 75 | 62 | 56,0 % | 96,8 % | 53 | 4 |
| 2021 | 24 | 19 | 87,5 % | 100,0 % | 8 | 0 |
| 2022 | 61 | 47 | 72,1 % | 87,2 % | 30 | 10 |
| 2023 | 40 | 43 | 85,0 % | 79,1 % | 11 | 14 |
| 2024 | 3 | 5 | non lu | non lu | 6 | 0 |
| 2025 | 32 | 39 | 65,6 % | 97,4 % | 32 | 1 |
| **2020-2025** | **235** | **215** | **70,2 %** | **91,6 %** | **140** | **29** |

Ce que montre la comparaison :

- **Les jours d'alerte varient ensemble** dans les deux départements (corrélation de 0,96 sur les six saisons). Le 91 est donc un bon témoin de la météo : si ses jours d'alerte changent autant que ceux du 77, c'est la météo.
- **I1 ne varie pas ensemble** (corrélation de −0,34 sur les cinq saisons lisibles, calculée sur trop peu de points pour être fiable). Le 91 a très peu de feux (29 en six saisons, aucun en 2021 et 2024) : son I1 reste près de 100 % quoi qu'il arrive. Le 91 n'est donc **pas** un témoin utilisable pour I1 lui-même.
- **G1 n'est pas lisible dans le 91** : seules deux saisons dépassent 10 feux (2022 et 2023).

### Règle d'attribution (fixée avant l'action)

Une baisse de I1 dans le 77 après l'action est attribuée à l'action seulement si les cinq conditions sont réunies :

1. **Elle dépasse le bruit** : plus de 32 points sur une saison, ou une baisse qui se maintient sur plusieurs saisons réunies.
2. **La météo ne l'explique pas** : les jours d'alerte du 91 n'ont pas changé dans la même proportion que ceux du 77.
3. **Le nombre de feux du 77 est dans sa plage habituelle** : entre 8 et 53 feux en saison sur 2020-2025.
4. **La mesure est fiable** : règles Q08 et Q09 vertes pour la saison.
5. **Aucune autre action** du SDIS 77 n'a eu lieu la même saison, d'après la liste qu'il fournit.

Si une condition manque, la baisse est notée « non attribuée » et la décision attend une saison de plus.

### Cas particulier : si l'action change le seuil lui-même

Si la recommandation retenue relève le seuil N, I1 baisse mécaniquement, puisque le dénominateur ne compte plus les mêmes jours. Ce n'est pas une preuve d'efficacité. Dans ce cas, c'est **G1** qui juge l'action : elle n'est un succès que si G1 ne monte pas de plus de 15 points.

### Limites

- Un seul témoin, avec peu de feux : il contrôle la météo, pas le reste.
- Six saisons d'historique, dont une (2024) presque vide : la plage « habituelle » est étroite.
- Un jour d'alerte sans feu peut être un feu évité grâce au dispositif ; ce cas ne se mesure pas et reste dans le risque résiduel de la fiche.
