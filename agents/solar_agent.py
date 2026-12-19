
from llm.client import generate_with_tools
from tools.prediction_tool import predict_power
from tools.anomaly_tool import detect_anomaly


# Tool registration
AVAILABLE_TOOLS = [
    predict_power,
    detect_anomaly
]


# Agent instructions
SYSTEM_PROMPT = """
You are an intelligent solar power plant monitoring assistant.

Use the available tools to:
- Predict expected power generation.
- Detect abnormal inverter behavior.
- Analyze inverter performance.

Never invent sensor readings or tool results.
Ask for missing information.
Explain results in simple language.
Do not treat anomalies as confirmed faults.

For general questions, answer without using tools.
"""


def run_agent(user_prompt: str) -> str:

    return generate_with_tools(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        tools=AVAILABLE_TOOLS
    )
