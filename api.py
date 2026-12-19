import json
from tools.anomaly_tool import detect_anomaly
import pandas as pd
from pathlib import Path
from itertools import cycle
from fastapi import FastAPI
from pydantic import BaseModel
from agents.langgraph_agent import run_agent

app = FastAPI(title="Solar Power Plant AI")


class AgentRequest(BaseModel):
    prompt: str


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/agent")
def execute_agent(request: AgentRequest):
    response = run_agent(request.prompt)

    return {"response": response}

# Load historical sensor data
file_path = Path(__file__).parent / "data/processed/solar_plant_data.csv"

df = pd.read_csv(file_path)

# Select daylight readings
df = df[df["IRRADIATION"] > 0]

# Select required sensor values
columns = [
    "IRRADIATION",
    "AMBIENT_TEMPERATURE",
    "MODULE_TEMPERATURE",
    "AC_POWER"
]

sensor_readings = cycle(df[columns].to_dict("records"))


@app.get("/sensor-data")
def get_sensor_data():
    return next(sensor_readings)




class SensorReading(BaseModel):
    IRRADIATION: float
    AMBIENT_TEMPERATURE: float
    MODULE_TEMPERATURE: float
    AC_POWER: float


@app.post("/check-anomaly")
def check_anomaly(data: SensorReading):
    return detect_anomaly(
        data.IRRADIATION,
        data.AMBIENT_TEMPERATURE,
        data.MODULE_TEMPERATURE,
        data.AC_POWER
    )


ALERT_FILE = Path(__file__).parent / "data/alerts.jsonl"


class Alert(BaseModel):
    status: str
    message: str
    timestamp: str
    anomaly_score: float


@app.post("/alerts")
def save_alert(alert: Alert):

    with open(ALERT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(alert.model_dump()) + "\n")

    return {"message": "Alert saved successfully"}


@app.get("/alerts")
def get_alerts():

    if not ALERT_FILE.exists():
        return []

    with open(ALERT_FILE, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]

