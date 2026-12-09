# Q2 - Plan d'attribution

## 1. Ce que l'on veut attribuer

### Action évaluée

Associer un niveau de dispositif préventif renforcé à chaque classe EFFIS, déclenché à la borne inférieure de la classe, puis adapter certaines mesures dans les zones où l'historique montre des feux d'au moins 1 hectare sous le seuil, sous contrainte financière.

### Indicateur principal suivi

**Part des feux d'au moins 1 hectare couverts par le niveau**, définie dans [`02_fiche_indicateurs.md`](02_fiche_indicateurs.md).

### Variation attendue

Après déploiement, l'effet recherché n'est pas une hausse mécanique de la couverture théorique, puisque les bornes EFFIS sont fixes. L'effet attendu est une baisse de la part des feux d'au moins 1 hectare survenant sans que les mesures adaptées au niveau et au territoire aient été activées, puis, si les données opérationnelles le permettent, une baisse de la part des feux dépassant 1 hectare et de la surface parcourue.

### Référence et bruit

- **Référence :** historique 2020-2025, mêmes mois et même territoire.
- **Bruit :** variation annuelle des KPI, à calculer avant le déploiement. Si l'effectif est insuffisant, le bruit est déclaré non estimable et l'analyse est regroupée à une échelle plus large.

## 2. Explications possibles d'une variation

| Explication | Ce que l'on observerait si elle était vraie | Vérification |
|---|---|---|
| Le dispositif ajusté a produit la variation | Amélioration après activation dans les zones traitées, supérieure à celle de zones comparables, à danger IFM et saison comparables | Comparaison avant/après et différence entre zones traitées et comparaison ; contrôle des dates et niveaux réellement activés |
| La météo a été moins favorable aux feux | Baisse similaire dans les zones traitées et non traitées ; IFM, sécheresse ou vent moins élevés | Comparer les distributions IFM et les conditions météorologiques entre périodes et territoires |
| La fréquentation ou les usages ont changé | Variation concentrée sur les week-ends, vacances, routes ou sites de loisirs, indépendamment du dispositif | Ajouter les données de fréquentation disponibles et comparer les calendriers |
| La couverture forestière ou l'entretien a changé | Variation localisée dans les secteurs ayant connu des travaux, débroussaillements ou changements d'occupation du sol | Documenter les interventions territoriales concomitantes |
| Les moyens ou délais d'intervention ont changé pour une autre raison | Baisse de la surface parcourue sans lien avec les niveaux EFFIS | Contrôler les moyens engagés, délais, effectifs et changements organisationnels |
| Ce n'est pas un vrai changement | Variation inférieure au bruit, données manquantes ou changement de définition | Contrôle de complétude, recalcul selon l'ancienne définition et comparaison au bruit historique |

## 3. Point de comparaison

### Comparaison privilégiée

Déploiement progressif par secteurs ou communes : comparer les zones recevant l'adaptation à des zones de Seine-et-Marne ne l'ayant pas encore reçue.

### Critères de comparabilité

- même saison et mêmes mois ;
- distribution historique de l'IFM proche ;
- surface forestière et occupation du sol comparables ;
- densité de population et fréquentation proches ;
- historique de feux d'au moins 1 hectare comparable ;
- accessibilité et distance aux centres de secours proches.

### Test de comparabilité

Avant déploiement, comparer sur 2020-2025 :

- niveau et tendance de la part des feux couverts ;
- nombre annuel de feux d'au moins 1 hectare ;
- surface médiane parcourue ;
- distribution des classes EFFIS ;
- complétude des données.

### Limites de comparaison

Les communes ne sont jamais parfaitement comparables. Le nombre de feux étendus peut être faible, les moyens opérationnels peuvent différer et l'activation d'un dispositif dans une zone peut produire des effets de débordement sur les zones voisines.

## 4. Règle de lecture fixée avant les résultats

### Calcul principal

```text
Effet = évolution dans les zones traitées
        - évolution dans les zones de comparaison
```

La comparaison porte sur les mêmes mois et sur des jours de danger IFM comparable.

### Conclusion à un effet

On conclut à un effet compatible avec la recommandation uniquement si :

1. l'écart va dans le sens attendu ;
2. il dépasse le bruit historique estimé ;
3. la complétude et les définitions sont stables ;
4. les zones étaient comparables avant l'action ;
5. aucun changement concomitant majeur n'explique mieux l'écart.

### Absence de conclusion

On ne conclut pas si l'effectif est insuffisant, si l'écart reste dans le bruit, si le groupe de comparaison divergeait avant le déploiement, ou si les données d'activation réelles ne sont pas disponibles.

## 5. Plan de collecte après déploiement

| Donnée | Granularité | Fréquence | Responsable pressenti |
|---|---|---|---|
| Classe EFFIS, niveau et seuil appliqué | jour-zone | quotidienne | pipeline data |
| Début, fin et zone d'activation réelle | activation | à chaque activation | SDIS 77 |
| Moyens et coût incrémental mobilisés | activation | à chaque activation | SDIS 77 / gestion |
| Feux, surface, localisation et IFM | feu | à chaque consolidation | BDIFF / pipeline |
| Délai d'intervention et moyens engagés | intervention | à chaque feu | SDIS 77, si accessible |
| Caractéristiques territoriales | zone | annuelle | projet data / sources territoriales |

## 6. Lien avec les contraintes financières et le ROI

L'attribution doit distinguer l'effet opérationnel du coût ajouté par la recommandation. Les coûts existants hors projet ne sont pas imputés. Le ROI ne pourra être confirmé que si l'écart observé sur les indicateurs opérationnels est supérieur au bruit et si les coûts incrémentaux du dispositif ajusté sont mesurés.

## 7. Limites

- Le plan ne prouve pas qu'un feu individuel a été évité.
- La rareté des feux d'au moins 1 hectare peut imposer plusieurs années d'observation.
- La population exposée et les caractéristiques territoriales nécessitent encore des définitions et sources stabilisées.
- L'IFM départemental ne permet pas une attribution communale des jours d'activation ; un IFM par zone est nécessaire.
