# Spécification — Île-de-France (Seine-et-Marne)

Groupe : Destiné BEHANZIN (chef de projet, responsable sources) · Sandrine YAO (responsable qualité et conformité) · Audrey MOBOU (responsable pipeline et modèle) · Version du 2026-12-05

> Ce fichier rassemble les décisions et renvoie aux pièces : analyses (`docs/analyse/`), fiches et inventaire (`docs/sources/`), matrice (`docs/sources/matrice.md`), journal (`docs/journal-des-decisions.md`), glossaire (`docs/glossaire.md`), profil des sources (`docs/qualite/profil-sources.md`).
> Sections 1 à 6 et 12 : Destiné BEHANZIN, à partir du brouillon de Sandrine YAO du 20/11/2026. Sections 7, 8, 9, 11 (qualité), 13 et 14 : Sandrine YAO. Sections 10 et 11 (architecture) : Audrey MOBOU.

## 1. La décision

Le commanditaire est la direction du SDIS 77 (Seine-et-Marne), qui prépare la saison des feux 2027 avec un budget qui ne permet pas de renforcer le dispositif sur tout le département pendant tout l'été. Elle doit décider où concentrer ses moyens et à partir de quel niveau de danger déclencher le dispositif renforcé (patrouilles, guet), sachant que le seuil actuel est contesté par les chefs de centre. L'échéance est la soutenance du 11 décembre 2026, pour une application à la saison 2027.

## 2. Les questions retenues

