## Q2 - Journal des décisions

Ce fichier consigne les choix méthodologiques de Q2. Les définitions sont disponibles dans [glossaire_q2.md](glossaire_q2.md).

### Décisions retenues

| ID | Décision | Statut | Justification | Conséquence |
|---|---|---|---|---|
| Q2-D01 | L'analyse principale porte sur les feux d'au moins 1 hectare | Retenue | Ils constituent le périmètre des feux étendus étudiés pour le dispositif renforcé | `surface_parcourue_ha >= 1` par défaut, ajustable dans le dashboard |
| Q2-D02 | La période de référence est 2020-2025 | Retenue | Périmètre historique déclaré pour Q2 | Les filtres permettent des analyses par sous-période |
| Q2-D03 | Les mois sont filtrables | Retenue | Prise en compte de la saisonnalité | Le même filtre s'applique aux feux et au calendrier IFM |
| Q2-D04 | La commune est filtrable pour les indicateurs fondés sur les feux | Retenue | Permet une lecture territoriale | Les KPI de feux sont recalculés sur la commune |
| Q2-D05 | Le seuil retenu pour le dispositif renforcé est IFM 21,3 | **Retenue - décision finale à valider métier** | 21,3 correspond à l'entrée dans la classe EFFIS « Élevé » et fournit une règle commune évitant un dispositif renforcé dès les classes basses | Le seuil 21,3 devient la référence de Q2 |
| Q2-D06 | Les valeurs finales des KPI au seuil 21,3 ne sont pas encore inscrites dans les documents | Retenue | Les résultats doivent être validés avant publication | Les documents indiquent le choix du seuil sans annoncer de chiffres |
| Q2-D07 | Un seuil ou dispositif distinct pour chaque classe EFFIS n'est pas retenu | Retenue | Les classes faibles et modérées couvrent une grande partie du calendrier et conduiraient à une alerte très fréquente, coûteuse humainement et financièrement | Les classes restent descriptives, mais ne définissent pas chacune un dispositif renforcé |
| Q2-D08 | Un dispositif par classe nécessiterait des caractéristiques complémentaires | Retenue | La météo seule ne suffit pas à cibler les zones : population, habitat, forêt, accessibilité et fréquentation seraient nécessaires | Ces critères sont reportés jusqu'à disponibilité de données suffisantes |
| Q2-D09 | Le nombre de feux de plus de 1 hectare par classe est insuffisant pour construire des profils robustes | Retenue | Les faibles effectifs rendent les conclusions instables et sensibles à quelques cas | Pas de dimensionnement spécifique par classe à ce stade |
| Q2-D10 | « Feu couvert » ne signifie pas « feu maîtrisé » | Retenue | La causalité n'est pas démontrée | Vocabulaire neutre conservé |
| Q2-D11 | « Taux de fausses alertes » est remplacé par « part des couvertures sans feu » | Retenue | Un danger élevé sans feu n'est pas une erreur | Interprétation non causale |
| Q2-D12 | Les feux sans IFM exploitable sont suivis séparément | Retenue | Sépare la qualité des données de la performance du seuil | Exclusion du dénominateur de la part couverte |
| Q2-D13 | Les autres seuils restent utilisables pour l'analyse de sensibilité | Retenue | Le dashboard manuel permet de tester la robustesse du choix sans modifier la recommandation | 21,3 reste le seuil recommandé |

### Retour sur les premiers résultats par classe

Les premiers résultats KPI par classe affichaient, pour plusieurs classes, une part de feux couverts de 100 % et aucun feu sous le seuil. Ce résultat venait du fait que les feux étaient filtrés dans l'intervalle d'une classe avant d'être comparés à la borne inférieure de cette même classe.

Ces résultats ne permettaient pas de justifier un dispositif par classe. Surtout, appliquer un dispositif renforcé dès chaque borne de classe aurait conduit à une alerte très fréquente dans les classes basses. Cette mobilisation permanente ou quasi permanente serait difficilement soutenable pour le SDIS 77 sur les plans humain, organisationnel et financier.

### Raison du choix de 21,3

Le seuil de 21,3 est retenu comme référence unique parce qu'il correspond à l'entrée dans la classe « Élevé ». Il évite de déclencher un dispositif renforcé dès les classes Faible ou Modéré, tout en conservant une règle harmonisée et compréhensible.

Ce choix ne signifie pas que les classes inférieures sont sans danger. Les feux sous 21,3 devront être analysés et, lorsque les données le permettront, le seuil devra être couplé à des critères territoriaux complémentaires.

### Données complémentaires nécessaires

| Donnée ou caractéristique | Utilité | Statut |
|---|---|---|
| Population et densité autour des feux | Identifier les enjeux humains | À collecter / définir |
| Proximité des habitations et établissements sensibles | Prioriser les zones exposées | À collecter |
| Couverture forestière et occupation du sol | Caractériser le combustible et les zones sensibles | Source à stabiliser |
| Accessibilité et distance aux secours | Adapter le prépositionnement | Donnée opérationnelle à obtenir |
| Fréquentation touristique ou de loisirs | Identifier les périodes à risque humain | Source à définir |
| Coût d'un jour de dispositif renforcé | Évaluer la soutenabilité du seuil | À collecter auprès du SDIS 77 |

### Choix abandonnés ou reportés

| Choix | Décision | Pourquoi | Conséquence |
|---|---|---|---|
| Dispositif renforcé distinct pour chaque classe EFFIS | Abandonné à ce stade | Risque d'alerte quasi permanente dans les classes basses et coût humain et financier important | Seuil unique de 21,3 |
| Dimensionnement du dispositif à partir des feux de chaque classe | Reporté | Trop peu de feux de plus de 1 hectare par classe pour une analyse robuste | Attendre davantage de données ou regrouper les observations |
| Publication des résultats KPI au seuil 21,3 | Reportée | Résultats à valider avant inscription dans les documents de décision | Aucun chiffre 21,3 dans les documents actuels |
| Optimisation libre du seuil par pas de 0,1 | Analyse secondaire | Risque de surajustement à l'historique | Page manuelle conservée pour la sensibilité |
| Appeler les feux couverts « feux maîtrisés » | Abandonné | Causalité non démontrée | Vocabulaire corrigé |

### Prochaines décisions nécessaires

- Valider avec le SDIS 77 le seuil de référence de 21,3.
- Définir le contenu opérationnel et le coût du dispositif renforcé associé.
- Collecter les caractéristiques territoriales complémentaires.
- Réévaluer la faisabilité d'une adaptation locale lorsque l'effectif de feux étendus sera suffisant.
- Valider les résultats KPI avant leur publication dans les documents.
