from functools import lru_cache

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.solar_agent import AVAILABLE_TOOLS, SYSTEM_PROMPT
from config import MODEL, gemini_key
from rag.rag_tool import search_knowledge_base


@lru_cache(maxsize=1)
def get_llm():
    return ChatGoogleGenerativeAI(
        model=MODEL,
        api_key=gemini_key(),
        request_timeout=25,
        retries=1,
        max_tokens=2048,
    )


@lru_cache(maxsize=1)
def get_agent():
    return create_agent(
        model=get_llm(),
        tools=[*AVAILABLE_TOOLS, search_knowledge_base],
        system_prompt=SYSTEM_PROMPT
        + """
        Use search_knowledge_base for solar plant troubleshooting.
        Base technical recommendations on retrieved information when available.
        """,
    )


def run_agent(user_prompt: str) -> str:
    response = get_agent().invoke(
        {"messages": [{"role": "user", "content": user_prompt}]},
        config={"recursion_limit": 11},
    )
    return response["messages"][-1].text
