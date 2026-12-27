# Script ou IA ? Deux problèmes, deux outils

Rapport : [en ligne](https://flowlysis-logistix.github.io/posts-linkedin/2026-12-script-ou-ia/) ([English](https://flowlysis-logistix.github.io/posts-linkedin/2026-12-script-ou-ia/en/)).

- **Problème 1**, où 31 509 demandes de crédit perdent du temps : un script répond exactement.
- **Problème 2**, qui a raison dans 157 plaintes contre des banques : mesuré avec trois méthodes sans IA, avec Claude Sonnet 5.6 et avec notre modèle local, Qwen4. Aucune des deux IA ne fait mieux, de façon prouvée, que répondre toujours « le client ».

## Contenu

- `REGLES.md` : les règles de mesure, avec la date des ajouts.
- `donnees/plaintes.csv` : les 157 plaintes, le lien vers chaque avis, l'issue des experts et celle de l'IA.
- `donnees/reponses-*.jsonl` : les réponses complètes de l'IA. `donnees/mesure-*.json` et `donnees/delais.json` : les résultats. `donnees/que-faire.json` : ce qu'on peut faire des délais, et le calcul des 484 accords sur 500.
- `scripts/` : les scripts de la mesure. Les textes sources ne sont pas copiés ici ; il faut les télécharger chez leurs éditeurs.

## Sources

- Ombudsfin, avis du collège : https://www.ombudsfin.be/fr/publications/avis-du-college. Les textes restent ceux d'Ombudsfin et ne sont pas couverts par la licence de ce dépôt ; seuls de courts extraits cités par l'IA figurent dans ses réponses.
- van Dongen, B. (2017) : BPI Challenge 2017. 4TU.ResearchData. https://doi.org/10.4121/uuid:5f3067df-f10b-45da-b98b-86ae4c7a310b
