"""
Assignment 3: Chat Completion API with Automated Token & Cost Analysis

This script demonstrates direct integration with OpenAI's Chat Completion API,
including token counting, cost calculation, and multiple prompt templates.
"""

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from enum import Enum

from dotenv import dotenv_values
import requests
import tiktoken


# Model pricing in USD per 1M tokens.
MODEL_PRICING = {
    "gpt-6-luna": {
        "input": 0.10,
        "cached_input": 0.01,
        "output": 0.50,
        "long_context_threshold": 272_000,
        "long_context_input_multiplier": 2.0,
        "long_context_output_multiplier": 1.5,
    },
    "gpt-4o": {"input": 2.5, "cached_input": 1.25, "output": 10.0},
    "gpt-4o-mini": {"input": 0.15, "cached_input": 0.075, "output": 0.6},
}

MODEL_MAX_OUTPUT_TOKENS = {
    "gpt-6-luna": 128_000,
    "gpt-4o": 16_384,
    "gpt-4o-mini": 16_384,
}

# Prompt templates for different use cases
PROMPT_TEMPLATES = {
    "code_review": {
        "system": (
            "You are an expert Python code reviewer with deep knowledge of best practices, "
            "design patterns, and performance optimization. Provide constructive feedback "
            "focusing on correctness, readability, efficiency, and maintainability."
        ),
        "user_template": "Please review the following Python code for best practices and potential improvements:\n\n{code}",
    },
    "summarization": {
        "system": (
            "You are a skilled content summarizer. Create clear, concise summaries that "
            "capture the essential information and key points. Maintain accuracy and context."
        ),
        "user_template": "Summarize the following text in 3-5 key points:\n\n{content}",
    },
    "qa": {
        "system": (
            "You are a helpful assistant that answers questions based on provided context. "
            "If the answer is not in the context, say so clearly. Be accurate and concise."
        ),
        "user_template": "Context:\n{context}\n\nQuestion: {question}",
    },
    "creative_writing": {
        "system": (
            "You are a creative writer known for engaging, vivid storytelling. "
            "Write with flair and imagination while maintaining coherence and flow."
        ),
        "user_template": "Write a {style} story about: {topic}",
    },
}


class PromptTemplate(str, Enum):
    """Available prompt templates"""
    CODE_REVIEW = "code_review"
    SUMMARIZATION = "summarization"
    QA = "qa"
    CREATIVE_WRITING = "creative_writing"


def build_template_messages(
    template: PromptTemplate,
    **kwargs: Any,
) -> list[dict[str, str]]:
    """Build chat messages from a prompt template and its variables."""
    if template not in PromptTemplate:
        raise ValueError(f"Unknown template: {template}")

    template_def = PROMPT_TEMPLATES[template.value]
    return [
        {"role": "system", "content": template_def["system"]},
        {
            "role": "user",
            "content": template_def["user_template"].format(**kwargs),
        },
    ]


@dataclass
class TokenMetrics:
    """Tracks token usage metrics"""
    prompt_tokens: int = 0
    cached_prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cumulative_tokens: int = field(default=0, init=False)

    def update(self, prompt: int, completion: int, cached_prompt: int = 0) -> None:
        """Update token counts"""
        self.prompt_tokens = prompt
        self.cached_prompt_tokens = min(max(cached_prompt, 0), prompt)
        self.completion_tokens = completion
        self.total_tokens = prompt + completion
        self.cumulative_tokens += self.total_tokens


