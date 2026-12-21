"""Server-side configuration. Hosting environment variables take precedence."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
MODEL = os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL") or "gemini-embedding-2"


def gemini_key():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Configure GEMINI_API_KEY to enable Gemini.")
    return key
