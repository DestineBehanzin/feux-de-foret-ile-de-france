# Q2 - Fiches d'indicateurs

**Question analytique :** à partir de quel niveau renforcer le dispositif préventif en Seine-et-Marne ?  
**Objectif associé :** évaluer chaque niveau de dispositif associé à une classe EFFIS, à partir de la borne inférieure de la classe, puis analyser les feux d'au moins 1 hectare situés sous ce seuil afin d'adapter les mesures en tenant compte des contraintes financières.  
**Période de référence :** 2020-2025.  
**Renvois :** les choix méthodologiques sont consignés dans [`decision_q2.md`](decision_q2.md), le plan causal dans [`attributions_q2.md`](attributions_q2.md) et les définitions dans [`glossaire_q2.md`](glossaire_q2.md).

## Jeu d'indicateurs v0

| Rôle | Indicateur | Décision éclairée |
|---|---|---|
| **KPI principal** | Part des feux d'au moins 1 ha couverts par le niveau | Apprécier la couverture historique obtenue avec la borne inférieure de la classe EFFIS sélectionnée |
| KPI secondaire | Nombre de feux d'au moins 1 ha couverts par le niveau | Donner le volume concret derrière la part couverte |
| Garde-fou | Nombre de feux d'au moins 1 ha sous le seuil du niveau | Repérer les feux qui n'auraient pas déclenché le niveau étudié et dont les caractéristiques doivent être analysées |
| Indicateur de charge | Part des jours d'activation sans feu d'au moins 1 ha observé | Apprécier la fréquence d'activation préventive sans feu étendu observé |

---

## Indicateur 1 - Part des feux d'au moins 1 ha couverts par le niveau

### 1. Question et objectif

Cet indicateur répond à Q2 en mesurant la couverture historique associée à la borne inférieure de la classe EFFIS sélectionnée. Il ne mesure ni l'extinction, ni la maîtrise, ni l'évitement d'un feu.

### 2. Formule

- **Numérateur :** nombre de feux d'au moins 1 ha disposant d'un IFM exploitable et dont l'IFM du jour est supérieur ou égal au seuil de la classe.
- **Dénominateur :** nombre total de feux d'au moins 1 ha disposant d'un IFM exploitable dans le périmètre filtré.
- **Unité :** pourcentage.

```text
Part couverte = feux >= 1 ha avec IFM >= seuil
                -------------------------------- x 100
                feux >= 1 ha avec IFM exploitable
```

Les feux sans IFM exploitable sont exclus du dénominateur et suivis séparément comme problème de qualité de données.

### 3. Paramètres

- **Classe EFFIS :** fixe automatiquement le seuil à sa borne inférieure : 0 ; 11,2 ; 21,3 ; 38 ; 50 ; 70.
- **Années et mois :** modifient les feux et les jours admissibles ; ils permettent de comparer des périodes saisonnières équivalentes.
- **Commune :** limite les feux au territoire sélectionné.
- **Surface minimale :** fixée à 1 ha pour l'analyse principale.

Une classe plus basse augmente généralement la couverture, mais peut augmenter la charge d'activation. Une classe plus élevée réduit généralement la couverture et augmente le nombre de feux sous le seuil.

### 4. Périmètre, période, granularité et fréquence

- **Territoire :** Seine-et-Marne, avec filtre communal.
- **Période de référence :** 2020-2025.
- **Saisonnalité :** mois sélectionnés dans le dashboard.
- **Granularité du numérateur :** un feu BDIFF.
- **Fréquence de mise à jour :** annuelle, après consolidation de la BDIFF et de l'IFM.

### 5. Source exacte et champs

- `marts.fait_feux` : `date_alerte`, `ifm_jour`, `surface_parcourue_ha`, `code_insee`, `nom_commune`.
- Classe et seuil : classes EFFIS du FWI, appliquées dans le dashboard.

### 6. Lignes utilisables

```text
Lignes utilisables = feux avec date_alerte, surface_parcourue_ha,
                     code_insee et ifm_jour renseignés
                     ------------------------------------------- x 100
                     feux >= 1 ha du périmètre
```

La valeur doit être calculée et affichée avant publication. Aucun pourcentage n'est inventé dans cette fiche.

