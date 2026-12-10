## Q2 - Fiches d'indicateurs

**Question analytique :** quel seuil IFM retenir pour le dispositif préventif renforcé en Seine-et-Marne sans imposer une alerte quasi permanente ?  
**Objectif associé :** retenir le seuil IFM de **21,3** comme référence commune du dispositif renforcé, analyser les feux d'au moins 1 hectare situés sous ce seuil et documenter la charge d'activation, avec publication des résultats validés et des KPI principaux mesurant les cas extrêmes.  
**Période de référence :** 2020-2025.  
**Renvois :** les choix méthodologiques sont consignés dans [decision_q2.md](decision_q2.md), le plan causal dans [03_attributions_q2.md](03_attributions_q2.md) et les définitions dans [glossaire_q2.md](glossaire_q2.md).

### Jeu d'indicateurs v0

| Rôle | Indicateur | Décision éclairée |
|---|---|---|
| **KPI principal** | Part des feux d'au moins 1 ha couverts par le seuil 21,3 | Apprécier la couverture historique obtenue avec le seuil commun retenu |
| KPI secondaire | Nombre de feux d'au moins 1 ha couverts par le seuil 21,3 | Donner le volume concret derrière la part couverte |
| Garde-fou | Nombre de feux d'au moins 1 ha sous le seuil 21,3 | Repérer les feux que le seuil ne couvrirait pas et dont les caractéristiques doivent être analysées |
| Indicateur de charge | Part des couvertures sans feu au seuil 21,3 | Apprécier la fréquence des jours couverts sans feu étendu observé et la charge potentielle du dispositif |

> **Décision méthodologique :** les KPI ne sont plus calculés séparément après filtrage préalable des feux dans chaque classe EFFIS. Cette ancienne méthode produisait mécaniquement 100 % de couverture à la borne inférieure de la classe. Le seuil par classe est également écarté car les classes faibles conduiraient à une alerte très fréquente, coûteuse humainement et financièrement, et parce que les feux de plus de 1 hectare sont trop peu nombreux par classe pour construire des profils robustes.

> **Publication des résultats :** les résultats validés au seuil 21,3 sont de **6 feux couverts sur 7 (85,7 %)**, **1 feu sous le seuil (14,3 %)** et **97,8 % de couvertures sans feu**.

### Indicateur 1 - Part des feux d'au moins 1 ha couverts par le seuil 21,3

#### 1. Question et objectif

Mesurer la couverture historique théorique obtenue en appliquant un seuil IFM commun de 21,3 à tous les feux du périmètre filtré.

Cet indicateur ne mesure ni l'extinction, ni la maîtrise, ni l'évitement d'un feu. **Résultat validé : 6 feux couverts sur 7, soit 85,7 %.**

#### 2. Formule

- **Numérateur :** feux d'au moins 1 ha avec IFM exploitable et `IFM >= 21,3`.
- **Dénominateur :** tous les feux d'au moins 1 ha avec IFM exploitable dans le périmètre filtré.
- **Unité :** pourcentage.

```text
Part couverte = feux >= 1 ha avec IFM >= 21,3
                ---------------------------------- x 100
                feux >= 1 ha avec IFM exploitable
```

Les feux sans IFM exploitable sont exclus du dénominateur et suivis séparément comme problème de qualité de données.

#### 3. Paramètres

- **Seuil IFM :** fixé à 21,3 pour la recommandation principale.
- **Années et mois :** modifient les feux et les jours admissibles et permettent de comparer des périodes saisonnières équivalentes.
- **Commune :** limite les feux au territoire sélectionné.
- **Surface minimale :** 1 ha par défaut, ajustable dans le dashboard.
- **Analyse de sensibilité :** d'autres seuils peuvent être testés dans une page séparée, sans remplacer la recommandation principale.

#### 4. Périmètre, période, granularité et fréquence

- **Territoire :** Seine-et-Marne, avec filtre communal.
- **Période de référence :** 2020-2025.
- **Saisonnalité :** mois sélectionnés dans le dashboard.
- **Granularité :** un feu BDIFF.
- **Fréquence de mise à jour :** annuelle, après consolidation de la BDIFF et de l'IFM.

#### 5. Source exacte et champs

