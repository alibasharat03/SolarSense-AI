import os
from pathlib import Path

from streamlit.testing.v1 import AppTest


def check_dashboard():
    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "streamlit_app.py"),
        default_timeout=45,
    )
    app.query_params["view"] = "classic"
    app.run()
    assert not app.exception and not app.error
    assert [m.value for m in app.metric] == ["7,722", "189", "2.45%", "22"]
    app.selectbox[1].set_value("Last 1 day").run()
    assert int(app.metric[0].value.replace(",", "")) < 7722
    app.radio[0].set_value("Sensor analysis").run()
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert app.metric[1].value == "1,014.67"
    assert app.metric[2].value == "Anomaly"
    assert float(app.metric[3].value) < 0
    assert "1014.67" in app.text[0].value
    app.radio[0].set_value("AI assistant").run()
    app.chat_input[0].set_value("temperature").run()
    assert not app.exception and not app.error
    assert "photovoltaic efficiency" in app.text[-1].value
    app.radio[0].set_value("Alert center").run()
    assert not app.exception and not app.error
    assert app.metric[0].value == "1"
    if os.getenv("SOLAR_STANDALONE") != "true":
        assert "474.67" in app.text[-1].value


def test_standalone(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("SOLAR_STANDALONE", "true")
    check_dashboard()


def check_interactive():
    import json

    from streamlit.components.v2.bidi_component.main import _make_trigger_id
    from streamlit.proto.WidgetStates_pb2 import WidgetStates

    app = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "streamlit_app.py"),
        default_timeout=50,
    ).run()
    assert not app.exception
    component = app.get("bidi_component")[0].proto
    assert len(json.loads(component.json)["rows"]) == 7722

    def action(kind, payload):
        event = {"kind": kind, "payload": payload, "nonce": kind}
        widgets = WidgetStates()
        widgets.widgets.add(
            id=_make_trigger_id(component.id, "events"),
            json_trigger_value=json.dumps([{"event": "action", "value": event}]),
        )
        app._run(widgets)
        assert not app.exception
        response = app.session_state["solar_reply"]
        assert response["kind"] == kind
        return response

    result = action(
        "analyze",
        {
            "IRRADIATION": 0.8,
            "AMBIENT_TEMPERATURE": 30,
            "MODULE_TEMPERATURE": 45,
            "AC_POWER": 200,
        },
    )
    assert result["report"]["model"]["expected_ac_power"] == 1014.67
    assert "1014.67" in result["report"]["text"]
    assert "efficiency" in action("ask", {"question": "module temperature"})["text"]
    assert len(action("alerts", {})["alerts"]) == 1
    action("clear", {})
    assert app.session_state["solar_chat"] == []
    assert "error" in action("analyze", {"IRRADIATION": -1})


def test_interactive_dashboard(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("SOLAR_STANDALONE", "true")
    check_interactive()

def test_standalone_gemini(monkeypatch):
    from agents import langgraph_agent
    import api

    calls = []
    monkeypatch.setenv("SOLAR_STANDALONE", "true")
    monkeypatch.setenv("GEMINI_API_KEY", "server-only-fixture")
    monkeypatch.setattr(langgraph_agent, "run_agent", lambda q: calls.append(q) or "Provider reply")
    api.agent_calls.clear()
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "streamlit_app.py"), default_timeout=45)
    app.query_params["view"] = "classic"
    app.run()
    app.radio[0].set_value("AI assistant").run()
    app.chat_input[0].set_value("What causes shading?").run()
    assert not app.exception and "Provider reply" in app.text[-1].value
    assert "What causes shading?" in calls[-1]
    app.chat_input[0].set_value("Explain further").run()
    assert "Provider reply" in calls[-1]
    app.radio[0].set_value("Sensor analysis").run()
    app.button[0].click().run()
    assert "is_anomaly=True" in calls[-1] and not app.exception
    assert app.metric[1].value == "1,014.67"
    assert "server-only-fixture" not in str(app.main)
    api.agent_calls.clear()
