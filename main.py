"""Assistant de recherche local — base de connaissances JSON + LLM Azure AI Inference (Kimi-K2.6).

Lancement :
    cp .env.example .env  # puis renseigner les trois variables AZURE_*
    uv run python main.py
"""

import os
import json
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_azure_ai.chat_models import AzureAIChatCompletionModel
from langchain_core.tools import tool

load_dotenv()

ENDPOINT = os.getenv("AZURE_AI_INFERENCE_ENDPOINT")
API_KEY = os.getenv("AZURE_AI_INFERENCE_API_KEY")
MODEL = os.getenv("AZURE_AI_INFERENCE_MODEL", "Kimi-K2.6")

with open("./kb.json", "r", encoding="utf-8") as f:
    KB = json.load(f)


@tool
def lookup_in_kb(query: str) -> str:
    """Cherche une entrée dans la base de connaissances locale et renvoie son contenu."""
    return KB[query]


@tool
def summarize(text: str, max_words: int) -> str:
    llm = AzureAIChatCompletionModel(endpoint=ENDPOINT, credential=API_KEY, model=MODEL)
    return llm.invoke(f"Résume en {max_words} mots maximum : {text}").content


SYSTEM_PROMPT_TEMPLATE = """Tu es un assistant qui aide à répondre à des questions à partir \
d'une base de connaissances locale. Utilise les outils disponibles pour chercher \
l'information puis donne ta réponse en français, claire et sourcée.

Question initiale : {question}"""


def build_agent():
    llm = AzureAIChatCompletionModel(endpoint=ENDPOINT, credential=API_KEY, model=MODEL)
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format()
    return create_agent(llm, tools=[lookup_in_kb, summarize], system_prompt=system_prompt)


def main():
    agent = build_agent()
    print("Assistant prêt. Posez une question (Ctrl+C pour quitter).")
    while True:
        try:
            user_input = input("\nQuestion: ").strip()
            if not user_input:
                continue
            result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
            print(f"\nRéponse: {result['messages'][-1].content}")
        except KeyboardInterrupt:
            print("\nÀ bientôt!")
            break


if __name__ == "__main__":
    main()
