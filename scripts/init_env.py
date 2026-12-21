"""Bootstrap private local credentials once. Never echo or overwrite them."""

import os
from pathlib import Path
from secrets import token_hex

root = Path(__file__).resolve().parents[1]
template = (root / ".env.example").read_text()
for name in ("SOLAR_API_KEY", "SOLAR_WEBHOOK_KEY", "N8N_ENCRYPTION_KEY"):
    template = template.replace(f"{name}=\n", f"{name}={token_hex(32)}\n")
try:
    fd = os.open(root / ".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    raise SystemExit("An .env file already exists. No changes made.")
with os.fdopen(fd, "w") as env:
    env.write(template)
