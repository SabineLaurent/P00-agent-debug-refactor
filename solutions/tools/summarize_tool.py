"""Outil de résumé de texte court."""

from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool

from config import ANTHROPIC_API_KEY, MODEL_NAME


@tool
def summarize(text: str, max_words: int = 30) -> str:
    """Résume un texte court en quelques mots.

    Args:
        text: le texte à résumer.
        max_words: longueur maximale du résumé en mots (30 par défaut).
    """
    llm = ChatAnthropic(model=MODEL_NAME, api_key=ANTHROPIC_API_KEY)
    response = llm.invoke(f"Résume en {max_words} mots maximum : {text}")
    return response.content