@dataclass
class CostMetrics:
    """Tracks cost metrics"""
    input_cost: float = 0.0
    cached_input_cost: float = 0.0
    output_cost: float = 0.0
    total_cost: float = 0.0
    cumulative_cost: float = field(default=0.0, init=False)

    def calculate(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        pricing: dict[str, int | float],
        cached_prompt_tokens: int = 0,
    ) -> None:
        """Calculate costs based on token usage and model pricing"""
        cached_tokens = min(max(cached_prompt_tokens, 0), prompt_tokens)
        uncached_tokens = prompt_tokens - cached_tokens
        input_multiplier = 1.0
        output_multiplier = 1.0
        if prompt_tokens > pricing.get("long_context_threshold", float("inf")):
            input_multiplier = pricing.get("long_context_input_multiplier", 1.0)
            output_multiplier = pricing.get("long_context_output_multiplier", 1.0)

        self.cached_input_cost = (
            cached_tokens * pricing.get("cached_input", pricing["input"])
            * input_multiplier / 1_000_000
        )
        self.input_cost = (
            uncached_tokens * pricing["input"] * input_multiplier / 1_000_000
            + self.cached_input_cost
        )
        self.output_cost = (
            completion_tokens * pricing["output"] * output_multiplier / 1_000_000
        )
        self.total_cost = self.input_cost + self.output_cost
        self.cumulative_cost += self.total_cost

    def to_dict(self) -> dict[str, float]:
        """Convert to dictionary"""
        return {
            "input_cost": self.input_cost,
            "cached_input_cost": self.cached_input_cost,
            "output_cost": self.output_cost,
            "total_cost": self.total_cost,
            "cumulative_cost": self.cumulative_cost,
        }


@dataclass
class CompletionResponse:
    """Represents a Chat Completion API response"""
    content: str
    tokens: TokenMetrics
    costs: CostMetrics
    model: str
    max_output_tokens: int


