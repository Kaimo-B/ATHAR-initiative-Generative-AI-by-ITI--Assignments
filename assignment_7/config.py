"""Settings, read from .env locally and from Space Secrets when deployed."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")  # Does not override variables that are already set.



def _key(name: str) -> str:
    value = os.getenv(name, "").strip()
    return "" if value == "your-api-key-here" else value


# Option A (groq) is free and needs no payment card. Option B (openai) is paid.
# Both accept the same Chat Completions format, so the agent loop does not change.
PROVIDERS = {
    "groq": ("GROQ_API_KEY", "https://api.groq.com/openai/v1", "openai/gpt-oss-120b"),
    "openai": ("OPENAI_API_KEY", "https://api.openai.com/v1", "gpt-6-luna"),
}
PROVIDER = os.getenv("LLM_PROVIDER", "").strip().lower() or "groq"
if PROVIDER not in PROVIDERS:
    raise ValueError(f"LLM_PROVIDER must be one of: {', '.join(PROVIDERS)}.")
KEY_NAME, BASE_URL, _default_model = PROVIDERS[PROVIDER]
API_KEY = _key(KEY_NAME)
MODEL = os.getenv("LLM_MODEL", "").strip() or _default_model

# Push notifications: Pushover if both keys are set, else ntfy, else print.
PUSHOVER_TOKEN = os.getenv("PUSHOVER_TOKEN", "").strip()
PUSHOVER_USER = os.getenv("PUSHOVER_USER", "").strip()
NTFY_TOPIC = os.getenv("NTFY_TOPIC", "").strip()

MAX_ITERATIONS = 8
MAX_OUTPUT_TOKENS = 1_200  # Includes the model's reasoning tokens.

# The app is public and uses the owner's API allowance, so conversations are bounded.
MAX_MESSAGE_CHARS = 1_500
MAX_USER_TURNS = 20

OWNER_NAME = "Dr. Kareem Badawi"
BIO_PATH = HERE / "about_me.md"
