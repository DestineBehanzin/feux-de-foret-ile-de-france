# Objectif Q3 : le seuil actuel ne convient pas

Auteure : Sandrine YAO

Question du groupe : Q3 (spécification, section 2).

## De la question à l'objectif

| Étape | Pour Q3 |
|---|---|
| Hypothèse stratégique | Le SDIS 77 cherche un seuil et des zones qui concentrent le dispositif renforcé sur les jours et les lieux à risque réel, sans dépasser son budget ([diagnostic](diagnostic-et-objectifs-retenus.md)) |
| Question analytique | Quelle part des jours de danger élevé ne voit aucun feu ? |
| Décision que la réponse nourrit | Garder, modifier ou compléter la règle de déclenchement |
| Enjeu | Les chefs de centre contestent le seuil actuel (commande) |
| Objectif | Réduire l'une des erreurs sans aggraver l'autre |

## Ce que la question doit vérifier

Hypothèse : le seuil actuel se trompe dans les deux sens : des jours d'alerte sans feu, et des feux partis les jours de danger faible.

**Ce qui la fonde** (BDIFF 2025, Météo des forêts 2025) :

- 16 jours jaunes ou orange sur 22 sans feu (73 %) ;
- sur 30 feux partis un jour avec un niveau publié, 20 un jour vert (67 %).

**Confirmée si** on trouve à la fois une part importante de jours d'alerte sans feu et au moins 25 % des feux de la saison un jour vert.

**Infirmée si** l'un des deux est presque absent (moins de 10 %).

## Les trois formulations

| Formulation | Texte |
|---|---|
| Action (pas un objectif) | Calibrer le seuil de déclenchement du dispositif renforcé |
| Objectif (pas SMART) | Réduire les fausses alertes du dispositif renforcé |
| Objectif SMART | D'ici la fin de l'été 2027, faire passer de [a %] à [b %] la part des jours de danger élevé où aucun feu ne part, sans augmenter la part des feux qui partent les jours de danger faible |

## Critère par critère

| Critère | Contenu |
|---|---|
| Spécifique | Les jours de danger élevé (au-dessus du seuil) dans le 77 où aucun feu ne part |
| Mesurable | La part passe de [a %] à [b %] (Météo des forêts : `niveau_j1` ; BDIFF : `Date de première alerte`) |
| Atteignable | [b %] est fixé avec le SDIS une fois [a %] connu, pas avant |
| Réaliste | La condition « sans augmenter la part des feux les jours de danger faible » empêche de gagner en montant le seuil au maximum |
| Temporel | Fin de l'été 2027 |

## Situation de référence


[a %] = 73 % : 16 jours jaunes ou orange sans feu sur 22 (saisons 2024 et 2025),
calculé le 03/12/2026 sur l'export BDIFF 2020-2025 et les archives de la Météo des forêts
(niveau du jour = niveau_j1 publié la veille). En 2024, aucun jour n'a dépassé le vert
dans le 77 : toute la mesure repose sur 2025. À confirmer par le calcul des indicateurs du pipeline.

Indications 2025 :

- jours jaunes ou orange sans feu : 16 sur 22 (73 %) ;
- part des feux partis un jour vert : 20 sur 30 (67 %).

## Test de cohérence

Peut-on atteindre l'objectif sans faire avancer la stratégie ? Oui, en montant le seuil : il y a moins de jours d'alerte, donc moins de jours d'alerte sans feu, mais on rate plus de feux. La condition bloque ce cas.

## Limites

- La Météo des forêts est en source bonus (journal D26) : sans elle, l'objectif se mesure avec les classes d'IFM.
- Le seuil appliqué aujourd'hui par le SDIS 77 n'est pas public : on teste tous les seuils.
- 22 jours d'alerte en deux saisons : trop peu pour juger un seuil, d'où le passage par l'IFM (journal D04).
