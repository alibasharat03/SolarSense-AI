import json

from tools.prediction_tool import predict_power
from tools.anomaly_tool import detect_anomaly


if __name__ == "__main__":
    # Simulated sensor readings
    irradiation = 0.8
    ambient_temperature = 30.0
    module_temperature = 45.0
    actual_ac_power = 200.0

    # Predict expected power
    prediction = predict_power(
        irradiation,
        ambient_temperature,
        module_temperature
    )

    # Detect anomalies
    anomaly = detect_anomaly(
        irradiation,
        ambient_temperature,
        module_temperature,
        actual_ac_power
    )

    expected_power = prediction["expected_ac_power"]

    # Combine results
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

    print("\n===== POWER PLANT ANALYSIS =====")
    print(json.dumps(report, indent=4))