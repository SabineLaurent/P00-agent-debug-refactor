"""Assistant de recherche local — base de connaissances JSON + LLM Anthropic.

Lancement :
    cp .env.example .env  # puis renseigner ANTHROPIC_API_KEY
    uv run python main.py
"""

import os
import json
from dotenv import load_dotenv
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

API_KEY = os.getenv("ANTHROPIC_API_KEY")

kb_path = os.path.join(os.path.dirname(__file__), "data", "kb.json")
with open(kb_path, "r", encoding="utf-8") as f:
    KB = json.load(f)


@tool
def lookup_in_kb(query: str) -> str:
    """Cherche une entrée dans la base de connaissances locale et renvoie son contenu."""
    normalized = query.strip().casefold()
    for key in KB:
        if key in normalized:
            return KB[key]
    return "Aucune entrée trouvée dans la base de connaissances pour ce terme."


@tool
def summarize(text: str, max_words: int) -> str:
    """Résume un texte selon un nombre maximum de mots."""
    llm = ChatAnthropic(model="claude-haiku-4-5", api_key=API_KEY)
    return llm.invoke(f"Résume en {max_words} mots maximum : {text}").content


SYSTEM_PROMPT = """Tu es un assistant qui aide à répondre à des questions à partir \
d'une base de connaissances locale. Utilise les outils disponibles pour chercher \
l'information puis donne ta réponse en français, claire et sourcée.

Style attendu : réponse courte, chaleureuse et naturelle, en texte brut. \
Pas d'emoji, pas de titres Markdown, pas de listes sauf si nécessaire, pas de texte technique. \
Explique simplement comme à un humain.

Question initiale : {input}"""


prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])


def build_agent():
    llm = ChatAnthropic(model="claude-haiku-4-5", api_key=API_KEY)
    tools = [lookup_in_kb, summarize]
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True)


def main():
    agent = build_agent()
    print("Assistant prêt. Posez une question (Ctrl+C pour quitter).")
    while True:
        try:
            user_input = input("\nQuestion: ").strip()
            if not user_input:
                continue
            answer = agent.invoke({"input": user_input})
            print(f"\nRéponse: {answer['output'][0]['text']}")
        except KeyboardInterrupt:
            print("\nÀ bientôt!")
            break


if __name__ == "__main__":
    main()
