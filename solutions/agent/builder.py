"""Construction de l'agent : LLM + outils + system prompt → graphe compilé prêt à invoke."""

from langchain.agents import create_agent
from langchain_azure_ai.chat_models import AzureAIChatCompletionsModel

from agent.prompts import SYSTEM_PROMPT
from config import (
    AZURE_AI_INFERENCE_API_KEY,
    AZURE_AI_INFERENCE_ENDPOINT,
    AZURE_AI_INFERENCE_MODEL,
)
from tools.kb_tool import lookup_in_kb
from tools.summarize_tool import summarize


def build_agent():
    llm = AzureAIChatCompletionsModel(
        endpoint=AZURE_AI_INFERENCE_ENDPOINT,
        credential=AZURE_AI_INFERENCE_API_KEY,
        model=AZURE_AI_INFERENCE_MODEL,
    )
    return create_agent(llm, tools=[lookup_in_kb, summarize], system_prompt=SYSTEM_PROMPT)
