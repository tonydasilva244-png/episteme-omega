# Décomposition du gain et précision de P3

## Calculs de planification · Aucune donnée P3

### 1 · Décomposition vérifiable du verdict pratique

Pour une politique j sur les mêmes N dossiers, noter Fⱼ la fraction de préparations fausses, Rⱼ celle des reports, Jⱼ celle des préparations justes et Cⱼ celle des changements facturés. Fⱼ + Rⱼ + Jⱼ = 1. Un changement peut aussi être une préparation fausse. Le compter dans Cⱼ et dans Fⱼ est voulu. Le coût fictif du report vaut r et celui du changement c. Les indices s et p signifient symétrique et préférence conditionnelle.

**Perte Lⱼ = Fⱼ + r Rⱼ + c Cⱼ.**

**Gain G = Lₛ − Lₚ = (Fₛ − Fₚ) + r(Rₛ − Rₚ) + c(Cₛ − Cₚ).**

La formule proposée par Astra est exacte. En remplaçant Fⱼ par 1 − Rⱼ − Jⱼ, on obtient une seconde écriture qui inclut explicitement les reports.

**G = (Jₚ − Jₛ) + (1 − r)(Rₚ − Rₛ) + c(Cₛ − Cₚ).**

Le signe positif du terme de report dans cette seconde identité se comprend à nombre de préparations justes constant. Remplacer une erreur par un report économise 1 − r. Remplacer une préparation juste par un report coûte r, puisque J diminue simultanément. Un changement monétaire ou une perte de communication n’entre dans aucune de ces sommes.

Pour rapprocher les verdicts, appeler ΔA le gain brut d’exactitude interne au coût nul et D = Cₛ − Cₚ la fréquence nette des changements évités. Définir H = (Jₚ − Jₛ) − ΔA, écart entre le gain d’exactitude des actions et celui des candidats internes. Alors, pour r = 0,25 et c = 0,10,

**G = ΔA + 0,10 D + H + 0,75(Rₚ − Rₛ).**

L’égalité courte d’Astra est donc justifiée lorsque H et la différence des reports sont nuls. Vérifier les égalités sur chaque dossier avant agrégation, car deux écarts contraires peuvent se masquer. Même population, même ordre de départage, même information, même admissibilité, une action initiale effectivement engagée sur S0 à chaque divergence et correspondance des candidats avec les actions suffisent dans le contraste proposé. Dans un problème à plusieurs classes, les deux choix concurrents peuvent être faux simultanément. Ce cas donne zéro au terme d’exactitude et peut encore compter comme changement évité.

Si seulement dix changements sont économisés sur 168 courbes et que les deux règles ont cinq victoires chacune, ΔA = 0 et G = 1/168 = 0,00595238. Si une perte en exactitude équivaut à une réponse juste de moins sur tout le lot, les mêmes dix changements évités suffisent tout juste à l’annuler. Sous les hypothèses de l’identité courte et à D positif, le point de rentabilité comptable est c* = −ΔA/D. Publier cette valeur à décisions fixées. Si le coût modifie les choix, ne pas extrapoler cette droite à d’autres politiques. Pour D nul, aucun seuil fini de changement ne modifie la comparaison à choix fixés.

### 2 · Droit de reporter et statut des masses

Le dossier à 0,49 pour S0 et 0,51 pour son alternative est à la frontière incluse. Pour éviter qu’un calcul binaire approximatif ne l’exclue, définir les comparaisons de scores sur la représentation décimale canonique, sans arrondir les affichages ni élargir la marge. Sous probabilités conditionnelles correctes et pour une préparation déjà engagée sur S0, les pertes attendues sont les suivantes.

| Choix | Changement gratuit | Changement à 0,10 |
|---|---:|---:|
| Préparer S0 | 0,51 | 0,51 |
| Préparer l’autre classe | 0,49 | 0,59 |
| Reporter si autorisé | 0,25 | 0,25 |

Ces calculs d’Astra sont corrects. Si l’autre classe est vraie, la protection de S0 coûte effectivement 1 contre 0,10, soit 0,90 de dommage. La perte réalisée peut avoir le signe opposé à l’économie attendue.

