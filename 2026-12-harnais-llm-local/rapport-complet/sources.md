# Sources du rapport complet

Relevées le 19.12.2026. Une ligne par source : ce qu'elle apporte au rapport. Aucun texte recopié ; les idées sont
reformulées. Plusieurs pages n'ont pas pu être lues en entier (accès refusé aux robots) : la ligne le dit, et l'idée
retenue vient alors des résumés concordants trouvés par la recherche.

## Écrire pour un comité, puis pour les techniciens

| Source | Auteur, date | Lien | Ce qu'elle apporte |
|---|---|---|---|
| Smart Brevity 101 (PDF) | Axios HQ | https://www.axioshq.com/hubfs/smart-brevity-101.pdf | Une accroche, une première phrase qui dit ce qui est neuf, puis « pourquoi ça compte » en une ou deux phrases, puis « pour aller plus loin » : notre ordre de la page du comité (PDF illisible par l'outil ; contenu confirmé par les résumés). |
| Our secret sauce for better communication | Axios, 23.09.2022 | https://www.axios.com/2022/09/23/our-secret-sauce-for-better-communication-axios-smart-brevity | Le livre *Smart Brevity* (VandeHei, Allen, Schwartz, Workman, 2022) : repères en gras (« Pourquoi ça compte », « Ce qui reste à prouver »), phrases courtes, un sujet par bloc (page non lue : accès refusé). |
| Critique du format | Columbia Journalism Review | https://www.cjr.org/criticism/axios-smart-brevity-longform.php | Limite du format : la brièveté écrase la nuance ; d'où la seconde partie, pour les techniciens, qui garde intervalles et réserves. |
| Storytelling with Data | Cole Nussbaumer Knaflic, Wiley, 2015 | https://www.oreilly.com/library/view/storytelling-with-data/9781119002253 | Contexte d'abord (qui lit, que doit-il faire), « grande idée » en une phrase qui dit l'enjeu, histoire en trois minutes, peu de graphes, désencombrés, chacun avec un titre qui dit le message, couleur réservée à ce qui compte. |
| Telling a compelling story with data | Chicago Booth, entretien avec C. N. Knaflic | https://www.chicagobooth.edu/careercast/telling-a-compelling-story-with-data-cole-nussbaumer-knaflic | La grande idée vient de *Resonate* (Nancy Duarte) : elle doit tenir sans les graphes et résister au « et alors ? ». |
| The Pyramid Principle | Barbara Minto (McKinsey), 1987 | https://www.monash.edu/student-academic-success/excel-at-writing/how-to-write/business-paper-using-the-minto-approach | La réponse d'abord (BLUF), puis les arguments groupés ; introduction en situation, complication, question : notre « situation » et « résultat » du comité. |
| Lettre aux actionnaires 2018 et mémos de six pages | Jeff Bezos, rapporté par CNBC, 23.04.2018 | https://www.cnbc.com/2018/04/23/what-jeff-bezos-learned-from-requiring-6-page-memos-at-amazon.html | Un récit écrit plutôt que des puces : il oblige à dire ce qui compte plus que quoi ; lecture en silence avant la discussion. D'où un rapport en phrases, lisible seul. |

## Business case, coût total et sensibilité

| Source | Auteur, date | Lien | Ce qu'elle apporte |
|---|---|---|---|
| Guide to total cost of ownership | New Zealand Government Procurement | https://www.procurement.govt.nz/assets/procurement-property/documents/guide-total-cost-ownership.pdf | Le coût total couvre toute la vie du bien (achat, exploitation, entretien, fin de vie) : d'où les lignes achat, électricité et temps d'entretien. |
| Approaches to sensitivity analysis | New Zealand Treasury, Better Business Cases | https://www.treasury.govt.nz/information-and-services/public-sector-leadership/investment-management/better-business-cases/additional-better-business-case-guidance/approaches-sensitivity-analysis | Scénarios « et si » et valeurs de bascule (la valeur d'une hypothèse qui renverse la conclusion) : d'où le tableau de sensibilité et le point mort (page non lue : accès refusé ; méthode confirmée par les résumés). |
| Detailed business case template (TPP18-06) | NSW Treasury | https://www.treasury.nsw.gov.au/documents/detailed-business-case-template-business-case-guidelines-tpp18-06 | Structure d'un business case (raison du changement, rapport qualité-prix, faisabilité) et variation des coûts autour d'un cas central. |
| Business case and TCO | Umbrex | https://umbrex.com/resources/enterprise-software-selection-playbook/build-the-business-case-and-total-cost-of-ownership/ | Cas central fait de la meilleure estimation, puis cas défavorables qui combinent plusieurs hypothèses de façon cohérente. |

