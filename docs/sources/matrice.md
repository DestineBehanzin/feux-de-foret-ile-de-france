# Matrice questions × sources (groupe)

> Projet : feux de forêt en Île-de-France (commande du SDIS 77, saison 2027)
> Tenue par le responsable sources (Destiné BEHANZIN). Version du 02/12/2026, construite à partir des questions individuelles de nos trois analyses (`docs/analyse/`) et de la proposition de matrice de Sandrine YAO (20/11/2026), dont les cellules sont reprises sauf mention dans la section 4.
> Les questions du groupe sont numérotées dans `docs/specification.md`, section 2 : la matrice renvoie à ces numéros (Q1 à Q4) sans recopier leurs énoncés.
> Colonnes : les sources de l'inventaire (`docs/sources/inventaire.md`). Chaque degré cite la colonne du fichier ou la rubrique de la fiche (`docs/sources/fiche-*.md`) qui le justifie.
> Légende : **complet** · **partiel** · **absent** · **inconnu** (non vérifié dans le fichier ou sa documentation).

## 1. Des questions individuelles aux questions du groupe

Quand deux membres ont posé la même question, elles sont fusionnées et les deux auteurs sont gardés.

| Question individuelle | Auteur | Fusionnée avec | Devient | Journal |
|---|---|---|---|---|
| Quels sont les moyens dont dispose le SDIS de Seine-et-Marne pour lutter au mieux contre les départs de feu ? | Destiné, Q1 | Sandrine, Q2 | **Q1** | D19 |
| Où sont concentrés ces moyens à ce jour ? | Destiné, Q2 | — | **Q1** (« où ») | D19 |
| Quels sont les moyens mis en place pour mieux lutter contre les départs de feu ? | Sandrine, Q2 | Destiné, Q1 | **Q1** | D14, D19 |
| Quels sont les impacts des moyens utilisés par le SDIS pour lutter contre les feux de forêt ? | Audrey, Q1 | — | **Q1** pour les moyens ; l'impact est écarté (non mesurable) | D21 |
| Quels sont les indicateurs de feux de forêt ? | Sandrine, Q1 | — | **Q1** et **Q4** | D14 |
| Quel est le seuil actuel de la Météo des forêts à partir duquel sont déclenchés les dispositifs ? | Audrey, Q3 | Destiné, Q4 | **Q2** et **Q3** | D15, D19 |
| Quelle est la marge de l'indice actuel ? | Destiné, Q4 | Audrey, Q3 | **Q3** | D15, D19 |
| Comment calcule-t-on l'indice ? | Destiné, Q3 | Audrey, Q4 | **Q4** ; la méthode de calcul va au glossaire | D22 |
| Qu'est-ce qui influence l'indice qui permet de déterminer l'apparition ou non d'un feu de forêt ? | Audrey, Q4 | Destiné, Q3 | **Q4** | D22 |
| Quels sont les niveaux de la Météo des forêts ? | Audrey, Q2 | Sandrine, Q3 | **Écartée** : question de découverte (réponse : niveaux 1 à 4) | D14 |
| Quels sont les niveaux d'indice disponibles ? Y a-t-il des données disponibles ? | Sandrine, Q3 | Audrey, Q2 | **Écartée** : question de découverte | D14 |
| Où peut-on avoir les données sur les indices ? | Sandrine, Q4 | — | **Écartée** : question de découverte (réponse : archives data.gouv.fr et API Météo-France) | D14 |

La comparaison du 77 avec la région et le reste du territoire (Q4) vient de la commande ; aucune question individuelle ne la pose, mais nos sections 4 la demandent (emprise « Seine-et-Marne, départements voisins, territoire national »).

## 2. Sources retenues