**Généralisation à toute la zone.** Si le maximum normalisé M possède au moins un concurrent à distance au plus 0,02, 2M − 0,02 ≤ 1, donc M ≤ 0,51. Le seuil 0,60 interdit de publier le candidat dans tous ces cas. Si les masses sont de véritables probabilités conditionnelles, le risque de toute préparation est au moins 1 − M ≥ 0,49, avant même le coût de changement. À 0,25, le report libre est alors strictement préférable partout dans la zone. À 0,50, cette dominance stricte disparaît près de la frontière. Les valeurs 0,10 et 0,50 restent des analyses de sensibilité.

Pour une affirmation dont la probabilité d’être juste vaut p, la perte prévue est 1 − p. L’indifférence avec un refus à 0,25 survient à p = 0,75, même avec plus de deux classes si l’erreur coûte uniformément 1. Pour deux préparations sans report, préférer le changement lorsque p(alternative) − p(S0) > c. À c = 0,10, aucune avance limitée à 0,02 ne suffit. Ce résultat économique est en partie imposé par les constantes. Les masses historiques d’APORIA sont des scores normalisés. Ces calculs conditionnels ne les transforment pas en probabilités fiables.

### 3 · Ce que l’on peut borner sans données

Le transfert comprend 168 courbes, organisées en 84 paires, 14 paires par graine et 12 par famille, soit deux par cellule graine × famille. La base a les mêmes effectifs. Les comparaisons de méthodes sont appariées sur chaque courbe. L’appariement de construction entre deux courbes est un deuxième niveau de dépendance.

Soient m le nombre de candidats internes différents, u et v les nombres de victoires de la préférence et du témoin. Alors ΔA = (u − v)/168 et |ΔA| ≤ (u + v)/168 ≤ m/168. Deux candidats différents peuvent être simultanément faux. Huit divergences permettent au plus 4,76 points. Il faut neuf gains nets pour atteindre au moins cinq points, soit 5,36 points sur cette grille. Neuf divergences ne suffisent donc pas nécessairement. Ce décompte ne donne aucun niveau de signification.

**Autre borne, en espérance.** Si les scores correspondent aux probabilités conditionnelles de la vérité sachant toutes les informations utilisées pour choisir, y compris le statut S0 et les appuis, le gain moyen attendu entre deux candidats de la zone est au plus 0,02 en valeur absolue sur chaque divergence. Pour une fréquence q de divergences, |E(ΔA)| ≤ 0,02 q. À q = 0,20, cela représente 0,004, soit 0,4 point. Sous les mêmes conditions avec une économie de changement par divergence, le gain pratique attendu est compris entre 0,08 q et 0,12 q. À q = 0,20, l’intervalle est de 0,016 à 0,024 unité. Ce résultat illustre l’effet du barème. Il ne valide pas une capacité de raisonnement.

### 4 · Puissance sous hypothèses explicites

**La puissance réelle de la procédure hiérarchique n’est pas identifiable avec le seul plan.** Les taux d’admissibilité, de divergence, de double erreur et la covariance sont inconnus. Le droit au succès dépend aussi des marges de sécurité. Les calculs suivants servent de repères exacts sous une autre loi, sans générer aucun cas.

Deux scénarios isolent la dépendance. Pour n = 84, chaque paire donne deux contrastes identiques et les paires sont indépendantes. Pour n = 168, les deux membres et les autres courbes sont indépendants. Les six graines n’introduisent aucun effet commun dans ces deux illustrations. Ce ne sont ni des bornes universelles ni deux façons autorisées de compter les vraies données. Des jumeaux complémentaires peuvent annuler leurs contrastes et les graines peuvent corréler des paires entières.

Chaque unité indépendante a une probabilité q de divergence. Dans ce modèle simplifié, une divergence signifie qu’exactement une méthode a raison, que les reports restent identiques et qu’un changement est économisé. Les unités ont la même loi. Soit p la probabilité conditionnelle que la préférence gagne. L’effet moyen en A vaut δ = q(2p − 1). En B il vaut δ + 0,10q. À effet nul, p₀ = 0,50 en A et 0,45 en B. La valeur de 0,45 cesse d’être applicable si deux classes sont fausses, si les reports diffèrent ou si une divergence n’économise pas un changement.