## Prix et consommation de la machine (hors du dépôt)

| Source | Auteur, date | Lien | Ce qu'elle apporte |
|---|---|---|---|
| DGX Spark 64 GB at 4 999 $, 128 GB jumps to 6 950 $ | HWBusters, 02.10.2026 (citant The Register) | https://hwbusters.com/news/nvidia-dgx-spark-64gb-arrives-at-4999-as-the-128gb-model-jumps-to-6950/ | Prix du DGX Spark 128 Go : 6 950 $ ; lancé à 3 999 $, puis 4 699 $ début 2026. Prix américain hors taxes : le prix belge TVA comprise reste à relever. |
| NVIDIA DGX Spark review | ServeTheHome, 14.10.2025 | https://servethehome.com/nvidia-dgx-spark-review-the-gb10-machine-is-so-freaking-cool/4 | Alimentation de 240 W ; mesuré : 40 à 45 W au repos, 60 à 90 W en génération de texte, un peu moins de 200 W au maximum. |
| NVIDIA DGX Spark review | Tom's Hardware | https://www.tomshardware.com/pc-components/gpus/nvidia-dgx-spark-review/4 | Budget de 140 W pour la puce GB10 (repris par la recherche ; page non lue en entier). |

## Chiffres tirés du dépôt

| Fichier | Ce qu'il apporte |
|---|---|
| `resultats/couts-jetons.json` | Durée, jetons et coût de location de chaque passage de 300 questions (E9 : 4,61 h, 3,36 €). |
| `resultats/tarifs-api.yaml` | Location du DGX Spark (0,79 $/h, GPUwerk), tarifs publics des API au 15.12.2026, taux BCE (1,0846 $/€). |
| `resultats/couts.yaml` | Prix de l'électricité (0,42 €/kWh tout compris, Wallonie), heure de consultant (150 €) ; coût Azure réel du serveur de recherche hébergé (clé `serveur_recherche_heberge`, lu le 19.12.2026 : 297,53 € en novembre 2026, partagé avec les autres outils du serveur) ; part Anthropic de la clé d'API du serveur, relevée dans la console d'Anthropic (`anthropic_30_jours_usd` : 851,36 $ sur les 30 derniers jours au 19.12.2026, périmètre de la clé à confirmer). |
| `journaux/reponses/<modèle>/*.p0.json`, champ `cout_usd` | Coût par question de Claude sans sources sur les 591 questions du jeu version 4 (`banc.boucle.jeu_600`), recalculé par le script à chaque construction : passages haiku-5-5-v4a et v4b (moyenne), sonnet-5-5-v4a, opus-4-8-v4a. |
| Prix d'achat d'une DGX Spark | 6 362,24 € hors TVA, prix actuel obtenu par Flowlysis le 19.12.2026 : cas central. Puissance comptée : 240 W en continu, pleine puissance de la machine (égale à celle de l'alimentation), relevé du 19.12.2026 ; 150 W en sensibilité. |
| `docs/rapport/index.html` | Coût par question des modèles Claude au tarif de l'API (65 questions de travail), justesse sur les 65 questions de départ. |
| `docs/journal.md`, 18.12.2026, 20 h 10 et 21 h 50 | Claude Haiku 5.5 et Sonnet 5.5 sans sources sur 591 questions, par domaine (indicatif). |
| `resultats/experiences.yaml`, `resultats/lecons.yaml`, `docs/echecs-e9-r8-r10.md` | Expériences, décisions, leçons, causes d'échec en code, logique et statistique. |
