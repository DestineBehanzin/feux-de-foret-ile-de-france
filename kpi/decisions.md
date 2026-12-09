# Décisions de mesure des indicateurs

Ce fichier garde les choix faits pour mesurer les indicateurs, avec leur raison, l'option écartée et leur effet sur les chiffres. Ces choix sont fixés avant de lire les résultats : les changer après coup reviendrait à choisir la mesure qui arrange.

Les décisions du projet (sources, pipeline, période) sont dans le journal des décisions ; une ligne ici renvoie au journal quand la décision y figure. Chaque membre ajoute les décisions de sa question dans sa section.

---

## Décisions de Q3 (Sandrine YAO)

| N° | Décision | Raison | Option écartée | Effet sur les indicateurs | Journal |
|---|---|---|---|---|---|
| Q3-1 | Mesurer le danger avec l'IFM de Copernicus, pas avec la Météo des forêts | L'IFM couvre six saisons (235 jours d'alerte) ; la Météo des forêts n'en couvre que deux (22 jours), trop peu pour estimer une référence et un bruit | Météo des forêts (niveaux jaune et orange) | [a %] passe de 73 % (Météo des forêts 2025) à 70,2 % (IFM 2020-2025) | D04, D26, D27 |
| Q3-2 | Seuil de déclenchement N = 21,3, début de la classe « élevé » de l'EFFIS | Seuil européen publié, fixé avant de regarder nos données ; le seuil du SDIS 77 n'est pas public | Chercher le seuil qui donne le meilleur I1 sur nos données (sur-ajustement) ; c'est à Q2 de comparer les seuils | Définit les jours d'alerte, donc I1 et S1 | À inscrire (après D39) |
| Q3-3 | IFM du département = maximum des mailles qui couvrent ses communes | Le dispositif se déclenche dès qu'une zone du département est en danger | Moyenne des mailles (`ifm_moyen`) | Plus de jours d'alerte qu'avec la moyenne : I1 tend à être surestimé (biais noté dans la fiche) | D39 (proposée) |
| Q3-4 | Danger faible = IFM du département < 11,2 (classes « très faible » et « faible ») | Bornes de l'EFFIS ; équivaut au niveau vert de la Météo des forêts utilisé dans l'hypothèse | Seuil propre au projet | Définit G1 | — |
| Q3-5 | Mesurer sur la saison, du 1er juin au 30 septembre | La période du dispositif renforcé ; 140 des 209 feux du 77 (67 %) ; on compare saison contre saison pour neutraliser la saisonnalité | Année entière (retenue par Q2, qui étudie la couverture des feux) | Une valeur par saison ; 732 jours de saison sur 2020-2025 | — |
| Q3-6 | Période 2020-2025 | Décision du groupe | 2016-2025, 2006-2025 | Six saisons d'historique pour la référence et le bruit | D36 |
| Q3-7 | Un feu compte le jour de sa date de première alerte | Règle fixe, écrite à l'avance : empêche de déplacer un feu d'un jour à l'autre | Date d'extinction | Un feu de plusieurs jours ne compte que le premier jour (biais noté dans la fiche) | — |
| Q3-8 | Seuil plancher : une saison n'est pas lue sous 10 jours d'alerte (I1) ou 10 feux (G1) | Un taux sur trois ou quatre cas varie par hasard | Lire toutes les saisons | Non lus : 2024 pour I1 ; 2021 et 2024 pour G1 | — |
| Q3-9 | Bruit = plus forte variation entre deux saisons lisibles successives ; seuil d'alerte = bruit arrondi au point supérieur | Règle simple, calculable sur six saisons | Écart-type (trop peu de saisons pour l'estimer) | Seuil d'alerte : 32 points pour I1, 15 points pour G1 | — |
| Q3-10 | Témoin pour l'attribution : l'Essonne (91) | Voisine, même météo, couverte par la BDIFF, hors de l'action du SDIS 77 ; plus de feux que les Yvelines (78) et le Val-d'Oise (95) | 78, 95 (trop peu de feux) ; 75, 92, 93, 94 (absents de la BDIFF) | Contrôle l'effet de la météo sur les jours d'alerte ; ne sert pas de témoin pour I1 (trop peu de feux dans le 91) | — |

---

## Décisions de Q1 (Destiné BEHANZIN)

| N° | Décision | Raison | Option écartée | Effet sur les indicateurs | Journal |
|---|---|---|---|---|---|
| Q1-1 | Compter tous les feux comme proxy des départs de feu d'origine humaine | Les 98 feux de cause connue sont tous d'origine humaine ; la part des causes remplies va de 5,6 % à 74,2 % selon l'année | Causes humaines connues seulement : l'indicateur suivrait le remplissage de `nature` | [a] = 18,7 feux par an au lieu de 8,3 ; biais de surestimation noté dans la fiche | — |
| Q1-2 | Communes prioritaires : le plus petit groupe de communes qui fait au moins la moitié des feux du 77, fixé une fois sur 2020-2025 | Critère Spécifique de l'objectif ; une liste fixe empêche de choisir les communes où les feux ont baissé | Les trois quarts des feux (15 communes) ; liste recalculée chaque année | Fontainebleau et Nemours, 112 feux sur 209 (53,6 %) | — |
| Q1-3 | Année civile de la date d'alerte, toute l'année | La prévention dans les communes vaut toute l'année ; 69 feux sur 209 partent hors de la saison de juin à septembre | Saison seule | Une valeur par année civile | D36 |
| Q1-4 | Garde-fou Q1-G2 : feux de 1 ha ou plus sur tout le 77 ; alerte au-delà de 7 dans l'année | Le dispositif se juge sur les feux de 1 ha ou plus ; 7 est le plus haut observé sur 2020-2025 (2020) | Feux de 1 ha ou plus dans les seules communes prioritaires (6 en six ans) ; lecture sur 2027-2029, au-delà de la date de l'objectif | Lisible dès 2027 ; il repère une dégradation, il ne prouve pas un progrès | D41 |
| Q1-5 | Bruit = plus forte variation d'une année à la précédente ; seuil d'alerte de Q1-S1 = plus bas observé | Règle simple, calculable sur six années | Écart-type (trop peu d'années pour l'estimer) | Seuils d'alerte : 22 feux pour Q1-I1, 49 % pour Q1-S1 | — |