### 7. Proxy et biais

Le terme « couvert » est un proxy : il signifie que l'IFM atteint la borne du niveau le jour du feu. Il ne prouve pas que le dispositif aurait été effectivement activé ni que le feu aurait été maîtrisé. Le biais est une **surestimation potentielle de la couverture opérationnelle réelle**.

### 8. Décision éclairée

- Si la part couverte est faible, le niveau sélectionné couvre mal l'historique des feux étendus ; il faut examiner une classe plus basse ou anticiper certaines mesures dans les zones à enjeux.
- Si elle augmente mais que la charge d'activation devient excessive, les contraintes financières et les caractéristiques des feux sous le seuil servent à cibler l'adaptation plutôt qu'à généraliser un renforcement coûteux.

### 9. Propriétaire

- **Calcul :** responsable data/KPI du projet Q2.
- **Relecture métier :** SDIS 77 ou référent opérationnel désigné.

### Jugement RACER

- **Relevant :** directement relié au choix du niveau de dispositif.
- **Accepted :** compréhensible si « couvert » est défini comme une couverture théorique par le seuil.
- **Credible :** calcul reproductible sur BDIFF et IFM, sous réserve de la qualité de la jointure.
- **Easy :** calcul simple et automatisable dans le dashboard.
- **Robust :** robuste seulement si les IFM non exploitables sont exclus et si l'effectif de feux est affiché.

### Détournement possible, garde-fou et risque résiduel

- **Détournement :** choisir systématiquement la classe la plus basse pour afficher une couverture proche de 100 %.
- **Garde-fou :** nombre de feux sous le seuil, part des jours d'activation sans feu observé et contraintes financières.
- **Risque résiduel :** le coût réel d'un niveau de dispositif n'est pas encore chiffré et la couverture ne prouve pas l'effet opérationnel.

### Référence, bruit et seuil d'alerte

- **Référence :** valeur 2020-2025, sur les mêmes mois, la même commune et le même seuil de classe.
- **Historique retenu :** 2020-2025, car il correspond au périmètre déclaré de Q2 et permet une lecture annuelle cohérente.
- **Bruit :** à estimer en recalculant la part année par année, puis en vérifiant une tendance. Si une commune a trop peu de feux, le bruit est **non estimable** à cette échelle.
- **Seuil d'alerte :** une baisse annuelle supérieure à la plus forte baisse historique observée déclenche une revue du niveau et des données. La valeur numérique sera inscrite après calcul du bruit.

---

## Indicateur 2 - Nombre de feux d'au moins 1 ha couverts par le niveau

### 1. Question et objectif

Donner le volume concret de feux étendus associé à la part couverte.

### 2. Formule

- **Numérateur :** feux d'au moins 1 ha avec IFM exploitable et IFM supérieur ou égal au seuil.
- **Dénominateur :** aucun.
- **Unité :** nombre de feux.

### 3. Paramètres

Classe EFFIS, années, mois, commune et surface minimale. La comparaison entre communes ne doit pas reposer sur ce nombre seul, car les volumes historiques diffèrent.

### 4. Périmètre, période, granularité et fréquence

Identiques à l'indicateur principal. Granularité : feu. Mise à jour annuelle.

### 5. Source exacte et champs

`marts.fait_feux` : `date_alerte`, `ifm_jour`, `surface_parcourue_ha`, `code_insee`, `nom_commune`.

### 6. Lignes utilisables

Même taux de lignes utilisables que l'indicateur principal.

### 7. Proxy et biais

« Couvert » reste un proxy de déclenchement théorique. Il peut surestimer la couverture opérationnelle réelle.

### 8. Décision éclairée

Permet de vérifier que la part couverte ne repose pas sur un effectif trop faible et d'indiquer le volume historique concerné.

### 9. Propriétaire

Responsable data/KPI ; relecture SDIS 77.

### Jugement RACER

- **Relevant :** complète la part par un volume.
- **Accepted :** lecture immédiate.
- **Credible :** reproductible sur les mêmes données.
- **Easy :** simple comptage.
- **Robust :** doit toujours être lu avec le total de feux exploitables.

### Détournement possible, garde-fou et risque résiduel

