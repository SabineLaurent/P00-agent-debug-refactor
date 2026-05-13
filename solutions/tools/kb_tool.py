"""Outil de recherche dans la base de connaissances locale."""

import json

from langchain_core.tools import tool

from config import KB_PATH


def _load_kb() -> dict[str, str]:
    with open(KB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


_KB = _load_kb()


@tool
def lookup_in_kb(query: str) -> str:
    """Cherche une entrée dans la base de connaissances locale.

    La recherche est case-insensitive et accepte les requêtes en langage naturel :
    elle renvoie l'entrée dont la clé apparaît dans la requête.
    """
    query_lower = query.lower()
    for key, value in _KB.items():
        if key.lower() in query_lower:
            return f"[{key}] {value}"
    return f"Aucune entrée trouvée pour : {query}"
