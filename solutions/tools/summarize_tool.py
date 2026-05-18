"""Outil de résumé de texte court."""

from langchain_azure_ai.chat_models import AzureAIChatCompletionsModel
from langchain_core.tools import tool

from config import (
    AZURE_AI_INFERENCE_API_KEY,
    AZURE_AI_INFERENCE_ENDPOINT,
    AZURE_AI_INFERENCE_MODEL,
)


@tool
def summarize(text: str, max_words: int = 30) -> str:
    """Résume un texte court en quelques mots.

    Args:
        text: le texte à résumer.
        max_words: longueur maximale du résumé en mots (30 par défaut).
    """
    llm = AzureAIChatCompletionsModel(
        endpoint=AZURE_AI_INFERENCE_ENDPOINT,
        credential=AZURE_AI_INFERENCE_API_KEY,
        model=AZURE_AI_INFERENCE_MODEL,
    )
    response = llm.invoke(f"Résume en {max_words} mots maximum : {text}")
    return response.content
