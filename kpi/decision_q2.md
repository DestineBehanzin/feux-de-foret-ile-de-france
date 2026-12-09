# Q2 - Journal des décisions

Ce fichier consigne les choix de Q2. Les définitions sont dans [`glossaire_q2.md`](glossaire_q2.md) et les formules complètes dans [`02_fiche_indicateurs_q2.md`](02_fiche_indicateurs_q2.md).

## Décisions retenues

| ID | Décision | Statut | Justification | Conséquence |
|---|---|---|---|---|
| Q2-D01 | L'analyse principale porte sur les feux d'au moins 1 hectare | Retenue | La recommandation vise les feux étendus, plus significatifs pour l'ajustement du dispositif | `surface_parcourue_ha >= 1` par défaut |
| Q2-D02 | La période de référence est 2020-2025 | Retenue | Périmètre déclaré pour Q2 ; les filtres permettent des sous-périodes| Référence et bruit estimés sur cette période |
| Q2-D03 | Les mois sont filtrables | Retenue | Prise en compte de la saisonnalité et comparaison de périodes équivalentes : de mai à septembre  | Le même filtre s'applique aux feux et au calendrier IFM |
| Q2-D04 | La commune est filtrable pour les indicateurs fondés sur les feux | Retenue | Permet une lecture territoriale des cas historiques | Les KPI de feux sont recalculés sur la commune |
| Q2-D05 | Le choix porte sur une classe EFFIS ; son seuil est sa borne inférieure | Retenue | Évite un seuil libre non justifié et conserve la grille harmonisée | Faible 0 ; Modéré 11,2 ; Élevé 21,3 ; Très élevé 38 ; Extrême 50 ; Très extrême 70 |
| Q2-D06 | À chaque classe est associé un niveau de dispositif à valider avec le SDIS 77 | Supposée à valider | Les classes décrivent le danger, pas la doctrine opérationnelle locale | Les noms et moyens des niveaux ne sont pas présentés comme établis |
| Q2-D07 | Les quatre indicateurs du jeu v0 sont conservés | Retenue | Ils couvrent la couverture, le volume, le risque résiduel et la charge | Voir `02_fiche_indicateurs.md` |
| Q2-D08 | « Feu couvert » ne signifie pas « feu maîtrisé » | Retenue | Aucune donnée ne prouve l'effet causal du dispositif sur l'extinction | Vocabulaire corrigé dans le dashboard et le glossaire |
| Q2-D09 | « Taux de fausses alertes » est remplacé par « part des jours d'activation sans feu observé » | Retenue | Un danger élevé sans feu n'est pas une erreur | Interprétation neutre et non causale |
| Q2-D10 | Les feux sans IFM exploitable sont exclus du dénominateur de la part couverte | Retenue | Sépare performance du seuil et qualité de données | Suivi séparé de la complétude |
| Q2-D11 | L'analyse des feux sous le seuil sert à ajuster les mesures, sous contrainte financière | Retenue | Évite d'abaisser automatiquement le niveau pour un cas isolé | Les adaptations futures doivent reposer sur des caractéristiques récurrentes et un coût mesuré |
| Q2-D12 | Le bruit est estimé année par année à périmètre constant | Retenue | Les filtres temporels ne suffisent pas à distinguer signal et variation habituelle | Si effectif insuffisant : « bruit non estimable » |

## Historique retenu pour le bruit

- **Période :** 2020-2025.
- **Découpage :** une valeur par année, mêmes mois, même commune ou même périmètre départemental, même classe.
- **Contrôle préalable :** vérifier une tendance avant de prendre le maximum des variations annuelles.
- **Cas de faible effectif :** regrouper au niveau départemental ou déclarer le bruit non estimable ; ne pas inventer de seuil d'alerte.

## Groupe de comparaison retenu pour l'attribution

- **Choix :** communes ou secteurs comparables de Seine-et-Marne ne recevant pas encore l'adaptation, dans le cadre d'un déploiement progressif.
- **Comparabilité :** IFM historique, surface forestière, densité, accessibilité et historique des feux étendus.
- **Limite :** ce groupe n'existe pas encore ; il devra être fixé avant déploiement et avant observation des résultats.

## Indicateurs impossibles ou incomplets

| Élément | Décision | Coût / conséquence |
|---|---|---|
| Part des jours d'activation à l'échelle communale avec `ifm_max` départemental | **Renoncer provisoirement** à l'interprétation communale ou masquer le KPI | Perte d'une mesure communale de charge ; nécessite une table `jour-zone-ifm` |
| Population exposée autour des feux | **Collecter / définir** | Travail de jointure spatiale, choix d'un rayon et dédoublonnage ; coût data récurrent |
| Coût réel d'un jour ou niveau de dispositif | **Collecter auprès du SDIS 77** | Sans ce coût, l'arbitrage financier et le ROI restent incomplets |
| Effet sur la maîtrise ou les hectares évités | **Ne pas approximer comme un fait** ; concevoir l'attribution | Nécessite données d'intervention et groupe de comparaison |

## Choix abandonnés ou reportés

| Choix | Décision | Pourquoi | Ce que cela coûte |
|---|---|---|---|
| Optimiser librement un seuil par pas de 0,1 | Abandonné | Non aligné avec la règle finale fondée sur les classes EFFIS | Moins de finesse numérique, mais décision plus explicable |
| Maximiser le rendement « feux/jour » | Abandonné | Peut favoriser une couverture trop faible et mélange des échelles | Perte d'un score synthétique, compensée par la lecture conjointe des KPI |
| Appeler les feux couverts « feux maîtrisés » | Abandonné | Causalité non démontrée | Aucun coût ; améliore la validité |
| Utiliser la Météo des forêts comme traduction directe des classes | Reporté | Source bonus et méthode différente de l'IFM seul | Pas de correspondance couleur affichée à ce stade |
| Donner un niveau opérationnel précis par classe | Reporté à validation SDIS 77 | Doctrine et moyens internes non disponibles | La recommandation reste analytique, non prescriptive sur les moyens |

## Prochaines décisions nécessaires

1. Fixer avec le SDIS 77 le contenu et le coût incrémental de chaque niveau.
2. Définir les caractéristiques territoriales retenues pour les feux sous le seuil.
3. Mesurer la complétude et le bruit annuel sur la couche lue par le dashboard.
