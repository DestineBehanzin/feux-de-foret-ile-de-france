# Fiche d'identité – Indice Forêt Météo (IFM) – Fire danger indices historical data (Copernicus)

> Fiche rédigée le 20/11/2026, mise à jour le 08/12/2026 après le téléchargement (scripts `scripts/ifm/`). Les valeurs ont été vérifiées dans le fichier ou dans sa documentation ; sinon, la rubrique indique « non vérifiée » et la raison. Questions numérotées comme dans la spécification du groupe (Q1 : où concentrer les moyens · Q2 : quel seuil de la Météo des forêts · Q3 : le seuil actuel convient-il · Q4 : comment se situe le 77).

| Rubrique | Valeur |
|:---|:---|
| Propriétaire et système | Copernicus Emergency Management Service (CEMS), opéré par l'ECMWF ; jeu `cems-fire-historical-v1` sur l'Early Warning Data Store (EWDS) |
| Mode d'accès (export, API, téléchargement) et format | Téléchargement depuis <https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1>, formats **NetCDF** ou **GRIB2**. **Compte gratuit EWDS obligatoire**, avec acceptation de la licence du jeu (onglet Download) et une **clé d'API personnelle** (fichier `.env`, jamais commité). Accès retenu : API avec la librairie `cdsapi` (`scripts/ifm/telecharger_ifm.py`), une année par fichier **NetCDF**, parfois livré dans une archive zip sous l'extension `.nc` ; conversion en CSV par `scripts/ifm/convertir_ifm.py` (voir [jeux produits par script](fiche-jeux-produits-par-script.md)) |
| Grain (une ligne = ?) | **Une valeur = une maille de la grille × un jour** (produit « Reanalysis », grille de 0,25°) |
| Emprise géographique | Monde ; extraction : Île-de-France avec une marge d'une maille, latitudes 48,0 à 49,5 et longitudes 1,25 à 3,75 |
| Période réellement couverte par les données | Depuis 1940 jusqu'à aujourd'hui, quotidien (selon la description du jeu de données). Extraction : au moins **du 01/01/2020 au 31/12/2025**, la période d'étude (journal D36 ; règle Q21), sans jour manquant (règle Q18) |
| Date de dernière mise à jour affichée sur la fiche | Non vérifiée : non relevée sur la page |
| Fréquence de mise à jour | Quotidienne, avec quelques jours de décalage (selon la documentation du catalogue) |
| Volumétrie | 15 variables proposées ; une seule téléchargée : `fire_weather_index`. Extraction : **77 mailles** par jour (7 latitudes × 11 longitudes ; règle Q19), soit 168 784 valeurs sur les 2 192 jours de 2020-2025 ; 34 mailles contiennent le centre d'au moins une commune d'Île-de-France, dont 17 pour le 77 |
| Clés disponibles (sur quoi pourra-t-on joindre ?) | Temps et coordonnées (latitude, longitude) : jointure avec la BDIFF par **date** et par **maille contenant la commune** ; avec la Météo des forêts par date et département |
| Données personnelles | Aucune (données météorologiques sur grille) |
| Licence | CC-BY (selon la page du jeu de données). Citation demandée : *Copernicus Climate Change Service, Climate Data Store, (2019): Fire danger indices historical data from the Copernicus Emergency Management Service* |
| Questions de votre analyse auxquelles elle pourrait répondre | **Q2** (chercher un seuil d'IFM sur les feux 2020-2025), **Q3** (danger météo des feux de printemps, hors saison de la Météo des forêts) |

## Conclusion

Source **retenue, indispensable pour Q2** : la Météo des forêts n'a eu qu'un seul jour orange dans le 77 en 2024-2025, et la BDIFF n'a pas 2026. L'IFM permet de travailler sur toute la période 2020-2025 (journal D36), hiver et printemps compris.
- Variables utiles : `Fire weather index` ; en option `Fine fuel moisture code`.
- Vérifié au téléchargement : un compte et une clé d'API sont nécessaires ; la variable demandée est `fire_weather_index` ; produit « Reanalysis », version `4_1`, grille 0,25°. Les années récentes peuvent n'exister qu'en version « intermediate » : le script la demande si la version « consolidated » est refusée.
- Contrôles à chaque chargement : une seule valeur par jour et par maille (Q17), aucun jour manquant (Q18), toutes les mailles chaque jour (Q19), indice renseigné et positif (Q20), période de la BDIFF couverte (Q21).
- Limite : maille d'environ 28 km × 18 km en Île-de-France, 17 mailles pour le 77 ; une maille mélange forêts, champs et villes.
