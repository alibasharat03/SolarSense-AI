"""Single-worker historical replay API. All data routes require a server key."""

import logging
import os
from collections import deque
from functools import lru_cache
from itertools import cycle
from pathlib import Path
from secrets import compare_digest
from threading import BoundedSemaphore, Lock
from time import monotonic

import pandas as pd
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Security
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

from config import ROOT
from tools.anomaly_tool import detect_anomaly
from tools.prediction_tool import predict_power

app = FastAPI(title="SolarSense AI")
logger = logging.getLogger(__name__)
ALERT_FILE = Path(os.getenv("SOLAR_ALERT_FILE") or ROOT / "data/alerts.jsonl")
alert_lock = Lock()
sensor_lock = Lock()
agent_lock = Lock()
agent_slots = BoundedSemaphore(2)
agent_calls = deque()
api_header = APIKeyHeader(name="X-Solar-Key", auto_error=False)


def authorize(key: str | None = Security(api_header)):
    expected = os.getenv("SOLAR_API_KEY", "")
    if len(expected) < 32:
        raise HTTPException(503, "API authentication is not configured")
    if not key or not compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid service credentials")


routes = APIRouter(dependencies=[Depends(authorize)])


@app.exception_handler(RequestValidationError)
async def invalid_payload(request: Request, exc: RequestValidationError):
    # Never reflect raw prompts, malformed JSON or non-finite numbers.
    return JSONResponse(
        {"detail": "Invalid request. Check the input schema."}, status_code=422
    )


@app.middleware("http")
async def limit_body(request: Request, call_next):
    if request.method == "POST":
        size = request.headers.get("content-length", "")
        if not size.isdecimal() or len(size) > 6 or int(size) > 131072:
            return JSONResponse(
                {"detail": "Invalid or excessive request size"}, status_code=413
            )
    return await call_next(request)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "agent": "gemini" if os.getenv("GEMINI_API_KEY", "").strip() else "local",
    }


class InputModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid", allow_inf_nan=False, str_strip_whitespace=True
    )


class SensorReading(InputModel):
    IRRADIATION: float = Field(gt=0, le=1e9, strict=True)
    AMBIENT_TEMPERATURE: float = Field(ge=-1e9, le=1e9, strict=True)
    MODULE_TEMPERATURE: float = Field(ge=-1e9, le=1e9, strict=True)
    AC_POWER: float = Field(ge=0, le=1e9, strict=True)


class AgentRequest(InputModel):
    prompt: str = Field(min_length=1, max_length=20000)
    reading: SensorReading | None = None


class Alert(InputModel):
    status: str = Field(min_length=1, max_length=80)
    message: str = Field(min_length=1, max_length=32000)
    timestamp: AwareDatetime
    anomaly_score: float


def local_report(request):
    from rag.rag_tool import local_search

    reading = request.reading
    summary = "Local knowledge search (Gemini disabled)."
    if reading:
        prediction = predict_power(
            reading.IRRADIATION, reading.AMBIENT_TEMPERATURE, reading.MODULE_TEMPERATURE
        )
        expected = prediction["expected_ac_power"]
        summary += (
            f"\n\nExpected AC power {expected:.2f}, actual {reading.AC_POWER:.2f}, "
            f"residual {reading.AC_POWER - expected:+.2f} in dataset units. "
            "A statistical outlier alone cannot confirm a fault."
        )
    return summary + "\n\n" + local_search(request.prompt)


@routes.post("/agent")
def execute_agent(request: AgentRequest):
    if not agent_slots.acquire(blocking=False):
        raise HTTPException(429, "Agent is busy")
    try:
        with agent_lock:
            now = monotonic()
            while agent_calls and agent_calls[0] <= now - 60:
                agent_calls.popleft()
            if len(agent_calls) >= 12:
                raise HTTPException(429, "Please wait before requesting more analyses")
            agent_calls.append(now)
        if health()["agent"] == "local":
            return {"response": local_report(request), "mode": "local"}
        from agents.langgraph_agent import run_agent

        response = run_agent(request.prompt)
        if not response or not response.strip():
            raise ValueError("Empty agent response")
        return {"response": response, "mode": "gemini"}
    except HTTPException:
        raise
    except Exception as exc:
        logger.warning("Analysis unavailable (%s)", type(exc).__name__)
        raise HTTPException(502, "Analysis service unavailable") from None
    finally:
        agent_slots.release()


@lru_cache(maxsize=1)
def sensor_readings():
    columns = list(SensorReading.model_fields)
    df = pd.read_csv(ROOT / "data/processed/solar_plant_data.csv", usecols=columns)
    daylight = df.loc[df["IRRADIATION"] > 0, columns].dropna()
    if daylight.empty:
        raise HTTPException(503, "No daylight sensor data")
    return cycle(daylight.to_dict("records"))


@routes.get("/sensor-data", response_model=SensorReading)
def get_sensor_data():
    with sensor_lock:
        return next(sensor_readings())


@routes.post("/check-anomaly")
def check_anomaly(data: SensorReading):
    args = (data.IRRADIATION, data.AMBIENT_TEMPERATURE, data.MODULE_TEMPERATURE)
    result = detect_anomaly(*args, data.AC_POWER)
    result["expected_ac_power"] = predict_power(*args)["expected_ac_power"]
    return result


@routes.post("/alerts")
def save_alert(alert: Alert):
    with alert_lock:
        ALERT_FILE.parent.mkdir(parents=True, exist_ok=True)
        with ALERT_FILE.open("a", encoding="utf-8") as file:
            file.write(alert.model_dump_json() + "\n")
    return {"message": "Alert saved successfully"}


@routes.get("/alerts", response_model=list[Alert])
def get_alerts():
    alerts = []
    with alert_lock:
        if ALERT_FILE.exists():
            with ALERT_FILE.open(encoding="utf-8") as file:
                for i, line in enumerate(file, 1):
                    try:
                        if line.strip():
                            alerts.append(Alert.model_validate_json(line))
                    except ValidationError:
                        logger.warning("Skipping malformed alert at line %d", i)
    return alerts


app.include_router(routes)
