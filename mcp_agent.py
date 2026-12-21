import asyncio

from langchain.agents import create_agent
from langchain_core.tools import StructuredTool

from agents.langchain_agent import get_llm
from mcp_client import solar_session


# Convert MCP tool into LangChain tool
def convert_tool(client, mcp_tool):

    async def execute(**kwargs):
        result = await client.call_tool(mcp_tool.name, kwargs)
        if result.isError:
            raise RuntimeError(str(result.content))

        return result.structuredContent

    return StructuredTool.from_function(
        coroutine=execute,
        name=mcp_tool.name,
        description=mcp_tool.description or mcp_tool.name,
        args_schema=mcp_tool.inputSchema,
    )


async def main():

    async with solar_session() as client:
        # Discover tools
        result = await client.list_tools()

        tools = [convert_tool(client, tool) for tool in result.tools]

        # Create AI agent
        agent = create_agent(
            model=get_llm(),
            tools=tools,
            system_prompt="You are a solar plant AI assistant. Use available tools for predictions and anomaly detection.",
        )

        while True:
            prompt = input("\nYou: ")

            if prompt.lower() in ["exit", "quit"]:
                break

            response = await agent.ainvoke(
                {"messages": [{"role": "user", "content": prompt}]},
                config={"recursion_limit": 11},
            )

            print("\nAgent:", response["messages"][-1].text)


if __name__ == "__main__":
    asyncio.run(main())
