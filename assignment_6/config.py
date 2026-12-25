"""Settings for the minutes drafter: environment, limits and model prices."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PLACEHOLDER_KEY = "your-api-key-here"


@dataclass(frozen=True)
class Provider:
    """A service that speaks the OpenAI Chat Completions format."""

    name: str
    key_variable: str
    base_url: str
    default_model: str


# Option A is free and needs no payment card. Option B is paid.
PROVIDERS = {
    "groq": Provider(
        "Groq", "GROQ_API_KEY", "https://api.groq.com/openai/v1", "openai/gpt-oss-120b"
    ),
    "openai": Provider(
        "OpenAI", "OPENAI_API_KEY", "https://api.openai.com/v1", "gpt-6-luna"
    ),
}

# USD per 1 million tokens. Check the provider's pricing page before relying on it.
# The Groq row is for the free plan. Change it if the account is ever upgraded.
MODEL_PRICING = {
    "openai/gpt-oss-120b": {"input": 0.0, "cached_input": 0.0, "output": 0.0},
    "gpt-6-luna": {"input": 0.10, "cached_input": 0.01, "output": 0.50},
    "gpt-4o-mini": {"input": 0.15, "cached_input": 0.075, "output": 0.60},
}


@dataclass(frozen=True)
class Settings:
    """Validated runtime settings."""

    provider: Provider
    api_key: str | None
    model: str
    max_output_tokens: int
    max_prompt_tokens: int
    timeout_seconds: float

    @property
    def demo_mode(self) -> bool:
        """Without a key the app runs offline with a rule-based stand-in."""
        return self.api_key is None


def _positive_int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip() or str(default)
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a whole number, not {raw!r}.") from exc
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return value


def load_settings(env_file: Path | None = None) -> Settings:
    """Read .env (if present), then the process environment."""
    load_dotenv(env_file or Path(__file__).with_name(".env"))

    choice = os.getenv("LLM_PROVIDER", "").strip().lower() or "groq"
    if choice not in PROVIDERS:
        raise ValueError(f"LLM_PROVIDER must be one of: {', '.join(PROVIDERS)}.")
    provider = PROVIDERS[choice]
    key = os.getenv(provider.key_variable, "").strip()
    model = os.getenv("LLM_MODEL", "").strip() or provider.default_model
    if model not in MODEL_PRICING:
        known = ", ".join(MODEL_PRICING)
        raise ValueError(f"No price is configured for {model!r}. Known models: {known}.")

    return Settings(
        provider=provider,
        api_key=key if key and key != PLACEHOLDER_KEY else None,
        model=model,
        max_output_tokens=_positive_int("MAX_OUTPUT_TOKENS", 3_000),
        max_prompt_tokens=_positive_int("MAX_PROMPT_TOKENS", 32_000),
        timeout_seconds=float(_positive_int("REQUEST_TIMEOUT_SECONDS", 90)),
    )
