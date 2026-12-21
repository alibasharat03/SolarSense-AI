"""Independent local MCP route to the ML tools."""

import asyncio
from contextlib import asynccontextmanager

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


@asynccontextmanager
async def solar_session(url="http://127.0.0.1:8001/mcp"):
    async with streamable_http_client(url) as (reader, writer, _):
        async with ClientSession(reader, writer) as client:
            await client.initialize()
            yield client


async def main():
    async with solar_session() as client:
        for tool in (await client.list_tools()).tools:
            print(tool.name, tool.description)
        args = {"irradiation": 0.8, "ambient_temperature": 30, "module_temperature": 45}
        for name in ["power_prediction", "anomaly_detection"]:
            if name == "anomaly_detection":
                args["ac_power"] = 200
            result = await client.call_tool(name, args)
            if result.isError:
                raise RuntimeError(f"{name} failed")
            if not result.structuredContent:
                raise RuntimeError(f"{name} did not return a structured result")
            print(name, result.structuredContent)


if __name__ == "__main__":
    asyncio.run(main())
