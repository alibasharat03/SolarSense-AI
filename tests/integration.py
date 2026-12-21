"""Run python -m tests.integration with n8n on PATH. Uses isolated, temporary data."""

import os
import secrets
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack
from pathlib import Path

import requests

from tests.test_dashboard import check_dashboard, check_interactive


def wait_for(session, url, process):
    for _ in range(120):
        if process.poll() is not None:
            raise RuntimeError(f"Service failed while waiting for {url}")
        try:
            if session.get(url, timeout=2).ok:
                return
        except (requests.ConnectionError, requests.Timeout):
            pass
        time.sleep(0.5)
    raise TimeoutError(url)


def stop(process):
    process.terminate()
    try:
        process.wait(timeout=12)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def main():
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as cleanup:
        api = "http://127.0.0.1:8000"
        webhook = "http://127.0.0.1:5678/webhook/solar-analysis"
        os.environ.update(
            GEMINI_API_KEY="",
            SOLAR_API_KEY=secrets.token_hex(32),
            SOLAR_WEBHOOK_KEY=secrets.token_hex(32),
            N8N_ENCRYPTION_KEY=secrets.token_hex(32),
            SOLAR_API_URL=api,
            SOLAR_WEBHOOK_URL=webhook,
            SOLAR_STANDALONE="false",
            SOLAR_ALERT_FILE=str(Path(tmp) / "alerts.jsonl"),
            SOLAR_MONITORING="false",
            N8N_USER_FOLDER=tmp,
            N8N_LISTEN_ADDRESS="127.0.0.1",
            N8N_LOG_LEVEL="error",
            N8N_DIAGNOSTICS_ENABLED="false",
            N8N_VERSION_NOTIFICATIONS_ENABLED="false",
            N8N_TEMPLATES_ENABLED="false",
            N8N_DISABLE_UI="true",
            N8N_PUBLIC_API_DISABLED="true",
            N8N_PORT="5678",
            DB_TYPE="sqlite",
            NO_PROXY="localhost,127.0.0.1",
            no_proxy="localhost,127.0.0.1",
        )

        def start(*args):
            process = subprocess.Popen(args)
            cleanup.callback(stop, process)
            return process

        def run(*args):
            subprocess.run(args, timeout=150, check=True)

        session = cleanup.enter_context(requests.Session())
        auth = {"X-Solar-Key": os.environ["SOLAR_API_KEY"]}
        server = start(sys.executable, "-m", "uvicorn", "api:app", "--no-access-log")
        mcp = start(sys.executable, "mcp_server.py")
        ui = start(
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "streamlit_app.py",
            "--server.address=127.0.0.1",
            "--server.headless=true",
            "--browser.gatherUsageStats=false",
        )
        wait_for(session, api + "/health", server)
        wait_for(session, "http://127.0.0.1:8501/_stcore/health", ui)
        assert session.get(api + "/health", timeout=5).json()["agent"] == "local"
        run("node", "scripts/provision.mjs")
        assert mcp.poll() is None
        run(sys.executable, "mcp_client.py")

        def monitor():
            run("n8n", "execute", "--id=aQRiB7BuIOMRCtmz")
            return session.get(api + "/alerts", headers=auth, timeout=5).json()

        assert monitor() == []
        # Entry 0 is normal. The first genuine outlier is at daylight index 326.
        for _ in range(325):
            session.get(
                api + "/sensor-data", headers=auth, timeout=5
            ).raise_for_status()
        alerts = monitor()
        assert len(alerts) == 1 and alerts[0]["anomaly_score"] < 0
        assert "474.67" in alerts[0]["message"]
        n8n = start("n8n", "start")
        wait_for(session, "http://127.0.0.1:5678/healthz/readiness", n8n)
        run(
            sys.executable,
            "scripts/wait_webhook.py",
            sys.executable,
            "-c",
            "print('Webhook ready')",
        )
        check_dashboard()
        check_interactive()
        print(
            "PASS: Streamlit, authenticated FastAPI and n8n, both monitoring paths, alert and MCP."
        )


if __name__ == "__main__":
    main()
