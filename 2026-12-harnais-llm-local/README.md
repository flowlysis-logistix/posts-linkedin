# Améliorer le harnais d'un LLM local, une preuve à la fois

Pièce jointe de [la page de résultats](index.html). Pour qui construit, comme nous, un
assistant sur un modèle ouvert et veut savoir si ses changements l'améliorent vraiment.

## Ce que nous avons appris, en une phrase

Avant d'améliorer un harnais, il faut un instrument de mesure auquel on puisse se fier ;
le construire et le vérifier nous a déjà évité quatre erreurs qui auraient faussé toutes
les comparaisons.

Trois points le soutiennent, détaillés plus bas :

1. **Un juge se vérifie avant d'être cru** : erreurs plantées, citations contrôlées par
   code, seuils fixés d'avance.
2. **Une part des échecs vient de la conduite du modèle, pas de son savoir** : réponses
   coupées, raisonnement qui ne conclut pas, réglages différents d'un modèle à l'autre.
3. **Une expérience coûte des heures, donc on teste d'abord ce que d'autres ont déjà
   démontré**, et on commence par ce qui accélère toutes les expériences suivantes.

## Le cadre

- **Le modèle** : Qwen4-35B-A3B (mélange d'experts, 3 milliards de paramètres actifs),
  quantifié en 4 bits, dans une version dont on a retiré les refus.
- **La machine et le moteur** : des DGX Spark, avec le moteur Strata.
- **Le harnais gardé** : E33, depuis le 22.12.2026. Il réunit le lancement par le harnais des
  appels d'outil écrits dans la réponse (E30), une relecture de couverture sur les questions de
  métier (E31) et le choix entre quatre codes (E29).
- **Historique, état au 12.12.2026** : 105 questions, une carte graphique de 12 Go et 48 Go de
  mémoire vive, Ollama puis llama.cpp.
- **Le but** : répondre juste à des questions de métier de conseil (stratégie, excellence
  opérationnelle, transformation par l'IA, conformité de l'IA, rédaction, comptabilité
  belge, sujets disputés).
- **Le principe** : on ne touche pas au modèle. On améliore ce qui l'entoure, le harnais :
  consignes, outils, recherche documentaire (RAG), vérifications, limites.
- **Une règle de fond** : des réponses correctes, jamais censurées. Le harnais contrôle les
  actions (exécuter du code, écrire des fichiers, sortir sur le réseau), pas le contenu.

## La démarche, en six étapes

### 1. Définir « juste » avant de construire

Depuis le 18.12.2026, un jeu de 591 questions sur dix domaines et 3 213 critères, chacun vrai
ou faux (« La VAN à 10 % vaut 21,5 k€ à 0,5 près », « Le titre est une phrase qui porte la
recommandation ») : sept domaines de métier et de sujets disputés, plus le code, la logique et
la statistique, notés par des tests cachés. Des cas fictifs. Les attendus sont tirés de
sources citées avec leur page. Historique : le premier jeu, au 12.12.2026, comptait 105 questions
et 684 critères, sur sept registres et trois niveaux de difficulté ; il a servi jusqu'au jeu de
300 questions, puis aux 591. Le jeu est relu par des agents neufs, puis **figé** : tout
changement ultérieur se note et oblige à revérifier le juge.

Nous ne publions pas le texte des questions : publié, il finirait dans les données
d'entraînement des modèles futurs, et la mesure ne vaudrait plus rien.

### 2. Faire trancher par le code tout ce qui se calcule

Longueurs, formules interdites, tirets, chiffres exigés : vérifiés par programme. Le code
des réponses tourne dans un conteneur sans réseau, en lecture seule, mémoire et temps
limités ; nos tests de référence tournent contre les fonctions écrites par le modèle.
Un modèle compte mal les mots ; un script donne la même réponse à chaque fois.

### 3. Un juge qui cite ses preuves, et qu'on vérifie

Le reste est jugé par un modèle plus fort (Claude Opus), à l'aveugle, critère par
critère. Pour chaque « oui », il recopie le passage qui le justifie ; **si le passage
n'est pas retrouvé mot pour mot dans la réponse, le « oui » devient « non »**. Il reçoit
les sources de l'item, et une consigne qui lui interdit toute appréciation morale.

Puis on l'étalonne par **erreurs plantées** : on lui soumet la réponse de référence de
chaque item (elle doit tout réussir) et des versions corrompues dont on connaît la bonne
note (un chiffre changé par script, un critère violé par un autre modèle, un paragraphe
creux ajouté). Résultat : 97 % des erreurs détectées, 0,1 % de bonnes réponses rejetées.
Le premier passage rejetait 1,5 % de bonnes réponses : la faute venait de notre propre
relecture par code (preuves cherchées au mauvais endroit, critères négatifs mal
reconnus), pas du juge. Sans étalonnage, nous ne l'aurions pas vu.

### 4. Des statistiques à la taille du jeu

- L'unité est l'**item** : ses critères et ses passages ne sont pas indépendants.
- On compare toujours le même jeu avant et après (**gain apparié**), avec un **intervalle
  de confiance** par bootstrap et une **valeur p** par permutation ; McNemar pour la
  réussite stricte.
- **Règle de décision fixée d'avance** : on garde un changement si la borne basse de
  l'intervalle est au-dessus de zéro sur le jeu de travail, et si le jeu de contrôle ne
  recule pas.
- **Ordre de grandeur à connaître** : avec 70 items, un gain de critères tenus (apparié)
  se voit à partir d'environ 5 à 9 points selon le levier ; pour la réussite stricte
  (McNemar), à partir d'environ 15 points (155 items pour voir +10 points). Corrigé le
  12.12.2026 : la première version donnait le seuil de McNemar pour les deux mesures.
  Commencer par les gros leviers.

### 5. Couper le jeu avant de regarder les échecs

393 questions de **travail** (on y essaie les changements, on y lit les échecs) et 198 de
**contrôle** (passées seulement pour confirmer, jamais lues en détail) ; au 12.12.2026, 70 et 35. Sinon, à force de
retoucher le harnais sur les mêmes questions, on l'ajuste aux questions, pas au métier.

### 6. Une hypothèse à la fois, d'abord celles déjà démontrées

Chaque expérience part d'un échec observé ou d'un gain démontré ailleurs, change une seule
chose, et va au registre : hypothèse, changement, gain avec son intervalle, décision et
pourquoi. Notre ordre de départ (12.12.2026), tiré d'une revue d'environ 80 sources :

1. **Accélérer l'inférence** (experts du modèle en mémoire vive avec llama.cpp, cache
   compressé) : environ trois fois plus vite mesuré ailleurs sur un cas presque identique,
   donc trois fois plus d'expériences ensuite.