class ChatCompletionClient:
    """Client for OpenAI Chat Completion API"""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-6-luna",
        max_output_tokens: int = 1024,
    ):
        """
        Initialize the client

        Args:
            api_key: OpenAI API key
            model: Model identifier (default: gpt-6-luna)
            max_output_tokens: Maximum completion tokens per request
        """
        if not api_key or not api_key.strip():
            raise ValueError("OPENAI_API_KEY must not be empty.")
        if max_output_tokens <= 0:
            raise ValueError("MAX_OUTPUT_TOKENS must be a positive integer.")
        model = model.strip()
        if model not in MODEL_PRICING:
            raise ValueError(
                f"No token pricing is configured for model '{model}'. "
                "Add its current input and output rates before using it."
            )
        if max_output_tokens > MODEL_MAX_OUTPUT_TOKENS[model]:
            raise ValueError(
                f"MAX_OUTPUT_TOKENS cannot exceed {MODEL_MAX_OUTPUT_TOKENS[model]:,} "
                f"for model '{model}'."
            )

        self.model = model
        self.model_max_output_tokens = MODEL_MAX_OUTPUT_TOKENS[model]
        self.max_output_tokens = max_output_tokens
        self.base_url = "https://api.openai.com/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        }
        self.tokens = TokenMetrics()
        self.costs = CostMetrics()

        # Initialize tokenizer for the model
        try:
            self.tokenizer = tiktoken.encoding_for_model(model)
        except KeyError:
            # Fallback for unknown models
            self.tokenizer = tiktoken.get_encoding("cl100k_base")

    def validate_api_key(self) -> None:
        """Check that the API key is valid and can access the configured model."""
        try:
            response = requests.get(
                f"{self.base_url}/models/{self.model}",
                headers=self.headers,
                timeout=30,
            )
        except requests.RequestException as e:
            raise RuntimeError(
                f"Could not validate the OpenAI API key: {e}"
            ) from e

        if response.status_code == 401:
            raise ValueError("Invalid OpenAI API key.")
        if response.status_code == 403:
            raise ValueError(
                f"The API key does not have permission to access model '{self.model}'."
            )
        if response.status_code == 404:
            raise ValueError(
                f"Model '{self.model}' was not found or is unavailable to this API key."
            )
        if not response.ok:
            raise RuntimeError(
                f"API key validation failed with HTTP {response.status_code}: "
                f"{response.text}"
            )

    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        return len(self.tokenizer.encode(text))

    def estimate_message_tokens(self, messages: list[dict[str, str]]) -> int:
        """Estimate tokens for a message list"""
        # OpenAI adds overhead for formatting
        token_count = 0
        for message in messages:
            token_count += 4  # Per-message overhead
            for value in message.values():
                token_count += self.count_tokens(value)
        token_count += 2  # Reply overhead
        return token_count

    def call_chat_completion(
        self,
        messages: list[dict[str, str]],
        max_tokens: int | None = None,
    ) -> CompletionResponse:
        """
        Make a chat completion API call

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum output tokens (defaults to the configured limit)

        Returns:
            CompletionResponse with content, tokens, and costs

        Raises:
            ValueError: If API key is invalid
            RuntimeError: If API call fails
        """
        output_limit = self.max_output_tokens if max_tokens is None else max_tokens
        if output_limit <= 0:
            raise ValueError("The output token limit must be a positive integer.")
        if output_limit > self.model_max_output_tokens:
            raise ValueError(
                f"Output token limit cannot exceed "
                f"{self.model_max_output_tokens:,} for model '{self.model}'."
            )

        payload = {
            "model": self.model,
            "messages": messages,
            "max_completion_tokens": output_limit,
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=30,
            )
        except requests.RequestException as e:
            raise RuntimeError(f"Error: could not connect to OpenAI's API. {e}") from e

        if response.status_code == 401:
            raise ValueError("Error: Invalid API key provided.")
        if response.status_code == 429:
            raise RuntimeError(
                "Error: Rate limit exceeded. Please wait before retrying."
            )
        if response.status_code == 404:
            raise ValueError(
                f"Error: Model '{self.model}' not found. Check available models at "
                "https://platform.openai.com/docs/models"
            )
        if not response.ok:
            raise RuntimeError(
                f"Error: OpenAI API returned HTTP {response.status_code}. {response.text}"
            )

        try:
            data = response.json()
            if "error" in data:
                raise RuntimeError(f"API Error: {data['error'].get('message', 'Unknown error')}")

            content = data["choices"][0]["message"]["content"]
            usage = data["usage"]

            # Update token metrics
            prompt_tokens = usage["prompt_tokens"]
            completion_tokens = usage["completion_tokens"]
            prompt_details = usage.get("prompt_tokens_details", {})
            cached_prompt_tokens = prompt_details.get("cached_tokens", 0)
            self.tokens.update(
                prompt_tokens,
                completion_tokens,
                cached_prompt_tokens,
            )

            # Calculate costs
            self.costs.calculate(
                prompt_tokens,
                completion_tokens,
                MODEL_PRICING[self.model],
                cached_prompt_tokens,
            )

            return CompletionResponse(
                content=content,
                tokens=self.tokens,
                costs=self.costs,
                model=self.model,
                max_output_tokens=output_limit,
            )

        except (KeyError, TypeError, ValueError, IndexError) as e:
            raise RuntimeError(
                f"Error: Unexpected API response format. {e}"
            ) from e

    def call_with_template(
        self,
        template: PromptTemplate,
        **kwargs: Any,
    ) -> CompletionResponse:
        """
        Make a completion call using a prompt template

        Args:
            template: PromptTemplate enum value
            **kwargs: Template variables (e.g., code, content, context, etc.)

        Returns:
            CompletionResponse with content, tokens, and costs
        """
        return self.call_chat_completion(
            build_template_messages(template, **kwargs)
        )


def print_header(title: str) -> None:
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def print_response(response: CompletionResponse) -> None:
    """Print formatted response with token and cost analysis"""
    print(f"\nModel: {response.model}")
    print(f"Maximum output tokens: {response.max_output_tokens:,}")
    print("\nResponse:")
    print("-" * 60)
    print(response.content)
    print("-" * 60)

    print("\nToken Usage:")
    print(f"  Input tokens:       {response.tokens.prompt_tokens:,}")
    print(f"  Cached input:       {response.tokens.cached_prompt_tokens:,}")
    print(f"  Output tokens:      {response.tokens.completion_tokens:,}")
    print(f"  Total this request: {response.tokens.total_tokens:,}")
    print(f"  Session total:      {response.tokens.cumulative_tokens:,}")

    print("\nCost Analysis:")
    print(f"  Input cost (total): ${response.costs.input_cost:.8f}")
    print(f"  Cached input part:  ${response.costs.cached_input_cost:.8f}")
    print(f"  Output cost:        ${response.costs.output_cost:.8f}")
    print(f"  Total this request: ${response.costs.total_cost:.8f}")
    print(f"  Session total:      ${response.costs.cumulative_cost:.8f}")


