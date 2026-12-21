"""Gate startup on header authentication becoming active, without calling the agent."""

import os
import sys
import time

import requests

for _ in range(60):
    try:
        status = requests.post(
            os.environ["SOLAR_WEBHOOK_URL"], json={}, timeout=2, allow_redirects=False
        ).status_code
        if status in (401, 403):
            break
        if status != 404:
            raise SystemExit(
                f"Unexpected webhook status {status}. Check header authentication."
            )
    except (requests.ConnectionError, requests.Timeout):
        pass
    time.sleep(1)
else:
    raise SystemExit("Webhook did not register")


if len(sys.argv) > 1:
    os.execvp(sys.argv[1], sys.argv[1:])
