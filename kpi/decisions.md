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
| Q1-1 | Compter tous les feux comme proxy des départs de feu d'origine humaine | Les 98 feux de cause connue sont tous d'origine humaine ; la part des causes remplies va de 5,6 % à 74,2 % selon l'année | Causes humaines connues seulement : l'indicateur suivrait le remplissage de `nature` | [a] = 21,2 feux par an au lieu de 9,8 ; biais de surestimation noté dans la fiche | — |
| Q1-2 | Communes prioritaires : déduites du suivi des feux par année. Une commune est prioritaire si elle a au moins 2 feux dans l'année, au moins 2 années sur 2020-2025. Règle fixée une fois, sur tous les feux et toute l'année | Le total sur six ans peut fausser les conclusions (remarque de l'enseignante) : une seule année forte suffit à classer une commune. La règle garde les communes où les feux reviennent ; une liste fixe empêche de choisir les communes où les feux ont baissé | Le plus petit groupe qui fait la moitié des feux du 77 sur le total des six ans ; au moins 3 années (Fontainebleau et Nemours seulement) ; au moins 1 année (12 communes) ; liste recalculée chaque année | Fontainebleau, Nemours, Le Vaudoué, Arbonne-la-Forêt et Larchant : 127 feux sur 209 (60,8 %) | — |
| Q1-3 | Année civile de la date d'alerte, toute l'année | La prévention dans les communes vaut toute l'année ; 69 feux sur 209 partent hors de la saison de juin à septembre | Saison seule | Une valeur par année civile | D36 |
| Q1-4 | Feux de 1 ha ou plus : lus en contexte et en sous-total de Q1-I1, pas comme garde-fou | Q1 analyse les deux groupes de feux ; ce sont Q2 et Q3 qui jugent le dispositif sur les feux de 1 ha ou plus (D41) ; 7 des 127 feux des communes prioritaires font 1 ha ou plus | Garde-fou Q1-G2 (feux de 1 ha ou plus sur tout le 77, alerte au-delà de 7) | Q1-I1 donné avec deux sous-totaux : 20,0 feux de moins de 1 ha et 1,2 feu de 1 ha ou plus par an | D41 |
| Q1-5 | Bruit = plus forte variation d'une année à la précédente ; seuil d'alerte placé au-delà | Règle du cours : une variation plus petite que le bruit ne se distingue pas du hasard ; calculable sur six années | Écart-type (trop peu d'années pour l'estimer) ; plus bas observé de Q1-S1 (54,5 %), qui reste dans le bruit | Seuils d'alerte : hausse de plus de 23 feux pour Q1-I1, variation de plus de 16 points pour Q1-S1, hausse de plus de 22 feux pour Q1-G1 | — |
| Q1-6 | Groupe de comparaison : les autres communes du 77 (Q1-G1) | Testé sur 2020-2025 : corrélation de 0,95 avec Q1-I1, 82 feux ; il suit la même météo et contient les communes voisines | Communes boisées à 30 % ou plus (0,89, seuil arbitraire) ; Essonne (−0,09) ; 78, 91 et 95 ensemble (−0,06) ; détail dans `03_attribution.md` | Effet lu sur Q1-S1, la part des communes prioritaires dans les feux du 77 | — |
| Q1-7 | Été de juin à septembre lu en contexte | Analyse sur toute l'année avec un zoom sur juin à septembre (D43) ; 80 des 127 feux des communes prioritaires partent l'été (63,0 %) | Indicateur piloté sur l'été seul : la prévention vaut toute l'année (Q1-3) | Colonne « Été » dans la mesure de Q1, pas de seuil d'alerte | D43 |
| Q1-8 | Q1-S4 = part des feux des communes prioritaires partis un jour sans alerte | Dit si l'alerte arrive les jours où les feux partent ; c'est ce que montre la page Streamlit Q1 et ce qui fonde la recommandation de rang 1 | Jours par an avec un IFM d'au moins 21,3, par maille : il dit où le danger est fréquent, pas si l'alerte couvre les feux, et ses valeurs (24,2 à 32,8 jours) sont trop proches pour classer les communes | Q1-S4 = 59,8 % (76 feux sur 127) | D40 |
| Q1-9 | Seuil plancher : Q1-S3 et Q1-S4 ne sont pas lus une année de moins de 10 feux dans les communes prioritaires ; bruit de Q1-S2 non estimable | Un taux sur sept feux varie au hasard (2024 : 7 feux, 100 % pour Q1-S4) ; moins de 10 causes connues en 2022, 2023 et 2024 | Lire toutes les années ; estimer un bruit sur 3 causes connues | Q1-S3 et Q1-S4 non lus en 2024 ; bruit de Q1-S3 = 3,14, seuil d'alerte à 3,2 ; bruit de Q1-S4 = 49,5 points, seuil d'alerte à 50 points | Q3-8 (même règle) |
| Q1-10 | Le jeu d'indicateurs de Q1 suit les 4 cadres de la page Streamlit Q1 : Où (Q1-I1 et Q1-S1), Qui (Q1-S2), Quand (Q1-S3), L'alerte (Q1-S4) | Ce sont les informations qui répondent à Q1, tirées de toute l'analyse de la page | Garder la répartition par cause et la population des communes touchées comme KPI : la répartition reste en contexte ; la population ne change pas d'une année à l'autre et les feux suivent la forêt, pas le nombre d'habitants | Q1-S2 devient une part (78 %) ; Q1-S3 devient le rapport vacances et hors vacances (2,16) ; la population passe en Écarté | — |

---

## Décisions du classement et du ROI (S4, Destiné BEHANZIN)

| N° | Décision | Raison | Option écartée | Ce que ça coûte | Journal |
|---|---|---|---|---|---|
| S4-1 | Q3 reporté après Q1 | Q3 juge un seuil que Q2 doit d'abord choisir ; son bénéfice (moins de jours d'alerte sans feu) reste une hypothèse | Q3 en rang 1 (effort faible) | En 2027, le département garde un seuil qui déclenche 7 jours d'alerte sur 10 sans feu | — |
| S4-2 | Q2 reporté après Q1 | La référence de Q2 n'est pas mesurée dans le dossier ; [b %] et [N] se fixent avec le SDIS | Classer Q2 sur des valeurs non mesurées | Pas de seuil départemental argumenté pour 2027 : 21,3 est gardé par défaut (R4) | — |
| S4-3 | Coût d'un jour de patrouille et coût d'une intervention : à collecter auprès du SDIS 77 | Données internes, non publiques (D02) ; sans elles, le ROI serait fait de nos hypothèses | Approximer avec un autre département (567 € par jour en Corse-du-Sud, 2018) ou avec la presse (1 300 € par intervention, toutes interventions) | Pas de ROI chiffré dans le dossier ; la décision attend ces chiffres | D02 |
| S4-4 | Valeur d'un feu évité : renoncer à la chiffrer | Aucune source publique pour un feu de forêt du 77 | Une valeur supposée, qui déciderait seule du ROI | Le dossier donne une condition (un feu évité doit valoir plus de 26 jours de patrouille environ), pas un résultat | — |
