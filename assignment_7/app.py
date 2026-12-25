"""Gradio chat page for the digital twin. Run with: python app.py"""

from __future__ import annotations

import logging

import gradio as gr
import openai

import config
from agent import run_twin

try:
    # Free Hugging Face accounts can host Gradio only on ZeroGPU hardware, which
    # refuses to start unless it finds a GPU function. This one is never called.
    import spaces

    @spaces.GPU(duration=1)
    def _zerogpu_startup_check() -> None:
        return None

except ImportError:
    pass

logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(message)s")
log = logging.getLogger("agent")
log.setLevel(logging.INFO)


def plain_text(content: object) -> str:
    """Gradio 6 sends message content as a list of parts; join the text ones."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            part["text"] for part in content if isinstance(part, dict) and part.get("type") == "text"
        )
    return ""


def clean_history(history: list[dict]) -> list[dict]:
    """Keep only what the model needs. Visitors cannot add system messages."""
    return [
        {"role": item["role"], "content": plain_text(item["content"])}
        for item in history
        if item["role"] in ("user", "assistant")
    ]


def respond(message: str, history: list[dict]) -> str:
    message = message.strip()
    past = clean_history(history)
    if not message:
        return "Please type a question."
    if len(message) > config.MAX_MESSAGE_CHARS:
        return f"Please keep messages under {config.MAX_MESSAGE_CHARS:,} characters."
    if sum(item["role"] == "user" for item in past) >= config.MAX_USER_TURNS:
        return "This conversation has reached its limit. Please start a new one."
    if not config.API_KEY:
        return "The owner has not set an API key yet, so I cannot answer."
    try:
        return run_twin(message, past)
    except openai.OpenAIError as exc:
        # The details go to the private log, not to a public page.
        log.error("Model call failed: %s", type(exc).__name__)
        return "Sorry, I could not reach the model just now. Please try again in a minute."


demo = gr.ChatInterface(
    fn=respond,
    title=f"{config.OWNER_NAME}: digital twin",
    description=(
        "An AI version of me that answers from a short bio. It can be wrong. "
        "If you share your name and email, they are sent to me so that I can reply."
    ),
    examples=[
        "What is your research about?",
        "What do you teach?",
        "ما هو تخصصك؟",
        "How can I get in touch with you?",
    ],
    cache_examples=False,
)

if __name__ == "__main__":
    demo.launch()
