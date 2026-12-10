# Classement des objectifs et dossier de ROI

Que mener en premier, et est-ce que ça vaut son coût ? Ce fichier classe les trois objectifs retenus, puis chiffre ce qui peut l'être pour l'objectif de rang 1.

Auteur : Destiné BEHANZIN · Rédigé le 10/12/2026 · Calcul : [`calculs/s4_plafond_benefice.sql`](calculs/s4_plafond_benefice.sql)

Statut des chiffres : **établi** (calculé sur nos données ou sourcé), **estimé** (calculé à partir d'un chiffre sourcé et d'une règle écrite), **supposé** (hypothèse).

---

## 1. Le classement

### Étape 1 : la donnée existe-t-elle ?

| Objectif | Question | Situation de référence | Verdict |
|---|---|---|---|
| Q1 · Réduire les départs de feu dans les communes prioritaires | Où concentrer les moyens ? | Mesurée : 21,2 feux par an, 2020-2025 ([objectif Q1](objectif-q1-destine-behanzin.md)) | Classé |
| Q3 · Moins de jours d'alerte sans feu | Le seuil convient-il ? | Mesurée : 70,2 % des jours d'alerte sans feu, saisons 2020-2025 ([objectif Q3](objectif-q3-sandrine-yao.md)) | Classé |
| Q2 · Un seuil qui couvre les feux avec peu de jours d'activation | À partir de quel seuil déclencher ? | « À mesurer » ([objectif Q2](objectif-q2-audrey-mobou.md)) | Classé avec réserve : la référence n'est pas encore mesurée dans le dossier |

Aucun objectif n'est éliminé : les données (BDIFF, IFM, vacances scolaires) existent pour les trois.

### Étape 2 : les recommandations et les objectifs qu'elles servent

Les recommandations de Q1 sortent de l'analyse de la page Streamlit Q1 et de la fiche Q1.

| Recommandation | Q1 | Q2 | Q3 | Ce qui la fonde | Statut |
|---|---|---|---|---|---|
| **R1** · Dans les communes prioritaires, déclencher l'alerte dès un IFM de 11,2 pendant les vacances scolaires, en plus de l'alerte dès 21,3 | oui | oui (seuil, feux couverts) | oui (jours d'alerte) | 6 feux sur 10 de ces communes partent un jour sans alerte ; R1 couvre 67 feux sur 127 au lieu de 51 | Établi (2020-2025) |
| **R2** · Patrouiller l'après-midi, de 13 h à 17 h, dans ces communes | oui | | | 46 feux sur 100 de ces communes partent entre 13 h et 17 h, contre 33 ailleurs | Établi |
| **R3** · Tourner la prévention vers les particuliers | oui | | | 46 des 59 causes connues dans ces communes sont l'imprudence d'un particulier | Établi, sur la moitié des feux (cause connue) |
| **R4** · Ailleurs, garder le seuil de 21,3, que Q3 vérifie et que Q2 détaille | | oui | oui | Seuil de référence du groupe (journal D40) | Établi pour le seuil ; son effet reste à mesurer |

R1 est la seule recommandation qui sert les trois objectifs.

### Étape 3 : impact et effort, lus ensemble

L'impact et l'effort sont lus côte à côte, sans diviser l'un par l'autre.

| Objectif | Impact attendu | Effort et coût | Risque | Dépendances |
|---|---|---|---|---|
| **Q1** | **Fort sur le lieu** : les 5 communes font 60,8 % des feux du 77 (établi). R1 met une alerte sur 16 feux de plus en 6 ans (établi). Le nombre de feux évités n'est pas mesurable (supposé) | **Moyen** : 68,7 jours de patrouille de plus par an (établi) ; coût d'un jour inconnu (section 2) | Moyen : 502 des 516 jours ajoutés n'ont vu aucun feu (établi) | Coût d'un jour de patrouille, à demander au SDIS |
| **Q3** | **Moyen** : 7 jours d'alerte sur 10 sans feu (établi) ; réduire ces jours économiserait des moyens (supposé) | **Faible** : changer une règle de déclenchement | Élevé : relever le seuil peut laisser partir des feux sans alerte (garde-fou G1 de Q3) | Le seuil à tester vient de Q2 |
| **Q2** | **À mesurer** : dépend de la couverture des feux par seuil, non mesurée dans le dossier | **Faible** pour changer la règle ; le coût dépend du nombre de jours d'activation [N] | Non estimable tant que la référence manque | Référence de Q2 ; [b %] et [N] à fixer avec le SDIS |

### Le classement

| Rang | Objectif | Pourquoi ce rang | Réserve |
|---|---|---|---|
| **1** | **Q1** | Référence mesurée, recommandation testée sur 2020-2025, et R1 sert les trois objectifs | Le bénéfice (feux évités) est une hypothèse : voir section 2 |
| 2 | Q3 | Référence mesurée et effort faible, mais le seuil à tester n'est pas encore choisi | Le bénéfice (moins de jours sans feu) est une hypothèse |
| 3 | Q2 | Effort faible, mais la référence n'est pas mesurée | Classé avec réserve tant que la référence manque |

### Ce que l'on reporte, et ce que ça coûte

| Objectif | Décision | Pourquoi | Ce que ça coûte |
|---|---|---|---|
| Q3 | Reporté après Q1 | Il juge un seuil que Q2 doit d'abord choisir | En 2027, le département garde un seuil qui déclenche 7 jours d'alerte sur 10 sans feu |
| Q2 | Reporté après Q1 | Sa référence n'est pas mesurée ; [b %] et [N] se fixent avec le SDIS | Pas de seuil départemental argumenté pour 2027 : R4 garde 21,3 par défaut |

Les deux reports sont inscrits dans [`decisions.md`](decisions.md) (S4-1 et S4-2).
