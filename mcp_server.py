from typing import Any

from mcp.server.fastmcp import FastMCP

from tools.anomaly_tool import detect_anomaly
from tools.prediction_tool import predict_power

mcp = FastMCP(
    "Solar Plant MCP Server",
    host="127.0.0.1",
    port=8001,
    stateless_http=True,
    json_response=True,
)


@mcp.tool()
def power_prediction(
    irradiation: float, ambient_temperature: float, module_temperature: float
) -> dict[str, Any]:
    """Predict expected solar power generation."""

    return predict_power(irradiation, ambient_temperature, module_temperature)


@mcp.tool()
def anomaly_detection(
    irradiation: float,
    ambient_temperature: float,
    module_temperature: float,
    ac_power: float,
) -> dict[str, Any]:
    """Detect abnormal solar plant performance."""

    return detect_anomaly(
        irradiation, ambient_temperature, module_temperature, ac_power
    )


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
    )
