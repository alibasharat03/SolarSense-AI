# SolarSense AI

SolarSense replays historical solar plant measurements, predicts expected AC power, flags statistical outliers and records automated alerts. The interactive dashboard combines power trends, manual analysis, a solar assistant, alert history and filters for inspecting individual readings. No physical plant is connected.

**[Open the live SolarSense AI demo](https://solarsense-ai.trimgrackle32.chatgpt.site)** · [Run the full stack](#quick-start) · [Architecture](#architecture)

The public dashboard runs both trained ML models in your browser and uses historical flags for alerts. [Open the assistant](https://solarsense-ai.trimgrackle32.chatgpt.site/#assistant) to see which mode is available. Local search works without an account. When the host enables Gemini, signed-in visitors can ask questions or explicitly send a prediction to Google for explanation. Full Streamlit deployments also support LangGraph, vector retrieval, FastAPI and n8n.

Try **Dashboard → Flagged readings → Inspect → Analyze reading**. The selected row fills the sensor form. Submit it, compare actual and expected output, then change one input to see how the prediction changes. Use the date selector and inverter filter to narrow the dashboard. In the chart, choose a legend item to hide a series, or use the left and right keys to inspect individual points.

## Quick start

Use Docker with Compose v2 or newer and Python 3.12. From the project root, generate local secrets once and start the stack.

```sh
python scripts/init_env.py
docker compose config -q
docker compose up --build -d
docker compose ps -a
```

Open [SolarSense on localhost](http://127.0.0.1:8501). The one-time provisioner should exit with code 0. The API, n8n and its editor have no published ports. The app waits until the webhook requires authentication. On first start, both Gemini and the one-minute monitor are off.

1. In **Dashboard**, filter the 7,722 held-out readings by inverter or date and download the filtered CSV.
2. In **Sensor analysis**, submit the defaults. Expected AC power is 1,014.67 against 200 actual. This reading is just inside the anomaly region.
3. In **AI assistant**, ask how module temperature affects efficiency. Without a key, the app returns matching local notes. With Gemini enabled, LangGraph can call ML and retrieval tools.
4. In **Alert center**, scheduled anomalies appear when the monitor is enabled. Manual analysis never creates alerts.

Stop with `docker compose down`. Keep the named volumes and encryption key. Deleting the volumes removes saved alerts and n8n state.

## Architecture

```mermaid
flowchart TD
    U["Streamlit"] -->|"Question or reading"| W["n8n authenticated webhook"]
    W --> A["FastAPI agent endpoint"]
    U -->|"Classify reading"| F["FastAPI ML endpoint"]
    S["n8n timer or manual trigger"] --> D["FastAPI daylight replay"]
    D --> F
    F --> B{"Monitoring outlier?"}
    B -->|"No"| N["Normal status"]
    B -->|"Yes"| A
    A --> G["LangGraph and Gemini"]
    A --> L["Local search when key is absent"]
    G --> R["Gemini embeddings and in-memory RAG"]
    G --> T["Regression and Isolation Forest"]
    F --> T
    M["Independent MCP host"] --> T
    A -->|"Monitoring response"| H["n8n formats alert"]
    H --> J["FastAPI JSONL storage"]
    J -->|"Read alerts"| U
```

- **Interactive requests** go from the Streamlit server to n8n and then FastAPI. The API also serves ML inference directly, so classification and expected power remain available if the agent fails.
- **Monitoring** replays one historical daylight row per tick. The workflow branches on the Boolean classification. An outlier prompt includes the existing score and asks the agent to reuse the result. An alert stores the analysis, score and workflow execution time. Disabling Gemini keeps the workflow operational using local ML and TF-IDF search.
- **Agent tools** include prediction, anomaly detection and document search. The graph bounds tool loops. The Gemini index is built lazily from six passages in `rag/knowledge.txt` and returns the two nearest passages. The local fallback is labeled and does not generate text with an LLM.
- **MCP** exposes the two ML tools independently over loopback Streamable HTTP. The ordinary dashboard workflow does not require MCP.

## Configuration

The setup script writes a private, ignored `.env` and refuses to overwrite it. Hosting environment variables take precedence. Never commit keys, copy real values into workflow exports, publish resolved Compose output or place secrets in browser code.

| Variable | Use |
|---|---|
| `SOLAR_API_KEY` | Service key sent to FastAPI as `X-Solar-Key`. Minimum 32 characters. |
| `SOLAR_WEBHOOK_KEY` | Separate n8n Header Auth secret sent as `X-Solar-Webhook`. |
| `N8N_ENCRYPTION_KEY` | Stable key for n8n credentials. Back it up separately from the volume. |
| `GEMINI_API_KEY` | Optional API-side secret. Blank enables local search and ML only. |
| `GEMINI_MODEL`, `GEMINI_EMBEDDING_MODEL` | Default to `gemini-3.5-flash-lite` and `gemini-embedding-2`. Verify project access and quotas before use. |
| `SOLAR_API_URL`, `SOLAR_WEBHOOK_URL` | Native service addresses. Compose uses private DNS names. Remote addresses require HTTPS. |
| `SOLAR_MONITORING` | Set to `true` before provisioning to enable a one-minute schedule. |
| `SOLAR_ALERT_FILE` | Native JSONL location, default `data/alerts.jsonl`. Compose uses `/state/alerts.jsonl`. |
| `SOLAR_STANDALONE` | Set to `true` only for the single-process Streamlit demo. |
| `SOLAR_DOMAIN` | DNS hostname for the optional HTTPS proxy. |

Use a dedicated n8n instance. The provisioner imports two named credentials via temporary files and manages the two workflow IDs under `automation/`. It republishes user analysis and optionally monitoring. Stop the stack before changing credentials, workflows or scheduling, then start it again. Reprovisioning overwrites edits to those IDs. Preserve `N8N_ENCRYPTION_KEY` when rotating the two service keys. Never mount a production n8n database for these tests.

## Hosting

### Public browser build

The hosted demo, static export and Streamlit component share `frontend/app.js`, `frontend/app.css` and the solar illustration. Streamlit sends typed events to `dashboard.py`, where the service credentials stay on the server. Open `/?view=classic` on the Streamlit host for the original native widgets and Plotly charts.

From the repository root with pinned Python packages installed and Node 24 available, build and check the public assets with the following commands.

```sh
python scripts/export_demo.py
node tests/check_demo.mjs
python -m http.server 8080 --bind 127.0.0.1 --directory dist
```

For a static-only site, publish only the contents of `dist/`. The exporter uses verified model files and writes the learned linear coefficients, Isolation Forest tree thresholds, adjusted leaf depths, six notes and selected evaluation fields. This makes those parameters and historical rows public. No local secrets or runtime alerts are exported. Browser parity checks cover all 7,722 rows and require matching classifications and predictions within rounding tolerance.

### Hosted Gemini assistant

The public deployment packages the five exported files and a server-side Worker. To reproduce the Worker after exporting the browser assets, run the two commands below.

```sh
node hosting/build.mjs dist dist/server/index.mjs
node tests/check_worker.mjs dist/server/index.mjs
```

Deploy the resulting ES module as the Worker entry point. The Sites build names it `dist/server/index.js`. Use the host's trusted identity boundary for `oai-authenticated-user-id`. On another host, replace this with verified server-side session identity before enabling Gemini. Never trust an identity header set by the browser.

1. Revoke any previously exposed key in [Google AI Studio](https://aistudio.google.com/api-keys). Create a dedicated Gemini-only replacement and configure project quotas.
2. Set `GEMINI_API_KEY` as a **secret** in the hosting environment and redeploy. Optionally set `GEMINI_MODEL`. Keep secrets out of source, browser storage and build artifacts.
3. Open `/api/assistant/status`. It reports `local` without a key, `signin` for anonymous visitors when configured, or `gemini` for signed-in visitors when configured. This tests configuration only. Verify a real reply from **AI assistant**. A labeled local fallback means the Google call did not complete.
4. Select **Analyze reading**, then **Ask Gemini about this result** to share that reading and prediction. Plain analysis stays in the browser.

The same-origin `POST /api/assistant` route accepts a question and up to six recent messages. The Worker supplies six project passages as context. It sends only the requested conversation and notes to Google's generateContent API, omits internal errors, and retains no chat transcript. The browser keeps messages in memory. A per-isolate burst limit of 12 requests per minute supplements provider quotas. Any signed-in visitor can consume the configured project quota. Keep the key unset until this audience is appropriate. This demo does not run the full n8n pipeline.

### Standalone Streamlit hosting

On [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud), select the reviewed GitHub branch, `streamlit_app.py` and Python 3.12. In app secrets set `SOLAR_STANDALONE = "true"`. Leave `GEMINI_API_KEY` empty for local ML and document search. To enable Gemini for an access-controlled deployment, add the replacement key as a top-level Streamlit secret, then restart. Both views call the same bounded LangGraph agent in-process, including ML tools and vector retrieval. This mode shows an example alert and requires no separate FastAPI or n8n process. Community Cloud can put idle apps to sleep.

### Full stack with HTTPS

Use an always-on Linux host with Docker Compose, persistent disk and DNS. Check compute, storage, network and IP charges before allocating resources. A sleeping web service cannot reliably run the timer. Use an existing free allocation where available.

1. Point a hostname to the host. Allow inbound web traffic on 80 and 443 only, with administration restricted separately.
2. Generate secrets on the host and set `SOLAR_DOMAIN` to the bare hostname. Keep public visitors on demo data. Use a fresh volume for public alerts.
3. Validate and start from the reviewed commit.

```sh
docker compose -f compose.yaml -f compose.public.yaml config -q
docker compose -f compose.yaml -f compose.public.yaml up --build -d
docker compose -f compose.yaml -f compose.public.yaml ps -a
```

Caddy routes HTTPS to Streamlit. Test the public dashboard from outside the host, submit the sample reading and verify that API and n8n ports remain private before replacing the public demo link. For rollback, bring down the same Compose files without removing volumes, restore the previous reviewed revision and start it with the same secret store and compatible backups.

**Privacy and cost** • When Gemini is enabled, prompts, sensor values, up to six prior chat messages and retrieval text may be sent to Google. Use only authorized data. Add access controls and provider-side usage limits before enabling Gemini for public traffic. The API allows two concurrent analyses and twelve requests per minute per process across all users. One analysis may involve several provider calls. These limits do not guarantee a spending cap.

## Developer setup

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -q
```

On Windows, activate with `.\\.venv\\Scripts\\Activate.ps1`. For standalone development set `SOLAR_STANDALONE=true` in the environment and run `python -m streamlit run streamlit_app.py`. To refresh the Linux Python 3.12 dependencies, edit `requirements.in`, run `uv pip compile requirements.in -o requirements.txt` and re-run the tests and dependency audit.

For native integration testing, use a clean development shell with Node 24 and n8n 2.50.16 on PATH. Stop other services on ports 5678, 5679, 8000, 8001 and 8501. Run `python -m tests.integration`. The harness creates temporary credentials, an isolated SQLite database and alert file, disables Gemini, starts real services, checks both monitoring branches and exercises the dashboard with Streamlit AppTest. Tests use simulated provider responses for LangGraph and Gemini embeddings. A separate live check requires an authorized Gemini project.

For MCP, run `python mcp_server.py` and then `python mcp_client.py` in a second terminal. `python mcp_agent.py` adds a Gemini agent. The scripts `main.py`, `test_agent.py`, `test_structured.py` and `test_llm.py` are optional live examples. `python test_tools.py` runs ML only.

## API reference

For native API development run `python scripts/init_env.py` once and `python -m uvicorn api:app`. [Local OpenAPI docs](http://127.0.0.1:8000/docs) support the service key. All data endpoints require `X-Solar-Key`. POST requests require JSON with Content-Length up to 128 KiB.

| Method | Path | Contract |
|---|---|---|
| GET | `/health` | Liveness and configured analysis mode. Does not call Google. |
| GET | `/sensor-data` | Next daylight reading. Wraps at the end and resets on restart. |
| POST | `/check-anomaly` | Reading → expected and actual AC power, Boolean flag, score and status. |
| POST | `/agent` | A nonempty `prompt` of up to 20,000 characters and optional `reading` → `response` and `mode`. |
| POST | `/alerts` | Save `status`, `message`, a timezone-aware `timestamp` and numeric `anomaly_score`. |
| GET | `/alerts` | Chronological file order. Malformed lines are skipped with a warning. |

Example daylight reading, with temperatures in °C and power and irradiation on the dataset scale.

```json
{"IRRADIATION":0.8,"AMBIENT_TEMPERATURE":30,"MODULE_TEMPERATURE":45,"AC_POWER":200}
```

## Data and model validation

`python ml/train.py` rebuilds the Plant 1 processed files, both Joblib models and their SHA-256 manifest. Run it in a clean working copy because it replaces the artifacts. Plant 2 is included separately. Training joins weather and generation by plant and timestamp, selects positive irradiation, and splits unique timestamps chronologically at 80%. The regression uses irradiation and two temperatures. Isolation Forest adds measured AC power, with 100 trees, 5% training contamination and seed 42.

| Historical evaluation | Result |
|---|---:|
| Daylight training rows | 30,654 |
| Held-out rows across 22 inverters | 7,722 |
| Mean absolute error | 45.3619 |
| Root mean squared error | 77.6357 |
| Regression R² | 0.9516 |
| Flagged readings | 189 (2.45%) |

A negative decision score indicates a statistical outlier. No confirmed fault labels are provided. Treat suggestions as investigation leads. The repository does not establish dataset licensing or physical power units. Verify provenance before redistribution. Load only trusted Joblib files. The manifest detects changes to model bytes but cannot establish the trustworthiness of a replacement manifest.

**Operational limits** • Run one API worker. Locks, rate counters and replay position are process-local. JSONL history grows over time. Back up and rotate it, or use a database and shared replay cursor before scaling. Public alerts are visible to all dashboard visitors. The sample alert is separate from runtime history.
