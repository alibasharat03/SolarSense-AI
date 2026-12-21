"""Test local tools, graph routing and vector retrieval with no provider traffic."""

import asyncio
from types import SimpleNamespace

from langchain_core.messages import AIMessage, ToolMessage

from agents import langgraph_agent
from mcp_agent import convert_tool
from rag import rag_tool


def test_graph_and_vector_search(monkeypatch):
    def embed_content(model, contents):
        vector = [1.0, 0.0] if "shading" in contents else [0.0, 1.0]
        return SimpleNamespace(embeddings=[SimpleNamespace(values=vector)])

    provider = SimpleNamespace(models=SimpleNamespace(embed_content=embed_content))
    monkeypatch.setattr(rag_tool, "get_client", lambda: provider)
    rag_tool.vector_store.cache_clear()

    class Model:
        def bind_tools(self, tools):
            assert len(tools) == 3
            return self

        def invoke(self, messages):
            if isinstance(messages[-1], ToolMessage):
                assert "Partial shading" in messages[-1].content
                return AIMessage(content="Verified retrieval")
            return AIMessage(
                content="",
                tool_calls=[
                    {
                        "id": "a",
                        "name": "search_knowledge_base",
                        "args": {"query": "shading"},
                    }
                ],
            )

    monkeypatch.setattr(langgraph_agent, "get_llm", Model)
    try:
        assert langgraph_agent.run_agent("shading") == "Verified retrieval"
    finally:
        rag_tool.vector_store.cache_clear()


def test_mcp_adapter():
    async def call_tool(name, args):
        assert name == "power_prediction" and args == {"irradiation": 1.0}
        return SimpleNamespace(
            isError=False, structuredContent={"expected_ac_power": 1200}
        )

    tool = SimpleNamespace(
        name="power_prediction",
        description="Predict AC power",
        inputSchema={
            "type": "object",
            "properties": {"irradiation": {"type": "number"}},
        },
    )
    adapter = convert_tool(SimpleNamespace(call_tool=call_tool), tool)
    assert asyncio.run(adapter.ainvoke({"irradiation": 1.0})) == {
        "expected_ac_power": 1200
    }
