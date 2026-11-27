"""
Assignment 3: Chat Completion API with Automated Token & Cost Analysis

This script demonstrates direct integration with OpenAI's Chat Completion API,
including token counting, cost calculation, and multiple prompt templates.
"""

import sys
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Any
from enum import Enum

from dotenv import dotenv_values
import requests
import tiktoken


# Model pricing (input cost per 1K tokens, output cost per 1K tokens)
MODEL_PRICING = {
    "gpt-4o": {"input": 0.015, "output": 0.060},
    "gpt-4o-mini": {"input": 0.0015, "output": 0.0060},
    "gpt-4-turbo": {"input": 0.010, "output": 0.030},
    "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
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


@dataclass
class TokenMetrics:
    """Tracks token usage metrics"""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cumulative_tokens: int = field(default=0, init=False)

    def update(self, prompt: int, completion: int) -> None:
        """Update token counts"""
        self.prompt_tokens = prompt
        self.completion_tokens = completion
        self.total_tokens = prompt + completion
        self.cumulative_tokens += self.total_tokens

    def to_dict(self) -> dict[str, int]:
        """Convert to dictionary"""
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "cumulative_tokens": self.cumulative_tokens,
        }


@dataclass
class CostMetrics:
    """Tracks cost metrics"""
    input_cost: float = 0.0
    output_cost: float = 0.0
    total_cost: float = 0.0
    cumulative_cost: float = field(default=0.0, init=False)

    def calculate(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        pricing: dict[str, float],
    ) -> None:
        """Calculate costs based on token usage and model pricing"""
        self.input_cost = (prompt_tokens * pricing["input"]) / 1000
        self.output_cost = (completion_tokens * pricing["output"]) / 1000
        self.total_cost = self.input_cost + self.output_cost
        self.cumulative_cost += self.total_cost

    def to_dict(self) -> dict[str, float]:
        """Convert to dictionary"""
        return {
            "input_cost": self.input_cost,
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
    temperature: float


class ChatCompletionClient:
    """Client for OpenAI Chat Completion API"""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini", temperature: float = 0.7):
        """
        Initialize the client

        Args:
            api_key: OpenAI API key
            model: Model identifier (default: gpt-4o-mini)
            temperature: Sampling temperature (0-2, default: 0.7)
        """
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.base_url = "https://api.openai.com/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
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

    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        return len(self.tokenizer.encode(text))

    def estimate_message_tokens(self, messages: list[dict[str, str]]) -> int:
        """Estimate tokens for a message list"""
        # OpenAI adds overhead for formatting
        token_count = 0
        for message in messages:
            token_count += 4  # Per-message overhead
            for key, value in message.items():
                token_count += self.count_tokens(value)
        token_count += 2  # Reply overhead
        return token_count

    def call_chat_completion(
        self,
        messages: list[dict[str, str]],
        max_tokens: Optional[int] = None,
        stream: bool = False,
    ) -> CompletionResponse:
        """
        Make a chat completion API call

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens in response (optional)
            stream: Whether to stream the response (default: False)

        Returns:
            CompletionResponse with content, tokens, and costs

        Raises:
            ValueError: If API key is invalid
            RuntimeError: If API call fails
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens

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
            usage = data.get("usage", {})

            # Update token metrics
            prompt_tokens = usage.get("prompt_tokens", 0)
            completion_tokens = usage.get("completion_tokens", 0)
            self.tokens.update(prompt_tokens, completion_tokens)

            # Calculate costs
            if self.model in MODEL_PRICING:
                self.costs.calculate(
                    prompt_tokens,
                    completion_tokens,
                    MODEL_PRICING[self.model],
                )

            return CompletionResponse(
                content=content,
                tokens=self.tokens,
                costs=self.costs,
                model=self.model,
                temperature=self.temperature,
            )

        except (KeyError, TypeError, ValueError) as e:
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
        if template not in PromptTemplate:
            raise ValueError(f"Unknown template: {template}")

        template_def = PROMPT_TEMPLATES[template.value]
        system_message = template_def["system"]
        user_message = template_def["user_template"].format(**kwargs)

        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ]

        return self.call_chat_completion(messages)


def print_header(title: str) -> None:
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def print_response(response: CompletionResponse) -> None:
    """Print formatted response with token and cost analysis"""
    print("\nResponse:")
    print("-" * 60)
    print(response.content)
    print("-" * 60)

    print("\nToken Usage:")
    print(f"  Prompt tokens:      {response.tokens.prompt_tokens:,}")
    print(f"  Completion tokens:  {response.tokens.completion_tokens:,}")
    print(f"  Total tokens:       {response.tokens.total_tokens:,}")
    print(f"  Cumulative tokens:  {response.tokens.cumulative_tokens:,}")

    print("\nCost Analysis:")
    print(f"  Input cost:    ${response.costs.input_cost:.6f}")
    print(f"  Output cost:   ${response.costs.output_cost:.6f}")
    print(f"  Total cost:    ${response.costs.total_cost:.6f}")
    print(f"  Running total: ${response.costs.cumulative_cost:.6f}")


def main() -> int:
    """Main function"""
    # Load configuration
    env_path = Path(__file__).with_name(".env")
    config = dotenv_values(env_path)

    api_key = config.get("OPENAI_API_KEY")
    if not api_key:
        print(
            f"Error: set OPENAI_API_KEY in {env_path}.",
            file=sys.stderr,
        )
        return 1

    model = config.get("OPENAI_MODEL", "gpt-4o-mini")

    print_header("Chat Completion API - Token & Cost Analysis")

    try:
        # Initialize client
        client = ChatCompletionClient(api_key, model=model, temperature=0.7)
        print(f"\nModel:       {model}")
        print(f"Temperature: 0.7")

        # Example 1: Code Review using template
        print_header("Example 1: Code Review")
        sample_code = '''
def calculate_average(numbers):
    total = 0
    for n in numbers:
        total = total + n
    return total / len(numbers)
'''
        response = client.call_with_template(
            PromptTemplate.CODE_REVIEW,
            code=sample_code,
        )
        print_response(response)

        # Example 2: Content Summarization
        print_header("Example 2: Content Summarization")
        sample_content = (
            "Artificial intelligence has revolutionized many industries. Machine learning models "
            "can process vast amounts of data, identify patterns, and make predictions with "
            "remarkable accuracy. From healthcare to finance, AI applications are increasing "
            "efficiency and enabling new possibilities. However, responsible AI development "
            "requires careful attention to bias, privacy, and ethical considerations."
        )
        response = client.call_with_template(
            PromptTemplate.SUMMARIZATION,
            content=sample_content,
        )
        print_response(response)

        # Example 3: Question Answering
        print_header("Example 3: Question Answering")
        context = "Python is a high-level, interpreted programming language known for its simplicity and readability."
        question = "What is Python and what are its key characteristics?"
        response = client.call_with_template(
            PromptTemplate.QA,
            context=context,
            question=question,
        )
        print_response(response)

        # Example 4: Creative Writing
        print_header("Example 4: Creative Writing")
        response = client.call_with_template(
            PromptTemplate.CREATIVE_WRITING,
            style="science fiction",
            topic="time travel",
        )
        print_response(response)

        # Final summary
        print_header("Session Summary")
        print(f"\nTotal API Calls:    4")
        print(f"Total Tokens Used:  {client.tokens.cumulative_tokens:,}")
        print(f"Total Cost:         ${client.costs.cumulative_cost:.6f}")

        return 0

    except ValueError as e:
        print(f"Configuration Error: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"API Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
