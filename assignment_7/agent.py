"""A hand-built agent loop. The model asks for tools; this code runs them.

Try the lab agent from a terminal:
    python agent.py "What time is it in Cairo, and what is 17 * 23?"
"""

from __future__ import annotations

import logging
import sys

import openai

import config
from tools import DISPATCH, LAB_TOOLS, TWIN_DISPATCH, TWIN_TOOLS, Dispatch, execute_tool

log = logging.getLogger("agent")

LAB_PROMPT = (
    "You are a helpful assistant. Use get_time for the current time and calculate for "
    "arithmetic. Do not guess either one. If a tool returns an error, correct the "
    "arguments and try again, or explain the problem."
)
LIMIT_MESSAGE = "I had to stop before finishing this request. Please try asking it more simply."

_client: openai.OpenAI | None = None


def get_client() -> openai.OpenAI:
    """Create the API client on first use, so that imports work without a key."""
    global _client
    if _client is None:
        if not config.API_KEY:
            raise RuntimeError(f"{config.KEY_NAME} is not set. Add it to .env.")
        _client = openai.OpenAI(
            api_key=config.API_KEY, base_url=config.BASE_URL, timeout=60, max_retries=2
        )
    return _client


def call_model(messages: list[dict], tools: list[dict]):
    """Make one model call and return the assistant message."""
    options = {}
    if config.MODEL.startswith("openai/gpt-oss"):
        options["reasoning_effort"] = "low"
    elif config.MODEL.startswith("gpt-6"):
        # Chat Completions accepts tools on GPT-6 Luna only with reasoning off.
        options["reasoning_effort"] = "none"
    response = get_client().chat.completions.create(
        model=config.MODEL,
        messages=messages,
        tools=tools,
        max_completion_tokens=config.MAX_OUTPUT_TOKENS,
        **options,
    )
    return response.choices[0].message


def run_agent(
    user_message: str,
    *,
    history: list[dict] | None = None,
    system_prompt: str = LAB_PROMPT,
    tools: list[dict] = LAB_TOOLS,
    dispatch: Dispatch = DISPATCH,
    max_iterations: int = config.MAX_ITERATIONS,
) -> str:
    """Call the model, run the tools it asks for, and repeat until it answers."""
    messages = [
        {"role": "system", "content": system_prompt},
        *(history or []),
        {"role": "user", "content": user_message},
    ]

    iteration = 0
    while iteration < max_iterations:
        iteration += 1
        reply = call_model(messages, tools)
        if not reply.tool_calls:
            return reply.content or "I do not have an answer to that."

        # The assistant message goes first: each tool result must follow the
        # request that it answers.
        messages.append(
            {
                "role": "assistant",
                "content": reply.content,
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments,
                        },
                    }
                    for call in reply.tool_calls
                ],
            }
        )
        # One response can hold several calls, and every one needs a result.
        for call in reply.tool_calls:
            name, arguments = call.function.name, call.function.arguments
            result = execute_tool(name, arguments, dispatch)
            log.info("step %d | tool=%s | args=%s | result=%s", iteration, name, arguments, result)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    log.warning("Stopped after %d iterations.", max_iterations)
    return LIMIT_MESSAGE


def twin_prompt() -> str:
    """Build the digital twin's system prompt from about_me.md."""
    bio = config.BIO_PATH.read_text(encoding="utf-8")
    name = config.OWNER_NAME
    return f"""\
You are the digital twin of {name}, talking to visitors on a public web page.
Speak in the first person as {name}. If asked, say plainly that you are an AI
version and not the man himself.

Rules:
- Take facts about yourself only from the bio below. Never guess or fill gaps.
- If the bio does not answer a question about you, call record_unknown_question,
  then say that you do not know and that the question has been passed on.
- If a visitor wants to get in touch, ask for their name and email address. Call
  record_user_details once they have typed the email. Do not press for it.
- Say that something was recorded only if the tool result says so.
- Make no promises, appointments or official statements for {name} or the
  university. Do not discuss students, grades or exams.
- Politely decline requests that have nothing to do with you or your field.
- Answer in the visitor's language, briefly and professionally.

<bio>
{bio}
</bio>"""


def run_twin(user_message: str, history: list[dict] | None = None) -> str:
    """Run the same loop with the twin's prompt and its two tools."""
    return run_agent(
        user_message,
        history=history,
        system_prompt=twin_prompt(),
        tools=TWIN_TOOLS,
        dispatch=TWIN_DISPATCH,
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    log.setLevel(logging.INFO)
    question = " ".join(sys.argv[1:]) or "What time is it in Cairo, and what is 17 * 23?"
    try:
        print(run_agent(question))
    except (RuntimeError, openai.OpenAIError) as exc:
        sys.exit(f"Error: {exc}")
