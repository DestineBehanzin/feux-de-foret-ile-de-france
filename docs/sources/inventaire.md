# Inventaire des sources

| Source | Explorée par | Pertinente pour nos questions ? | Ce que nous avons découvert |
|---|---|---|---|
| Plans de protection des forêts contre les incendies (PPFCI / PDPFCI) : <https://observatoire.foret.gouv.fr/themes/les-plans-de-protection-des-forets-contre-les-incendies-ppfci> | Destiné BEHANZIN | Oui, à vérifier | Le PDPFCI est le document stratégique officiel qui organise la prévention et la lutte contre les feux de forêt dans un département, sous l'autorité du préfet et pour 10 ans. Ce n'est pas un fichier de données : le plan de Seine-et-Marne reste à lire |
| Interventions SDIS : <https://defis.data.gouv.fr/datasets/53699736a3a729239d204c29> | Destiné BEHANZIN | Partiellement | Nombre d'interventions des services d'incendie et de secours par département et par an (2008-2024), en métropole et outre-mer. `Feux de végétations` mélange forêts, champs et broussailles |
| Météo des forêts : <https://portail-api.meteofrance.fr/web/fr/api/DonneesPubliquesMeteoForets> et archives <https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets> | Destiné BEHANZIN, Sandrine YAO | Oui | Niveau de danger de feux de forêt établi à partir des prévisions météorologiques et de l'état de sécheresse de la végétation, par département, pour le lendemain (J+1) et le surlendemain (J+2), pendant la saison seulement |
| Forêts publiques : <https://www.data.gouv.fr/datasets/forets-publiques-diffusion-publique> | Audrey MOBOU | À vérifier | Base qui recense les forêts publiques du territoire (Office national des forêts) |
| Statistiques nationales des SDIS : <https://www.ressourcesdupompier.com/etudes-statistiques/> | Audrey MOBOU | Partiellement | Statistiques annuelles de l'activité des SDIS en France, publiées en PDF |
| BD Forêt V2 : <https://www.data.gouv.fr/datasets/bd-foret-r> | Audrey MOBOU, Sandrine YAO | Oui | Base de référence des espaces forestiers de France métropolitaine ; c'est une version améliorée de la BD Forêt V1. Elle donne la surface de forêt par commune |
| BDIFF : <https://bdiff.agriculture.gouv.fr/> | Sandrine YAO | Oui | Application qui centralise les données sur les incendies de forêt en France depuis 2006 et les met à disposition du public et des services de l'État ; une ligne par feu |
| Stratégie nationale de défense des forêts et des surfaces non boisées contre les incendies : <https://observatoire.foret.gouv.fr/themes/la-strategie-francaise-de-lutte-contre-les-feux-de-foret> | Sandrine YAO | À vérifier | Les différents moyens de lutte, décrits à l'échelle nationale |
| Pyronear : <https://defis.data.gouv.fr/datasets/679123b6ef0f97629ae0d5e1> | Sandrine YAO | Non | Images de départs de feux pour entraîner des modèles de détection ; le SDIS 77 est partenaire (caméras) |
| Indice Forêt Météo (IFM), Copernicus : <https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1> | Sandrine YAO | Oui | Indice de danger météorologique quotidien depuis 1940, sur une grille de 0,25° ; seule source qui couvre le printemps et les années avant 2024 |
| Admin Express : <https://www.data.gouv.fr/datasets/admin-express/> | Sandrine YAO | Oui | Référentiel officiel des communes et des départements (codes INSEE, population, géométries) : clé de toutes les jointures |
| Comptes des SDIS (OFGL) : <https://www.data.gouv.fr/datasets/comptes-des-sdis-2012-2025> | Sandrine YAO | Oui | Comptes de chaque SDIS par exercice (2012-2025) : seule source publique sur les moyens financiers ; la BSPP (75, 92, 93, 94) est absente |
| Jours fériés : <https://www.data.gouv.fr/datasets/jours-feries-en-france> | Sandrine YAO | Oui | Liste des jours fériés de métropole (2006-2031 dans le fichier) |
| Vacances scolaires : <https://www.data.gouv.fr/datasets/5aeb1610c751df5402613fae> | Sandrine YAO | Oui | Un jour par ligne, vacances par zone ; le 77 est en zone C |
| Arrêtés préfectoraux du 77 : <https://www.seine-et-marne.gouv.fr/Actualites/Incendies-points-de-situation-et-arretes-prefectoraux> | Sandrine YAO | Oui, à collecter | Arrêtés en PDF (fermetures de massif, interdictions) : seule trace publique de ce qui a été déclenché ; pas de fichier de données, table à relever à la main |
| EFFIS, base des surfaces brûlées : <https://forest-fire.emergency.copernicus.eu/applications/data-and-services> | Sandrine YAO | Non (inaccessible) | Téléchargement impossible le 20/11/2026 (certificat du serveur expiré) ; l'historique passe par un formulaire de demande (journal D06) |

Réponses :
- Toutes nos questions ont des sources disponibles.

- Les sources qui nous ont surpris:
    Pyronear: il y a trop de modèles, trop d'informations, volumétrie énorme et a déterminer manuellement.
    Statistique Nationale des SDIS, Stratégie nationale de défense des forêts et des surfaces non boisées contre les incendies, Plans de Protection des Forêts Contre les Incendies (PPFCI/PDPFCI): Le format de ces nous ont surpris, elles sont sous format PDF, articles, blog.
    BD Foret V2: c'est une version améliorée de BDV1 elle meme issue d'une autre source de données.

- Les sources qui semblent utiles mais inexploitables dans le temps du projet:
Pyronear