| N° | Question | Décision qu'elle éclaire | Proposée par |
|---|---|---|---|
| Q1 | Où faut-il concentrer nos moyens, humains comme financiers, pour lutter au mieux contre les départs de feu ? | Communes et périodes (mois, heures, types de jour) où renforcer la prévention, la surveillance et l'intervention | Commande ; Destiné, Sandrine et Audrey (matrice, section 1) |
| Q2 | À partir de quel niveau de la Météo des forêts devons-nous déclencher le dispositif renforcé ? | Seuil de déclenchement des patrouilles et du guet pour 2027 | Commande ; Audrey et Destiné |
| Q3 | Le seuil actuel convient-il (alertes sans feu, feux partis quand l'indice était bas) ? | Garder, modifier ou compléter la règle de déclenchement | Commande (reproches des chefs de centre) ; Audrey et Destiné |
| Q4 | Comment se comporte l'indice dans le 77 et la région, et comment le 77 se situe-t-il par rapport au reste du territoire ? | Argumenter une demande de renforts ou de cofinancement | Commande ; Destiné, Audrey et Sandrine |

Questions écartées, avec la raison et le renvoi au journal :

- « Quels sont les niveaux de la Météo des forêts ? » (Audrey), « Quels sont les niveaux d'indice disponibles ? » et « Où peut-on avoir les données sur les indices ? » (Sandrine) : on connaît déjà la réponse (niveaux 1 à 4, archives data.gouv.fr) ; elles ne mènent à aucune décision (journal D14).
- « Quels sont les impacts des moyens utilisés par le SDIS ? » (Audrey) : l'impact n'est pas mesurable avec des données publiques (D21).
- « Comment calcule-t-on l'indice ? » (Destiné) et « Qu'est-ce qui influence l'indice ? » (Audrey) : reformulées dans Q4 ; la méthode est lue dans la documentation de Météo-France (D22).
- « Quels sont les indicateurs de feux de forêt ? » et « Quels sont les moyens mis en place ? » (Sandrine) : intégrées à Q1 et Q4 (D14).

## 3. Les sources retenues

Sources socle : BDIFF, IFM et Admin Express (journal D26). Les autres sources sont chargées dans la base mais ni nettoyées ni analysées (D27). Période d'étude : 2020-2025 (D36).

| Source | Fiche | Localisation (URL, API, fichier) | Mode de récupération | Champs utiles | Questions servies |
|---|---|---|---|---|---|
| BDIFF (socle) | `docs/sources/fiche-bdiff.md` | https://bdiff.agriculture.gouv.fr/ | Export manuel CSV (`Incendies.csv`), France entière, 2020 à 2025 | `Numéro`, `Année`, `Département`, `Code INSEE`, `Nom de la commune`, `Date de première alerte`, `Surface parcourue (m2)`, `Surface forêt (m2)`, `Nature`, `Précision des surfaces`, `Précision de la donnée` | Q1, Q2, Q3, Q4 |
| IFM Copernicus (socle) | `docs/sources/fiche-ifm-copernicus.md` | https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1 | Script `scripts/ifm/telecharger_ifm.py` (compte EWDS et clé personnelle), puis conversion du NetCDF en CSV jour × maille (`scripts/ifm/convertir_ifm.py`) ; emprise de l'Île-de-France, 2020 à 2025 | `date`, `latitude`, `longitude`, `fwi` | Q2, Q3, Q4 |
| Admin Express (socle) | `docs/sources/fiche-admin-express.md` | Service WFS IGN, couches `ADMINEXPRESS-COG.LATEST:commune` et `:departement` | Scripts `scripts/extraire_communes_idf.py` et `scripts/extraire_departements_france.py` | `code_insee`, `nom_officiel`, `code_insee_du_departement`, `population`, `date_du_recensement`, `geometrie` | Q1, Q3, Q4 |
| Météo des forêts (bonus) | `docs/sources/fiche-meteo-des-forets.md` | https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets (`mdf_2024.csv.gz`, `mdf_2025.csv.gz`, `mdf_2026.csv.gz`) | Téléchargement direct des CSV compressés | `date`, `num_dep`, `niveau_j1`, `niveau_j2` | Q2, Q3, Q4 |
| BD Forêt V2 (bonus) | `docs/sources/fiche-bd-foret-v2.md` | Service WFS IGN, couche `LANDCOVER.FORESTINVENTORY.V2:formation_vegetale` | Script `scripts/extraire_surface_foret_77.py` : surface de forêt par commune du 77 | `code_tfv`, `geom` | Q1, Q3, Q4 |
| Comptes des SDIS, OFGL (bonus) | `docs/sources/fiche-comptes-sdis-ofgl.md` | https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/ofgl-base-sdis/exports/csv?use_labels=true | Téléchargement direct CSV | `Exercice`, `Code Département`, `CBUDG`, `Agrégat`, `Montant`, `Population totale SDIS` | Q1, Q4 |
| Jours fériés (bonus) | `docs/sources/fiche-jours-feries.md` | https://etalab.github.io/jours-feries-france-data/csv/jours_feries_metropole.csv | Téléchargement direct CSV | `date`, `nom_jour_ferie` | Q1, Q2, Q3 |
| Vacances scolaires (bonus) | `docs/sources/fiche-vacances-scolaires.md` | https://raw.githubusercontent.com/AntoineAugusti/vacances-scolaires/master/data.csv | Téléchargement direct CSV | `date`, `vacances_zone_c`, `nom_vacances` | Q1, Q2, Q3 |

Sources écartées, avec la raison :

- **Arrêtés préfectoraux du 77** : non retenus, non chargés (journal D37).
- **EFFIS** : téléchargement indisponible (certificat expiré), historique sur demande (D06).
- **Interventions SDIS** : « feux de végétations » mélange forêts, champs et broussailles, grain annuel (D11).
- **Statistiques nationales des SDIS** : effectifs seulement, une année, en PDF (D08).
- **Pyronear** : images, pas de jointure possible (D12).
- **Stratégie nationale** : pas une source de données ; citée seulement dans le diagnostic KPI (D34).
- **PDPFCI de Seine-et-Marne** : introuvable en ligne, non demandé à la préfecture (D34).
- **Forêts publiques** : contenu non vérifié, non utilisée (D10).
- **Trafic routier, OpenStreetMap, festivals** : hypothèse de fréquentation gardée comme piste qualitative (D18).
- **Données internes du SDIS 77** : non publiques (D02).

## 4. Les sources de référence

| Donnée | Sources concernées | Source de référence | Pourquoi |
|---|---|---|---|
| Départs de feu de forêt | BDIFF, Interventions SDIS (« Feux de végétations ») | **BDIFF** | Grain du feu, définition stricte de la forêt ; les interventions mélangent forêt, champs et broussailles |
| Danger de feu par jour | IFM Copernicus, Météo des forêts | **IFM** | Source socle (D26, D27) ; une valeur chaque jour de l'année sur 2020-2025, alors que la Météo des forêts ne couvre que les saisons 2024 à 2026 |
| Population d'un département | Admin Express (somme des communes : 1 468 108 pour le 77), OFGL (`Population totale SDIS` : 1 468 459 en 2025) | **Admin Express** | Source socle ; l'OFGL est en bonus, non nettoyée (D27) |
| Population d'une commune | Admin Express | **Admin Express** | Seule source au grain communal |
| Liste, codes et noms des communes | BDIFF (`Code INSEE`, `Nom de la commune`), Admin Express | **Admin Express** | Référentiel officiel à jour (COG) |
| Codes et noms des départements | BDIFF, Météo des forêts, OFGL, Admin Express | **Admin Express** | Référentiel commun ; codes sur 2 caractères |
| Surface de forêt | BD Forêt V2, BDIFF (`Surface forêt (m2)` = forêt brûlée) | **BD Forêt V2** pour la forêt existante ; **BDIFF** pour la forêt brûlée | Ce ne sont pas les mêmes grandeurs ; la BD Forêt est en bonus (D27) |

## 5. Les manques

Matrice complète : `docs/sources/matrice.md`

| Question | Ce qui manque | Décision | Ce que la décision coûte | Journal |
|---|---|---|---|---|
| Q1 | Localisation et nombre des moyens (casernes, engins, effectifs) | Renoncer : données non publiques ; l'OFGL est chargée en bonus mais non analysée | Q1 désigne les communes et les périodes à risque, pas la répartition actuelle des moyens | D02, D08, D27 |
| Q1 | Localisation des feux à l'intérieur d'une commune | Renoncer : grain communal | Fontainebleau couvre presque tout le massif : pas de zonage interne | D07 |
| Q2 | Assez de jours orange croisables avec des feux (1 seul en 2024-2025 dans le 77) | Approximer : seuil cherché sur l'IFM 2020-2025 croisé avec la BDIFF | Recommandation en valeur d'IFM, sans niveau jaune ou orange ; efficacité non observable | D04, D27, D36 |
| Q2 | Dates d'activation et coût du dispositif actuel | Renoncer (non public) | Coût exprimé en nombre de jours d'activation | D02 |
| Q2, Q3 | Feux de l'été 2026 (BDIFF arrêtée en 2025) | Approximer : étude de cas | Pas de nombre de départs de feu pour 2026 | D05, D06 |
| Q3 | Seuil actuellement appliqué par le SDIS 77 | Renoncer : tester tous les seuils ; PDPFCI non demandé | Pas de jugement direct sur le seuil réel | D15, D34 |
| Q2, Q3 | Mesures réellement prises pendant les jours de danger | Renoncer : arrêtés préfectoraux non relevés | On ne sait pas ce qui a été déclenché chaque jour | D37 |

## 6. Les incohérences repérées et les transformations nécessaires

| Sources | Nature (format de date, unité, recouvrement, clé) | Exemple tiré du fichier | Transformation nécessaire |
|---|---|---|---|
| BDIFF | Format de fichier : nombre de lignes avant l'en-tête variable | Export 2025 : 2 lignes (`"Nombre d'incendies suivant les critères de sélection : 2541"`, puis les critères) ; export 2020 : 3 lignes (un avertissement sur l'ancien formulaire en plus) | Repérer automatiquement la ligne d'en-tête (`config/sources.yml`) |
| BDIFF | Format de date | `Date de première alerte` = date et heure (alerte à la minute) | Extraire `date_alerte` (jour) et `heure_alerte` |
| BDIFF | Unité | `Surface parcourue (m2)` en m² | Diviser par 10 000 → hectares |
| BDIFF (avant / depuis 2023) | Recouvrement des colonnes de surface | Depuis 2023 : `Surfaces agricoles (m2)`, `Autres surfaces (m2)` ; avant : `Surfaces non boisées (m2)`… (définitions BDIFF) | Ne garder que `Surface parcourue (m2)` et `Surface forêt (m2)`, communs aux deux périodes |
| BDIFF | Clé | `Numéro` se répète d'une année à l'autre | Clé (`Année`, `Département`, `Numéro`) |
| BDIFF × Admin Express | Clé : code commune | Risque de codes de communes fusionnées ; aucun code des feux d'Île-de-France 2020-2025 absent d'Admin Express | Pas de table de passage nécessaire sur 2020-2025 ; contrôle à chaque chargement |
| IFM × communes | Grain spatial | Maille de 0,25° ; 77 mailles couvrent l'Île-de-France | Rattacher chaque commune à la maille qui contient son centre ; valeur départementale = maximum (choix à documenter) |
| Météo des forêts 2024-2025 / 2026 (bonus) | Format : séparateur et nom de colonne | `2025-06-03T14:50:06Z,1,1,1,Ain` en 2025 ; `2026-05-28T14:50:07Z;01;1;1;Ain` en 2026 | Non réalisée : source bonus (D27) |
| Météo des forêts × BDIFF (bonus) | Format de date : date de publication et date cible | `date` = `2026-07-11T14:50:05Z`, `niveau_j1` = `3` s'applique au 12/07/2026 | Non réalisée : source bonus (D27) |
| OFGL (bonus) | Format long | Une ligne par `Agrégat` (84 420 lignes) | Non réalisée : source bonus (D27) |
| Jours fériés (bonus) | Clé en double | `2008-05-01` présent 2 fois (« 1er mai » et « Ascension ») | Non réalisée : source bonus (D27) |

## 7. Conformité

| Champ | Source | Question qui le justifie | Décision (garder, pseudonymiser, écarter) | Technique |
|---|---|---|---|---|
| `Code INSEE`, `Nom de la commune` | BDIFF | Q1, Q3, Q4 | Garder | Aucune : localisation à la commune, pas de personne |
| `Date de première alerte` | BDIFF | Q1, Q2, Q3 | Garder | Publication agrégée (jour, mois, heure) ; jamais la date-heure exacte d'un feu isolé dans une petite commune |
| `Nature` | BDIFF | Q1 | Garder pour l'analyse, publier en agrégé | Ne pas publier la cause d'un feu individuel dans une commune de moins de 5 feux sur la période |
| `Nombre de décès`, `Nombre de bâtiments totalement détruits`, `Nombre de bâtiments partiellement détruits` | BDIFF | Aucune | Écarter | Colonnes conservées dans `raw` (données brutes intactes), absentes du modèle `stg_bdiff_incendies` et de toutes les couches suivantes |
| `population` | Admin Express | Q1, Q4 | Garder | Total communal : pas de donnée personnelle |
| Arrêtés préfectoraux (toute la source) | Arrêtés préfectoraux | Aucune : source non retenue | Écarter | Source non chargée |
| Images | Pyronear | Aucune | Écarter | Source non chargée |
| Clé d'accès à l'API EWDS (IFM Copernicus) | Configuration | Téléchargement de l'IFM | Ne jamais partager ni versionner | Clé personnelle dans `.env` (ignoré par Git) ; `.env.example` ne contient que le nom de la variable, sans valeur ; chaque membre crée son propre compte gratuit |

Risque de ré-identification par croisement : **faible**. Aucune source retenue ne contient de personne. Le seul risque est de croiser, pour une petite commune, la date et l'heure exactes d'un feu, sa cause (« malveillance ») et des articles de presse, ce qui pourrait désigner une affaire judiciaire. On publie donc les feux en agrégé (commune × mois, ou département × jour), et la cause seulement au niveau du département.

## 8. Historisation

| Source | Ce qui change dans le temps | Exemple | Ce que l'on garde |
|---|---|---|---|
| Météo des forêts | Format des fichiers selon la saison | 2026 : séparateur `;`, `num_dep` sur 2 caractères, `nom_dep` | Chaque fichier brut tel quel, avec sa date de téléchargement et son empreinte SHA-256 |
| BDIFF | Découpage des surfaces depuis 2023 ; corrections possibles d'anciennes fiches | Colonnes de surface différentes avant et depuis 2023 (définitions BDIFF) | Chaque export brut, archivé ; on ne recharge pas par-dessus : un nouvel export est chargé à côté, les lignes inchangées ne sont pas réinsérées (empreinte de ligne) |
| Admin Express | Limites et codes des communes (fusions) ; population mise à jour | Version `LATEST`, population 2023 (2022 pour quelques communes) | Le fichier extrait (`scripts/extraire_communes_idf.py`), archivé ; table de passage des anciens codes non construite : aucun code INSEE des feux d'Île-de-France 2020-2025 absent d'Admin Express (règle Q06) |
| BD Forêt V2 | Millésime par département, mise à jour irrégulière | Élaborée entre 2007 et 2018 | Le fichier extrait (`scripts/extraire_surface_foret_77.py`), archivé ; une seule version |
| Comptes des SDIS | Ajout d'un exercice par an ; métadonnées parfois en retard | data.gouv.fr affiche 2012-2023, le fichier contient 2012-2025 | Le fichier téléchargé, daté |
| Jours fériés | Fenêtre glissante (20 ans de passé) | Fichier actuel : 2006 → 2031 | Le fichier téléchargé, archivé (2006 sortira de la fenêtre) |
| Vacances scolaires | Ajout des années futures | Fichier actuel : 1990 → 2028 | Le fichier téléchargé, daté |
| IFM Copernicus | Versions du produit ; Copernicus a arrêté les mises à jour à partir du 16/11/2026 | Jeu `cems-fire-historical-v1` | Le nom du jeu, inscrit dans `scripts/ifm/telecharger_ifm.py` ; le fichier converti, archivé |
| Résultats de qualité | Mesures des règles à chaque exécution du pipeline | Contre-épreuve du 05/12/2026 : S01 conforme, en échec, puis de nouveau conforme | Une ligne par règle et par exécution dans `audit.quality_results`, jamais modifiée |

## 9. Entrées attendues et qualité

Pour chaque source retenue, ce que vous exigez d'elle :

| Source | Champs requis | Champs pouvant être vides (raison) | Clé et grain | Référentiel attendu | Période attendue |
|---|---|---|---|---|---|
| BDIFF | `Année`, `Numéro`, `Département`, `Code INSEE`, `Date de première alerte`, `Surface parcourue (m2)` | `Nature` (origine inconnue : 54,5 % de vides dans le 77 en 2025) ; `Surface forêt (m2)` peut valoir 0 | (`Année`, `Département`, `Numéro`) · un feu (le numéro seul ne suffit pas : contrôlé par la règle Q02) | Communes Admin Express | 2020 → 2025 |
| Météo des forêts | `date`, `num_dep`, `niveau_j1` | `niveau_j2` (sert seulement à la stabilité) | (`date_cible`, `num_dep`) · un département × un jour | 96 départements métropolitains | Saisons 2024, 2025, 2026 |
| IFM Copernicus | `date`, `latitude`, `longitude`, `fwi` (après conversion du NetCDF) | aucun | (`date`, `latitude`, `longitude`) · une maille × un jour | Grille 0,25° couvrant l'Île-de-France : 77 mailles | 2020 → 2025 |
| BD Forêt V2 | `code_tfv`, `geom` | `essence` (non utilisée) | `id` · un polygone ; après extraction : `code_insee` · une commune du 77 | Département 77 (Admin Express) | Dernière édition |
| Admin Express | `code_insee`, `code_insee_du_departement`, `population`, `geometrie` | aucun | `code_insee` · une commune | Code officiel géographique | Dernière édition |
| Comptes des SDIS | `Exercice`, `Code Département`, `CBUDG`, `Agrégat`, `Montant`, `Population totale SDIS` | aucun | (`Exercice`, `Code Département`, `Agrégat`) pour `CBUDG` = `1` · un département × un exercice × un agrégat | 97 départements (101 moins 75, 92, 93, 94) | 2012 → 2025 |
| Jours fériés | `date`, `nom_jour_ferie` | aucun | `date` · un jour férié | Calendrier | 2020 → 2025 |
| Vacances scolaires | `date`, `vacances_zone_c` | `nom_vacances` (vide hors vacances) | `date` · un jour | Calendrier continu | 2020 → 2025 |

Noms retenus dans le pipeline : nom de la source (`config/sources.yml`, colonne `source_name` de `raw.csv_records` et de `audit`), fichier attendu dans `data/incoming/`, modèle de la couche nettoyée (schéma `staging`).

| Source | Nom de la source | Fichier | Modèle nettoyé |
|---|---|---|---|
| BDIFF | `bdiff_incendies` | `Incendies.csv` | `stg_bdiff_incendies` |
| IFM Copernicus | `ifm_idf` | `ifm_idf.csv` | `stg_ifm` |
| Admin Express (communes) | `communes_idf` | `communes_idf.csv` | `stg_communes` |
| Admin Express (départements) | `departements_france` | `departements_france.csv` | `stg_departements` |
| BD Forêt V2 | `surface_foret_communes_77` | `surface_foret_par_commune_77.csv` | non nettoyée : source bonus (D27) |
| Météo des forêts | `meteo_des_forets_2024`, `meteo_des_forets_2025`, `meteo_des_forets_2026` | `mdf_2024.csv.gz`, `mdf_2025.csv.gz`, `mdf_2026.csv.gz` | non nettoyée : source bonus (D27) |
| Comptes des SDIS | `comptes_sdis_ofgl` | `ofgl-base-sdis.csv` | non nettoyée : source bonus (D27) |
| Jours fériés | `jours_feries` | `jours_feries_metropole.csv` | non nettoyée : source bonus (D27) |
| Vacances scolaires | `vacances_scolaires` | `vacances_scolaires.csv` | non nettoyée : source bonus (D27) |

Profil de chaque source : taux de remplissage des champs requis, entités présentes comparées au référentiel, bornes des dates. Chaque chiffre vient du fichier de votre région. Fichier ou requête qui l'a produit : `scripts/qualite/profil_sources.py`, résultat dans `docs/qualite/profil-sources.md`. Points saillants :

- BDIFF 2025 : 2 541 feux, champs requis remplis à 100 % ; `Nature` remplie à 55,3 % (France) et 45,5 % (77) ; 0 doublon ; 25 communes du 77 sur 507, toutes reconnues par le référentiel ; dates du 01/01/2025 au 31/12/2025.
- Météo des forêts : 96 départements chaque saison ; 77 présent 120, 120 et 131 jours, sans jour manquant ; 0 doublon ; `niveau_j1` toujours entre 1 et 4.
- Comptes des SDIS : 84 420 lignes, 0 vide ; 97 départements chaque exercice ; 0 doublon sur la clé.
- Jours fériés : 286 lignes, 1 date en double (`2008-05-01`). Vacances : 14 245 jours, 0 manquant, 0 doublon.
- Admin Express : 1 266 communes en Île-de-France, dont 507 dans le 77, 0 doublon ; 101 départements, dont 8 en Île-de-France. BD Forêt : 507 communes sur 507 couvertes, dont 502 avec de la forêt, 151 101 ha de forêt (formations forestières : codes `F`, landes exclues).
- Export BDIFF 2020-2025 chargé dans le pipeline : 16 356 feux en France, dont 209 dans le 77 ; cause connue pour 46,9 % des feux du 77 ; 2,4 % des feux du 77 signalés comme données partielles ou non valides.
- IFM 2020-2025 : 168 784 lignes = 2 192 jours × 77 mailles, sans jour ni maille manquants.

Règles de qualité (trois au minimum, sur deux niveaux de complétude et une autre dimension) :

| N° | Source | Niveau ou dimension | Sélecteur | Prédicat | Seuil (et sa justification) | Décision (bloquer, alerter, tolérer) |
|---|---|---|---|---|---|---|
| R1 | BDIFF | Complétude, niveau du champ | Toutes les lignes | `Code INSEE`, `Date de première alerte`, `Département` non vides | 100 % (profil : 100 % en 2025 ; sans ces champs, un feu ne se rattache ni à une commune ni à un jour) | **Bloquer** la ligne (rejet journalisé dans `audit`) |
| R2 | BDIFF | Complétude, niveau du champ | Lignes du 77 | Part de `Nature` non vide | ≥ 40 % (profil : 45,5 % dans le 77 en 2025 ; en dessous, la répartition des causes n'est plus interprétable) | **Alerter** ; tolérer au-dessus |
| R3 | Météo des forêts | Complétude, niveau de l'entité | (`num_dep` = `77`) pour chaque saison | Un niveau pour chaque jour entre la première et la dernière publication | 0 jour manquant (profil : 0 en 2024, 2025, 2026 ; un trou fausserait le compte des jours d'activation) | **Bloquer** le chargement de la saison |
| R4 | Comptes des SDIS | Complétude, niveau de l'entité | `CBUDG` = `1`, chaque `Exercice` | Nombre de départements distincts | = 97 (profil : 97 chaque exercice) | **Alerter** si inférieur |
| R5 | Météo des forêts | Validité | Toutes les lignes | `niveau_j1` ∈ {1, 2, 3, 4} | 100 % (profil : 0 valeur hors domaine) | **Bloquer** la ligne |
| R6 | Jours fériés | Unicité | Toutes les lignes | Une seule ligne par `date` | 0 doublon après transformation (profil : 1 doublon brut, `2008-05-01`, attendu) | **Tolérer** le brut, **bloquer** si un doublon subsiste en couche nettoyée |
| R7 | BDIFF × Admin Express | Cohérence (intégrité référentielle) | Lignes du 77 | `Code INSEE` présent dans Admin Express | 100 % (profil : 0 code absent en 2025) | **Alerter** et rattacher via la table de passage (communes fusionnées) |
| R8 | BDIFF | Validité | Toutes les lignes | `Surface parcourue (m2)` ≥ `Surface forêt (m2)` ≥ 0 | 100 % (la forêt brûlée est une partie de la surface parcourue) | **Alerter** |

Mise en œuvre dans le pipeline (au 05/12/2026) : les règles portent d'abord sur les trois sources socle (BDIFF, IFM, Admin Express, décision D26). Elles sont écrites en SQL (`src/pipeline/quality/regles_schema.sql`, `regles_qualite.sql`), exécutées par l'asset Dagster `rapport_qualite` juste après le chargement, et chaque résultat est enregistré dans `audit.quality_results`. Une règle « bloquer » en échec arrête le pipeline avant la couche nettoyée. Détail : `docs/qualite/regles-qualite.md`.

| Règle de la spécification | Règle du pipeline | État |
|---|---|---|
| R1 · BDIFF, champs essentiels | Q01 (block) | En place |
| R2 · BDIFF, part de `Nature` dans le 77 | Q05 (warn) | En place : 46,9 % |
| R3 · Météo des forêts, jours manquants | — | Non mise en œuvre : source bonus, chargée mais ni nettoyée ni utilisée pour l'analyse (D27) |
| R4 · Comptes des SDIS, 97 départements | — | Non mise en œuvre : source bonus, chargée mais ni nettoyée ni utilisée pour l'analyse (D27) |
| R5 · Météo des forêts, `niveau_j1` dans le domaine | — | Non mise en œuvre : source bonus, chargée mais ni nettoyée ni utilisée pour l'analyse (D27) |
| R6 · Jours fériés, unicité | — | Non mise en œuvre : source bonus, chargée mais ni nettoyée ni utilisée pour l'analyse (D27) |
| R7 · BDIFF × Admin Express, code INSEE connu | Q06 (warn) | En place |
| R8 · BDIFF, surface forêt ≤ surface parcourue | Q04 (warn) | En place |

Règles ajoutées pendant la réalisation :

| Règles | Vérifient | Décision |
|---|---|---|
| S01 à S04 | Chaque enregistrement de BDIFF, IFM, communes et départements contient les colonnes utilisées par la couche nettoyée (colonne renommée ou supprimée dans un nouvel export) | Bloquer |
| S05 | Nombre de colonnes inchangé (BDIFF 24, IFM 4, communes 7, départements 6) | Alerter |
| Q02, Q03 | BDIFF : un feu par (`Année`, `Département`, `Numéro`) ; année cohérente avec la date d'alerte | Bloquer |
| Q07 à Q10 | BDIFF : chaque département de la grande couronne et chaque année présents ; export non tronqué ; données partielles | Alerter |
| Q11 à Q16 | Admin Express : unicité, format des codes, 507 communes du 77, 8 départements d'Île-de-France, population | Bloquer (Q11 à Q15), alerter (Q16) |
| Q17 à Q21 | IFM : un indice par maille et par jour, aucun jour manquant, 77 mailles chaque jour, indice positif, période couverte | Bloquer (Q17 à Q19), alerter (Q20, Q21) |

Résultat sur les données chargées : 26 règles exécutées, 26 conformes. Contre-épreuve : la colonne `Code INSEE` renommée sur 3 feux fait échouer S01 (mesure 3) et arrête le pipeline avant dbt.

La couche nettoyée ajoute ses propres tests dbt (21 tests : clés uniques et champs non nuls, intégrité des feux avec les communes, année cohérente, surface forêt ≤ surface parcourue, 507 communes du 77, aucun jour ni maille IFM manquants).

Ce que ces indicateurs de qualité ne permettent pas d'affirmer :

- Que **tous les feux ont été saisis** dans la BDIFF : un feu absent n'est pas détectable (exemple : 2 feux dans le 78 en 2025 contre 55 dans le 77, différence réelle ou saisie inégale ?).
- Que les **surfaces sont exactes** : toutes celles du 77 sont estimées, aucune mesurée.
- Que la **cause** renseignée est juste : elle est déclarative.
- Que la Météo des forêts « se trompe » : un jour orange sans feu n'est pas une erreur de l'indice, qui mesure un danger.


## 10. Architecture

Schéma : `docs/architecture.md` (diagramme Mermaid)
Le pipeline suit une architecture en couches allant des fichiers sources au dashboard Streamlit. Chaque couche a une responsabilité précise afin de séparer l’ingestion, le contrôle qualité, les transformations métier et la restitution.

| Couche | Rôle | Contenu réel | Outil | Questions servies |
|---|---|---|---|---|
| **Sources** | Fichiers reçus ou préparés avant leur chargement | Fichiers CSV déposés dans `data/incoming/` : `Incendies.csv`, Météo des forêts 2024 à 2026, comptes SDIS de l’OFGL, jours fériés, vacances scolaires, communes d’Île-de-France, départements français, surfaces forestières des communes de Seine-et-Marne et données IFM. Le fichier `communes_mailles_ifm.csv` est généré par `scripts/extraire_communes_mailles_ifm.py` à partir des données géographiques disponibles. Les fichiers NetCDF `ifm_2020.nc` à `ifm_2025.nc` servent à préparer les données IFM consolidées. | Scripts Python de préparation et dépôt des fichiers dans `data/incoming/` | Q1 à Q4 |
| **Orchestration** | Exécuter les différentes étapes dans le bon ordre et suivre leur état | Le job Dagster `pipeline_complet` enchaîne l’ingestion des fichiers CSV, la production du rapport de qualité et l’exécution des modèles dbt. Les principales étapes sont `ingest_csv_sources`, `rapport_qualite` et `modeles_dbt`. | Dagster | Q1 à Q4 |
| **Données brutes** | Conserver les enregistrements sources avec un minimum de transformation | Le schéma `raw` contient `raw.csv_records`. Chaque ligne source est conservée avec son contenu en JSONB et les métadonnées nécessaires à sa traçabilité, notamment le nom de la source et les informations du chargement. Les tables `audit.load_log`, `audit.quality_results` et `audit.rejected_records` enregistrent respectivement les lots chargés, les résultats des contrôles qualité et les lignes rejetées. | PostgreSQL, assets d’ingestion Dagster | Q1 à Q4 |
| **Contrôle qualité** | Vérifier les fichiers avant et pendant leur intégration | Le pipeline applique **26 règles de qualité** portant notamment sur la présence des colonnes attendues, les types, les formats, les valeurs obligatoires, les doublons, les plages de valeurs, la cohérence des dates et la validité des identifiants. Les anomalies sont enregistrées dans le schéma `audit`. Des tests dbt complètent ces contrôles sur les modèles transformés : unicité, absence de valeurs nulles, intégrité référentielle et cohérence métier. | Validateurs Python, PostgreSQL, tests dbt | Q1 à Q4 |
| **Données nettoyées** | Normaliser les sources dans des modèles structurés et typés | Le schéma `staging` contient les modèles réellement utilisés : `stg_bdiff_incendies`, `stg_communes`, `stg_communes_mailles_ifm`, `stg_departements` et `stg_ifm`. Ces modèles extraient les champs du JSONB, harmonisent les noms de colonnes, convertissent les dates et les valeurs numériques, normalisent les codes géographiques et préparent les données nécessaires aux jointures. | dbt, couche `staging` | Q1 à Q4 |
| **Données consolidées** | Croiser les sources au grain nécessaire aux analyses | Le schéma `intermediate` contient `int_commune`, `int_feux_ifm` et `int_danger_jour_departement`. `int_commune` associe chaque commune à ses caractéristiques et à sa maille IFM. `int_feux_ifm` rapproche les incendies de la valeur IFM du jour et de la maille correspondante. `int_danger_jour_departement` produit une information quotidienne de danger au niveau départemental. | dbt, couche `intermediate` | Q1 à Q4 |
| **Données prêtes pour l’analyse** | Fournir des tables stables directement exploitables par le dashboard | Le schéma `marts` contient `dim_commune`, `dim_departement`, `fait_feux` et `fait_danger_jour`. Les dimensions fournissent les référentiels géographiques. Les tables de faits regroupent les incendies et les niveaux quotidiens de danger nécessaires au calcul des indicateurs. | dbt, couche `marts` | Q1 à Q4 |
| **Restitution** | Mettre les résultats à disposition du commanditaire | Le dashboard est réalisé avec Streamlit: une page d’accueil présentant le contexte, les données et les règles de lecture, puis une page dédiée à chacune des questions d’analyse. Les pages proposent les KPI, filtres, tableaux, graphiques et cartes nécessaires à l’interprétation des résultats. | Streamlit | Q1 à Q4 |

## Enchaînement du pipeline

Le fonctionnement global peut être résumé ainsi :

```text
Fichiers sources
    ↓
data/incoming/
    ↓
Validation des fichiers par les 26 règles de qualité
    ↓
raw.csv_records
    ↓
Modèles dbt staging
    ↓
Modèles dbt intermediate
    ↓
Modèles dbt marts
    ↓
Dashboard Streamlit en cinq pages
```

L’ensemble est orchestré par le job Dagster :

```text
pipeline_complet
```

Ce job exécute successivement :

```text
ingest_csv_sources
        ↓
rapport_qualite
        ↓
modeles_dbt
```

Les tests dbt sont exécutés pendant `dbt build`. Un test bloquant en erreur empêche la validation complète du job et peut provoquer l’arrêt ou l’exclusion des modèles dépendants.

## 11. Contraintes

| Contrainte | Comment l'architecture la respecte |
|---|---|
| Outils gratuits uniquement | Python, PostgreSQL, Dagster, dbt Core, Docker sont libres et gratuits ; toutes les sources sont publiques et gratuites (journal D02) ; pour la restitution, Streamlit est gratuit (Power BI Desktop aussi, mais le partage en ligne est payant) |
| Conserver les données brutes | Fichiers originaux archivés dans `data/archive/` ; `raw.csv_records` garde chaque ligne telle quelle (JSONB) avec son empreinte SHA-256 ; aucune transformation avant `staging` |
| Données incomplètes | Au chargement : chaque ligne invalide est rejetée et journalisée dans `audit.rejected_records` ; au-delà d'un taux de rejet fixé par source (5 % pour la BDIFF, 0 pour les autres), le fichier entier est refusé et annulé. Après le chargement : barrière de 26 règles (bloquer, alerter) avant la couche nettoyée. Les manques connus (2026, seuil actuel, moyens) sont traités par les décisions D02, D04, D05, D15 |
| Accès à une source limité ou interrompu | Chargement idempotent (empreinte SHA-256 du fichier et de chaque ligne : un fichier rechargé n'est pas dupliqué) ; un fichier absent est ignoré sans empêcher les autres de se charger ; le téléchargement de l'IFM attend et réessaie quand la file d'attente du service est pleine ; exemple vécu : EFFIS inaccessible (D06), remplacée par une étude de cas |
| Reproductibilité | Chaque fichier source a une provenance écrite : adresse de téléchargement publique ou script d'extraction ; le pipeline complet se relance en une seule commande (job Dagster `pipeline_complet`) |

## 12. Planning de réalisation

| Jalon | Couche | Responsable | Date | Preuve qu'il est atteint |
|---|---|---|---|---|
| Fichiers bruts téléchargés (BDIFF 2020-2025, IFM, Admin Express) | Sources | Destiné BEHANZIN, Sandrine YAO | 2026-12-04 | Fichiers présents dans `data/incoming/` |
| Chargement et nettoyage des 3 sources socle | Données brutes, données nettoyées | Audrey MOBOU (ingestion), Sandrine YAO (qualité, staging) | 2026-12-04 | Lignes par source dans `raw.csv_records` ; `dbt build --select staging` passe |
| Chargement de toutes les sources | Données brutes | Sandrine YAO | 2026-12-05 | 11 sources présentes dans `raw.csv_records` ; lots réussis dans `audit.load_log` |
| Spécification dans `main`, tag `spec-v1` | — | Destiné BEHANZIN | 2026-12-05 | Tag `spec-v1` visible sur GitHub |
| Pré-recette depuis un clone neuf | Toutes | Groupe | 2026-12-05 | Le job `pipeline_complet` réussit en suivant le README |
| Recette du jalon | Toutes | Destiné BEHANZIN | 2026-12-06 | Liste du ticket #60 cochée |
| Indicateurs et verdict de l'hypothèse | Données consolidées, données prêtes pour l'analyse | Audrey MOBOU, Sandrine YAO (indicateurs), Destiné BEHANZIN (verdict) | 2026-12-07 | Une requête par question renvoie un résultat ; verdict écrit dans `kpi/` |
| Restitution et documentation finale | Restitution | Groupe (dataviz), Destiné BEHANZIN (recommandation) | 2026-12-08 | L'application Streamlit affiche les indicateurs de Q1 à Q4 |
| Rendu | — | Destiné BEHANZIN | 2026-12-09 | Tag `v1.0` visible sur GitHub |
| Soutenance | — | Groupe | 2026-12-11 | — |

Exemple de preuve : une table qui se charge, un test qui passe, une table prête pour l'analyse.
Ce qui est prévu pendant les trois semaines sans cours : organisation du dépôt Git, ingestion, analyse des sources à ajouter, ébauche de dashboard, nettoyage des données chargées et spécification. Le planning a été recalé à la réunion du 03/12 (journal D35).
## 13. Glossaire

Lien : `docs/glossaire.md` · Nombre de termes : 69 · Termes encore « à vérifier » : 5 (massif de Fontainebleau, grand feu, CODIS, CCF, PDPFCI)

## 14. Limites connues

Ce que cette spécification ne permettra pas de dire au commanditaire, et pourquoi :

- **L'efficacité du dispositif** : un jour sans feu peut être un jour où les patrouilles ont empêché un départ ; ce n'est pas mesurable.
- **Le jugement du seuil actuel** : il n'est pas public (D02, D15) ; on compare des seuils sans savoir lequel est appliqué.
- **Le nombre de départs de feu en 2026** : la BDIFF s'arrête en 2025 (D05) ; l'été 2026 est une étude de cas.
- **Un seuil exprimé en niveaux de la Météo des forêts** : elle n'a qu'un jour orange croisable avec des feux en 2024-2025 ; le seuil repose sur l'IFM (D04) et Q2, Q3 sont traitées sans parler en niveaux jaune ou orange (D27).
- **La répartition des moyens en pompiers, engins ou casernes** : données non publiques ; on parle en euros (D08).
- **Où, à l'intérieur du massif de Fontainebleau** : grain communal (D07).
- **Pourquoi les feux se concentrent à Fontainebleau** : la fréquentation n'est pas mesurée (D18).
- **La comparaison avec Paris et la petite couronne** : la BSPP est absente des comptes des SDIS.
- **Des tendances sur une longue période** : l'étude porte sur 2020-2025, soit 6 saisons et 209 feux dans le 77 ; une année exceptionnelle pèse lourd.
- **Un danger précis à la commune** : l'IFM est calculé sur des mailles d'environ 25 km (77 mailles pour l'Île-de-France) ; deux communes d'une même maille ont le même indice.
- **L'effet des jours fériés, des vacances, de la surface de forêt ou des dépenses des SDIS** : ces sources sont chargées mais ni nettoyées ni analysées (D27).
