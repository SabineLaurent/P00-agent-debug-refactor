# Brief : Déboguer et refactorer un agent conversationnel existant

Brief rattaché à la SP **« Prendre en main un agent conversationnel en environnement métier »**. Cible la Phase 0 du parcours.

## Référentiels
- [2023] Certification RNCP37827 — Développeur en intelligence artificielle

## Ressources
- Le repo du projet (ce dépôt) — code de départ buggué fourni par le formateur
- [Documentation LangChain — `create_agent`](https://docs.langchain.com/oss/python/langchain/agents)
- [Documentation LangChain — décorateur `@tool`](https://python.langchain.com/docs/how_to/custom_tools/)
- [`langchain-azure-ai` — chat models](https://python.langchain.com/docs/integrations/chat/azure_ai/)
- [Azure AI Foundry — Inference API](https://learn.microsoft.com/azure/ai-foundry/model-inference/)
- Article d'introduction à la lecture de tracebacks Python (lien à fournir par le formateur)

## Contexte du projet
Vous venez d'arriver chez **Nimbus & Co**, une PME de conseil qui a commencé à intégrer un assistant conversationnel pour aider ses collaborateurs à retrouver rapidement des informations dans un référentiel métier. L'agent, écrit en Python avec LangChain et branché sur le déploiement Kimi-K2.6 hébergé par Azure AI Foundry, a été développé en urgence par un ancien stagiaire et personne dans l'équipe n'arrive plus à le lancer. Votre responsable vous le confie pour deux raisons : remettre le projet en état de marche, puis le rendre maintenable pour la suite.

Le code livré tient en un seul fichier `main.py` d'environ 80 lignes, mêlant chargement de configuration, définition d'outils, prompts et boucle d'exécution. Vous allez d'abord faire tourner le programme, observer ses erreurs, et les corriger une à une. Une fois l'agent fonctionnel, vous le découperez en modules cohérents en suivant un plan fourni.

Vos tâches sont les suivantes :
- installer le projet en suivant le README et lancer `uv run python main.py` une première fois pour observer la première erreur ; consigner ce message dans un fichier `BUGS_FOUND.md` à la racine.
- corriger les bugs un par un : pour chaque erreur rencontrée, lire le message complet, identifier le fichier et la ligne en cause, consulter la documentation citée, appliquer le correctif, puis relancer. Documenter dans `BUGS_FOUND.md` chaque bug avec son symptôme, sa cause racine et le correctif appliqué.
- vérifier que l'agent répond correctement à au moins trois questions différentes utilisant la base de connaissances locale (`data/kb.json`), par exemple sur le RGPD, la TVA et le SMIC.
- une fois l'agent fonctionnel, restructurer le code monolithique de `main.py` en plusieurs modules : `config.py`, `agent/builder.py`, `agent/prompts.py`, `tools/kb_tool.py`, `tools/summarize_tool.py`. Le `main.py` final ne doit plus contenir que la boucle d'entrée utilisateur.
- remplacer les valeurs en dur (nom du modèle, chemin de la base, prompts) par des constantes nommées et regroupées dans `config.py` ou `agent/prompts.py` selon leur rôle.
- ajouter des type hints sur toutes les fonctions publiques que vous avez créées.

## Modalités pédagogiques
Travail individuel. 3 jours (21h). Présentiel avec point quotidien d'équipe. Versionnement Git obligatoire : un commit après chaque bug corrigé, puis des commits séparés pour chaque étape du refactor.

## Modalités d'évaluation
- Revue de code en 1:1 avec le formateur en fin de journée 1 (bugs corrigés) et en fin de journée 3 (refactor terminé).
- Auto-évaluation sur la grille de compétences Simplonline.
- Démo de 5 minutes en fin de projet : faire tourner l'agent sur trois questions et présenter la nouvelle arborescence modulaire.

## Livrables
- Le repo Git avec l'historique des commits (un commit par bug + commits de refactor).
- Le fichier `BUGS_FOUND.md` : pour chaque bug, son symptôme, sa cause racine, le correctif appliqué.
- L'arborescence modulaire `config.py / agent/ / tools/` opérationnelle.
- Un README mis à jour si la procédure de lancement a changé.

## Critères de performance
- L'agent répond sans erreur à au moins trois questions sur les entrées de la base de connaissances.
- Aucun import inutilisé, aucun chemin de fichier en dur en dehors de `config.py`.
- Chaque module créé contient un docstring d'une phrase expliquant son rôle.
- Le fichier `main.py` final fait moins de 30 lignes.

## Compétences visées (avec niveau)
- **C6** — Organiser et réaliser une veille technique — niveau 1
- **C17** — Développer les composants techniques et les interfaces d'une application — niveau 1
- **CT3** — Définir le périmètre d'un problème rencontré — niveau 1
- **CT4** — Rechercher de façon méthodique des pistes de résolution — niveau 1
- **CT5** — Partager la solution adoptée via la documentation — niveau 1
