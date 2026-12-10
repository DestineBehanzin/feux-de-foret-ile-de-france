# Fiche d'identité – Ordre départemental d'opérations feux de forêts et d'espaces naturels (Ain, édition 2023)

> Fiche rédigée le 09/12/2026. Les valeurs ont été vérifiées dans le document ; sinon, la rubrique indique « non vérifiée » et la raison. Questions numérotées comme dans la spécification (section 2).

| Rubrique | Valeur |
|:---|:---|
| Propriétaire et système | Préfecture de l'Ain : l'ordre « est arrêté annuellement par madame la préfète de l'Ain » (section 1.1). Il s'applique au SDIS de l'Ain et à tous les services de prévention et de lutte |
| Mode d'accès (export, API, téléchargement) et format | Téléchargement direct, sans compte : <https://www.ain.gouv.fr/contenu/telechargement/22737/157407/file/OD%20Feu%20de%20for%C3%AAts.pdf>. Document **PDF**, pas de fichier de données |
| Grain (une ligne = ?) | Sans objet : c'est un texte, pas une table |
| Emprise géographique | Département de l'Ain (01). **Pas la Seine-et-Marne** : l'ordre départemental du SDIS 77 n'a pas été trouvé (recherche du 09/12/2026) |
| Période réellement couverte par les données | Édition 2023. « Les dispositions du présent ordre sont applicables de façon permanente et tout au long de l'année » (section 1.1) ; les patrouilles décrites portent sur « la saison 2023 » (section 8.1.1) |
| Date de dernière mise à jour affichée sur la fiche | « Édition 2023 » (page de titre) ; fichier PDF modifié le 15/06/2023 |
| Fréquence de mise à jour | Annuelle : l'ordre « est arrêté annuellement » (section 1.1) |
| Volumétrie | 28 pages |
| Clés disponibles (sur quoi pourra-t-on joindre ?) | Aucune : pas de table. Le texte donne des seuils de surface de feu (1, 5 et 10 ha) et la règle de déclenchement des dispositifs préventifs |
| Données personnelles | Non vérifiée en détail : aucun nom de personne trouvé dans le texte ; seules les coordonnées de la préfecture figurent |
| Licence | Non vérifiée : document administratif public, licence de réutilisation non indiquée |
| Questions de votre analyse auxquelles elle pourrait répondre | **Q1, Q2, Q3** : quels feux le dispositif renforcé doit empêcher, et comment ce dispositif se déclenche |

## Ce que le document dit

- **Feux de 1 ha ou plus** : « Tous les feux d'au moins 1 hectare font l'objet d'une remontée d'information à la préfecture et d'une inscription sur le bulletin de renseignements quotidien » (section 10.1).
- **BDIFF** : « Le SDIS doit renseigner la base de données nationale (BDIFF) de tous les feux de forêts de plus d'1 hectare » (section 10.4).
- **Feux plus grands** : au-delà de 5 ha, le CODIS rend compte au COZ ; à partir de 10 ha, un événement SYNERGI est créé (section 10.2).
- **Déclenchement des dispositifs préventifs** : « Pendant la saison feux de forêts, une évaluation du niveau de risque est faite la veille pour le lendemain par le SDIS », « au regard des indices de Météo-France, de l'expertise du terrain partagée avec l'ONF et de la pression incendiaire » (section 8.1) ; patrouilles ONF « les jours à risques » (section 8.1.1).
- **Doctrine** : « l'attaque rapide des feux naissants rendue possible par une mobilisation préventive des moyens » (section 3.3).

## Conclusion

- Source **documentaire**, non chargée dans le pipeline : elle sert à justifier la séparation des feux de moins de 1 ha et de 1 ha ou plus (journal D41).
- Le dispositif préventif se déclenche la veille, selon le niveau de risque : la surface d'un feu ne le déclenche pas, elle dit si le feu a été contenu.
- Limite : c'est le texte d'un autre département. Celui du 77 reste à trouver.
- Notre BDIFF du 77 contient des feux de moins de 1 ha (194 sur 209 en 2020-2025), alors que l'obligation de saisie citée ici ne porte que sur les feux de plus de 1 ha : la saisie des petits feux peut ne pas être complète.
