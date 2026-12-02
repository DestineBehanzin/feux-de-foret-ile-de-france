---
updated: 2026-11-13T12:32:19.918+01:00
edited_seconds: 6
---
# Analyse de la commande - Destiné BEHANZIN

## 1. Les questions
Quatre questions dont la réponse aiderait la direction à trancher.

> [!test] Test
> Le test : si la réponse est X, la direction fait A ; si elle est Y, elle fait B. Si A et B sont identiques, ce n'est pas une question analytique pertinente.

1.Quels sont les moyens dont dispose le SDIS de Seine-et-marne pour lutter au mieux contre les départs de feu?
2.Ou sont concentrés ces moyens à ce jour?
3.Comment calcule-t-on l'indice?
4.Quelle est la marge de l'indice actuel?

## 2. Les termes inconnus

Les mots de la commande que vous ne savez pas définir précisément, ou qui peuvent se comprendre de plusieurs façons.

| Terme | Ce que je crois qu'il veut dire | Ce qu'il faudrait vérifier |
|---|---|---|
|météo des forets |c'est la prédiction de la température dans les forets| La définition|
|indice|valeur cible|son périmetre|
|dispositif renforcé|moyens mis en place pour éteindre le feu|ce qu'il en est réellement|
|feux de forets|les feux qui se déclenchent en foret|a partir de quoi un phénomène est considéré comme un feu de foret|
|départ de feu|la source d'un feu de foret||

## 3. Les besoins

La décision à éclairer, en une phrase :

Ce qui manque dans la commande pour y répondre (une information, une précision, une hypothèse à confirmer) :
-Les définitions des termes techniques.
-Les données
-Est ce que le seuil possède une marge?
 Si oui elle est de combien?


## 4. Les données

Pour chaque question, la donnée qu'il vous faudrait idéalement pour répondre.

| Question | Donnée idéale | Grain (une ligne = ?) | Période | Fraîcheur | Emprise géographique |
|---|---|---|---|---|---|
| 1 |Données des moyens | | 2026 ou les années précédentes| |Seine et marne, dans les autres départements autour et sur le territoire nationale  |
| 2 |Données des concentrations des moyens | |2026 ou les années précédentes | | Seine et marne, dans les autres départements autour et sur le territoire nationale|
| 3 |Calcul de l'indice | |2026 ou les années précédentes | |Seine et marne, dans les autres départements autour et sur le territoire nationale |
| 4 |Indice , et ses marges | |2026 ou les années précédentes | |Seine et marne, dans les autres départements autour et sur le territoire nationale |

## 5. Confrontation aux sources

> Section 5 remise au format du modèle le 02/12/2026. Les sections 1 à 4 n'ont pas été modifiées.
> Sources confrontées : celles que j'ai explorées (fiches `docs/sources/fiche-interventions-sdis.md`, `docs/sources/fiche-ppfci.md`) et la Météo des forêts (fiche du groupe `docs/sources/fiche-meteo-des-forets.md`). Chaque degré cite la colonne du fichier ou la rubrique de la fiche qui le justifie ; une cellule « complet » sans colonne citée compte comme « inconnu ».

### Matrice

| Question | Interventions SDIS | Météo des forêts | PPFCI / PDPFCI |
|---|---|---|---|
| 1 | **Partiel** : `Feux de végétations`, `Incendies` et `Total interventions` mesurent l'activité du SDIS 77, pas ses moyens (donnée indirecte) ; grain département × année (fiche, rubrique « Grain ») | **Absent** : `date`, `num_dep`, `niveau_j1`, `niveau_j2` ne décrivent que le niveau de danger | **Inconnu** : fiche, rubrique « Grain : non vérifiée » ; le plan de Seine-et-Marne n'a pas été ouvert |
| 2 | **Partiel** : une seule ligne pour le 77 par année (`Numéro` = `77`) ; ne dit pas où, dans le département, les moyens sont concentrés (grain trop large) | **Absent** : aucune colonne sur les moyens | **Inconnu** : fiche, rubrique « Grain : non vérifiée » |
| 3 | **Absent** : aucune colonne d'indice | **Partiel** : `niveau_j1` et `niveau_j2` donnent le niveau (1 à 4), pas sa méthode de calcul | **Absent** : document de planification, pas de calcul d'indice |
| 4 | **Absent** : aucune colonne d'indice | **Absent** : `date`, `num_dep`, `niveau_j1`, `niveau_j2` ne contiennent ni seuil ni marge | **Absent** : aucune donnée d'indice |

### Écarts avec la section 4

| Question | Meilleure source | Grain | Période | Fraîcheur | Emprise |
| -------- | ---------------- | ----- | ------- | --------- | ------- |
| 1 | Interventions SDIS | non défini → un département × une année | 2026 ou années précédentes → 2008-2024 | non défini → annuelle (dernière mise à jour : 02/07/2026) | = (France, par département) |
| 2 | Interventions SDIS | non défini → un département × une année | 2026 ou années précédentes → 2008-2024 | non défini → annuelle | Seine-et-Marne et voisins → = au grain du département, rien à l'intérieur du 77 |
| 3 | Météo des forêts | non défini → un département × un jour | 2026 ou années précédentes → saisons 2024, 2025 et 2026 seulement | non défini → quotidienne, publiée la veille vers 17 h | Seine-et-Marne, voisins et national → France métropolitaine (96 départements) |
| 4 | Météo des forêts | non défini → un département × un jour | 2026 ou années précédentes → saisons 2024, 2025 et 2026 seulement | non défini → quotidienne | Seine-et-Marne, voisins et national → France métropolitaine (96 départements) |

### Décisions

Aucune de mes questions n'a de source « complet ».

| Question | Ce qui manque | Décision | Pourquoi | Ce que la décision coûte |
|---|---|---|---|---|
| Q1 | L'inventaire des moyens du SDIS 77 (effectifs, engins, casernes) | approximer | Aucune source publique ne l'inventorie ; l'activité (Interventions SDIS) et, hors de mon inventaire, les dépenses du SDIS donnent une mesure indirecte. Le PDPFCI est à vérifier d'abord (cellule « inconnu ») | Les moyens sont décrits par leur activité ou leur coût, pas en pompiers ni en engins |
| Q2 | La localisation des moyens à l'intérieur du 77 | renoncer | La localisation des casernes et des engins n'est pas publique ; je reformule au grain que les sources permettent : où partent les feux, par commune | On saura où sont les besoins, pas où sont aujourd'hui les moyens |
| Q3 | La méthode de calcul de l'indice | collecter | Elle n'est pas dans le fichier ; elle se trouve dans la documentation de Météo-France | Une lecture de documentation ; la question devient une entrée du glossaire plutôt qu'une analyse |
| Q4 | Une marge ou un seuil de l'indice | renoncer | Les archives ne donnent que les niveaux ; je reformule : à quel niveau les feux partent-ils, pour juger le seuil actuel | La question change d'objet : on juge les niveaux par les feux observés |
