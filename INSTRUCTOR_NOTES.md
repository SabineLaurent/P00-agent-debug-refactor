# Instructor notes — agent-debug-refactor

Document privé formateur. Cette branche `instructor` contient `INSTRUCTOR_NOTES.md` et le dossier `solutions/`. La branche `main` n'a que la version étudiant.

## Vue d'ensemble

Le `main.py` distribué aux étudiants contient **6 bugs** organisés pour fournir une progression pédagogique :

1. Erreurs au chargement du module (rapide à débloquer) — bugs 1, 3, 5.
2. Erreurs sémantiques au premier `invoke` (demandent plus d'analyse) — bugs 4, 2.
3. Erreur runtime conditionnelle (la plus subtile) — bug 6.

Ordre de manifestation au lancement : **1 → 3 → 5 → 4 → 2 → 6**.

---

## Bug 1 — Import typo : `ChatAntropic`

**Localisation** : `main.py` ligne 11, et réinstanciation lignes ~32 et ~52.

```python
from langchain_anthropic import ChatAntropic
```

**Symptôme** : `ImportError: cannot import name 'ChatAntropic' from 'langchain_anthropic'`. Échoue dès `python main.py`.

**Cause** : faute de frappe (`Antropic` au lieu de `Anthropic`).

**Fix** : `from langchain_anthropic import ChatAnthropic` et remplacer toutes les occurrences (recommander à l'étudiant le rechercher-remplacer de l'éditeur).

**Compétence travaillée** : CT3 (cerner le périmètre — apprendre à lire un traceback Python).

---

## Bug 2 — Variable d'environnement mal nommée dans `.env.example`

**Localisation** : `.env.example` ligne 1.

```
ANTHRPIC_API_KEY=sk-ant-remplacer-par-la-cle-fournie-par-le-formateur
```

…tandis que `main.py` lit `os.getenv("ANTHROPIC_API_KEY")`.

**Symptôme** : après `cp .env.example .env` et avoir collé la clé, le programme se lance mais échoue au premier appel LLM avec une erreur 401 Anthropic (`anthropic.AuthenticationError` ou message équivalent). La variable `API_KEY` du module vaut `None` car la clé attendue n'est pas dans l'env.

**Cause** : typo dans `.env.example` (`ANTHRPIC` au lieu de `ANTHROPIC`).

**Fix** : corriger le nom de la variable dans `.env.example` puis dans le `.env` que l'étudiant a déjà créé. Bonus pédagogique : suggérer d'ajouter un check `if not API_KEY: raise RuntimeError(...)` au démarrage (c'est ce que fait la solution dans `config.py::assert_config()`).

**Compétence travaillée** : CT4 (rechercher méthodiquement — il faut croiser deux fichiers et un message d'erreur HTTP qui ne pointe pas directement sur la cause).

---

## Bug 3 — Chemin de fichier relatif faux

**Localisation** : `main.py` ligne 19.

```python
with open("./kb.json", "r", encoding="utf-8") as f:
```

**Symptôme** : `FileNotFoundError: [Errno 2] No such file or directory: './kb.json'`. Échoue dès le chargement du module.

**Cause** : la base est à `data/kb.json`, pas à la racine.

**Fix** : `open("data/kb.json", ...)`. Mieux : utiliser `pathlib.Path(__file__).parent / "data" / "kb.json"` pour être robuste au répertoire de lancement — c'est ce que fait la solution dans `config.py::KB_PATH`.

**Compétence travaillée** : C17 niv 1 (utilisation correcte des chemins de fichier, lecture de la doc `pathlib`).

---

## Bug 4 — Variable de prompt `{question}` jamais remplie

**Localisation** : `main.py` ligne 37 (`SYSTEM_PROMPT`).

```python
SYSTEM_PROMPT = """Tu es un assistant qui aide à répondre à des questions à partir \
d'une base de connaissances locale. Utilise les outils disponibles pour chercher \
l'information puis donne ta réponse en français, claire et sourcée.

Question initiale : {question}"""
```

**Symptôme** : au premier `agent.invoke({"input": user_input})`, LangChain lève `KeyError: 'Input to ChatPromptTemplate is missing variables {'question'}'` (ou message équivalent listant la variable manquante).

**Cause** : le prompt système référence `{question}` mais le code passe seulement `{"input": ...}` à `invoke`. La variable n'est jamais fournie.

**Fix** : retirer `{question}` du prompt système (puisque le message humain `{input}` la contient déjà). Solution propre : remplacer la dernière phrase par `Réponds en français, de manière claire et sourcée.`. Voir `solutions/agent/prompts.py`.

**Compétence travaillée** : C17 niv 1 (comprendre le fonctionnement des prompt templates LangChain et la propagation des variables).

---

## Bug 5 — Outil `summarize` sans docstring

**Localisation** : `main.py` lignes 30-33.

```python
@tool
def summarize(text: str, max_words: int) -> str:
    llm = ChatAntropic(model="claude-haiku-4-5", api_key=API_KEY)
    return llm.invoke(f"Résume en {max_words} mots maximum : {text}").content
```

**Symptôme** : `ValueError: Function must have a docstring if description not provided.` au moment de l'application du décorateur `@tool` (donc dès le chargement du module).

**Cause** : `@tool` exige une description, qu'il déduit du docstring de la fonction. Sans docstring, LangChain refuse de construire l'outil.

**Fix** : ajouter un docstring qui décrit le rôle de l'outil et ses arguments. Exemple minimal : `"""Résume un texte court en quelques mots."""`. Solution complète dans `solutions/tools/summarize_tool.py`.

**Compétence travaillée** : C6 (lecture méthodique de la doc LangChain), CT5 (apprendre que la documentation d'un outil n'est pas optionnelle — c'est elle qui permet au LLM de choisir quand l'appeler).

---

## Bug 6 — Lookup exact dans `lookup_in_kb`

**Localisation** : `main.py` lignes 22-25.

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

Le `main.py` corrigé fait ~80 lignes mélangées. Cible :

```
.
├── main.py                  # ~25 lignes — boucle utilisateur uniquement
├── config.py                # env vars, MODEL_NAME, KB_PATH, assert_config()
├── agent/
│   ├── __init__.py
│   ├── builder.py           # build_agent() -> AgentExecutor
│   └── prompts.py           # SYSTEM_PROMPT, AGENT_PROMPT
└── tools/
    ├── __init__.py
    ├── kb_tool.py           # lookup_in_kb
    └── summarize_tool.py    # summarize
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
- **Chargement de la KB au moment de l'import** : OK pour ce projet (petite KB). On peut suggérer une lazy-load à un étudiant rapide.
- **`API_KEY` lu une seule fois au top du module** : si l'étudiant oublie de propager `ANTHROPIC_API_KEY` à chaque `ChatAnthropic(...)`, la solution `config.py` centralise cette valeur — montrer pourquoi c'est une bonne pratique.

---

## Comment utiliser cette branche en cours

1. Sur la branche `main` : c'est ce que l'étudiant reçoit. Le formateur peut faire `git checkout main` pour voir exactement ce que voit l'étudiant.
2. Sur la branche `instructor` : tous les bugs documentés ici + une version "propre" complète dans `solutions/`. À consulter pour préparer la session, débloquer un étudiant en difficulté, ou animer la correction collective.
3. Au moment de distribuer aux étudiants : pousser uniquement `main` sur le remote partagé, garder `instructor` sur un remote privé (ou en local).
