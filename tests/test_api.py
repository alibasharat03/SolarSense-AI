import hashlib
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import api
from tools.models import load_verified

READING = dict(
    IRRADIATION=0.8, AMBIENT_TEMPERATURE=30, MODULE_TEMPERATURE=45, AC_POWER=200
)
ALERT = dict(
    status="ANOMALY",
    message="Inspect readings",
    timestamp="2026-01-01T12:00:00Z",
    anomaly_score=-0.01,
)


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("SOLAR_API_KEY", "a" * 64)
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr(api, "ALERT_FILE", tmp_path / "state" / "alerts.jsonl")
    api.agent_calls.clear()
    api.sensor_readings.cache_clear()
    with TestClient(api.app, headers={"X-Solar-Key": "a" * 64}) as client:
        yield client


def test_fail_closed(client, monkeypatch):
    assert client.get("/health").json()["agent"] == "local"
    client.headers.pop("X-Solar-Key")
    for path in ["/alerts", "/sensor-data"]:
        assert client.get(path).status_code == 401
    for path in ["/alerts", "/check-anomaly", "/agent"]:
        assert client.post(path, json={}).status_code == 401
    monkeypatch.delenv("SOLAR_API_KEY")
    assert client.get("/alerts").status_code == 503


@pytest.mark.parametrize(
    "update",
    [
        {"AC_POWER": -1},
        {"IRRADIATION": 0},
        {"MODULE_TEMPERATURE": "nan"},
        {"AC_POWER": True},
        {"IRRADIATION": 1e100},
        {"unknown": 12},
    ],
)
def test_invalid_readings(client, update):
    assert client.post("/check-anomaly", json=READING | update).status_code == 422


def test_models(client):
    response = client.post("/check-anomaly", json=READING).json()
    assert response["expected_ac_power"] == 1014.67
    assert response["is_anomaly"] and response["anomaly_score"] < 0
    first = client.get("/sensor-data").json()
    assert first["IRRADIATION"] > 0
    assert not client.post("/check-anomaly", json=first).json()["is_anomaly"]


def test_alerts(client):
    assert client.get("/alerts").json() == []
    assert client.post("/alerts", json=ALERT | {"timestamp": "bad"}).status_code == 422
    assert client.post("/alerts", json=ALERT).status_code == 200
    with api.ALERT_FILE.open("a") as f:
        f.write("bad row\n")
    assert client.get("/alerts").json() == [ALERT]


def test_local_report_and_limits(client):
    assert client.post("/agent", json={"prompt": "  "}).status_code == 422
    assert client.post("/agent", json={"prompt": "x" * 20001}).status_code == 422
    assert client.post("/agent", json={"prompt": "x" * 140000}).status_code == 413
    result = client.post("/agent", json={"prompt": "dust", "reading": READING}).json()
    assert "1014.67" in result["response"] and "Dust accumulation" in result["response"]
    api.agent_calls.extend([api.monotonic()] * 12)
    assert client.post("/agent", json={"prompt": "test"}).status_code == 429


def test_provider_errors_are_private(client, monkeypatch):
    from agents import langgraph_agent

    def fail(prompt):
        raise RuntimeError("private-provider-details")

    monkeypatch.setenv("GEMINI_API_KEY", "dummy")
    monkeypatch.setattr(langgraph_agent, "run_agent", fail)
    result = client.post("/agent", json={"prompt": "dust"})
    assert result.status_code == 502 and "private-provider-details" not in result.text


def test_refuse_modified_model(tmp_path):
    (tmp_path / "sha256.json").write_text(
        json.dumps({"bad": hashlib.sha256(b"ok").hexdigest()})
    )
    (tmp_path / "bad").write_bytes(b"bad")
    with pytest.raises(ValueError, match="integrity"):
        load_verified(tmp_path / "bad")


def test_workflow_exports():
    for file in Path("automation").glob("*.json"):
        workflow = json.loads(file.read_text())
        assert not workflow["pinData"] and not workflow["active"]
        for node in workflow["nodes"]:
            if node["type"].endswith(("httpRequest", "webhook")):
                assert node["credentials"]["httpHeaderAuth"]["id"]


def test_nonfinite_json_is_rejected_without_reflecting_input(client):
    result = client.post(
        "/check-anomaly",
        content='{"IRRADIATION":1e400}',
        headers={"Content-Type": "application/json"},
    )
    assert result.status_code == 422
    assert "1e400" not in result.text


def test_secret_placeholders_stay_empty():
    from dotenv import dotenv_values

    values = dotenv_values(".env.example")
    for name in (
        "GEMINI_API_KEY",
        "SOLAR_API_KEY",
        "SOLAR_WEBHOOK_KEY",
        "N8N_ENCRYPTION_KEY",
    ):
        assert values.get(name) == "", f"Remove the credential from {name}"
