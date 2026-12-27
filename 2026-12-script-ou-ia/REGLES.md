# Règles, fixées le 23.12.2026 au soir, avant toute réponse d'un modèle (remplacent la première version)

But : montrer quel outil convient à quel problème, script ou IA. Pas de comparaison de modèles.

- **Cas** : les 160 avis français d'Ombudsfin découpés, moins 3 doublons (a020, a045, a099) = 157. Aucun autre retrait.
- **Montré** : plainte et position de la banque. **Caché** : tout ce qui suit.
- **Vérité** : issue lue par un agent dans la partie cachée (client, banque, partage). Seconde lecture publiée : les cas « nets »
  seulement (aucun doute signalé, et accord avec le verdict écrit quand il existe).
- **IA** : notre version de Qwen4-35B-A3B, en local, avec réflexion, sans nos sources. Une réponse par avis, graine 1.
  Réponse absente ou illisible = erreur. Une coupure technique (réseau, serveur) se refait à l'identique.
- **Sans IA, trois références** : toujours « client » ; règle à mots-clés ; classement statistique des mots (Bayes naïf, appris sur
  les 156 autres avis). La meilleure des trois est celle à battre.
- **Conclusion** : l'IA est utile ici si elle bat la meilleure référence, test apparié de McNemar exact, p < 0,05. Sinon, on l'écrit.
- **Croisement** : 50 demandes de crédit (graine 20261223) : durée totale en jours (à 0,1 près) et étape avant la plus longue attente.
  Les deux justes = bonne réponse. Le script de calcul fait la vérité.
- **Stabilité** : 30 avis (graine 20261223) refaits avec les graines 2 et 3.
- **Contrôle « thème seul »** : même question sans le dossier, avec le seul thème, sur les 157. Si l'IA fait aussi bien (McNemar,
  p ≥ 0,05), elle ne lit pas : on l'écrit. Scores aussi par période, pour voir si les avis anciens, plus souvent recopiés sur
  internet, sont mieux réussis.
- **Relevés** : jetons, temps, puissance de la carte, versions, réponses complètes et réflexion.
- **Citation** : la phrase citée doit se trouver dans le texte montré.
- **Exemple mis en avant** : a106 (faux policier), gardée même si l'IA se trompe.
- **À dire dans le post** : faits résumés par l'ombudsman, qui connaît son verdict ; avis publics, peut-être vus à l'entraînement.
- **Trois exemples du rapport**, fixés avant la mesure : a106 ; une erreur de l'IA tirée au sort parmi ses erreurs entre client et banque
  (graine 20261223, identifiants triés) ; un avis « partage » tiré au sort de la même façon parmi les cas nets.
- **Repère Claude Sonnet 5.6** (demande de Jonathan, 23.12.2026, 20 h 50 ; écrit avant toute réponse de Sonnet et de Qwen) : mêmes
  157 plaintes, même contrôle « thème seul », mêmes 50 demandes de crédit, même consigne, une réponse, sans outil ni source, par
  l'abonnement. Sonnet plutôt qu'Opus, car Opus a relevé les vérités. Ses temps ne se comparent pas (service en ligne). La
  conclusion « l'IA est utile ici » reste jugée sur le modèle local ; Sonnet est comparé à la même référence, avec le même test.
- **Si le modèle local n'est pas mesuré à temps** (23.12.2026, 21 h 25, panne du loueur ; écrit après les réponses de Sonnet, juste après le tirage des exemples selon la règle ci-dessus, avant toute réponse du modèle local) : le
  rapport sort avec les scripts et Sonnet 5.6, dit que le modèle local n'est pas encore mesuré, et l'erreur montrée en exemple est tirée
  au sort de la même façon parmi celles de Sonnet. Une fois le modèle local mesuré, ses résultats s'ajoutent, quels qu'ils soient ; les
  trois plaintes montrées restent les mêmes.
- **Modèle local mesuré** (23.12.2026, 23 h 40, écrit après ses résultats) : 424 réponses, aucune coupée ni manquante, notées par le même
  script. Ajouté après coup, et signalé comme tel dans le rapport : le test apparié entre Sonnet et le modèle local.
- **Stabilité de Sonnet** (24.12.2026, 4 h 02, demande de Jonathan, écrit avant ces réponses) : mêmes 30 avis que le modèle local, deux
  appels neufs de plus par avis, même consigne. Le service en ligne ne permet pas de fixer la graine. Résultat publié quel qu'il soit.
- **Mêmes 50 demandes pour les trois outils** (27.12.2026, demande de Jonathan, ajouté après les résultats) : le script reçoit les mêmes
  lignes que les IA. Même critère : durée à 0,1 jour près et bonne ligne. Temps des IA relevés le 23.12.2026. Coût de Sonnet au
  tarif public, sans cache ; ses jetons lus, non enregistrés le 23.12, ont été relevés le 27.12 en renvoyant les 50 mêmes demandes
  (50 justes sur 50 de nouveau). `scripts/memes50.py`, `scripts/jetons_sonnet.py`.
- **Qwen4 sur une autre machine** (27.12.2026, demande de Jonathan) : les mêmes 50 demandes, même modèle, moteur, réglages et charge, sur
  une RTX PRO 6000 Max-Q de 96 Go. Première passe écartée : une seconde série de demandes tournait en même temps sur le même serveur, ses
  temps sont faux (elle donnait 49 justes). Refaite en entier, seule : 43 justes, chiffre publié. `scripts/cinquante_rtx.py`.
- **Que faire de ces chiffres, et cinq questions** (27.12.2026, demande de Jonathan, ajoutés après les résultats) : `scripts/que_faire.py` calcule
  la part des offres annulées, les délais de réponse, les dossiers incomplets et le seuil de 484 accords sur 500 (binomiale exacte,
  unilatérale, 95 %). Ce sont des constats, pas des gains mesurés. L'exemple de volume repose sur nos hypothèses.
