# Inventaire des sources

| Source | Explorée par | Pertinente pour nos questions ? | Ce que nous avons découvert |
|---|---|---|---|
| Plans de protection des forêts contre les incendies (PPFCI / PDPFCI) : <https://observatoire.foret.gouv.fr/themes/les-plans-de-protection-des-forets-contre-les-incendies-ppfci> · [fiche](fiche-ppfci.md) | Destiné BEHANZIN | À vérifier | Le Plan départemental de protection des forêts contre l'incendie (PDPFCI) est le document stratégique officiel qui organise la prévention et la lutte contre les feux de forêt dans un département. Élaboré sous l'autorité du préfet et encadré par le Code forestier, il définit la politique locale pour 10 ans |
| Interventions SDIS : <https://defis.data.gouv.fr/datasets/53699736a3a729239d204c29> · [fiche](fiche-interventions-sdis.md) | Destiné BEHANZIN | Partiellement | Elle donne les interventions réalisées par les services d'incendie et de secours français, en métropole et dans les DOM |
| Météo des forêts : <https://portail-api.meteofrance.fr/web/fr/api/DonneesPubliquesMeteoForets> · [fiche](fiche-meteo-des-forets.md) | Destiné BEHANZIN | Oui, en bonus | Elle présente le flux de la Météo des forêts, qui indique un niveau de danger de feux de forêt établi à partir des prévisions météo et de l'état de sécheresse de la végétation. L'information est donnée par département pour le lendemain (J+1) et le surlendemain (J+2) |
| Forêts publiques : <https://www.data.gouv.fr/datasets/forets-publiques-diffusion-publique> · [fiche](fiche_Forets_publiques.md) | Audrey MOBOU | À vérifier | C'est la base de données qui recense les différentes forêts publiques du territoire |
| Statistiques nationales des SDIS : <https://www.ressourcesdupompier.com/etudes-statistiques/> · [fiche](fiche_Statistiques_SDIS.md) | Audrey MOBOU | Partiellement | Ce sont les statistiques annuelles de l'activité des SDIS en France |
| BD Forêt V2 : <https://www.data.gouv.fr/datasets/bd-foret-r> · [fiche](fiche-bd-foret-v2.md) | Audrey MOBOU | Oui, en bonus | C'est une base de données de référence des espaces forestiers. Elle contient les informations sur les milieux forestiers de toute la France métropolitaine |
| BDIFF : <https://bdiff.agriculture.gouv.fr/> · [fiche](fiche-bdiff.md) | Sandrine YAO | Oui, prioritaire | BDIFF est une application internet qui centralise toutes les données sur les incendies de forêt en France depuis 2006 et les met à disposition du public et des services de l'État |
| Stratégie nationale de défense des forêts et des surfaces non boisées contre les incendies : <https://observatoire.foret.gouv.fr/themes/la-strategie-francaise-de-lutte-contre-les-feux-de-foret> · [fiche](../analyse/exploration-politique.md) | Sandrine YAO | À vérifier | Les différents moyens de lutte |
| Pyronear : <https://defis.data.gouv.fr/datasets/679123b6ef0f97629ae0d5e1> · [fiche](fiche-pyronear.md) | Sandrine YAO | Non | Des images de départs de feux, pour entraîner des modèles de détection. Le SDIS 77 est partenaire (caméras) |
| Indice Forêt Météo (IFM), Copernicus : <https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1> · [fiche](fiche-ifm-copernicus.md) | Sandrine YAO | Oui, prioritaire | Indice de danger météo calculé chaque jour depuis 1940, sur une grille. C'est la seule source qui couvre le printemps et les années avant 2024 |
| Admin Express : <https://www.data.gouv.fr/datasets/admin-express/> · [fiche](fiche-admin-express.md) | Sandrine YAO | Oui, prioritaire | Référentiel officiel des communes et des départements (codes INSEE, population, contours). Il sert à faire les jointures |
| Comptes des SDIS (OFGL) : <https://www.data.gouv.fr/datasets/comptes-des-sdis-2012-2025> · [fiche](fiche-comptes-sdis-ofgl.md) | Sandrine YAO | Oui, en bonus | Les comptes de chaque SDIS par année (2012-2025). C'est la seule source publique sur les moyens financiers. La BSPP (75, 92, 93, 94) n'y est pas |
| Jours fériés : <https://www.data.gouv.fr/datasets/jours-feries-en-france> · [fiche](fiche-jours-feries.md) | Sandrine YAO | Oui, en bonus | La liste des jours fériés en métropole |
| Vacances scolaires : <https://www.data.gouv.fr/datasets/5aeb1610c751df5402613fae> · [fiche](fiche-vacances-scolaires.md) | Sandrine YAO | Oui, en bonus | Un jour par ligne, avec les vacances par zone. Le 77 est en zone C |
| Arrêtés préfectoraux du 77 : <https://www.seine-et-marne.gouv.fr/Actualites/Incendies-points-de-situation-et-arretes-prefectoraux> · [fiche](fiche-arretes-prefectoraux-77.md) | Sandrine YAO | Oui, en bonus | Des arrêtés en PDF (fermeture de massifs, interdictions). Pas de fichier de données : il faut les relever à la main |
| EFFIS, base des surfaces brûlées : <https://forest-fire.emergency.copernicus.eu/applications/data-and-services> · pas de fiche (journal D06) | Sandrine YAO | Non (inaccessible) | Téléchargement impossible le 20/11/2026 (certificat du serveur expiré). L'historique se demande par un formulaire |

Sources prioritaires : BDIFF, IFM et Admin Express, sur conseil de la prof (journal D26). Les autres sources utiles passent en bonus.

Réponses :

- **Quelles questions de nos analyses n'ont encore aucune source ?** Au 17/11, nous pensions que toutes nos questions avaient une source. La confrontation (`matrice.md`) montre le contraire : Q1, Q2 et Q3 n'ont aucune source « complet ». Trois questions n'ont même aucune source : la marge de l'indice actuel, le seuil appliqué aujourd'hui par le SDIS (pas public) et l'impact des moyens (pas mesurable).
- **Quelle source nous a surpris, et pourquoi ?**
  - Pyronear : il y a trop de modèles, trop d'informations, une volumétrie énorme (environ 1,3 Go d'images), à trier à la main.
  - Statistiques nationales des SDIS, Stratégie nationale, PPFCI / PDPFCI : leur format nous a surpris, ce sont des PDF, des articles, des blogs.
  - BD Forêt V2 : c'est une version améliorée de la BD Forêt V1, elle-même issue d'une autre source.
  - Météo des forêts : le format des archives change d'une saison à l'autre.
- **Quelle source semble utile mais inexploitable dans le temps du projet ?** Pyronear (des images, pas de jointure possible avec les feux) et EFFIS (inaccessible).
