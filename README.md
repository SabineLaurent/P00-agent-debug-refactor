# Agent debug & refactor

Assistant de recherche local : un agent LangChain qui interroge une base de connaissances JSON et utilise un LLM Azure AI Inference (déploiement **Kimi-K2.6**) pour formuler ses réponses.

**Ce repo contient volontairement des bugs.** Ton travail consiste à les trouver, les corriger, puis à restructurer le code monolithique en modules clairs. Les consignes pédagogiques détaillées te sont remises séparément par ton formateur.

## Prérequis

- Python 3.11 ou plus
- [uv](https://docs.astral.sh/uv/) installé (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- Un accès au déploiement Azure AI Foundry (endpoint + clé + nom de modèle), fourni par le formateur

## Setup

```bash
# 1. Installer les dépendances
uv sync

# 2. Configurer les variables Azure
cp .env.example .env
# édite .env et renseigne les trois variables AZURE_*
```

Tu trouveras l'**endpoint** et la **clé** dans le portail Azure AI Foundry → ton projet → onglet *Models + endpoints* → ouvrir le déploiement Kimi-K2.6.

```bash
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

- [LangChain — `create_agent`](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain — décorateur `@tool`](https://python.langchain.com/docs/how_to/custom_tools/)
- [`langchain-azure-ai` — chat models](https://python.langchain.com/docs/integrations/chat/azure_ai/)
- [Azure AI Foundry — Inference API](https://learn.microsoft.com/azure/ai-foundry/model-inference/)
