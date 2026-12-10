## Q2 - Glossaire KPI

Les définitions ci-dessous correspondent à la décision méthodologique actuelle de Q2. Le seuil recommandé pour le dispositif renforcé est **IFM 21,3**. Sur le périmètre étudié, il couvre **6 feux sur 7 (85,7 %)** ; **1 feu sur 7 (14,3 %)** reste sous le seuil et la **part des activations sans feu atteint 97,8 %**.

| Terme | Définition retenue pour Q2 | Source / statut |
|---|---|---|
| **Attribution** | Démarche visant à déterminer si une variation observée vient du dispositif, d'un changement concomitant ou du bruit. | Cours KPI |
| **Baseline** | Situation sans l'ajout recommandé. Seuls les coûts et bénéfices supplémentaires sont comptés dans le ROI. | Cours KPI |
| **BDIFF** | Base utilisée pour les dates, communes et surfaces parcourues des feux. | Source projet |
| **Borne 21,3** | Valeur d'IFM correspondant à l'entrée dans la classe EFFIS « Élevé ». Elle est retenue comme seuil de référence du dispositif renforcé. | EFFIS ; décision Q2-D05 |
| **Borne inférieure d'une classe EFFIS** | Plus petite valeur de l'intervalle d'une classe. Les bornes restent descriptives, mais ne donnent plus lieu à un dispositif renforcé distinct pour chaque classe. | EFFIS ; décision méthodologique |
| **Bruit** | Variation habituelle d'un indicateur d'une année à l'autre, à périmètre, saison et seuil constants. | Cours KPI |
| **Classe EFFIS** | Classe harmonisée du FWI : faible, modéré, élevé, très élevé, extrême, très extrême. Elle décrit le niveau de danger mais ne définit pas, dans la recommandation finale, un dispositif renforcé propre à chaque classe. | EFFIS ; choix du projet |
| **Contrainte financière** | Limite liée au coût des personnels, véhicules, équipements, coordination, maintenance et suivi du dispositif. | Choix du projet ; à chiffrer |
| **Coût humain** | Effet d'une mobilisation fréquente sur la disponibilité, la fatigue, l'organisation et la soutenabilité des équipes du SDIS 77. | Choix du projet ; à documenter |
| **Couverture mécanique à 100 %** | Résultat obtenu lorsqu'on filtre les feux dans une classe puis qu'on les compare à la borne inférieure de cette classe. Ce résultat ne prouve pas la qualité d'un seuil. | Méthode abandonnée |
| **Couverture théorique** | Fait que l'IFM atteint le seuil le jour du feu. Elle ne démontre ni l'activation réelle ni la maîtrise du feu. | Choix du projet |
| **Feu couvert** | Feu d'au moins 1 ha dont l'IFM exploitable atteint ou dépasse le seuil étudié. Dans la recommandation finale, le seuil retenu est 21,3. | Choix du projet |
| **Feu d'au moins 1 hectare** | Feu dont `surface_parcourue_ha >= 1`. Il constitue le périmètre principal d'analyse, ajustable dans le dashboard. | BDIFF ; choix du projet |
| **Feu sous le seuil** | Feu d'au moins 1 ha dont l'IFM exploitable est inférieur au seuil étudié. Cela ne signifie pas absence d'intervention. | Choix du projet |
| **Faible effectif par classe** | Nombre insuffisant de feux de plus de 1 hectare dans une classe EFFIS pour caractériser de manière stable un dispositif propre à cette classe. | Limite des données Q2 |
| **FWI / IFM** | Indice météorologique de danger d'incendie, sans unité. `ifm_max` est la valeur quotidienne maximale des mailles du département (journal D39) : elle sert pour les feux couverts comme pour les jours d'activation. | Copernicus/EFFIS ; tables du projet |
| **Garde-fou** | Mesure empêchant une optimisation trompeuse : feux sous le seuil, couvertures sans feu, effectif exploitable et contraintes humaines et financières. | Cours KPI ; choix du projet |
| **IFM exploitable** | Valeur numérique et finie permettant de comparer un feu au seuil. | Choix du projet |
| **Jour d'activation** | Jour où l'IFM atteint ou dépasse le seuil étudié. Pour la recommandation, le seuil de référence est 21,3. | Choix du projet |
| **Couverture sans feu** | Jour où le seuil est atteint sans feu d'au moins 1 hectare observé dans le même périmètre. Ce n'est pas nécessairement une fausse alerte. | Choix du projet |
| **Niveau de dispositif préventif renforcé** | Ensemble de moyens supplémentaires à définir avec le SDIS 77. Le projet recommande un seuil de référence de 21,3, mais ne fixe pas encore le contenu opérationnel de ce niveau. | À valider avec le SDIS 77 |
| **Part des feux couverts** | Nombre de feux couverts divisé par le nombre de feux avec IFM exploitable, multiplié par 100. Résultat au seuil 21,3 : **6 sur 7, soit 85,7 %**. | Choix du projet ; résultat validé |
| **Part des couvertures sans feu** | Nombre de jours où le seuil est atteint sans feu observé, divisé par tous les jours où le seuil est atteint. Résultat au seuil 21,3 : **97,8 %**. | Choix du projet ; résultat validé |
| **Périmètre** | Ensemble des données retenues après application du territoire, des années, des mois et de la surface minimale. | Choix du projet |
| **Proxy** | Variable utilisée lorsqu'une caractéristique n'est pas directement disponible ; son biais doit être documenté. | Cours KPI |
| **Référence** | Historique 2020-2025 utilisé pour analyser le seuil, à saison et périmètre constants. | Choix du projet |
| **Saisonnalité** | Variation liée aux mois ; contrôlée par les filtres appliqués aux feux et au calendrier IFM. | Cours KPI |
| **SDIS 77** | Service départemental d'incendie et de secours de Seine-et-Marne, chargé de valider la doctrine, les moyens et les coûts. | Commande projet |
| **Seuil IFM retenu** | Valeur 21,3 recommandée comme référence commune du dispositif renforcé. Le choix doit encore être validé métier. | Décision Q2-D05 |
| **Seuil par classe** | Approche abandonnée à ce stade, car elle conduirait à des alertes très fréquentes dans les classes basses et nécessiterait des caractéristiques territoriales non suffisamment documentées. | Décision Q2-D07 |
| **Seuil manuel** | Valeur alternative testée dans une page de sensibilité. Il ne remplace pas la recommandation principale de 21,3. | Analyse secondaire |
| **Surface parcourue** | Surface finale renseignée pour un feu, exprimée en hectares. | BDIFF |
| **Part des feux de 1 hectare ou plus couverts** | Nombre de feux de 1 hectare ou plus couverts par le seuil, divisé par le nombre total de feux de 1 hectare ou plus avec IFM exploitable. KPI principal des cas extrêmes. Résultat : **6 sur 7, soit 85,7 %**. | KPI principal Q2 ; résultat validé |
| **Part de la surface cumulée associée aux feux couverts** | Somme des surfaces des feux couverts divisée par la surface cumulée de tous les feux analysés. Vérifie si le seuil couvre les événements les plus importants sans l'interpréter comme des hectares sauvés. | KPI principal des cas extrêmes |
| **Surface maximale couverte** | Surface du feu couvert le plus étendu. Le seuil couvre notamment des feux proches de **3 et 5 hectares**. | KPI principal des cas extrêmes |
| **Écart au seuil des feux non couverts** | Différence entre 21,3 et l'IFM du feu non couvert. Le seul feu concerné se situe à **13,8 points** sous le seuil. | Garde-fou Q2 ; résultat validé |
| **Taux de fausses alertes** | Terme abandonné, remplacé par « part des couvertures sans feu ». | Décision Q2-D11 |