def read_multiline_input(label: str) -> str:
    """Read pasted or typed text until the user enters END on its own line."""
    print(f"{label} (enter END on a line by itself when finished):")
    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)

    text = "\n".join(lines).strip()
    if not text:
        raise ValueError("Input cannot be empty.")
    return text


def get_user_request() -> tuple[str, list[dict[str, str]]] | None:
    """Ask the user to select a use case and collect the corresponding input."""
    print_header("Choose a use case")
    print("1. Custom prompt")
    print("2. Code review")
    print("3. Summarization")
    print("4. Question and answer")
    print("5. Creative writing")
    print("0. Exit")

    choice = input("Choice: ").strip()
    if choice == "0":
        return None
    if choice == "1":
        prompt = read_multiline_input("Enter your prompt")
        return "Custom prompt", [{"role": "user", "content": prompt}]
    if choice == "2":
        code = read_multiline_input("Paste the code to review")
        return "Code review", build_template_messages(
            PromptTemplate.CODE_REVIEW,
            code=code,
        )
    if choice == "3":
        content = read_multiline_input("Paste the text to summarize")
        return "Summarization", build_template_messages(
            PromptTemplate.SUMMARIZATION,
            content=content,
        )
    if choice == "4":
        context = read_multiline_input("Enter the context")
        question = input("Enter your question: ").strip()
        if not question:
            raise ValueError("Question cannot be empty.")
        return "Question and answer", build_template_messages(
            PromptTemplate.QA,
            context=context,
            question=question,
        )
    if choice == "5":
        style = input("Story style: ").strip()
        topic = input("Story topic: ").strip()
        if not style or not topic:
            raise ValueError("Both story style and topic are required.")
        return "Creative writing", build_template_messages(
            PromptTemplate.CREATIVE_WRITING,
            style=style,
            topic=topic,
        )

    raise ValueError("Choose one of the listed options.")


def main() -> int:
    """Main function"""
    env_path = Path(__file__).with_name(".env")
    config = dotenv_values(env_path)

    api_key = config.get("OPENAI_API_KEY")
    if not api_key:
        print(
            f"Error: set OPENAI_API_KEY in {env_path}. "
            "Copy .env.example to .env and add your key.",
            file=sys.stderr,
        )
        return 1

    try:
        model = (config.get("OPENAI_MODEL") or "gpt-6-luna").strip()
        max_output_tokens = int(config.get("MAX_OUTPUT_TOKENS") or "1024")
        client = ChatCompletionClient(
            api_key=api_key,
            model=model,
            max_output_tokens=max_output_tokens,
        )
        client.validate_api_key()
    except ValueError as e:
        print(f"Configuration Error: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"API validation error: {e}", file=sys.stderr)
        return 1

    print_header("OpenAI Chat Completion - Token & Cost Analysis")
    print(f"API key check: passed; '{model}' is available.")
    print(f"Maximum output tokens per request: {max_output_tokens:,}")

    total_calls = 0
    while True:
        try:
            request = get_user_request()
        except ValueError as e:
            print(f"Input error: {e}", file=sys.stderr)
            continue
        except EOFError:
            break

        if request is None:
            break

        use_case, messages = request
        print_header(use_case)
        try:
            response = client.call_chat_completion(messages)
        except (ValueError, RuntimeError) as e:
            print(f"API error: {e}", file=sys.stderr)
            continue

        total_calls += 1
        print_response(response)

    print_header("Session Summary")
    print(f"Total API calls: {total_calls}")
    print(f"Total tokens:    {client.tokens.cumulative_tokens:,}")
    print(f"Total cost:      ${client.costs.cumulative_cost:.8f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
