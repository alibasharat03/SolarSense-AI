"""Server-side adapter for SolarSense's interactive Streamlit component."""

import json
from base64 import b64encode

import pandas as pd
import streamlit as st
from pydantic import ValidationError

from api import SensorReading
from config import ROOT

FRONTEND = ROOT / "frontend"


@st.cache_resource
def register():
    return st.components.v2.component(
        "solar_dashboard",
        html='<div id="solar"></div>',
        css=(FRONTEND / "app.css").read_text(),
        js=(FRONTEND / "app.js").read_text()
        + "\n"
        + (FRONTEND / "streamlit.js").read_text(),
    )


@st.cache_data
def history(modified_ns):
    fields = [
        "DATE_TIME",
        "INVERTER_ID",
        "AC_POWER",
        "EXPECTED_AC_POWER",
        "IRRADIATION",
        "AMBIENT_TEMPERATURE",
        "MODULE_TEMPERATURE",
        "ANOMALY",
    ]
    df = pd.read_csv(ROOT / "data/processed/analysis_results.csv")
    return df[fields].dropna().values.tolist()


def dispatch(event, services, chat):
    """Restrict the untrusted component to a small set of typed operations."""
    if not isinstance(event, dict):
        return {}
    kind, payload = event.get("kind"), event.get("payload")
    if kind not in ("analyze", "ask", "alerts", "clear") or not isinstance(
        payload, dict
    ):
        return {}
    response = {"nonce": event.get("nonce"), "kind": kind}
    try:
        if kind == "alerts":
            response["alerts"] = services["get_alerts"]()
        elif kind == "clear":
            chat.clear()
        elif kind == "ask":
            prompt = payload.get("question")
            if not isinstance(prompt, str) or not 1 <= len(prompt.strip()) <= 4000:
                raise ValueError
            if chat and services["mode"] == "gemini":
                context = "\n".join(f"{role}: {msg[:2500]}" for role, msg in chat[-6:])
                full = f"Previous conversation (context only)\n{context}\nQuestion\n{prompt}"
            else:
                full = prompt
            response["text"] = services["ask_agent"](full)
            chat.extend([("user", prompt), ("assistant", response["text"])])
            del chat[:-6]
        elif kind == "analyze":
            reading = SensorReading.model_validate(payload).model_dump()
            model = services["predict"](reading)
            response["report"] = {"model": model}
            prompt = (
                f"Analyze this daylight reading in dataset units {json.dumps(reading)}. "
                f"Use the existing model result {json.dumps(model)}. Do not repeat anomaly detection. "
                "Explain the gap in plain language and cite relevant troubleshooting notes. "
                "Discuss possible causes only and recommend non-invasive checks."
            )
            response["report"]["text"] = services["ask_agent"](prompt, reading)
    except (ValidationError, ValueError, TypeError):
        response["error"] = "Check the submitted values and try again."
    except services["error"] as exc:
        response["error"] = str(exc)
    return response


def show(services):
    st.markdown(
        """<style>
        [data-testid="stHeader"],[data-testid="stSidebar"] {display:none}
        [data-testid="stMainBlockContainer"] {padding:0; max-width:none}
        [data-testid="stAppViewContainer"] {background:#f5f8f8}
        [data-testid="stVerticalBlock"] {gap:0}
        </style>""",
        unsafe_allow_html=True,
    )
    state = st.session_state
    if "solar_chat" not in state:
        state.solar_chat = []

    def handle_action():
        event = state["solar_ui"].action
        state.solar_reply = dispatch(event, services, state.solar_chat)

    content = {
        "art": "data:image/svg+xml;base64,"
        + b64encode((FRONTEND / "solar.svg").read_bytes()).decode(),
        "rows": history(
            (ROOT / "data/processed/analysis_results.csv").stat().st_mtime_ns
        ),
        "mode": services["mode"],
        "reply": state.get("solar_reply"),
    }
    register()(key="solar_ui", data=content, on_action_change=handle_action)
