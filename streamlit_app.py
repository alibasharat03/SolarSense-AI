"""Historical monitoring dashboard and authenticated service client."""
import os
from datetime import datetime
from urllib.parse import urlsplit

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

from config import ROOT

BASE = ROOT
STANDALONE = os.getenv("SOLAR_STANDALONE", "").lower() == "true"
API = os.getenv("SOLAR_API_URL", "http://127.0.0.1:8000").rstrip("/")
WEBHOOK = os.getenv("SOLAR_WEBHOOK_URL", "http://localhost:5678/webhook/solar-analysis")
DATA = BASE / "data" / "processed" / "analysis_results.csv"
TEAL, BLUE, AMBER, RED, INK = "#087F73", "#2563EB", "#D97706", "#DC2626", "#142D3A"

st.set_page_config(page_title="SolarSense AI", page_icon="☀️", layout="wide", initial_sidebar_state="expanded" if st.query_params.get("view") == "classic" else "collapsed")
st.markdown("""
<style>
.block-container {max-width: 1280px; padding-top: 2rem; padding-bottom: 2rem;}
[data-testid="stSidebar"] {border-right: 1px solid rgba(125,150,160,.18);}
.hero {background: linear-gradient(112deg,#102C3A 0%,#12544F 72%,#087F73 100%);border-radius:20px;padding:29px 32px;color:#fff;margin-bottom:20px;box-shadow:0 8px 26px #0a38331a;}
.hero h1 {font-size:2.45rem;line-height:1.13;margin:10px 0 8px;color:#fff;letter-spacing:-.045em;font-weight:750;}
.hero p {color:#D9EEE9;margin:0;max-width:700px;font-size:1rem;line-height:1.6;}
.eyebrow {font-size:.73rem;font-weight:700;letter-spacing:.16em;color:#B2F1D9;text-transform:uppercase;}
.brand {font-size:1.4rem;font-weight:780;letter-spacing:-.045em;margin:0 0 .25rem;}
.brand span {color:#087F73;}
.kicker {font-size:.72rem;letter-spacing:.13em;font-weight:700;text-transform:uppercase;opacity:.65;margin:1rem 0 .25rem;}
[data-testid="stMetric"] {border:1px solid rgba(125,150,160,.24);padding:17px 19px;border-radius:15px;background:rgba(125,150,160,.035);min-height:108px;}
[data-testid="stMetricValue"] {font-weight:730;letter-spacing:-.035em;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:16px;}
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {border-radius:10px;font-weight:600;min-height:42px;}
[data-testid="stChatMessage"] {border-radius:14px;}
.footer {border-top:1px solid rgba(125,150,160,.25);padding-top:16px;margin-top:34px;font-size:.78rem;opacity:.7;}
@media(max-width:640px) {.hero {padding:22px 20px;} .hero h1 {font-size:1.75rem;} .block-container {padding-top:1.1rem;}}
</style>
""", unsafe_allow_html=True)

class ServiceError(Exception):
    pass


def request_json(method, url, payload=None, timeout=15):
    """One HTTP request; do not silently retry POSTs that may execute an agent."""
    try:
        endpoint = urlsplit(url)
        if endpoint.scheme != "https" and not (
            endpoint.scheme == "http" and endpoint.hostname in {"127.0.0.1", "localhost", "api", "n8n"}
        ):
            raise ServiceError("Remote services require HTTPS.")
        if url == WEBHOOK:
            headers = {"X-Solar-Webhook": os.getenv("SOLAR_WEBHOOK_KEY", "")}
        elif url.startswith(API + "/"):
            headers = {"X-Solar-Key": os.getenv("SOLAR_API_KEY", "")}
        else:
            raise ServiceError("Unknown service URL")
        r = requests.request(method, url, headers=headers, json=payload,
                             timeout=timeout, allow_redirects=False)
    except requests.Timeout as exc:
        raise ServiceError("The service timed out. Check the FastAPI / n8n terminals before retrying.") from exc
    except requests.RequestException as exc:
        raise ServiceError("Could not connect. Make sure FastAPI and n8n are running and the URLs are correct.") from exc
    if not 200 <= r.status_code < 300:
        if r.status_code == 404 and url == WEBHOOK:
            raise ServiceError("Webhook not found (404). Publish Solar Plant User Analysis in n8n and confirm its Production URL.")
        if r.status_code == 429:
            raise ServiceError("Analysis is busy. Please retry in a minute.")
        raise ServiceError(f"Service returned HTTP {r.status_code}.")
    try:
        return r.json()
    except ValueError as exc:
        raise ServiceError("The service did not return JSON. Check the webhook response settings.") from exc


