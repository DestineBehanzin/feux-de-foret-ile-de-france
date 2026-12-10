# Diagnostic stratégique et objectifs retenus

Auteurs : Destiné BEHANZIN, Audrey MOBOU, Sandrine YAO

## 1. Diagnostic en quatre niveaux

| Niveau | Pour le SDIS 77 | Établi ou supposé |
|---|---|---|
| Stratégie | Lutter au mieux contre les départs de feu avec un budget limité | Établi : « notre budget ne nous permet pas de renforcer le dispositif sur tout le département pendant tout l'été » (commande) |
| Enjeu | Le seuil actuel se trompe dans les deux sens : des alertes sans feu, et des feux partis quand l'indice était bas | Établi : reproches des chefs de centre (commande) |
| Objectif | Mettre le dispositif renforcé là et quand le risque est réel | Supposé |
| Action | Choisir les zones prioritaires et le seuil de déclenchement pour 2027 | Établi : les deux questions de la commande |

## 2. Hypothèse stratégique

« Le SDIS 77 cherche un seuil et des zones qui concentrent le dispositif renforcé sur les jours et les lieux à risque réel, sans dépasser son budget. »

**Ce qui la fonde** :

- la commande : budget limité, seuil contesté ;
- la Stratégie nationale de défense des forêts (édition 2025, p. 14) : « positionner au cœur des secteurs les plus à risque les moyens nécessaires à une extinction sans délai » ;
- BDIFF 2025 : 24 feux sur 55 (44 %) dans une seule commune, Fontainebleau.

**Confirmée si**, sur 2020-2025, on trouve à la fois des jours d'alerte sans feu et des feux partis hors alerte.

**Infirmée si** l'un des deux est presque absent : le problème n'est alors que d'un côté.

## 3. Verdict

**Confirmée sur 2020-2025**, mesurée sur l'IFM (saisons de juin à septembre ; jour d'alerte : `ifm_max` ≥ 21,3, journal D39 et D40) :

- jours d'alerte sans feu : 165 jours sur 235 (70,2 %) ;
- feux hors alerte : 44 feux sur 140 partis un jour où `ifm_max` < 21,3 (31,4 %).

Aucun des deux n'est presque absent : selon la règle écrite à la section 2, l'hypothèse est confirmée. Calcul : [`calculs/verdict_hypothese.sql`](calculs/verdict_hypothese.sql).

Première estimation, qui a servi à poser l'hypothèse (saison 2025 seule, Météo des forêts) : 16 jours jaunes ou orange sans feu sur 22 (73 %) ; 20 feux sur 30 partis un jour vert (67 %).

**Limites** :

- le seuil de 21,3 est un seuil européen de référence (début de la classe « élevé » de l'EFFIS), pas le seuil du SDIS 77, qui n'est pas public (D40) ;
- l'IFM du département est le maximum de ses mailles : le nombre de jours d'alerte est surestimé (D39) ;
- la saison 2024 n'est pas lisible : 3 jours d'alerte seulement ;
- sur les feux de 1 ha ou plus (D41), 2 feux sur 11 sont partis hors alerte : avec si peu de feux, les données ne permettent pas de trancher le côté « feux manqués » pour ces feux ;
- les feux hors saison (69 sur 209) ne sont pas dans la mesure.

## 4. Objectifs retenus

Mise en commun du 03/12/2026. Chaque objectif a été écrit par un membre (commit individuel).

| Question | Objectif SMART | Fichier |
|---|---|---|
| Q1 | D'ici la fin de l'été 2027, faire passer le nombre de départs de feu d'origine humaine dans les communes prioritaires du 77 de [a] à [b] par an, sans hausse dans les autres communes | [objectif-q1-destine-behanzin.md](objectif-q1-destine-behanzin.md) |
| Q2 | Pour la saison 2027, déclencher le dispositif renforcé à un seuil qui couvre au moins [b %] des feux de la saison, avec au plus [N] jours d'activation par saison | [objectif-q2-audrey-mobou.md](objectif-q2-audrey-mobou.md) |
| Q3 | D'ici la fin de l'été 2027, faire passer de [a %] à [b %] la part des jours de danger élevé où aucun feu ne part, sans augmenter la part des feux qui partent les jours de danger faible | [objectif-q3-sandrine-yao.md](objectif-q3-sandrine-yao.md) |

Doublons fusionnés : aucun, chaque objectif répond à une question différente.

Q4 (situer le 77) n'a pas d'objectif propre : elle éclaire une demande de renforts, pas une action du SDIS. Elle est abandonnée par choix du groupe (journal D45 ; décision S4-5 de [decisions.md](decisions.md)).
