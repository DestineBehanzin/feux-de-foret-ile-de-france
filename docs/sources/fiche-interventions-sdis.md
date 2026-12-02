# Fiche d'identité – Interventions réalisées par les services d'incendie et de secours

> Fiche de Destiné BEHANZIN. Valeurs vérifiées sur la page data.gouv.fr du jeu de données et dans le fichier `interventions2024.csv`. Une rubrique non vérifiée l'indique, avec la raison.

| Rubrique | Valeur |
|:---|:---|
| Propriétaire et système | Ministère de l'Intérieur, Direction générale de la sécurité civile et de la gestion des crises (DGSCGC) : collecte annuelle auprès des services d'incendie et de secours |
| Mode d'accès (export, API, téléchargement) et format | Téléchargement direct sur <https://www.data.gouv.fr/datasets/53699736a3a729239d204c29> : **un fichier CSV par année** (séparateur `;`, encodage Windows-1252). Aussi lisible par l'API tabulaire de data.gouv.fr (bêta) |
| Grain (une ligne = ?) | **Une ligne = un service d'incendie et de secours (un département) × une année** ; colonnes de comptage par type d'intervention (`Feux de végétations`, `Incendies`, `Secours à personne`, `Total interventions`…) |
| Emprise géographique | France entière, par département ; Paris et la petite couronne (75, 92, 93, 94) sont défendus par la BSPP |
| Période réellement couverte par les données | **2008 → 2024** : un fichier par année sur la page data.gouv.fr |
| Date de dernière mise à jour affichée sur la fiche | 02/07/2026 |
| Fréquence de mise à jour | Annuelle |
| Volumétrie | Fichier 2024 : **99 lignes, 71 colonnes**, environ 30 Ko. Seine-et-Marne 2024 : 225 `Feux de végétations`, 106 665 `Total interventions` |
| Clés disponibles (sur quoi pourra-t-on joindre ?) | `Numéro` (code du département), `Département`, `Année` |
| Données personnelles | Aucune : comptages agrégés par département et par année |
| Licence | Licence Ouverte (`fr-lo`) |
| Questions de votre analyse auxquelles elle pourrait répondre | Q1 (activité du SDIS 77, donnée indirecte sur les moyens), Q2 (comparaison entre départements, au grain du département seulement) |

## Conclusion

- `Feux de végétations` mélange forêts, champs et broussailles : ce n'est pas une mesure des feux de forêt.
- Le grain (département × année) est trop large pour dire où, à l'intérieur du 77, les moyens sont concentrés.
- Les chiffres contiennent un séparateur de milliers non standard (`1 189`) à nettoyer avant tout calcul.
