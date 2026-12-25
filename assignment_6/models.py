"""Chat-model adapters. The pipeline only needs an object with `complete`."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Protocol

import openai

from config import MODEL_PRICING, Settings

Messages = list[dict[str, str]]


@dataclass(frozen=True)
class Usage:
    input_tokens: int = 0
    cached_tokens: int = 0
    output_tokens: int = 0

    def __add__(self, other: Usage) -> Usage:
        return Usage(
            self.input_tokens + other.input_tokens,
            self.cached_tokens + other.cached_tokens,
            self.output_tokens + other.output_tokens,
        )

    def cost(self, model: str) -> float:
        """Cost in USD at the rates in config.py."""
        price = MODEL_PRICING[model]
        fresh = self.input_tokens - self.cached_tokens
        return (
            fresh * price["input"]
            + self.cached_tokens * price["cached_input"]
            + self.output_tokens * price["output"]
        ) / 1_000_000


@dataclass(frozen=True)
class ModelReply:
    text: str
    usage: Usage


class ModelError(RuntimeError):
    """A provider failure, worded for the person using the app."""


class ChatModel(Protocol):
    def complete(self, messages: Messages) -> ModelReply: ...


class APIModel:
    """Chat Completions in JSON mode, on Groq or OpenAI."""

    def __init__(self, settings: Settings, client: openai.OpenAI | None = None) -> None:
        self.settings = settings
        self.client = client or openai.OpenAI(
            api_key=settings.api_key,
            base_url=settings.provider.base_url,
            timeout=settings.timeout_seconds,
            max_retries=2,
        )

    def complete(self, messages: Messages) -> ModelReply:
        name = self.settings.provider.name
        options: dict[str, object] = {}
        if self.settings.model.startswith(("gpt-6", "openai/gpt-oss")):
            # Reasoning tokens count as output, so keep this rewriting task light.
            options["reasoning_effort"] = "low"
        try:
            response = self.client.chat.completions.create(
                model=self.settings.model,
                messages=messages,
                max_completion_tokens=self.settings.max_output_tokens,
                response_format={"type": "json_object"},
                **options,
            )
        except openai.AuthenticationError as exc:
            raise ModelError(f"{name} rejected the API key. Check it in .env.") from exc
        except openai.RateLimitError as exc:
            raise ModelError(
                f"{name}'s usage limit has been reached. Wait a minute and try again. "
                "If it continues, the daily limit is used up."
            ) from exc
        except openai.APITimeoutError as exc:
            raise ModelError("The model took too long to answer. Try again.") from exc
        except openai.APIConnectionError as exc:
            raise ModelError(f"Could not reach {name}. Check the internet connection.") from exc
        except openai.APIStatusError as exc:
            if exc.status_code == 413:
                raise ModelError(
                    f"The notes are too long for {name}'s limit. Split them and try again."
                ) from exc
            raise ModelError(f"{name} returned an error (HTTP {exc.status_code}).") from exc

        choice = response.choices[0]
        if choice.finish_reason == "length":
            raise ModelError(
                "The draft was cut off at the output limit. "
                "Shorten the notes or raise MAX_OUTPUT_TOKENS."
            )
        return ModelReply(choice.message.content or "", self._usage(response.usage))

    @staticmethod
    def _usage(usage: object) -> Usage:
        if usage is None:
            return Usage()
        details = getattr(usage, "prompt_tokens_details", None)
        return Usage(
            input_tokens=usage.prompt_tokens,
            cached_tokens=getattr(details, "cached_tokens", 0) or 0,
            output_tokens=usage.completion_tokens,
        )


class DemoModel:
    """Offline stand-in. It splits labelled notes with rules; it is not an LLM."""

    DECISION = ("decision:", "القرار:")
    ACTION = ("action:", "تكليف:")

    def complete(self, messages: Messages) -> ModelReply:
        notes = messages[1]["content"].split("<notes>")[1].split("</notes>")[0]
        blocks = [block.strip().splitlines() for block in notes.split("\n\n") if block.strip()]
        title = "Meeting notes"
        if len(blocks) > 1 and len(blocks[0]) == 1:
            title = blocks.pop(0)[0]
        draft = {"meeting_title": title, "topics": [self._topic(block) for block in blocks[:30]]}
        return ModelReply(json.dumps(draft, ensure_ascii=False), Usage())

    def _topic(self, lines: list[str]) -> dict[str, object]:
        discussion, decision, actions = [], None, []
        for line in lines[1:]:
            label, _, rest = line.partition(":")
            tag = f"{label.strip().lower()}:"
            if tag in self.DECISION:
                decision = rest.strip()
            elif tag in self.ACTION:
                task, owner, deadline = (part.strip() for part in (rest + "||").split("|")[:3])
                actions.append({"task": task, "owner": owner, "deadline": deadline})
            else:
                discussion.append(line.strip())
        return {
            "title": lines[0].strip(),
            "discussion": " ".join(discussion),
            "decision": decision,
            "actions": actions,
        }


def build_model(settings: Settings) -> ChatModel:
    return DemoModel() if settings.demo_mode else APIModel(settings)
