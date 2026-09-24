"""Environment-driven configuration. Loads a local .env if present."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "anthropic/claude-opus-5"


def api_key() -> str | None:
    return os.environ.get("OPENROUTER_API_KEY") or None


def model() -> str:
    return os.environ.get("SHAMAA_MODEL") or DEFAULT_MODEL


def db_path() -> Path:
    raw = os.environ.get("SHAMAA_DB")
    return Path(raw) if raw else PROJECT_ROOT / "shamaa.db"