- **Détournement :** comparer des communes uniquement par le nombre brut.
- **Garde-fou :** part couverte et effectif total exploitable.
- **Risque résiduel :** faible effectif ou concentration sur une année atypique.

### Référence, bruit et seuil d'alerte

- **Référence :** nombre annuel moyen 2020-2025 à périmètre constant.
- **Bruit :** amplitude annuelle historique, après vérification d'une tendance.
- **Seuil d'alerte :** baisse au-delà de la plus forte baisse historique, avec revue de la couverture et de la qualité des données.

---

## Indicateur 3 - Nombre de feux d'au moins 1 ha sous le seuil du niveau

### 1. Question et objectif

Identifier les feux étendus qui n'auraient pas déclenché le niveau étudié sur le seul critère de l'IFM.

### 2. Formule

- **Numérateur :** feux d'au moins 1 ha avec IFM exploitable strictement inférieur à la borne de la classe.
- **Dénominateur :** aucun.
- **Unité :** nombre de feux.

### 3. Paramètres

Les mêmes filtres que l'indicateur principal. Une classe plus élevée augmente généralement ce nombre.

### 4. Périmètre, période, granularité et fréquence

Seine-et-Marne ou commune sélectionnée ; 2020-2025 ; mois sélectionnés ; granularité feu ; mise à jour annuelle.

### 5. Source exacte et champs

`marts.fait_feux` : `date_alerte`, `ifm_jour`, `surface_parcourue_ha`, `code_insee`, `nom_commune`. Les caractéristiques complémentaires futures pourront inclure population, densité, proximité des habitations, couverture forestière et accessibilité, avec sources et proxys documentés avant usage.

### 6. Lignes utilisables

Feux d'au moins 1 ha avec IFM exploitable et localisation exploitable, divisés par tous les feux d'au moins 1 ha du périmètre.

### 7. Proxy et biais

« Non couvert » signifie uniquement « sous la borne du niveau ». Il ne signifie ni absence d'intervention, ni absence de couverture par un niveau inférieur. Employer ce terme sans définition conduirait à une surestimation du défaut de prise en charge.

### 8. Décision éclairée

Déclenche l'analyse détaillée des cas sous le seuil. Si ces feux sont nombreux, étendus ou concentrés dans des zones à enjeu, le décideur peut anticiper certaines mesures à une classe inférieure, sous contrainte financière.

### 9. Propriétaire

Responsable data/KPI ; qualification métier par le SDIS 77.

### Jugement RACER

- **Relevant :** mesure le risque résiduel de la règle de classe.
- **Accepted :** acceptable si le terme « sous le seuil » est privilégié à « non pris en charge ».
- **Credible :** calcul direct sur les feux exploitables.
- **Easy :** simple comptage et tableau détaillé.
- **Robust :** dépend de la fiabilité de l'IFM associé au feu et de l'effectif disponible.

### Détournement possible, garde-fou et risque résiduel

- **Détournement :** abaisser le seuil sur la base d'un seul cas atypique.
- **Garde-fou :** afficher l'effectif, les années, la surface, la commune et vérifier les caractéristiques récurrentes avant toute adaptation.
- **Risque résiduel :** variables territoriales encore absentes ou utilisées comme proxys imparfaits.

### Référence, bruit et seuil d'alerte

- **Référence :** distribution annuelle 2020-2025 par classe, mêmes mois et même territoire.
- **Bruit :** variation annuelle du nombre et de la part de feux sous le seuil ; non estimable si l'effectif est insuffisant.
- **Seuil d'alerte :** apparition d'un nombre annuel de feux sous le seuil supérieur au maximum historique, ou présence d'un cas sous le seuil répondant à une règle d'enjeu fixée à l'avance. La règle d'enjeu sera finalisée lorsque les variables territoriales seront disponibles.

---

## Indicateur 4 - Part des jours d'activation sans feu d'au moins 1 ha observé

### 1. Question et objectif

Mesurer la charge préventive produite par une classe, sans qualifier ces journées de « fausses alertes ».

### 2. Formule

- **Numérateur :** jours où l'IFM atteint ou dépasse la borne de la classe sans feu d'au moins 1 ha observé dans le même périmètre.
- **Dénominateur :** total des jours où l'IFM atteint ou dépasse cette borne.
- **Unité :** pourcentage de jours d'activation.

