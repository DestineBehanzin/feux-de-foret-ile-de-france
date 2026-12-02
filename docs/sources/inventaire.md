# Inventaire des sources

> Projet : feux de forêt en Île-de-France (commande du SDIS 77, saison 2027)
> Tenu par le responsable sources (Destiné BEHANZIN). Première version le 17/11/2026 (9 sources explorées), mise à jour le 02/12/2026 avec les sources explorées ensuite et les fiches correspondantes.
> Une fiche par source dans `docs/sources/` ; quand deux membres ont exploré la même source, la mise en commun garde la fiche la plus complète.

| Source | Explorée par | Pertinente pour nos questions ? | Ce que nous avons découvert |
|---|---|---|---|
| Plans de protection des forêts contre les incendies (PPFCI / PDPFCI) : <https://observatoire.foret.gouv.fr/themes/les-plans-de-protection-des-forets-contre-les-incendies-ppfci> · fiche `fiche-ppfci.md` | Destiné BEHANZIN | Oui, à vérifier | Le PDPFCI est le document stratégique officiel qui organise la prévention et la lutte contre les feux de forêt dans un département, sous l'autorité du préfet et pour 10 ans. Ce n'est pas un fichier de données : le plan de Seine-et-Marne reste à lire |
| Interventions SDIS : <https://defis.data.gouv.fr/datasets/53699736a3a729239d204c29> · fiche `fiche-interventions-sdis.md` | Destiné BEHANZIN | Partiellement | Nombre d'interventions des services d'incendie et de secours par département et par an (2008-2024), en métropole et outre-mer. `Feux de végétations` mélange forêts, champs et broussailles |
| Météo des forêts : <https://portail-api.meteofrance.fr/web/fr/api/DonneesPubliquesMeteoForets> et archives <https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets> · fiche `fiche-meteo-des-forets.md` | Destiné BEHANZIN, Sandrine YAO | Oui | Niveau de danger de feux de forêt établi à partir des prévisions météorologiques et de l'état de sécheresse de la végétation, par département, pour le lendemain (J+1) et le surlendemain (J+2), pendant la saison seulement |
| Forêts publiques : <https://www.data.gouv.fr/datasets/forets-publiques-diffusion-publique> · fiche `fiche-forets-publiques.md` | Audrey MOBOU | À vérifier | Base qui recense les forêts publiques du territoire (Office national des forêts) |
| Statistiques nationales des SDIS : <https://www.ressourcesdupompier.com/etudes-statistiques/> · fiche `fiche-statistiques-sdis.md` | Audrey MOBOU | Partiellement | Statistiques annuelles de l'activité des SDIS en France, publiées en PDF |
| BD Forêt V2 : <https://www.data.gouv.fr/datasets/bd-foret-r> · fiche `fiche-bd-foret-v2.md` | Audrey MOBOU, Sandrine YAO | Oui | Base de référence des espaces forestiers de France métropolitaine ; c'est une version améliorée de la BD Forêt V1. Elle donne la surface de forêt par commune |
| BDIFF : <https://bdiff.agriculture.gouv.fr/> · fiche `fiche-bdiff.md` | Sandrine YAO | Oui | Application qui centralise les données sur les incendies de forêt en France depuis 2006 et les met à disposition du public et des services de l'État ; une ligne par feu |
| Stratégie nationale de défense des forêts et des surfaces non boisées contre les incendies : <https://observatoire.foret.gouv.fr/themes/la-strategie-francaise-de-lutte-contre-les-feux-de-foret> · fiche `fiche-strategie-nationale.md` | Sandrine YAO | À vérifier | Les différents moyens de lutte, décrits à l'échelle nationale |
| Pyronear : <https://defis.data.gouv.fr/datasets/679123b6ef0f97629ae0d5e1> · fiche `fiche-pyronear.md` | Sandrine YAO | Non | Images de départs de feux pour entraîner des modèles de détection ; le SDIS 77 est partenaire (caméras) |
| Indice Forêt Météo (IFM), Copernicus : <https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1> · fiche `fiche-ifm-copernicus.md` | Sandrine YAO | Oui | Indice de danger météorologique quotidien depuis 1940, sur une grille de 0,25° ; seule source qui couvre le printemps et les années avant 2024 |
| Admin Express : <https://www.data.gouv.fr/datasets/admin-express/> · fiche `fiche-admin-express.md` | Sandrine YAO | Oui | Référentiel officiel des communes et des départements (codes INSEE, population, géométries) : clé de toutes les jointures |
| Comptes des SDIS (OFGL) : <https://www.data.gouv.fr/datasets/comptes-des-sdis-2012-2025> · fiche `fiche-comptes-sdis-ofgl.md` | Sandrine YAO | Oui | Comptes de chaque SDIS par exercice (2012-2025) : seule source publique sur les moyens financiers ; la BSPP (75, 92, 93, 94) est absente |
| Jours fériés : <https://www.data.gouv.fr/datasets/jours-feries-en-france> · fiche `fiche-jours-feries.md` | Sandrine YAO | Oui | Liste des jours fériés de métropole (2006-2031 dans le fichier) |
| Vacances scolaires : <https://www.data.gouv.fr/datasets/5aeb1610c751df5402613fae> · fiche `fiche-vacances-scolaires.md` | Sandrine YAO | Oui | Un jour par ligne, vacances par zone ; le 77 est en zone C |
| Arrêtés préfectoraux du 77 : <https://www.seine-et-marne.gouv.fr/Actualites/Incendies-points-de-situation-et-arretes-prefectoraux> · fiche `fiche-arretes-prefectoraux-77.md` | Sandrine YAO | Oui, à collecter | Arrêtés en PDF (fermetures de massif, interdictions) : seule trace publique de ce qui a été déclenché ; pas de fichier de données, table à relever à la main |
| EFFIS, base des surfaces brûlées : <https://forest-fire.emergency.copernicus.eu/applications/data-and-services> · fiche `fiche-effis.md` | Sandrine YAO | Non (inaccessible) | Téléchargement impossible le 20/11/2026 (certificat du serveur expiré) ; l'historique passe par un formulaire de demande (journal D06) |

Réponses :

- **Quelles questions de nos analyses n'ont encore aucune source ?** Le 17/11, nous pensions que toutes nos questions avaient une source. La confrontation (exercice 3, `docs/sources/matrice.md`) montre le contraire : seules les questions de découverte (niveaux de l'indice disponibles, où trouver les données) ont une source « complet », la Météo des forêts ; les autres n'ont que des sources partielles, et trois n'ont aucune source, même partielle : la marge de l'indice actuel (Destiné, Q4), le seuil actuellement appliqué par le SDIS (Audrey, Q3), qui n'est pas public, et l'impact des moyens utilisés (Audrey, Q1), qui n'est pas mesurable.

- **Quelle source nous a surpris, et pourquoi ?**
  - Pyronear : beaucoup de modèles et d'informations, une volumétrie énorme (environ 1,3 Go d'images), à trier à la main.
  - Statistiques nationales des SDIS, Stratégie nationale, PPFCI / PDPFCI : leur format nous a surpris : PDF, articles, pages de blog, pas de fichier de données.
  - BD Forêt V2 : c'est une version améliorée de la BD Forêt V1, elle-même issue d'une autre source.
  - Météo des forêts : le format des archives change d'une saison à l'autre (séparateur `;` et code département sur 2 caractères en 2026).

- **Quelle source semble utile mais inexploitable dans le temps du projet ?** Pyronear (images, pas de jointure possible avec les feux) et EFFIS (inaccessible).
