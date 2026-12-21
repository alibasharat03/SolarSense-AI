"""Only load reviewed model files. Verify the same bytes that joblib reads."""

import hashlib
import io
import json
import math
from pathlib import Path

import joblib


def load_verified(path: Path):
    manifest = json.loads((path.parent / "sha256.json").read_text())
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest[path.name]:
        raise ValueError("Model integrity check failed")
    return joblib.load(io.BytesIO(data))


def validate(irradiation, ambient, module, power=0.0):
    if not all(
        math.isfinite(x) and abs(x) <= 1e9
        for x in (irradiation, ambient, module, power)
    ):
        raise ValueError("Sensor value outside numeric limits")
    if irradiation <= 0 or power < 0:
        raise ValueError("Positive irradiation and nonnegative AC power required")