### 3. Paramètres

Classe EFFIS, période, mois et territoire. Le territoire doit être identique pour l'IFM et les feux.

### 4. Périmètre, période, granularité et fréquence

- **Granularité :** jour-territoire.
- **Période :** 2020-2025 et mois sélectionnés.
- **Fréquence :** annuelle.
- **Restriction actuelle :** si `ifm_max` est départemental, l'indicateur est départemental et ne doit pas être présenté comme communal.

### 5. Source exacte et champs

- `marts.fait_danger_jour` : `jour`, `ifm_max`, `code_departement`.
- `marts.fait_feux` : `date_alerte`, `surface_parcourue_ha`, `code_insee`.

### 6. Lignes utilisables

Nombre de jours avec `jour` et `ifm_max` renseignés, divisé par le nombre de jours calendaires attendus pour les années et mois sélectionnés. La complétude doit être publiée.

### 7. Proxy et biais

Un jour d'activation sans feu n'est pas une fausse alerte : le danger peut avoir été réel sans départ de feu. Le biais d'une lecture en « fausse alerte » serait une **surestimation de l'inutilité du dispositif**. En outre, comparer un IFM départemental à des feux communaux surestime les jours sans feu de la commune.

### 8. Décision éclairée

Permet de comparer la prudence et la charge générées par les classes. Une part élevée appelle une analyse des coûts, mais ne justifie pas à elle seule de relever la classe.

### 9. Propriétaire

Responsable data/KPI ; validation de l'échelle et lecture métier par le SDIS 77.

### Jugement RACER

- **Relevant :** représente une dimension de charge utile à la décision financière.
- **Accepted :** accepté si renommé et défini sans notion de faute.
- **Credible :** crédible uniquement à échelle géographique identique.
- **Easy :** calcul simple sur un calendrier quotidien complet.
- **Robust :** non robuste en lecture communale avec l'IFM départemental actuel.

### Détournement possible, garde-fou et risque résiduel

- **Détournement :** relever le seuil pour réduire cet indicateur sans considérer les feux sous le seuil.
- **Garde-fou :** part des feux couverts et nombre de feux sous le seuil.
- **Risque résiduel :** absence de mesure directe des coûts et impossibilité d'attribuer l'absence de feu au dispositif.

### Référence, bruit et seuil d'alerte

- **Référence :** valeur 2020-2025 pour la même classe, les mêmes mois et le même territoire.
- **Bruit :** variation annuelle historique, après contrôle de la complétude du calendrier.
- **Seuil d'alerte :** hausse supérieure à la plus forte hausse historique, associée à une revue du coût et du niveau. Non calculable par commune tant que l'IFM communal n'est pas disponible.

---

## Pre-mortem du jeu v0

| Rang | Cause d'échec à un an | Probabilité | Gravité | Garde-fou |
|---:|---|---|---|---|
| 1 | Le taux de jours d'activation est interprété par commune alors que l'IFM est départemental | Élevée | Élevée | Masquer l'indicateur au niveau communal ou produire un IFM journalier par commune |
| 2 | Les conclusions reposent sur trop peu de feux d'au moins 1 ha | Élevée | Élevée | Afficher l'effectif exploitable, la répartition annuelle et déclarer le bruit non estimable si nécessaire |
| 3 | « Couvert » est interprété comme « maîtrisé » | Moyenne | Élevée | Définition dans le glossaire, aide dans le dashboard et validation métier |

## Indicateurs écartés

| Indicateur | Raison |
|---|---|
| Rendement « feux couverts par jour d'activation » | Écarté : mélange une couverture des feux et une charge départementale, et peut favoriser une classe très haute couvrant trop peu de feux |
| Jours moyens d'activation par an | Écarté de l'affichage principal : redondant avec le calendrier d'activation et non nécessaire aux quatre KPI retenus |
| Feux maîtrisés | Écarté : aucune donnée ne permet d'attribuer la maîtrise du feu au dispositif |
| Population exposée | Reportée : la source, le rayon d'exposition et la méthode de dédoublonnage ne sont pas encore fixés |
