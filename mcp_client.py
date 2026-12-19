
import asyncio
from mcp import Client


async def main():

    async with Client("http://127.0.0.1:8001/mcp") as client:

        # Discover available tools
        tools = await client.list_tools()

        for tool in tools.tools:
            print(tool.name)
            print(tool.description)

        # Execute prediction tool
        result = await client.call_tool(
            "power_prediction",
            {
                "irradiation": 0.8,
                "ambient_temperature": 30,
                "module_temperature": 45
            }
        )

        print("\nPrediction Result:")
        print(result.structured_content)


asyncio.run(main())
