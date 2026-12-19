
import os

from rag.rag_tool import search_knowledge_base
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from llm.client import MODEL
from agents.solar_agent import SYSTEM_PROMPT, AVAILABLE_TOOLS


# 1. Initialize LLM
llm = ChatGoogleGenerativeAI(
    model=MODEL,
    api_key=os.getenv("GEMINI_API_KEY")
)


# 2. Create LangChain agent
agent = create_agent(
    model=llm,
    tools=[
        *AVAILABLE_TOOLS,
        search_knowledge_base
    ],
    system_prompt=SYSTEM_PROMPT + """
    Use search_knowledge_base for solar plant
    technical and troubleshooting questions.
    Base technical recommendations on retrieved
    information when available.
    """
)


# 3. Execute agent
def run_agent(user_prompt: str) -> str:

    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    })

    return response["messages"][-1].text
