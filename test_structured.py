
from pydantic import BaseModel
from google.genai import types

from llm.client import get_client, MODEL
from agents.solar_agent import run_agent


# 1. Define output structure
class SolarReport(BaseModel):
    expected_power: float
    actual_power: float
    status: str
    recommendation: str


if __name__ == "__main__":
    # 2. Get response from our existing agent
    user_prompt = """
    Analyze inverter performance.
    Irradiation is 0.8,
    ambient temperature is 30,
    module temperature is 45,
    actual AC power is 200.
    Predict expected power and detect anomalies.
    """

    agent_response = run_agent(user_prompt)


    # 3. Convert response into structured output
    response = get_client().models.generate_content(
        model=MODEL,
        contents=(
            "Convert this report into the required structure. "
            "Preserve the reported values. Do not invent data.\n"
            + agent_response
        ),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=SolarReport
        )
    )


    # 4. Validate response
    report = SolarReport.model_validate_json(response.text)


    # 5. Display JSON
    print(report.model_dump_json(indent=4))