def ask_agent(prompt, reading=None):
    payload = {"prompt": prompt, "reading": reading}
    if STANDALONE:
        from api import AgentRequest, execute_agent, health, local_report
        from fastapi import HTTPException

        request = AgentRequest(**payload)
        if health()["agent"] == "local":
            return local_report(request)
        try:
            return execute_agent(request)["response"]
        except HTTPException as exc:
            if exc.status_code == 429:
                raise ServiceError("Gemini is busy. Please retry in a minute.") from None
            raise ServiceError("Gemini did not respond. Check the server key, model and quota.") from None
    result = request_json("POST", WEBHOOK, payload, timeout=180)
    if isinstance(result, list) and len(result) == 1:
        result = result[0]
    if not isinstance(result, dict) or not isinstance(result.get("response"), str) or not result["response"].strip():
        raise ServiceError("Expected a JSON object with a non-empty 'response' field. In n8n, use When Last Node Finishes / First Entry JSON.")
    return result["response"]


def get_alerts():
    if STANDALONE:
        import json
        return [json.loads(line) for line in (ROOT / "data/example-alerts.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    result = request_json("GET", f"{API}/alerts", timeout=5)
    if not isinstance(result, list) or not all(isinstance(x, dict) for x in result):
        raise ServiceError("GET /alerts did not return the expected list of alert objects.")
    return result


def backend_mode():
    if STANDALONE:
        from api import health
        return "gemini" if health()["agent"] == "gemini" else "standalone"
    return remote_mode(API)


@st.cache_data(ttl=15, show_spinner=False)
def remote_mode(api_url):
    try:
        result = request_json("GET", f"{api_url}/health", timeout=3)
        if isinstance(result, dict) and result.get("status") == "healthy":
            return result.get("agent", "unknown")
        return None
    except ServiceError:
        return None


@st.cache_data(show_spinner=False)
def load_history(path, modified):
    df = pd.read_csv(path)
    required = {"DATE_TIME", "INVERTER_ID", "AC_POWER", "EXPECTED_AC_POWER", "ANOMALY"}
    if not required.issubset(df.columns):
        raise ValueError("Missing expected historical result columns: " + ", ".join(sorted(required - set(df.columns))))
    df["DATE_TIME"] = pd.to_datetime(df["DATE_TIME"], errors="coerce")
    for col in ("AC_POWER", "EXPECTED_AC_POWER"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    labels = df["ANOMALY"].astype(str).str.strip().str.lower()
    df["flagged"] = labels.map({"true": True, "false": False, "1": True, "0": False, "1.0": True, "0.0": False})
    return df.dropna(subset=["DATE_TIME", "AC_POWER", "EXPECTED_AC_POWER", "flagged", "INVERTER_ID"]).sort_values("DATE_TIME")


def hero(tag, heading, subtitle):
    # Only static strings are passed to this HTML helper.
    st.markdown(f'<div class="hero"><div class="eyebrow">{tag}</div><h1>{heading}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def style_chart(fig, height=345):
    fig.update_layout(height=height, margin=dict(l=8, r=12, t=15, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Arial, sans-serif", size=12), legend=dict(orientation="h", y=1.12, x=0), hovermode="x unified")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(125,150,160,.20)", zeroline=False)
    return fig


def overview():
    hero("Operations overview · Historical simulation", "Solar plant intelligence", "Monitor performance, investigate unusual behavior and turn sensor data into actionable insights.")
    st.caption("Historical model evaluation data • Not a live solar plant feed")
    try:
        df = load_history(str(DATA), DATA.stat().st_mtime_ns)
        if df.empty:
            raise ValueError("No usable historical records found.")
    except (OSError, ValueError) as exc:
        st.warning(f"Historical dataset unavailable: {exc}")
        return
    left, right = st.columns([2, 1])
    with left:
        inverter = st.selectbox("Inverter", ["All inverters"] + sorted(df["INVERTER_ID"].astype(str).unique().tolist()))
    with right:
        days = st.selectbox("Historical period", ["All available dates", "Last 3 days", "Last 1 day"])
    view = df if inverter == "All inverters" else df[df["INVERTER_ID"].astype(str) == inverter]
    if days != "All available dates":
        n = 3 if days == "Last 3 days" else 1
        view = view[view["DATE_TIME"] >= df["DATE_TIME"].max() - pd.Timedelta(days=n)]
    if view.empty:
        st.info("No records for this filter.")
        return
    flagged = int(view["flagged"].sum())
    cols = st.columns(4)
    cols[0].metric("Sensor records", f"{len(view):,}")
    cols[1].metric("Flagged readings", f"{flagged:,}")
    cols[2].metric("Anomaly rate", f"{flagged / len(view):.2%}")
    cols[3].metric("Inverters", int(view["INVERTER_ID"].nunique()))
    st.caption(f"Selected period: {view['DATE_TIME'].min():%d %b %Y} – {view['DATE_TIME'].max():%d %b %Y} · flagged readings are model classifications, not confirmed faults.")
    a, b = st.columns([2.1, 1])
    with a:
        with st.container(border=True):
            st.subheader("Power generation trend")
            st.caption("Average per inverter at each timestamp; original dataset power units.")
            trend = view.groupby("DATE_TIME", as_index=False)[["AC_POWER", "EXPECTED_AC_POWER"]].mean()
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=trend.DATE_TIME, y=trend.EXPECTED_AC_POWER, name="Expected", line=dict(color=TEAL, width=2.5)))
            fig.add_trace(go.Scatter(x=trend.DATE_TIME, y=trend.AC_POWER, name="Actual", line=dict(color=BLUE, width=2)))
            fig.update_yaxes(title_text="Power (dataset units)")
            st.plotly_chart(style_chart(fig), width="stretch", config={"displayModeBar": False})
    with b:
        with st.container(border=True):
            st.subheader("Reading health")
            st.caption("Isolation Forest classifications")
            pie = go.Figure(go.Pie(labels=["Normal", "Flagged"], values=[len(view)-flagged, flagged], hole=.72, marker=dict(colors=[TEAL, AMBER]), textinfo="none", hovertemplate="%{label}: %{value:,}<extra></extra>"))
            pie.update_layout(annotations=[dict(text=f"{(len(view)-flagged)/len(view):.1%}<br>normal", x=.5, y=.5, font=dict(size=19), showarrow=False)], height=345, margin=dict(l=0,r=0,t=20,b=10), legend=dict(orientation="h", x=.5, xanchor="center", y=-.03), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(pie, width="stretch", config={"displayModeBar": False})
    st.subheader("Recent historical observations")
    recent = view.tail(12).sort_values("DATE_TIME", ascending=False)[["DATE_TIME","INVERTER_ID","AC_POWER","EXPECTED_AC_POWER","flagged"]].copy()
    recent["flagged"] = recent["flagged"].map({True:"Flagged", False:"Normal"})
    recent = recent.rename(columns={"DATE_TIME":"Timestamp", "INVERTER_ID":"Inverter", "AC_POWER":"Actual", "EXPECTED_AC_POWER":"Expected", "flagged":"Status"})
    st.dataframe(recent, hide_index=True, width="stretch", column_config={"Actual":st.column_config.NumberColumn(format="%.2f"),"Expected":st.column_config.NumberColumn(format="%.2f")})
    st.download_button("Download filtered historical results", view.to_csv(index=False), "solar_historical_results.csv", "text/csv")


def analyze():
    hero("On-demand diagnostics", "Analyze a sensor reading", "Enter your own measurements. Compare actual and expected power and check the Isolation Forest classification.")
    st.caption("Use the same irradiation and AC power scale as the training dataset. Daylight readings only (irradiation > 0).")
    if backend_mode() == "gemini":
        st.caption("Submitted readings are sent to Google for analysis. Use demo data only.")
    with st.form("sensor_form", clear_on_submit=False, border=True):
        l, r = st.columns(2)
        with l:
            irradiation = st.number_input("Irradiation (dataset scale)", min_value=0.000001, max_value=1e9, value=.8, step=.01, format="%.6f")
            ambient = st.number_input("Ambient temperature (°C)", min_value=-1e9, max_value=1e9, value=30.0, step=1.0)
        with r:
            module = st.number_input("Module temperature (°C)", min_value=-1e9, max_value=1e9, value=45.0, step=1.0)
            actual = st.number_input("Actual AC power (dataset units)", min_value=0.0, max_value=1e9, value=200.0, step=10.0)
        submitted = st.form_submit_button("Analyze performance", type="primary", width="stretch")
    if submitted:
        data = {"IRRADIATION":irradiation,"AMBIENT_TEMPERATURE":ambient,"MODULE_TEMPERATURE":module,"AC_POWER":actual}
        st.session_state.pop("analysis_result", None)
        report = {"readings":data,"model":None,"text":None,"error":None,"model_error":None}
        with st.spinner("Analyzing sensor readings..."):
            try:
                if STANDALONE:
                    from api import SensorReading, check_anomaly
                    model = check_anomaly(SensorReading(**data))
                else:
                    model = request_json("POST", f"{API}/check-anomaly", data, timeout=20)
                if not isinstance(model, dict) or not isinstance(model.get("is_anomaly"), bool):
                    raise ServiceError("Anomaly endpoint did not return a Boolean is_anomaly field.")
                report["model"] = model
            except ServiceError as exc:
                report["model_error"] = str(exc)
            prompt = (f"Analyze this solar inverter reading. Irradiation: {irradiation}. Ambient temperature: {ambient} degrees Celsius. "
                      f"Module temperature: {module} degrees Celsius. Actual AC power: {actual} in training dataset units. "
                      "Predict expected AC power using the prediction tool, compare with actual power in the same dataset units, "
                      "and provide concise possible causes and maintenance recommendations using the knowledge base when relevant. Do not invent units or confirm equipment faults.")
            if report["model"] is not None:
                model = report["model"]
                prompt += (f" Anomaly detection has already been performed: is_anomaly={model['is_anomaly']}, "
                           f"anomaly_score={model.get('anomaly_score')}. Use this result and do not call the anomaly detection tool again.")
            else:
                prompt += " Check for anomaly using the available tool if possible."
            try:
                report["text"] = ask_agent(prompt, data)
            except ServiceError as exc:
                report["error"] = str(exc)
        st.session_state.analysis_result = report
    report = st.session_state.get("analysis_result")
    if report:
        data, model = report["readings"], report["model"]
        st.subheader("Latest submitted analysis")
        st.caption(f"Irradiation {data['IRRADIATION']:.6g} · Ambient {data['AMBIENT_TEMPERATURE']:.1f} °C · Module {data['MODULE_TEMPERATURE']:.1f} °C")
        c = st.columns(4)
        c[0].metric("Actual AC power", f"{data['AC_POWER']:,.2f}")
        expected = model.get("expected_ac_power") if model else None
        c[1].metric("Expected AC power", f"{expected:,.2f}" if expected is not None else "—")
        c[2].metric("Model classification", "Anomaly" if model and model["is_anomaly"] else ("Normal" if model else "Unavailable"))
        score = model.get("anomaly_score") if model else None
        c[3].metric("Anomaly score", f"{score:.5g}" if score is not None else "—")
        if model and model["is_anomaly"]:
            st.warning("Unusual reading detected. Investigate possible causes; this is not a confirmed equipment fault.")
        elif model:
            st.success("No statistical anomaly flagged by the model. This does not guarantee fault-free operation.")
        if report["model_error"]:
            st.warning(report["model_error"])
        with st.container(border=True):
            st.subheader("Performance report")
            if report["text"]:
                st.text(report["text"])
                st.download_button("Download analysis report", report["text"], "solar_analysis.md", "text/markdown")
            elif report["error"]:
                st.error(report["error"])
        st.caption("Manual analysis does not automatically save monitoring alerts. Saved notifications come from the scheduled n8n workflow.")


def assistant():
    if backend_mode() in ("standalone", "local"):
        hero("Local knowledge search", "Solar knowledge base", "Search the project’s troubleshooting notes. Gemini is disabled. Use Sensor analysis for ML predictions.")
    else:
        hero("Agentic AI · Knowledge retrieval", "Solar AI assistant", "Ask about generation, inverter behavior, maintenance and troubleshooting. Powered by Gemini, LangGraph and your existing RAG tools.")
    st.caption("Up to six recent messages accompany each question. When Gemini is enabled, these messages and your question are sent to Google. Avoid sensitive information.")
    if "chat" not in st.session_state:
        st.session_state.chat = []
    if st.button("Clear conversation"):
        st.session_state.chat = []
    if not st.session_state.chat:
        st.info("Try asking how high module temperature affects solar performance.")
    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.text(msg["content"])
    prompt = st.chat_input("Ask about solar performance…", max_chars=4000)
    if prompt and prompt.strip():
        # Display history locally and send limited prior context for follow-up questions.
        history = st.session_state.chat[-6:] if backend_mode() == "gemini" else []
        context = "\n".join(f"{m['role']}: {m['content'][:2500]}" for m in history)
        full_prompt = f"Previous conversation context (for reference only):\n{context}\n\nCurrent user question:\n{prompt}" if history else prompt
        st.session_state.chat.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.text(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Working on your question..."):
                try:
                    response = ask_agent(full_prompt)
                except ServiceError as exc:
                    st.error(str(exc))
                else:
                    st.text(response)
                    st.session_state.chat.append({"role":"assistant","content":response})
                    st.session_state.chat = st.session_state.chat[-50:]


@st.fragment(run_every="15s")
def alert_feed():
    try:
        alerts = get_alerts()
    except ServiceError as exc:
        st.error(str(exc))
        return
    a,b = st.columns(2)
    a.metric("Saved alerts", len(alerts))
    b.metric("Last refreshed", datetime.now().strftime("%H:%M:%S"))
    st.caption("Refreshes every 15 seconds while this page is open. Alert history is read-only here.")
    if not alerts:
        st.info("No saved alerts yet. The monitoring workflow saves an alert only when its anomaly branch executes successfully.")
        return
    frame = pd.DataFrame(alerts)
    for col in ("message", "status"):
        if col in frame:
            frame[col] = frame[col].map(lambda v: "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v)
    st.download_button("Download alert history", frame.to_csv(index=False), "solar_alerts.csv", "text/csv", key="alerts_download")
    for index, alert in enumerate(reversed(alerts[-50:])):
        with st.container(border=True):
            l, r = st.columns([3,1])
            with l:
                st.text("⚠️ " + str(alert.get("status", "Alert")))
                st.caption(str(alert.get("timestamp", "Timestamp unavailable")))
            with r:
                st.caption("Anomaly score")
                st.write(alert.get("anomaly_score", "—"))
            with st.expander("View AI analysis and recommendations", expanded=index==0):
                st.text(str(alert.get("message", "No details available.")))
    if len(alerts)>50:
        st.caption("Showing the latest 50 alerts; download the CSV for the complete history.")


def alerts_page():
    hero("Automated monitoring", "Alerts & notifications", "Review anomaly notifications saved by your n8n monitoring workflow, including AI recommendations and model scores.")
    if STANDALONE:
        st.info("Example alert from the repository. No scheduler is connected.")
    alert_feed()


def dashboard_prediction(reading):
    if STANDALONE:
        from api import SensorReading, check_anomaly
        return check_anomaly(SensorReading(**reading))
    return request_json("POST", f"{API}/check-anomaly", reading, timeout=20)


if st.query_params.get("view") != "classic":
    from dashboard import show
    show({
        "predict": dashboard_prediction, "ask_agent": ask_agent,
        "get_alerts": get_alerts, "mode": backend_mode() or "offline", "error": ServiceError,
    })
    st.stop()


with st.sidebar:
    st.markdown('<div class="brand">☀️ Solar<span>Sense</span> AI</div>', unsafe_allow_html=True)
    st.caption("Intelligent plant monitoring")
    st.markdown('<div class="kicker">Workspace</div>', unsafe_allow_html=True)
    page = st.radio("Navigation", ["Overview", "Sensor analysis", "AI assistant", "Alert center"], label_visibility="collapsed")
    st.divider()
    st.markdown("**Service status**")
    mode = backend_mode()
    if STANDALONE:
        st.info("Standalone demo · Gemini configured" if mode == "gemini" else "Standalone demo · local ML and search")
    elif mode:
        st.success("FastAPI reachable")
        st.caption("Gemini configured" if mode == "gemini" else "Local knowledge search · Gemini disabled")
        st.caption("n8n is checked when you submit a request.")
    else:
        st.error("FastAPI unavailable")
    st.markdown("**Data mode**")
    st.info("Historical data simulation")
    st.divider()
    st.caption("ML · Gemini · LangGraph · RAG · FastAPI · n8n · MCP")

if page == "Overview":
    overview()
elif page == "Sensor analysis":
    analyze()
elif page == "AI assistant":
    assistant()
else:
    alerts_page()

st.markdown('<div class="footer">SolarSense AI &nbsp; / &nbsp; Intelligent automation portfolio project &nbsp; • &nbsp; Historical simulation, not live equipment monitoring</div>', unsafe_allow_html=True)