| Question | BDIFF | IFM Copernicus | Météo des forêts | BD Forêt V2 | Admin Express | Comptes des SDIS (OFGL) | Jours fériés | Vacances scolaires | Arrêtés préfectoraux 77 |
|---|---|---|---|---|---|---|---|---|---|
| Q1 | **Partiel** : `Code INSEE`, `Date de première alerte`, `Nature` disent où, quand et pourquoi partent les feux, au grain du feu ; rien sur les moyens, et pas de 2026 (fiche, rubrique « Période ») | **Absent** : maille de 0,25° (fiche, rubrique « Grain ») ; ne localise pas les feux | **Absent** : un seul niveau par département (`num_dep`) | **Partiel** : `code_tfv`, `geom` donnent la surface forestière par commune, pour rapporter les feux à la forêt (donnée indirecte) | **Partiel** : `code_insee`, `population`, `geometrie` : référentiel des communes, sans feux ni moyens | **Partiel** : `Agrégat` (« Frais de personnel », « Dépenses d'équipement - véhicules ») et `Montant` : moyens financiers du SDIS, sans répartition à l'intérieur du département | **Partiel** : `date`, `nom_jour_ferie` : moments de forte fréquentation, à croiser avec les feux | **Partiel** : `date`, `vacances_zone_c` : moments de forte fréquentation, à croiser avec les feux | **Inconnu** : table pas encore constituée (fiche, rubriques « Période » et « Volumétrie » non vérifiées) |
| Q2 | **Partiel** : `Date de première alerte` permet de dater chaque feu, mais 2024-2025 ne comptent qu'un seul jour orange dans le 77, et 2026 est absent | **Partiel** : `Fire weather index` quotidien depuis 1940 (fiche, rubrique « Période ») : permet un seuil sur 20 ans, mais c'est un IFM, pas un niveau de la Météo des forêts ; fichier pas encore téléchargé | **Partiel** : `niveau_j1` complet pour le 77 (120, 120 et 131 jours, profil) mais seulement 1 jour orange en 2024-2025, les saisons croisables avec des feux | **Absent** : pas de dimension temporelle | **Absent** : référentiel sans dimension temporelle | **Absent** : comptes annuels | **Partiel** : `date` permet de tester une règle « niveau + jour férié » | **Partiel** : `date`, `vacances_zone_c` permettent de tester une règle « niveau + vacances » | **Inconnu** : table pas encore constituée |
| Q3 | **Partiel** : feux datés et localisés ; ne dit pas quel était le seuil appliqué | **Partiel** : seule source qui couvre le printemps (`Fire weather index` toute l'année) | **Partiel** : `niveau_j1`, `niveau_j2` disent ce qui était annoncé, pas le seuil du SDIS ; saison juin-septembre seulement (profil : 03/06 → 30/09 en 2024 et 2025) | **Partiel** : `code_tfv`, `geom` : poids du massif de Fontainebleau (16 162 ha de forêt) | **Partiel** : `code_insee` : délimiter le massif par communes | **Absent** : comptes annuels | **Partiel** : `date` : feux par indice bas un jour férié | **Partiel** : `date`, `vacances_zone_c` : feux par indice bas pendant les vacances | **Inconnu** : table pas encore constituée |
| Q4 | **Complet** : `Département`, `Date de première alerte`, `Surface parcourue (m2)` ; export France entière (2 541 feux, 90 départements en 2025, profil) | **Partiel** : grille mondiale, comparaison possible, mais fichier pas encore téléchargé | **Complet** : `num_dep`, `niveau_j1` pour les 96 départements métropolitains, chaque jour des saisons 2024, 2025, 2026 (profil) | **Partiel** : `code_tfv`, `essence`, `tfv_g11` décrivent la végétation (facteur de risque), sans indice ; extraction limitée au 77 pour l'instant | **Partiel** : `population` et `geometrie` pour les ratios ; couche département pour la France entière | **Partiel** : `Population totale SDIS`, `Montant en € par habitant` pour 97 départements ; la BSPP (75, 92, 93, 94) est absente | **Absent** | **Absent** | **Absent** : 77 seulement |

## 3. Sources de l'inventaire écartées

| Question | Interventions SDIS | Statistiques nationales des SDIS | Forêts publiques | PPFCI / PDPFCI | Stratégie nationale / moyens de lutte | Pyronear | EFFIS |
|---|---|---|---|---|---|---|---|
| Q1 | **Partiel** : `Feux de végétations`, `Total interventions` par département et par an (fiche, rubrique « Grain ») : activité du SDIS, pas ses moyens ; végétation ≠ forêt | **Partiel** : `Effectif SPP-SPM`, `Effectif SPV-SPR` par département, 2024 seulement, en PDF | **Inconnu** : fiche, rubrique « Grain : Inconnu » | **Inconnu** : fiche, rubrique « Grain : non vérifiée » ; plan de Seine-et-Marne non lu | **Partiel** : moyens décrits à l'échelle nationale, sans tableau par département | **Partiel** : `partner` = « SDIS 77 » et `camera` montrent l'existence de caméras de détection, sans inventaire des moyens | **Inconnu** : fichier non téléchargeable le 20/11/2026 (journal D06) |
| Q2 | **Absent** : grain annuel | **Absent** | **Inconnu** | **Inconnu** | **Inconnu** | **Absent** : images | **Inconnu** : même raison |
| Q3 | **Absent** : grain annuel | **Absent** | **Inconnu** | **Inconnu** | **Inconnu** | **Absent** : images | **Inconnu** : même raison |
| Q4 | **Partiel** : `Feux de végétations` comparable entre départements, mais végétation ≠ forêt | **Partiel** : effectifs comparables entre départements, 2024 seulement | **Inconnu** | **Inconnu** | **Inconnu** | **Absent** | **Inconnu** : même raison |

## 4. Divergences entre nos matrices individuelles, et arbitrage

Quand nos degrés divergeaient pour une même cellule, le responsable sources est retourné au fichier ou à la fiche pour trancher (journal D20).

| Cellule | Degrés proposés | Arbitrage | Pièce qui tranche |
|---|---|---|---|
| Interventions SDIS × concentration des moyens (Q1) | Destiné : complet · Sandrine : partiel | **Partiel** | `interventions2024.csv` : une ligne par département et par an (99 lignes) ; les colonnes comptent des interventions, pas des moyens, et ne disent rien à l'intérieur du 77 |
| PPFCI / PDPFCI × moyens (Q1) | Destiné : complet · Sandrine : inconnu | **Inconnu** | Fiche PPFCI, rubrique « Grain : non vérifiée » ; aucune colonne citée, le plan du 77 n'a pas été lu |
| Statistiques nationales des SDIS × moyens (Q1) | Audrey : complet mais inexploitable (téléchargement impossible) · Sandrine : partiel | **Partiel** | Annexes par département de l'édition 2025 (p. 68-69) : `Effectif SPP-SPM`, `Effectif SPV-SPR` pour 2024 seulement, ni engins ni casernes |
| BD Forêt V2 × ce qui influence l'indice (Q4) | Audrey : complet · proposition de matrice de groupe (Sandrine) : partiel | **Partiel** | Fiche BD Forêt V2 : `code_tfv`, `tfv_g11`, `essence` décrivent la végétation ; aucune colonne d'indice ni de météo |
| Météo des forêts × marge de l'indice (Q3) | Destiné : inconnu | **Partiel** pour Q3, absent pour la marge | Profil des sources : colonnes `date`, `num_dep`, `niveau_j1`, `niveau_j2`, sans seuil ni marge |

## 5. Lecture de la matrice dans les deux sens

**Questions sans source « complet » (des manques)** : Q1, Q2 et Q3. Chacune a une décision dans la section 6.

**Sources sans question, à écarter ou à interroger** :

- **Pyronear** : ne répond à aucune de nos questions (D12). Elle pourrait servir une question que nous n'avons pas posée : les caméras de détection du SDIS 77 couvrent-elles les communes où partent les feux ?
- **Interventions SDIS** : gardée comme contexte (D11). Elle pourrait servir une question non posée : quelle part de l'activité du SDIS 77 les feux de végétation représentent-ils ?
- **EFFIS** : inaccessible (D06).
- **Forêts publiques, PPFCI / PDPFCI, Stratégie nationale** : cellules « inconnu », à vérifier avant toute décision (D10).

## 6. Questions sans source « complet », et décisions

Détail, raisons et coûts : `docs/journal-des-decisions.md`.

| Question | Ce qui manque | Décision | Journal |
|---|---|---|---|
| Q1 | La localisation des moyens (casernes, engins) et leur coût par type d'intervention | **Approximer** : « où » par BDIFF × BD Forêt × Admin Express ; « moyens » par l'OFGL (euros) | D07, D08 |
| Q1 | L'impact des moyens utilisés (question d'Audrey) | **Renoncer** : un jour sans feu peut être un jour où le dispositif a empêché un départ ; ce n'est pas mesurable | D21 |
| Q2 | Assez de jours orange croisables avec des feux | **Approximer** : seuil cherché sur l'IFM 2006-2025, puis traduit en niveau avec la Météo des forêts 2024-2026 | D04 |
| Q2 | Les dates d'activation et le coût du dispositif actuel | **Renoncer** (données internes du SDIS, non publiques) : coût exprimé en nombre de jours d'activation | D02 |
| Q3 | Le seuil actuellement appliqué par le SDIS 77, et sa marge (questions d'Audrey et de Destiné) | **Renoncer** à le connaître : on teste tous les seuils possibles | D15 |
| Q4 | La méthode de calcul de l'indice (questions de Destiné et d'Audrey) | **Collecter** : documentation de Météo-France, reprise au glossaire | D22 |
| Q2, Q3 | Les feux de l'été 2026 | **Approximer** : étude de cas (Météo des forêts, arrêtés préfectoraux) | D05 |
| Q1, Q2, Q3 | Contenu réel de la table des arrêtés préfectoraux | **Collecter** : relevé manuel 2024-2026 | D09 |

**Cellules « inconnu » à vérifier d'abord** : Forêts publiques, PPFCI / PDPFCI de Seine-et-Marne, Stratégie nationale, EFFIS (D06, D10).
