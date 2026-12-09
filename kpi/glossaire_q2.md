# Q2 - Glossaire KPI

Les définitions ci-dessous s'appliquent aux calculs de Q2. Lorsqu'un terme a un sens différent dans une source externe, le choix du projet est indiqué explicitement.

| Terme | Définition retenue pour Q2 | Source / statut |
|---|---|---|
| **Attribution** | Démarche visant à déterminer si une variation observée vient du dispositif, d'un changement concomitant ou du bruit. | Cours KPI ; choix méthodologique |
| **Baseline** | Situation sans l'ajout recommandé. Pour le ROI, seuls les coûts et bénéfices supplémentaires par rapport à cette situation sont comptés. | Cours KPI |
| **BDIFF** | Base de données sur les incendies de forêt utilisée pour les dates, communes et surfaces des feux. | Source projet |
| **Borne inférieure d'une classe EFFIS** | Plus petite valeur d'IFM de la classe ; elle constitue le seuil du niveau étudié. Bornes retenues : 0 ; 11,2 ; 21,3 ; 38 ; 50 ; 70. | EFFIS ; choix du projet pour le déclenchement |
| **Bruit** | Variation habituelle de l'indicateur d'une année à l'autre à périmètre, saison et définition constants. | Cours KPI |
| **Classe EFFIS** | Classe harmonisée de danger fondée sur le FWI : faible, modéré, élevé, très élevé, extrême, très extrême. | EFFIS |
| **Contrainte financière** | Limite de coût qui encadre l'adaptation du dispositif : personnels, véhicules, équipements, maintenance et mesure des KPI. | Choix du projet ; coûts à chiffrer |
| **Couverture théorique** | Relation historique selon laquelle l'IFM atteint le seuil le jour du feu. Elle ne démontre ni l'activation réelle ni la maîtrise du feu. | Choix du projet |
| **Feu couvert par le niveau** | Feu d'au moins 1 ha, avec IFM exploitable, dont l'IFM du jour est supérieur ou égal à la borne inférieure de la classe sélectionnée. | Choix du projet |
| **Feu d'au moins 1 hectare** | Feu dont `surface_parcourue_ha >= 1`. Il constitue le périmètre principal de Q2. | Choix du projet ; champ BDIFF |
| **Feu sous le seuil du niveau** | Feu d'au moins 1 ha, avec IFM exploitable, dont l'IFM du jour est strictement inférieur à la borne de la classe. Cela ne signifie pas absence d'intervention ou absence de niveau inférieur. | Choix du projet |
| **Fréquence** | Rythme de recalcul et de publication d'un indicateur. Pour Q2 : mise à jour annuelle après consolidation des données. | Choix du projet |
| **FWI / IFM** | Indice météorologique de danger d'incendie, sans unité. Dans le projet, `ifm_jour` est la valeur associée au feu et `ifm_max` la valeur quotidienne maximale disponible pour le département. | Copernicus/EFFIS ; tables du projet |
| **Garde-fou** | Mesure ou règle différente du KPI principal qui empêche une optimisation trompeuse. Pour Q2 : feux sous le seuil, charge d'activation, effectif exploitable et contrainte financière. | Cours KPI ; choix du projet |
| **Granularité** | Unité élémentaire du calcul : feu pour les indicateurs de couverture ; jour-territoire pour l'activation. | Choix du projet |
| **Hypothèse** | Proposition supposée qui doit être confirmée ou infirmée. Elle n'est jamais présentée comme un fait. | Cours KPI |
| **Hypothèse critique** | Paramètre dont la plus petite variation en pourcentage fait basculer la conclusion du ROI. | Cours KPI |
| **IFM exploitable** | Valeur `ifm_jour` non nulle, numérique et utilisable pour comparer le feu au seuil. | Choix du projet |
| **Jour d'activation** | Jour où l'IFM du territoire atteint ou dépasse la borne de la classe étudiée. Un jour est compté une seule fois. | Choix du projet |
| **Jour d'activation sans feu observé** | Jour d'activation sans feu d'au moins 1 ha enregistré dans le même périmètre. Ce n'est pas nécessairement une fausse alerte. | Choix du projet |
| **Lignes utilisables** | Part des enregistrements pour lesquels tous les champs nécessaires à la formule sont renseignés. | Cours KPI |
| **Niveau de dispositif préventif renforcé** | Ensemble gradué de mesures préventives associé analytiquement à une classe EFFIS. Son contenu opérationnel doit être validé avec le SDIS 77. | Hypothèse du projet à valider |
| **Part des feux couverts** | Nombre de feux d'au moins 1 ha couverts, divisé par les feux d'au moins 1 ha avec IFM exploitable, multiplié par 100. | Choix du projet |
| **Part des jours d'activation sans feu observé** | Jours d'activation sans feu d'au moins 1 ha, divisés par tous les jours d'activation, multipliés par 100. | Choix du projet |
| **Périmètre** | Ensemble des données retenues après application du territoire, de la période, des mois et de la surface minimale. | Choix du projet |
| **Proxy** | Variable utilisée à la place d'un concept non directement disponible ; son biais et son sens doivent être documentés. | Cours KPI |
| **RACER** | Critères de validation d'un indicateur : Relevant, Accepted, Credible, Easy, Robust. | Cours KPI |
| **Référence / situation de référence** | Valeur historique à laquelle l'indicateur est comparé, choisie avant lecture des résultats et calculée à saison et périmètre constants. Pour Q2 : 2020-2025. | Cours KPI ; choix du projet |
| **ROI** | `(bénéfices - coûts) / coûts`, calculé sur un horizon écrit et uniquement sur les effets ajoutés par la recommandation. | Cours KPI |
| **Saisonnalité** | Variation liée aux mois ou saisons. Elle est contrôlée en appliquant les mêmes mois aux feux et au calendrier IFM. | Cours KPI ; choix du projet |
| **SDIS 77** | Service départemental d'incendie et de secours de Seine-et-Marne, décideur métier pressenti pour valider niveaux, moyens et coûts. | Commande projet |
| **Seuil d'alerte KPI** | Écart au-delà de la plus forte variation historique habituelle, lié à une décision écrite. Il ne s'agit pas de la borne EFFIS ni de la cible de l'objectif. | Cours KPI |
| **Seuil IFM du niveau** | Borne inférieure de la classe EFFIS utilisée pour évaluer le déclenchement du niveau. | Choix du projet |
| **Surface parcourue** | Surface finale renseignée pour un feu, exprimée en hectares. Elle ne mesure pas à elle seule la gravité humaine ou économique. | BDIFF |
| **Taux de fausses alertes** | Terme abandonné. Il est remplacé par « part des jours d'activation sans feu observé », car un danger élevé sans feu n'est pas une erreur. | Décision Q2-D09 |
