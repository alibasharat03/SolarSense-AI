
from mcp.server import MCPServer
from tools.prediction_tool import predict_power
from tools.anomaly_tool import detect_anomaly

mcp = MCPServer("Solar Plant MCP Server")


@mcp.tool()
def power_prediction(
    irradiation: float,
    ambient_temperature: float,
    module_temperature: float
) -> dict:
    """Predict expected solar power generation."""

    return predict_power(
        irradiation,
        ambient_temperature,
        module_temperature
    )


@mcp.tool()
def anomaly_detection(
    irradiation: float,
    ambient_temperature: float,
    module_temperature: float,
    ac_power: float
) -> dict:
    """Detect abnormal solar plant performance."""

    return detect_anomaly(
        irradiation,
        ambient_temperature,
        module_temperature,
        ac_power
    )


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        port=8001
    )
