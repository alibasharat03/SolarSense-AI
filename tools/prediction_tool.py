from functools import lru_cache
from pathlib import Path

import pandas as pd

from tools.models import load_verified, validate

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = BASE_DIR / "models" / "regression.joblib"


@lru_cache(maxsize=1)
def load_model():
    return load_verified(MODEL_PATH)


def predict_power(
    irradiation: float, ambient_temperature: float, module_temperature: float
) -> dict:
    """
    Predict expected solar inverter AC power
    based on environmental conditions.

    Args:
        irradiation: Solar irradiation, using the training dataset scale.
        ambient_temperature: Surrounding air temperature in Celsius.
        module_temperature: Solar panel temperature in Celsius.

    Returns:
        Dictionary containing expected AC power.
    """

    # 1. Input validation
    validate(irradiation, ambient_temperature, module_temperature)

    # 2. Model loading
    model = load_model()

    # 3. Feature transformation
    features = pd.DataFrame(
        [
            {
                "IRRADIATION": irradiation,
                "AMBIENT_TEMPERATURE": ambient_temperature,
                "MODULE_TEMPERATURE": module_temperature,
            }
        ]
    )

    # 4. Model inference
    prediction = float(model.predict(features)[0])

    # 5. Output postprocessing
    return {
        "irradiation": irradiation,
        "ambient_temperature": ambient_temperature,
        "module_temperature": module_temperature,
        "expected_ac_power": round(max(0.0, prediction), 2),
    }
