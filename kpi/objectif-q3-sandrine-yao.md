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

**Confirmée si** on trouve à la fois une part importante de jours d'alerte sans feu et au moins 25 % des feux de la saison un jour de danger faible (vert dans la Météo des forêts ; IFM < 11,2 dans le pipeline).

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
| Mesurable | La part passe de [a %] à [b %] (IFM Copernicus : `ifm_max` ≥ 21,3 dans `marts.fait_danger_jour` ; BDIFF : `Date de première alerte`) |
| Atteignable | [b %] est fixé avec le SDIS une fois [a %] connu, pas avant |
| Réaliste | La condition « sans augmenter la part des feux les jours de danger faible » empêche de gagner en montant le seuil au maximum |
| Temporel | Fin de l'été 2027 |

## Situation de référence

[a %] = **70,2 %** : 165 jours d'alerte sans feu sur 235, saisons 2020-2025 (juin à septembre), mesuré le 07/12/2026 sur les classes d'IFM du pipeline. Le détail par saison, le bruit et le seuil d'alerte sont dans la [fiche indicateurs](02_fiches_indicateurs.md) (section Q3).

La première estimation (73 %, 16 jours sur 22, Météo des forêts 2025) a servi à poser l'hypothèse ; elle reposait sur une seule saison et a été remplacée par la mesure sur l'IFM.

## Test de cohérence

Peut-on atteindre l'objectif sans faire avancer la stratégie ? Oui, en montant le seuil : il y a moins de jours d'alerte, donc moins de jours d'alerte sans feu, mais on rate plus de feux. La condition bloque ce cas.

## Limites

- La Météo des forêts est en source bonus (journal D26) : l'objectif se mesure avec les classes d'IFM.
- Le seuil appliqué aujourd'hui par le SDIS 77 n'est pas public : la mesure retient le seuil « élevé » de l'EFFIS (21,3), fixé avant de regarder les résultats.
- La Météo des forêts ne donnait que 22 jours d'alerte en deux saisons ; l'IFM en donne 235 sur six saisons (journal D04).
