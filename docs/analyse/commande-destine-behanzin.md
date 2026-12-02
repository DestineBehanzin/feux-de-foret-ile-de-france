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

Les sources sont celles de l'inventaire du groupe (17/11). Pour chaque case, je donne la colonne du fichier ou la rubrique de la fiche qui justifie le degré.

### Matrice

| Question | Interventions SDIS | Météo des forêts | PPFCI / PDPFCI | Forêts publiques | Statistiques nationales des SDIS | BD Forêt V2 | BDIFF | Stratégie nationale | Pyronear |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Partiel : grâce à `Feux de végétations`, `Incendies` et `Total interventions`, on connaît l'activité du SDIS 77, mais pas ses moyens. Une ligne = un département par an (fiche, « Grain ») | Absent : `niveau_j1` et `niveau_j2` donnent un niveau de danger, rien sur les moyens | Inconnu : fiche, « Grain : non vérifiée », je n'ai pas ouvert le plan de Seine-et-Marne | Inconnu : fiche d'Audrey, « Grain : Inconnu » | Partiel : les annexes par département (édition 2025, p. 68-69) donnent `Effectif SPP-SPM` et `Effectif SPV-SPR`, donc les pompiers, pour 2024 seulement. Ni engins ni casernes | Absent : `code_tfv`, `essence`, `geom` décrivent la végétation | Absent : `Date de première alerte`, `Code INSEE`, `Surface parcourue (m2)`, `Nature` décrivent les feux, pas les moyens | Partiel : page web (fiche, « Mode d'accès ») qui décrit les moyens de lutte pour toute la France, pas pour le 77 | Partiel : `partner` = « SDIS 77 » et `camera` montrent que le SDIS 77 a des caméras Pyronear, mais ce n'est pas la liste de ses moyens |
| 2 | Partiel : une seule ligne par an pour le 77 (`Numéro` = `77`), on ne sait pas où sont les moyens dans le département | Absent : `niveau_j1`, `niveau_j2` donnent seulement le niveau de danger | Inconnu : fiche, « Grain : non vérifiée » | Inconnu : fiche d'Audrey, « Grain : Inconnu » | Partiel : `Effectif SPP-SPM` et `Effectif SPV-SPR` par département seulement, rien à l'intérieur du 77 | Absent : `code_tfv`, `essence` décrivent seulement la végétation | Absent : `Code INSEE` dit où partent les feux, pas où sont les moyens | Inconnu : fiche, « Grain : à compléter » | Absent : pas de commune ni de coordonnées (fiche, « Clés disponibles ») |
| 3 | Absent : `Feux de végétations`, `Incendies`, `Total interventions` comptent des interventions, aucune colonne sur l'indice | Partiel : `niveau_j1` et `niveau_j2` donnent le niveau (1 à 4), mais pas comment il est calculé | Inconnu : fiche, « Grain : non vérifiée » ; le plan n'a pas été ouvert, il peut parler de l'indice | Inconnu : fiche d'Audrey, « Grain : Inconnu » | Absent : les annexes donnent `Interventions` et les effectifs, rien sur l'indice | Absent : `code_tfv`, `tfv`, `essence`, `geom` : rien sur l'indice | Absent : `Date de première alerte`, `Code INSEE`, `Nature`… : rien sur l'indice | Inconnu : fiche, « Grain : à compléter » | Absent : fiche, « Grain : une ligne = une image », pas d'indice |
| 4 | Absent : `Feux de végétations`, `Incendies`, `Total interventions` comptent des interventions, aucune colonne sur l'indice | Absent : `date`, `num_dep`, `niveau_j1`, `niveau_j2`, il n'y a ni seuil ni marge | Inconnu : fiche, « Grain : non vérifiée » ; le plan n'a pas été ouvert | Inconnu : fiche d'Audrey, « Grain : Inconnu » | Absent : les annexes donnent `Interventions` et les effectifs, rien sur l'indice | Absent : `code_tfv`, `tfv`, `essence`, `geom` : rien sur l'indice | Absent : `Date de première alerte`, `Code INSEE`, `Nature`… : rien sur l'indice | Inconnu : fiche, « Grain : à compléter » | Absent : fiche, « Grain : une ligne = une image », pas d'indice |

### Écarts avec la section 4

| Question | Meilleure source | Grain | Période | Fraîcheur | Emprise |
| -------- | ---------------- | ----- | ------- | --------- | ------- |
| 1 | Statistiques nationales des SDIS | non défini → un département | 2026 ou années précédentes → 2024 seulement | non défini → annuelle | = au niveau du département |
| 2 | Statistiques nationales des SDIS | non défini → un département | 2026 ou années précédentes → 2024 seulement | non défini → annuelle | Seine-et-Marne et autour → département seulement, rien à l'intérieur du 77 |
| 3 | Météo des forêts | non défini → un département et un jour | 2026 ou années précédentes → saisons 2024, 2025 et 2026 | non défini → quotidienne, pendant la saison | = (France métropolitaine, par département) |
| 4 | Météo des forêts | non défini → un département et un jour | 2026 ou années précédentes → saisons 2024, 2025 et 2026 | non défini → quotidienne, pendant la saison | = (France métropolitaine, par département) |

### Décisions

Aucune de mes questions n'a de source « complet ». Avant de décider pour Q1 et Q2, il faut d'abord vérifier les cases « inconnu » : le PDPFCI de Seine-et-Marne, Forêts publiques et la Stratégie nationale.

| Question | Ce qui manque | Décision | Pourquoi | Ce que la décision coûte |
|---|---|---|---|---|
| Q1 | La liste des moyens du SDIS 77 (pompiers, engins, casernes) | approximer | Aucune source publique ne la donne. Les effectifs (Statistiques des SDIS) et l'activité (Interventions SDIS) donnent une idée des moyens | On parle d'effectifs et d'interventions, pas d'engins ni de casernes |
| Q2 | Où sont les moyens à l'intérieur du 77 | renoncer | La position des casernes et des engins n'est pas publique. Je reformule : où partent les feux dans le 77, par commune (BDIFF, `Code INSEE`) | On saura où sont les besoins, pas où sont les moyens aujourd'hui |
| Q3 | La méthode de calcul de l'indice | collecter | Elle n'est pas dans les fichiers, elle est dans la documentation de Météo-France | Une lecture de documentation : la question devient une entrée du glossaire |
| Q4 | Une marge ou un seuil de l'indice | renoncer | Les archives donnent seulement les niveaux. Je reformule : à quel niveau les feux partent-ils ? | On juge le seuil actuel à partir des feux observés |
