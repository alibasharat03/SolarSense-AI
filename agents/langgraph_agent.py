from langchain_core.messages import SystemMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from agents.langchain_agent import get_llm
from agents.solar_agent import AVAILABLE_TOOLS, SYSTEM_PROMPT
from rag.rag_tool import search_knowledge_base

# 1. Available tools
tools = [*AVAILABLE_TOOLS, search_knowledge_base]


# 2. Gemini node
def gemini_node(state: MessagesState):

    response = (
        get_llm()
        .bind_tools(tools)
        .invoke(
            [
                SystemMessage(
                    content=SYSTEM_PROMPT
                    + """
        Use the knowledge base for technical
        and troubleshooting questions.
        """
                ),
                *state["messages"],
            ]
        )
    )

    return {"messages": [response]}


# 3. Create graph
workflow = StateGraph(MessagesState)


# 4. Add nodes
workflow.add_node("gemini", gemini_node)
workflow.add_node("tools", ToolNode(tools))


# 5. Connect nodes
workflow.add_edge(START, "gemini")

workflow.add_conditional_edges("gemini", tools_condition)

workflow.add_edge("tools", "gemini")


# 6. Compile graph
graph = workflow.compile()


# 7. Execute graph
def run_agent(user_prompt: str) -> str:

    response = graph.invoke(
        {"messages": [{"role": "user", "content": user_prompt}]},
        config={"recursion_limit": 11},
    )

    return response["messages"][-1].text
