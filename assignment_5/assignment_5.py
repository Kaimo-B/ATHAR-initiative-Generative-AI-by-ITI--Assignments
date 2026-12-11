"""Pydantic-validated, provider-neutral LLM query pipeline."""

from __future__ import annotations

import json
import sys
from typing import Protocol, TypeVar

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class QueryInput(BaseModel):
    """Validated question and supporting context supplied to the pipeline."""

    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=1, max_length=2_000)
    context: str = Field(min_length=1, max_length=12_000)

    @field_validator("question", "context")
    @classmethod
    def trim_and_reject_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class Answer(BaseModel):
    """Structured answer expected from the model."""

    model_config = ConfigDict(extra="forbid")

    answer: str = Field(min_length=1)
    key_points: list[str] = Field(min_length=1, max_length=5)
    confidence: float = Field(ge=0, le=1)

    @field_validator("answer")
    @classmethod
    def trim_and_reject_blank_answer(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("key_points")
    @classmethod
    def trim_and_reject_blank_points(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values]
        if any(not value for value in cleaned):
            raise ValueError("key points must not be blank")
        return cleaned

    @field_validator("confidence", mode="before")
    @classmethod
    def reject_non_numeric_confidence(cls, value: object) -> object:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("confidence must be a number")
        return value


class ChatModel(Protocol):
    """Interface implemented by a provider-specific chat-model adapter."""

    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        max_output_tokens: int,
    ) -> str:
        """Return the model's response text."""


class ContextWindowError(ValueError):
    """Raised when the prompt and reserved output exceed the context window."""


class OutputParseError(ValueError):
    """Raised when model text is not a valid instance of the output schema."""


ModelT = TypeVar("ModelT", bound=BaseModel)


class PydanticOutputParser:
    """Parse JSON text and validate it against a Pydantic model."""

    def __init__(self, model_type: type[ModelT]) -> None:
        self.model_type = model_type

    def parse(self, text: str) -> ModelT:
        if not isinstance(text, str):
            raise OutputParseError("Model response must be JSON text.")

        try:
            payload = json.loads(text, parse_constant=self._reject_json_constant)
            return self.model_type.model_validate(payload)
        except (ValueError, ValidationError) as exc:
            raise OutputParseError(
                f"Model response is not valid {self.model_type.__name__} JSON: {exc}"
            ) from exc

    @staticmethod
    def _reject_json_constant(value: str) -> None:
        raise ValueError(f"{value} is not a valid JSON value")


def estimate_tokens(text: str) -> int:
    """Use UTF-8 bytes as a conservative content-token budget proxy."""
    return len(text.encode("utf-8"))


def estimate_message_tokens(messages: list[dict[str, str]]) -> int:
    """Budget message content plus a fixed framing allowance per message."""
    return sum(
        4 + estimate_tokens(value)
        for message in messages
        for value in message.values()
    ) + 2 * len(messages)


def build_messages(query: QueryInput) -> list[dict[str, str]]:
    """Build the model prompt, including the output model's JSON schema."""
    schema = json.dumps(Answer.model_json_schema(), ensure_ascii=False)
    return [
        {
            "role": "system",
            "content": (
                "Answer the question using only the supplied context. "
                "If the context does not contain the answer, say so. "
                "Return only a JSON object matching this schema: "
                f"{schema}"
            ),
        },
        {
            "role": "user",
            "content": f"Context:\n{query.context}\n\nQuestion:\n{query.question}",
        },
    ]


class QueryPipeline:
    """Compose validation, prompt construction, model invocation, and parsing."""

    def __init__(
        self,
        model: ChatModel,
        *,
        context_window_tokens: int = 4_096,
        output_reserve_tokens: int = 512,
    ) -> None:
        if (
            isinstance(context_window_tokens, bool)
            or not isinstance(context_window_tokens, int)
            or isinstance(output_reserve_tokens, bool)
            or not isinstance(output_reserve_tokens, int)
        ):
            raise TypeError("Context window and output reserve must be integers.")
        if context_window_tokens <= 0 or output_reserve_tokens <= 0:
            raise ValueError("Context window and output reserve must be positive.")
        if output_reserve_tokens >= context_window_tokens:
            raise ValueError("Output reserve must be smaller than the context window.")

        self.model = model
        self.context_window_tokens = context_window_tokens
        self.output_reserve_tokens = output_reserve_tokens
        self.parser = PydanticOutputParser(Answer)

    def run(self, raw_query: dict[str, object]) -> Answer:
        """Validate, build, budget, invoke, and parse one query."""
        query = QueryInput.model_validate(raw_query)
        messages = build_messages(query)
        prompt_tokens = estimate_message_tokens(messages)
        required_tokens = prompt_tokens + self.output_reserve_tokens
        if required_tokens > self.context_window_tokens:
            raise ContextWindowError(
                "Prompt estimate and output reserve exceed the context window "
                f"({prompt_tokens} + {self.output_reserve_tokens} > "
                f"{self.context_window_tokens} tokens)."
            )

        response_text = self.model.complete(
            messages,
            max_output_tokens=self.output_reserve_tokens,
        )
        return self.parser.parse(response_text)


class DemoChatModel:
    """Offline stand-in that returns a clearly labeled, deterministic response."""

    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        max_output_tokens: int,
    ) -> str:
        del max_output_tokens
        question = messages[-1]["content"].split("\n\nQuestion:\n", maxsplit=1)[-1]
        return json.dumps(
            {
                "answer": f"Demo response for: {question}",
                "key_points": ["Generated by the local demo adapter, not an LLM."],
                "confidence": 0.0,
            }
        )


def main() -> int:
    print("Pydantic-validated LLM query pipeline (offline demo)")
    print("Enter the source context; finish with a line containing END.")
    context_lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        context_lines.append(line)

    question = input("Question: ")
    pipeline = QueryPipeline(DemoChatModel())
    try:
        answer = pipeline.run(
            {"question": question, "context": "\n".join(context_lines)}
        )
    except (ValidationError, ContextWindowError, OutputParseError) as exc:
        print(f"Pipeline error: {exc}", file=sys.stderr)
        return 1

    print(answer.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