Le nombre M des divergences suit une loi binomiale de paramètres n et q. Pour chaque valeur m de M, le nombre de victoires suit une loi binomiale de paramètres m et p. On cherche le plus petit entier k tel que la probabilité d’au moins k victoires sous p₀ soit au plus 0,0125. À défaut, prendre m + 1. Cela réserve 1,25 % à la direction favorable pour un intervalle bilatéral de 97,5 %. Le calcul additionne, pour chaque m de 0 à n, la probabilité de M = m multipliée par la probabilité d’au moins k victoires sous p. Les sommes sont faites sur entiers avant conversion finale. Aucune simulation.

| Divergences q | Effet A | Effet B par cas | A · 84 unités | A · 168 unités | B · 84 unités | B · 168 unités |
|---|---:|---:|---:|---:|---:|---:|
| 5 % | +5 points | +0,055 | 12,72 % | 73,98 % | 24,34 % | 84,95 % |
| 10 % | +5 points | +0,060 | 11,94 % | 34,63 % | 19,08 % | 50,84 % |
| 20 % | +5 points | +0,070 | 7,12 % | 17,19 % | 14,75 % | 35,62 % |
| 20 % | 0 point | +0,020 | 0,67 % | 0,84 % | 1,94 % | 3,43 % |
| 20 % | +0,4 point | +0,024 | 0,84 % | 1,14 % | 2,36 % | 4,40 % |
| 20 % | +10 points | +0,120 | 34,64 % | 72,32 % | 50,97 % | 87,77 % |

Lecture des quatre dernières colonnes, probabilité de conclure dans le sens favorable pour le test conditionnel seul. En A à effet nul, c’est un risque de conclusion positive erronée. Les lignes à +5 et +10 points supposent que les scores omettent une information ou sont mal calibrés conditionnellement. Elles servent à examiner l’ancien calcul. À effet constant, augmenter le nombre de discordances peut augmenter le bruit, car une plus grande fraction des discordances devient défavorable.

**Reconstitution de l’ancien chiffre.** Pour n = 336 unités indépendantes, q = 0,20, δ = 0,05, p = 0,625 et queue favorable à 0,025, la somme donne 49,3663 %. Je retrouve les 49,4 % cités. Cela ne démontre ni l’origine documentaire du premier calcul ni son applicabilité à P3.

### 5 · Dépendance et marges difficiles à établir

Si la graine est la seule unité indépendante, la probabilité bilatérale minimale du test exact des signes avec six signes non nuls indépendants et équiprobables est 2/64 = 3,125 %. Elle dépasse 2,5 %. Ce test concerne les signes et ne constitue pas un test sans hypothèses de la différence moyenne. Il ne décrit pas la distribution du bootstrap. Un retrait successif des six graines doit servir à voir si le verdict est porté par une seule graine.

**Zéro événement ne garantit pas une marge étroite.** Pour n essais indépendants ayant la même probabilité h d’une dégradation, la probabilité de zéro dégradation vaut (1 − h)ⁿ. La borne supérieure bilatérale exacte à 95 % après zéro événement est 1 − 0,025^(1/n). Elle vaut 14,25 % pour 24 unités, 7,40 % pour 48, 4,30 % pour 84 et 2,17 % pour 168. Dans ce scénario, il faudrait 183 unités pour passer sous 2 % et 122 pour passer sous 3 %. En unilatéral à 95 %, 168 unités donneraient 1,77 %. D’où la nécessité de spécifier les côtés à l’avance.

Ces nombres s’appliquent au risque d’un événement défavorable dans ce modèle simple. Ils ne constituent pas les intervalles d’une différence nette appariée, qui dépend aussi des gains. Il ne faut en déduire aucun redimensionnement automatique. Pour les corrections après rupture et invalidation, les familles 5 et 6 réunissent au plus 48 courbes de transfert avant filtrage des erreurs initiales. L’incertitude risque de dominer. Un effet structurellement identique entre bras se vérifie par construction et par contrôle des sorties. Un zéro constaté sans identité structurelle exige une analyse d’incertitude.

### 6 · Reproduction documentaire

Le fichier Calculs_analytiques.py reproduit les sommes et les bornes par calcul direct en Python standard. Calculs.json conserve les valeurs non arrondies. Audit_lecture_seule.py vérifie les empreintes des archives locales et recompte les transitions stockées sans appeler d’agent, sans importer de moteur et sans produire de nouvelles observations. Audit.json contient les données de contrôle. Ces opérations ne mesurent aucune performance P3.
