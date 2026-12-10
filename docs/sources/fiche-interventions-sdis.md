# Fiche d'identité – Interventions des SDIS

| Rubrique | Valeur |
|:---|:---|
| Propriétaire et système | Ministère de l'Intérieur (DGSCGC) |
| Mode d'accès (export, API, téléchargement) et format | Téléchargement sur data.gouv.fr : un fichier CSV par année (séparateur `;`, encodage Windows-1252). Aussi lisible par l'API tabulaire de data.gouv.fr (bêta) |
| Grain (une ligne = ?) | Une ligne = un département et une année |
| Emprise géographique | France, par département. Paris et la petite couronne (75, 92, 93, 94) sont couverts par la BSPP |
| Période réellement couverte par les données | 2008-2024 (un fichier par année) |
| Date de dernière mise à jour affichée sur la fiche | 2 juillet 2026 |
| Fréquence de mise à jour | Annuelle |
| Volumétrie | Fichier 2024 : 99 lignes, 71 colonnes (environ 30 Ko) |
| Clés disponibles (sur quoi pourra-t-on joindre ?) | `Numéro` (code du département), `Département`, `Année` |
| Données personnelles | Aucune : ce sont des comptages par département |
| Licence | Licence Ouverte |
| Questions de votre analyse auxquelles elle pourrait répondre | Q1 et Q2, mais seulement au niveau du département |

## Conclusion

- `Feux de végétations` mélange forêts, champs et broussailles : ce n'est pas un nombre de feux de forêt.
- Seine-et-Marne en 2024 : 225 feux de végétations, sur 106 665 interventions au total.
- Une ligne par département : on ne voit pas ce qui se passe à l'intérieur du 77.
- Les nombres utilisent un espace pour les milliers (`1 189`) : à nettoyer avant de calculer.