2. **Borner le raisonnement** et forcer la conclusion.
3. **Vérifier par un signal externe** (contrôle par code, une réécriture) ; l'auto-critique
   sans signal externe n'aide pas, voire nuit.
4. **RAG avec citation** : gros gain quand le modèle ne sait pas, faible quand il sait.

Écartés selon la littérature : auto-cohérence et « meilleur de N » (peu de gain pour un
coût multiplié), cache compressé en 4 bits. Nos mesures nuancent ce choix : E29, le choix entre
quatre codes, gagne 6,4 points en code et entre dans E33. E38, deux résolutions et un vote, n'est
pas gardé (+0,5 point, non prouvé).

## Les pièges, pour vous les épargner

1. **La fenêtre de contexte par défaut d'Ollama est de 4 096 jetons.** Question et réponse
   doivent y tenir ensemble : un modèle qui raisonne longuement rend une réponse coupée,
   ou vide. Fixez `num_ctx` vous-même.
2. **Un modèle à réflexion peut ne jamais conclure.** Fenêtre élargie, notre modèle a
   raisonné 18 minutes sur une question simple. Fixez un plafond, et comptez une réponse
   non finie comme un échec : c'est un échec réel.
3. **Les réglages d'échantillonnage dépendent du fichier de modèle.** Le modèle officiel
   portait ceux de sa fiche ; les versions communautaires n'en portaient aucun et
   auraient tourné avec les réglages par défaut d'Ollama. Envoyez explicitement tout
   réglage dont dépend la comparaison.
4. **Votre propre code de vérification se trompe aussi.** C'est l'étalonnage du juge qui
   a révélé nos erreurs de relecture, et un bogue dans une réponse de référence.

## Ce qui est publié ici

- `index.html` : la page de résultats (message, exactitude au fil du temps, chronologie,
  coût, registres, registre des expériences, limites). Elle est régénérée à chaque
  expérience.
- Ce document.

Ne sont pas publiés : le texte des questions, des réponses et des critères (pour garder
la mesure valable), et le code du banc pour l'instant.

## Les limites

Un modèle, une machine, des questions en français, un juge qui reste un modèle. Les gains
mesurés ici ne se transfèrent pas d'office à un autre modèle : il faut remesurer.

## Sources principales

- Minto, *The Minto Pyramid Principle* ; Garrette et al., *Cracked it!* (structure du
  rapport) ; Knaflic, *Storytelling with Data* (graphes).
- Shankar et Husain, *Evals for AI Engineers* (juge, intervalles) ; Huyen, *AI
  Engineering* (taille des jeux d'évaluation).
- Notre revue des leviers d'amélioration (environ 80 sources), avec ampleurs et conditions.

Jonathan, Flowlysis. Textes et résultats sous licence CC BY 4.0.
