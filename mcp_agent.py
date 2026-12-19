
import asyncio
from mcp import Client
from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from agents.langchain_agent import llm


# Convert MCP tool into LangChain tool
def convert_tool(client, mcp_tool):

    async def execute(**kwargs):
        result = await client.call_tool(
            mcp_tool.name, kwargs
        )
        if result.is_error:
            raise RuntimeError(str(result.content))

        return result.structured_content

    return StructuredTool.from_function(
        coroutine=execute,
        name=mcp_tool.name,
        description=mcp_tool.description or mcp_tool.name,
        args_schema=mcp_tool.input_schema
    )


async def main():

    async with Client("http://127.0.0.1:8001/mcp") as client:

        # Discover tools
        result = await client.list_tools()

        tools = [
            convert_tool(client, tool)
            for tool in result.tools
        ]

        # Create AI agent
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt="You are a solar plant AI assistant. Use available tools for predictions and anomaly detection."
        )

        while True:
            prompt = input("\nYou: ")

            if prompt.lower() in ["exit", "quit"]:
                break

            response = await agent.ainvoke({
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            })

            print("\nAgent:", response["messages"][-1].text)


asyncio.run(main())
