# SolarSense AI

Agentic AI and intelligent workflow automation prototype for solar power plant performance monitoring.

## Overview
SolarSense AI combines machine learning, Gemini, LangChain, LangGraph, RAG, FastAPI, n8n and MCP. It predicts expected AC power, identifies unusual readings, generates possible troubleshooting recommendations and saves anomaly alerts for a Streamlit dashboard. Historical sensor data is replayed to simulate monitoring; no physical solar plant is connected.

## Architecture
```mermaid
flowchart TD
    U[Streamlit / user] --> W[n8n user analysis webhook]
    W --> A[FastAPI agent endpoint]
    S[n8n schedule or manual trigger] --> D[FastAPI sensor data endpoint]
    D --> C[FastAPI anomaly endpoint / Isolation Forest]
    C --> I{Anomaly?}
    I -->|Yes| A
    I -->|No| N[Normal status]
    A --> G[LangGraph / LangChain / Gemini]
    G --> T[Prediction, anomaly and RAG tools]
    G --> R[AI response]
    R -->|Monitoring workflow| L[n8n generates and saves alert]
    L --> J[FastAPI / JSONL alert history]
    J --> U
    M[MCP-compatible host / client] --> MS[MCP server]
    MS --> T
```

MCP is an independent tool-access route; not every FastAPI request uses MCP. The monitoring agent is prompted to reuse the existing anomaly result rather than repeat detection.

## Tech stack
Python, Pandas, scikit-learn, Joblib, Gemini, LangChain, LangGraph, Pydantic, FastAPI, Uvicorn, n8n, MCP, Streamlit and Plotly.

## Setup
Create a virtual environment and install dependencies listed in the project's `requirements.txt`. Make sure it includes the versions used by your working environment, including agent, API, MCP and frontend dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a local `.env` from `.env.example` and configure `GEMINI_API_KEY`. Never commit real keys. Ensure the required CSVs and trusted trained model artifacts are available; document their source and licensing if they are not included.

Start the services in separate terminals from the project root (with the virtual environment active for Python):

```powershell
python -m uvicorn api:app --reload
```

```powershell
npx n8n
```

Import the two exported workflows from `automation/`, verify the local endpoints, remove pinned test data, publish the user-analysis workflow and activate scheduled monitoring when ready. The production webhook path used by the app is `/webhook/solar-analysis`.

```powershell
python -m streamlit run streamlit_app.py --theme.base light
```

Open `http://localhost:8501`. FastAPI docs: `http://127.0.0.1:8000/docs`. n8n editor: `http://localhost:5678`.

Optional independent MCP demo (separate terminals):

```powershell
python mcp_server.py
python mcp_client.py
```

The MCP agent example can be tested separately with `python mcp_agent.py` while the MCP server is running.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | API availability |
| POST | /agent | Agent analysis |
| GET | /sensor-data | Next historical sensor reading |
| POST | /check-anomaly | Direct anomaly inference |
| POST | /alerts | Save alert |
| GET | /alerts | Retrieve alerts |

## Limitations
This is a local educational prototype. The anomaly model flags statistical outliers, not confirmed equipment faults. The knowledge base is small and uses in-memory vector retrieval. JSONL storage and local unauthenticated endpoints are for demonstration only. Production use would require live sensor integration, independent model validation, authentication, durable storage and monitoring. Review the final local implementation and test the complete application before representing it as deployed or production-ready.
