"""Prompts de l'agent — centralisés ici pour pouvoir les ajuster sans toucher au reste."""

from langchain_core.prompts import ChatPromptTemplate

SYSTEM_PROMPT: str = (
    "Tu es un assistant qui aide à répondre à des questions à partir d'une "
    "base de connaissances locale. Utilise les outils disponibles pour chercher "
    "l'information puis donne ta réponse en français, claire et sourcée."
)

AGENT_PROMPT: ChatPromptTemplate = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])
