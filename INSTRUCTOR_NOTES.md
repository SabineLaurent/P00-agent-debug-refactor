# Instructor notes — agent-debug-refactor

Document privé formateur. Cette branche `instructor` contient `INSTRUCTOR_NOTES.md` et le dossier `solutions/`. La branche `main` n'a que la version étudiant.

Stack : **Python + LangChain 1.x + `langchain-azure-ai` + Azure AI Inference (déploiement Kimi-K2.6)**.

## Vue d'ensemble

Le `main.py` distribué aux étudiants contient **6 bugs** organisés pour fournir une progression pédagogique :

1. Erreurs au chargement du module (rapides à débloquer) — bugs 1, 5, 3.
2. Erreurs sémantiques au premier `build_agent` / `invoke` (demandent plus d'analyse) — bugs 4, 2.
3. Erreur runtime conditionnelle (la plus subtile) — bug 6.

Ordre de manifestation au lancement : **1 → 5 → 3 → 4 → 2 → 6**.

---

## Bug 1 — Import typo : `AzureAIChatCompletionModel`

**Localisation** : `main.py` ligne 12, et réinstanciations lignes ~33 et ~49.

```python
from langchain_azure_ai.chat_models import AzureAIChatCompletionModel
```

**Symptôme** : `ImportError: cannot import name 'AzureAIChatCompletionModel' from 'langchain_azure_ai.chat_models'`. Échoue dès `uv run python main.py`.

**Cause** : faute de frappe sur le nom de la classe (`Completion` au lieu de `Completions`, sans 's').

**Fix** : `from langchain_azure_ai.chat_models import AzureAIChatCompletionsModel` et remplacer toutes les occurrences (recommander le rechercher-remplacer de l'éditeur).

**Compétence travaillée** : CT3 (cerner le périmètre — apprendre à lire un traceback Python et à recouper avec la documentation du package).

---

## Bug 2 — Variable d'environnement mal nommée dans `.env.example`

**Localisation** : `.env.example` ligne 1.

```
AZURE_AI_INFERNCE_API_KEY=...
AZURE_AI_INFERENCE_ENDPOINT=...
AZURE_AI_INFERENCE_MODEL=Kimi-K2.6
```

…tandis que `main.py` lit `os.getenv("AZURE_AI_INFERENCE_API_KEY")` (orthographe correcte).

**Symptôme** : après `cp .env.example .env` et avoir collé la clé, le programme se lance mais échoue au premier appel Azure avec une erreur d'authentification (401, `Unauthorized`, ou message équivalent côté `azure-ai-inference`). La variable `API_KEY` du module vaut `None` car la clé attendue (`AZURE_AI_INFERENCE_API_KEY`) n'est pas dans l'environnement.

**Cause** : typo dans `.env.example` (`INFERNCE` au lieu de `INFERENCE`, le 'E' manque entre `R` et `N`).

**Fix** : corriger le nom de la variable dans `.env.example` puis dans le `.env` que l'étudiant a déjà créé. Bonus pédagogique : suggérer d'ajouter un check `if not API_KEY: raise RuntimeError(...)` au démarrage — c'est ce que fait la solution dans `config.py::assert_config()`.

**Compétence travaillée** : CT4 (rechercher méthodiquement — il faut croiser deux fichiers et un message d'erreur HTTP/SDK qui ne pointe pas directement sur la cause).

---

## Bug 3 — Outil `summarize` sans docstring

**Localisation** : `main.py` lignes ~31-33.

```python
@tool
def summarize(text: str, max_words: int) -> str:
    llm = AzureAIChatCompletionsModel(endpoint=ENDPOINT, credential=API_KEY, model=MODEL)
    return llm.invoke(f"Résume en {max_words} mots maximum : {text}").content
```

**Symptôme** : `ValueError: Function must have a docstring if description not provided.` au moment de l'application du décorateur `@tool` (donc dès le chargement du module).

**Cause** : `@tool` exige une description, qu'il déduit du docstring de la fonction. Sans docstring, LangChain refuse de construire l'outil.

**Fix** : ajouter un docstring qui décrit le rôle de l'outil et ses arguments. Exemple minimal : `"""Résume un texte court en quelques mots."""`. Solution complète dans `solutions/tools/summarize_tool.py`.

**Compétence travaillée** : C6 (lecture méthodique de la doc LangChain), CT5 (apprendre que la documentation d'un outil n'est pas optionnelle — c'est elle qui permet au LLM de choisir quand l'appeler).

---

## Bug 4 — `SYSTEM_PROMPT_TEMPLATE.format()` sans variable `{question}`

**Localisation** : `main.py` lignes ~38-43 (template) et ~52 (appel `.format()`).

```python
SYSTEM_PROMPT_TEMPLATE = """Tu es un assistant ... Question initiale : {question}"""

def build_agent():
    llm = AzureAIChatCompletionsModel(...)
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format()
    return create_agent(llm, tools=[...], system_prompt=system_prompt)
```

**Symptôme** : à `build_agent()`, Python lève `KeyError: 'question'` au moment du `.format()`.

**Cause** : la chaîne contient un placeholder `{question}` mais `.format()` est appelé sans argument. L'auteur initial pensait certainement substituer la question de l'utilisateur, mais avec la nouvelle API `create_agent` le system_prompt est figé au moment de la construction de l'agent — la question utilisateur arrive ensuite dans les messages.

**Fix** : retirer `{question}` du template (la version solution stocke directement `SYSTEM_PROMPT` comme constante sans placeholder, et supprime l'appel `.format()`). Voir `solutions/agent/prompts.py` et `solutions/agent/builder.py`.

**Compétence travaillée** : C17 niv 1 (comprendre le fonctionnement de `str.format()` et la différence entre paramétrisation au build vs au runtime).

---

## Bug 5 — Chemin de fichier relatif faux

**Localisation** : `main.py` ligne 20.

```python
with open("./kb.json", "r", encoding="utf-8") as f:
```

**Symptôme** : `FileNotFoundError: [Errno 2] No such file or directory: './kb.json'`. Échoue dès le chargement du module.

**Cause** : la base est à `data/kb.json`, pas à la racine.

**Fix** : `open("data/kb.json", ...)`. Mieux : utiliser `pathlib.Path(__file__).parent / "data" / "kb.json"` pour être robuste au répertoire de lancement — c'est ce que fait la solution dans `config.py::KB_PATH`.

**Compétence travaillée** : C17 niv 1 (utilisation correcte des chemins de fichier, lecture de la doc `pathlib`).

---

## Bug 6 — Lookup exact dans `lookup_in_kb`

**Localisation** : `main.py` lignes ~24-27.

```python
@tool
def lookup_in_kb(query: str) -> str:
    """Cherche une entrée dans la base de connaissances locale et renvoie son contenu."""
    return KB[query]
```

**Symptôme** : marche si l'agent appelle `lookup_in_kb("rgpd")` (clé exacte). Plante avec `KeyError: 'qu\'est-ce que le rgpd ?'` si l'agent passe une formulation en langage naturel. C'est une erreur **conditionnelle** : selon la stratégie d'extraction de l'agent, parfois ça marche, parfois ça plante.

**Cause** : le dict est interrogé en lookup exact. L'agent, lui, n'a pas de raison de connaître les clés exactes ; il transmet souvent la question reformulée.

**Fix** : recherche par sous-chaîne case-insensitive. Voir `solutions/tools/kb_tool.py` :

```python
query_lower = query.lower()
for key, value in _KB.items():
    if key.lower() in query_lower:
        return f"[{key}] {value}"
return f"Aucune entrée trouvée pour : {query}"
```

**Compétence travaillée** : CT3 niv 1 (cerner que le bug est sur certaines entrées seulement → quelle classe d'inputs ?) + CT4 (chercher la bonne API : `in`, `.lower()`, itération sur `items()`).

---

## Partie 2 — Refactor : ce qu'on attend de l'étudiant

Le `main.py` corrigé fait ~75 lignes mélangées. Cible :

```
.
├── main.py                  # ~25 lignes — boucle utilisateur uniquement
├── config.py                # env vars Azure, AZURE_AI_INFERENCE_MODEL, KB_PATH, assert_config()
├── agent/
│   ├── __init__.py
│   ├── builder.py           # build_agent() -> CompiledStateGraph (create_agent)
│   └── prompts.py           # SYSTEM_PROMPT (string nu, sans placeholder)
└── tools/
    ├── __init__.py
    ├── kb_tool.py           # lookup_in_kb
    └── summarize_tool.py    # summarize (utilise AzureAIChatCompletionsModel)
```

Version de référence complète : voir `solutions/` sur cette branche.

### Critères de validation refactor

- `main.py` ≤ 30 lignes, n'importe que `build_agent` et `assert_config`.
- Aucune magic string dans `main.py` ou les modules `tools/` : tout passe par `config.py` ou `prompts.py`.
- Chaque module commence par un docstring d'une phrase.
- Toutes les fonctions publiques ont des type hints sur leurs arguments et leur retour.
- `uv run python main.py` continue de fonctionner à l'identique après le refactor.

### Pièges fréquents

- **Imports circulaires** : si l'étudiant met `KB_PATH` et `lookup_in_kb` ensemble, des imports circulaires peuvent apparaître quand `agent/builder.py` importe les outils. Le découpage proposé (constantes dans `config.py`, outils dans `tools/`, prompts dans `agent/prompts.py`) évite ce piège.
- **`from agent.builder import build_agent` ne marche pas** : il faut un `__init__.py` (vide suffit) dans `agent/` et `tools/`. Bonne occasion d'expliquer le mécanisme des packages Python.
- **Format d'endpoint Azure** : si l'endpoint ne contient pas le path complet (`/openai/v1`), le constructeur émet un warning et l'appel échoue. La doc renvoyée par le constructeur est explicite — il faut savoir la lire.
- **`API_KEY` lu une seule fois au top du module** : si l'étudiant oublie de propager la clé à chaque construction de `AzureAIChatCompletionsModel`, la solution `config.py` centralise cette valeur — montrer pourquoi c'est une bonne pratique.

---

## Comment utiliser cette branche en cours

1. Sur la branche `main` : c'est ce que l'étudiant reçoit. Le formateur peut faire `git checkout main` pour voir exactement ce que voit l'étudiant.
2. Sur la branche `instructor` : tous les bugs documentés ici + une version "propre" complète dans `solutions/`. À consulter pour préparer la session, débloquer un étudiant en difficulté, ou animer la correction collective.
3. Au moment de distribuer aux étudiants : pousser uniquement `main` sur le remote partagé, garder `instructor` sur un remote privé (ou en local).
