# Agent debug & refactor

Assistant de recherche local : un agent LangChain qui interroge une base de connaissances JSON et utilise un LLM Anthropic pour formuler ses réponses.

**Ce repo contient volontairement des bugs.** Ton travail consiste à les trouver, les corriger, puis à restructurer le code monolithique en modules clairs. Voir `BRIEF.md` pour le détail des consignes pédagogiques.

## Prérequis

- Python 3.11 ou plus
- [uv](https://docs.astral.sh/uv/) installé (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- Une clé API Anthropic (fournie par ton formateur)

## Setup

```bash
# 1. Installer les dépendances
uv sync

# 2. Configurer la clé API
cp .env.example .env
# édite .env et colle ta clé Anthropic

# 3. Lancer
uv run python main.py
```

Au premier lancement, **ça ne marche pas**. C'est normal — c'est l'exercice. Lis le message d'erreur, ouvre le fichier mentionné, corrige, relance.

## Structure de départ

```
.
├── main.py            # Tout le code de l'agent (à découper en modules)
├── data/kb.json       # Base de connaissances locale
├── .env.example       # Template de configuration
└── pyproject.toml     # Dépendances
```

## Ressources utiles

- [LangChain — Tool calling agents](https://python.langchain.com/docs/how_to/agent_executor/)
- [LangChain — décorateur `@tool`](https://python.langchain.com/docs/how_to/custom_tools/)
- [LangChain — ChatPromptTemplate](https://python.langchain.com/docs/concepts/prompt_templates/)
- [API Anthropic — Messages](https://docs.anthropic.com/en/api/messages)