- `marts.fait_feux` : `date_alerte`, `surface_parcourue_ha`, `code_insee`, `nom_commune` ; `marts.fait_danger_jour` : `ifm_max` (IFM du département le jour de l'alerte, journal D39).
- Seuil : 21,3, borne d'entrée dans la classe EFFIS « Élevé ».

#### 6. Lignes utilisables

```text
Lignes utilisables = feux avec date, surface et IFM exploitables
                     -------------------------------------------- x 100
                     feux >= 1 ha du périmètre
```

La valeur de complétude doit être suivie avec l'effectif. Sur le périmètre validé, **7 feux sont analysés**, dont **6 couverts (85,7 %) et 1 sous le seuil (14,3 %)**.

#### 7. Proxy et biais

Le terme « couvert » est un proxy : il signifie que l'IFM atteint 21,3 le jour du feu. Il ne prouve pas que le dispositif aurait été réellement activé ni que le feu aurait été maîtrisé. Le biais est une surestimation potentielle de la couverture opérationnelle réelle.

#### 8. Décision éclairée

- Vérifier si 21,3 fournit une couverture jugée acceptable des feux étendus.
- Identifier les feux sous 21,3 pour orienter de futures adaptations territoriales.
- Comparer la couverture à la charge d'activation et aux contraintes humaines et financières.

#### 9. Propriétaire

- **Calcul :** responsable data/KPI de Q2.
- **Relecture métier :** SDIS 77 ou référent opérationnel désigné.

#### Jugement RACER

- **Relevant :** directement relié au seuil retenu.
- **Accepted :** compréhensible si la couverture est explicitement qualifiée de théorique.
- **Credible :** reproductible sur BDIFF et IFM, sous réserve de la qualité de la jointure.
- **Easy :** calcul simple et automatisable.
- **Robust :** dépend de la complétude de l'IFM et du nombre de feux disponibles.

#### Détournement possible, garde-fou et risque résiduel

- **Détournement :** abaisser le seuil pour augmenter artificiellement la couverture.
- **Garde-fou :** part des couvertures sans feu, nombre de feux sous le seuil et coût des jours d'activation.
- **Risque résiduel :** le coût réel du dispositif et son effet opérationnel ne sont pas encore connus.

#### Référence, bruit et seuil d'alerte

- **Référence :** valeur 2020-2025, mêmes mois, même territoire et seuil fixe de 21,3.
- **Bruit :** variation annuelle de la part couverte ; non estimable si l'effectif est insuffisant.
- **Seuil d'alerte :** baisse annuelle supérieure à la plus forte baisse historique habituelle, après contrôle d'une tendance et de la complétude.

### Indicateur 2 - Nombre de feux d'au moins 1 ha couverts par le seuil 21,3

#### 1. Question et objectif

Donner le volume concret de feux étendus associé à la part couverte au seuil 21,3. **Résultat validé : 6 feux couverts sur 7.**

#### 2. Formule

- **Numérateur :** feux d'au moins 1 ha avec IFM exploitable et `IFM >= 21,3`.
- **Dénominateur :** aucun.
- **Unité :** nombre de feux.

#### 3. Paramètres

Seuil fixe de 21,3, années, mois, commune et surface minimale. La comparaison entre communes ne doit pas reposer sur ce nombre seul, car les volumes historiques diffèrent.

#### 4. Périmètre, période, granularité et fréquence

Identiques à l'indicateur principal. Granularité : feu. Mise à jour annuelle.

#### 5. Source exacte et champs

`marts.fait_feux` : `date_alerte`, `surface_parcourue_ha`, `code_insee`, `nom_commune` ; `marts.fait_danger_jour` : `ifm_max` (IFM du département le jour de l'alerte, journal D39).

#### 6. Lignes utilisables

Même taux de lignes utilisables que l'indicateur principal.

#### 7. Proxy et biais

« Couvert » reste un proxy de déclenchement théorique. Le nombre ne mesure pas des feux évités ou maîtrisés.

#### 8. Décision éclairée

Permet de vérifier que la part couverte ne repose pas sur un effectif trop faible et de donner le volume historique concerné.

#### 9. Propriétaire

Responsable data/KPI ; relecture SDIS 77.

#### Jugement RACER

- **Relevant :** complète la part par un volume.
- **Accepted :** lecture immédiate.
- **Credible :** reproductible.
- **Easy :** simple comptage.
- **Robust :** doit être lu avec le total de feux exploitables.

#### Détournement possible, garde-fou et risque résiduel

- **Détournement :** comparer les communes uniquement par le nombre brut.
- **Garde-fou :** part couverte et effectif total exploitable.
- **Risque résiduel :** faible effectif ou concentration sur une année atypique.

#### Référence, bruit et seuil d'alerte

- **Référence :** nombre annuel moyen 2020-2025 au seuil 21,3 et à périmètre constant.
- **Bruit :** amplitude annuelle historique, après vérification d'une tendance.
- **Seuil d'alerte :** baisse au-delà de la variation historique habituelle, avec revue de la qualité des données et du périmètre.

### Indicateur 3 - Nombre de feux d'au moins 1 ha sous le seuil 21,3

#### 1. Question et objectif

Identifier les feux étendus qui ne seraient pas couverts par le déclenchement au seuil 21,3. **Résultat validé : 1 feu sur 7, soit 14,3 %.**

#### 2. Formule

- **Numérateur :** feux d'au moins 1 ha avec IFM exploitable et `IFM < 21,3`.
- **Dénominateur :** aucun.
- **Unité :** nombre de feux.

#### 3. Paramètres

Seuil fixe 21,3, années, mois, commune et surface minimale.

#### 4. Périmètre, période, granularité et fréquence

Seine-et-Marne ou commune sélectionnée ; 2020-2025 ; mois sélectionnés ; granularité feu ; mise à jour annuelle.

#### 5. Source exacte et champs

`marts.fait_feux` : `date_alerte`, `surface_parcourue_ha`, `code_insee`, `nom_commune` ; `marts.fait_danger_jour` : `ifm_max` (IFM du département le jour de l'alerte, journal D39).

Les caractéristiques futures pourront inclure population, densité, proximité des habitations, couverture forestière, accessibilité et fréquentation, sous réserve de sources et de proxys documentés.

#### 6. Lignes utilisables

Feux d'au moins 1 ha avec IFM et localisation exploitables, rapportés aux feux d'au moins 1 ha du périmètre.

#### 7. Proxy et biais

« Sous le seuil » signifie uniquement que l'IFM est inférieur à 21,3. Cela ne signifie ni absence d'intervention ni absence de danger.

#### 8. Décision éclairée

Déclencher l'analyse détaillée des cas non couverts. Si des caractéristiques récurrentes apparaissent, elles pourront compléter le seuil lorsque davantage de données seront disponibles.

Le faible nombre de feux de plus de 1 hectare par classe empêche actuellement de définir un dispositif propre à chaque classe.

#### 9. Propriétaire

Responsable data/KPI ; qualification métier par le SDIS 77.

#### Jugement RACER

- **Relevant :** mesure le risque résiduel du seuil 21,3.
- **Accepted :** acceptable si le terme « sous le seuil » est privilégié à « non pris en charge ».
- **Credible :** calcul direct sur les feux exploitables.
- **Easy :** simple comptage et tableau détaillé.
- **Robust :** dépend de la fiabilité de l'IFM associé au feu et de l'effectif disponible.

#### Détournement possible, garde-fou et risque résiduel

- **Détournement :** modifier le seuil sur la base d'un seul cas atypique.
- **Garde-fou :** afficher l'effectif, les années, la surface et la commune ; rechercher des caractéristiques récurrentes.
- **Risque résiduel :** variables territoriales encore absentes et effectif limité.

#### Référence, bruit et seuil d'alerte

- **Référence :** distribution annuelle 2020-2025 au seuil 21,3, mêmes mois et même territoire.
- **Bruit :** variation annuelle du nombre de feux sous le seuil ; non estimable si l'effectif est insuffisant.
- **Seuil d'alerte :** nombre annuel supérieur au maximum historique habituel ou apparition d'un cas répondant à une règle d'enjeu fixée à l'avance.

### Indicateur 4 - Part des couvertures sans feu au seuil 21,3

#### 1. Question et objectif

Mesurer la charge préventive potentielle du seuil 21,3 sans qualifier ces journées de « fausses alertes ». **Résultat validé : 97,8 % de couvertures sans feu.**

#### 2. Formule

- **Numérateur :** jours avec `IFM >= 21,3` sans feu d'au moins 1 ha observé dans le même périmètre.
- **Dénominateur :** total des jours avec `IFM >= 21,3`.
- **Unité :** pourcentage des jours couverts.

#### 3. Paramètres

Seuil fixe 21,3, période, mois et territoire. Le territoire doit être identique pour l'IFM et les feux.

#### 4. Périmètre, période, granularité et fréquence

- **Granularité :** jour-territoire.
- **Période :** 2020-2025 et mois sélectionnés.
- **Fréquence :** annuelle.
- **Restriction actuelle :** si `ifm_max` est départemental, l'indicateur reste départemental et ne doit pas être interprété comme communal.

#### 5. Source exacte et champs

- `marts.fait_danger_jour` : `jour`, `ifm_max`, `code_departement`.
- `marts.fait_feux` : `date_alerte`, `surface_parcourue_ha`, `code_insee`.

#### 6. Lignes utilisables

Nombre de jours avec `jour` et `ifm_max` renseignés, divisé par le nombre de jours calendaires attendus pour les années et mois sélectionnés.

#### 7. Proxy et biais

Une couverture sans feu n'est pas une fausse alerte : le danger peut avoir été réel sans départ de feu. Comparer un IFM départemental à des feux communaux surestime en outre les jours sans feu à l'échelle communale.

#### 8. Décision éclairée

Évaluer si le seuil de 21,3 entraînerait une charge d'activation compatible avec les moyens humains et financiers du SDIS 77.

Cet indicateur est central dans l'abandon du seuil par classe : déclencher dès les classes basses augmenterait fortement la fréquence des jours couverts et pourrait conduire à une alerte quasi permanente.

#### 9. Propriétaire

Responsable data/KPI ; validation de l'échelle et lecture métier par le SDIS 77.

#### Jugement RACER

- **Relevant :** représente la charge utile à la décision financière et humaine.
- **Accepted :** accepté si défini sans notion de faute.
- **Credible :** crédible uniquement à échelle géographique identique.
- **Easy :** calcul simple sur un calendrier quotidien complet.
- **Robust :** non robuste en lecture communale avec l'IFM départemental actuel.

#### Détournement possible, garde-fou et risque résiduel

- **Détournement :** relever le seuil pour réduire la charge sans considérer les feux sous le seuil.
- **Garde-fou :** part des feux couverts, feux sous le seuil et conséquences territoriales.
- **Risque résiduel :** absence de mesure directe des coûts et impossibilité d'attribuer l'absence de feu au dispositif.

#### Référence, bruit et seuil d'alerte

- **Référence :** valeur 2020-2025 au seuil 21,3, pour les mêmes mois et le même territoire.
- **Bruit :** variation annuelle historique, après contrôle de la complétude du calendrier.
- **Seuil d'alerte :** hausse supérieure à la variation historique habituelle, associée à une revue des coûts et de la soutenabilité.

### Pre-mortem du jeu v0

| Rang | Cause d'échec à un an | Probabilité | Gravité | Garde-fou |
|---:|---|---|---|---|
| 1 | La part des couvertures sans feu est interprétée par commune alors que l'IFM est départemental | Élevée | Élevée | Masquer l'indicateur communal ou produire un IFM journalier par zone |
| 2 | Les conclusions reposent sur trop peu de feux d'au moins 1 ha | Élevée | Élevée | Afficher les effectifs, analyser plusieurs années et déclarer le bruit non estimable si nécessaire |
| 3 | Le seuil 21,3 est appliqué sans mesure du coût humain et financier | Élevée | Élevée | Collecter heures-agents, moyens et coût incrémental avant validation métier |
| 4 | « Couvert » est interprété comme « maîtrisé » | Moyenne | Élevée | Définition dans le glossaire, aide dans le dashboard et validation métier |

### Indicateurs ou approches écartés

| Indicateur ou approche | Raison |
|---|---|
| Dispositif distinct pour chaque classe EFFIS | Écarté à ce stade : risque d'alerte quasi permanente dans les classes basses, coûts humain et financier importants et effectif insuffisant de feux étendus par classe |
| Couverture calculée après filtrage des feux dans une classe | Écartée : produit mécaniquement 100 % à la borne inférieure de la classe |
| Rendement « feux couverts par jour d'activation » | Écarté : mélange une couverture des feux et une charge départementale et peut favoriser un seuil couvrant trop peu de feux |
| Jours moyens d'activation par an | Écarté de l'affichage principal : redondant avec le calendrier d'activation |
| Feux maîtrisés | Écarté : aucune donnée ne permet d'attribuer la maîtrise du feu au dispositif |
| Population exposée | Reportée : source, rayon d'exposition et méthode de dédoublonnage non fixés |
