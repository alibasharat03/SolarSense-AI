import json

from tools.prediction_tool import predict_power
from tools.anomaly_tool import detect_anomaly
from llm.client import generate_response


if __name__ == "__main__":
    # 1. Simulated sensor readings

    irradiation = 0.8
    ambient_temperature = 30.0
    module_temperature = 45.0
    actual_ac_power = 200.0

    # 2. Execute ML prediction tool

    prediction = predict_power(
        irradiation,
        ambient_temperature,
        module_temperature
    )

    # 3. Execute ML anomaly detection tool

    anomaly = detect_anomaly(
        irradiation,
        ambient_temperature,
        module_temperature,
        actual_ac_power
    )

    # 4. Calculate performance metrics

    expected_power = prediction["expected_ac_power"]

    report = {
        "prediction": prediction,
        "anomaly_detection": anomaly,
        "power_residual": round(
            actual_ac_power - expected_power, 2
        ),
        "power_shortfall_percentage": round(
            max(0, expected_power - actual_ac_power)
            / expected_power * 100, 2
        ) if expected_power > 0 else None
    }

    # 5. Define system prompt

    system_prompt = """
    You are an intelligent solar power plant
    monitoring assistant.

    Analyze the machine learning results provided.

    Explain:
    1. Operational status
    2. Power generation performance
    3. Possible causes of underperformance
    4. Recommended investigation steps

    Do not invent sensor readings.
    Distinguish possible causes from confirmed faults.
    Recommend only safe, non-invasive checks.
    """

    # 6. Inject ML results into the user prompt

    user_prompt = f"""
    Analyze the following machine learning results:

    {json.dumps(report, indent=4)}
    """

    # 7. Send the report to Gemini

    response = generate_response(
        system_prompt,
        user_prompt
    )

    # 8. Display results

    print("\n===== MACHINE LEARNING RESULTS =====")
    print(json.dumps(report, indent=4))

    print("\n===== AI ANALYSIS =====")
    print(response)