"""Construction de l'agent : LLM + outils + prompt → AgentExecutor."""

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_anthropic import ChatAnthropic

from agent.prompts import AGENT_PROMPT
from config import ANTHROPIC_API_KEY, MODEL_NAME
from tools.kb_tool import lookup_in_kb
from tools.summarize_tool import summarize


def build_agent() -> AgentExecutor:
    llm = ChatAnthropic(model=MODEL_NAME, api_key=ANTHROPIC_API_KEY)
    tools = [lookup_in_kb, summarize]
    agent = create_tool_calling_agent(llm, tools, AGENT_PROMPT)
    return AgentExecutor(agent=agent, tools=tools, verbose=True)
