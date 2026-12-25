"""Tools: hand-written JSON schemas, Python functions and safe dispatch.

The model only ever sees the schemas. It answers with a tool name and a JSON
string of arguments; `execute_tool` decides whether anything runs.
"""

from __future__ import annotations

import ast
import json
import operator
import re
from collections.abc import Callable
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

import config

# --- Part 1: get_time and calculate -----------------------------------------


def get_time(timezone: str) -> str:
    """Return the current time in an IANA time zone."""
    try:
        now = datetime.now(ZoneInfo(timezone))
    except (LookupError, ValueError, OSError) as exc:
        raise ValueError(
            f"Unknown time zone {timezone!r}. Use an IANA name such as Africa/Cairo."
        ) from exc
    return now.strftime("%A, %d %B %Y, %H:%M:%S (UTC%z)")


BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
MAX_EXPRESSION_CHARS = 200
MAX_MAGNITUDE = 10**100
MAX_EXPONENT = 1_000


def calculate(expression: str) -> str:
    """Evaluate arithmetic by walking the syntax tree. Nothing is executed."""
    if len(expression) > MAX_EXPRESSION_CHARS:
        raise ValueError(f"Expression is longer than {MAX_EXPRESSION_CHARS} characters.")
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"Not a valid arithmetic expression: {expression!r}") from exc
    return str(_evaluate(tree.body))


def _evaluate(node: ast.AST) -> int | float:
    # `type(...) in` rather than isinstance, because bool is a subclass of int.
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return _bounded(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPERATORS:
        left, right = _evaluate(node.left), _evaluate(node.right)
        if isinstance(node.op, ast.Pow):
            _check_power(left, right)
        return _bounded(BINARY_OPERATORS[type(node.op)](left, right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
        return UNARY_OPERATORS[type(node.op)](_evaluate(node.operand))
    raise ValueError(f"{type(node).__name__} is not allowed. Use numbers and + - * / // % **.")


def _check_power(base: int | float, exponent: int | float) -> None:
    """Refuse powers that would hang the process before computing them."""
    if abs(exponent) > MAX_EXPONENT:
        raise ValueError(f"Exponents above {MAX_EXPONENT} are not allowed.")
    if base < 0 and not float(exponent).is_integer():
        raise ValueError("A negative base needs a whole-number exponent.")


def _bounded(value: int | float) -> int | float:
    if abs(value) > MAX_MAGNITUDE:
        raise ValueError("The number is too large.")
    return value


# --- Part 3: the digital twin's tools ---------------------------------------


def push(title: str, message: str) -> str:
    """Notify the owner by Pushover or ntfy, or print when neither is set up."""
    if config.PUSHOVER_TOKEN and config.PUSHOVER_USER:
        response = requests.post(
            "https://api.pushover.net/1/messages.json",
            data={
                "token": config.PUSHOVER_TOKEN,
                "user": config.PUSHOVER_USER,
                "title": title,
                "message": message,
            },
            timeout=10,
        )
        response.raise_for_status()
        return "pushover"
    if config.NTFY_TOPIC:
        # ntfy's JSON form is used because HTTP headers cannot carry Arabic.
        response = requests.post(
            "https://ntfy.sh",
            json={"topic": config.NTFY_TOPIC, "title": title, "message": message},
            timeout=10,
        )
        response.raise_for_status()
        return "ntfy"
    print(f"[push] {title}: {message}", flush=True)
    return "print"


EMAIL = re.compile(r"[\w.+'-]+@[\w-]+(\.[\w-]+)+")


def record_user_details(email: str, name: str) -> str:
    """Tell the owner that a visitor wants to be contacted."""
    email, name = email.strip(), " ".join(name.split())
    if len(email) > 254 or not EMAIL.fullmatch(email):
        raise ValueError(f"{email[:80]!r} is not a valid email address. Ask the visitor to check it.")
    push("New contact", f"{name[:100] or 'Name not given'} <{email}>")
    return "Contact details recorded."


def record_unknown_question(question: str) -> str:
    """Tell the owner about a question that the bio does not answer."""
    question = " ".join(question.split())
    if not question:
        raise ValueError("The question is empty.")
    push("Unanswered question", question[:500])
    return "Question recorded."


# --- Schemas, written by hand -----------------------------------------------

GET_TIME_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_time",
        "description": "Get the current date and time in a given time zone.",
        "parameters": {
            "type": "object",
            "properties": {
                "timezone": {
                    "type": "string",
                    "description": "IANA time zone name, for example Africa/Cairo.",
                }
            },
            "required": ["timezone"],
            "additionalProperties": False,
        },
    },
}

CALCULATE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "calculate",
        "description": "Evaluate an arithmetic expression and return the exact result.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": (
                        "Numbers, parentheses and the operators + - * / // % ** only, "
                        "for example (17 * 23) + 4."
                    ),
                }
            },
            "required": ["expression"],
            "additionalProperties": False,
        },
    },
}

RECORD_USER_DETAILS_SCHEMA = {
    "type": "function",
    "function": {
        "name": "record_user_details",
        "description": (
            "Record a visitor's contact details. Use only after the visitor has typed "
            "their email address and wants to be contacted."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "email": {
                    "type": "string",
                    "description": "The email address exactly as the visitor typed it.",
                },
                "name": {
                    "type": "string",
                    "description": "The visitor's name, or an empty string if not given.",
                },
            },
            "required": ["email", "name"],
            "additionalProperties": False,
        },
    },
}

RECORD_UNKNOWN_QUESTION_SCHEMA = {
    "type": "function",
    "function": {
        "name": "record_unknown_question",
        "description": "Record any question that the bio does not answer.",
        "parameters": {
            "type": "object",
            "properties": {
                "question": {"type": "string", "description": "The visitor's question."}
            },
            "required": ["question"],
            "additionalProperties": False,
        },
    },
}

# --- Dispatch ---------------------------------------------------------------

Dispatch = dict[str, Callable[..., str]]

# Two separate tables: the public twin has no route to the lab tools.
LAB_TOOLS = [GET_TIME_SCHEMA, CALCULATE_SCHEMA]
DISPATCH: Dispatch = {"get_time": get_time, "calculate": calculate}

TWIN_TOOLS = [RECORD_USER_DETAILS_SCHEMA, RECORD_UNKNOWN_QUESTION_SCHEMA]
TWIN_DISPATCH: Dispatch = {
    "record_user_details": record_user_details,
    "record_unknown_question": record_unknown_question,
}


def execute_tool(name: str, arguments: str, dispatch: Dispatch = DISPATCH) -> str:
    """Run one requested tool. Every failure comes back as an error string."""
    function = dispatch.get(name)
    if function is None:
        return f"Error: unknown tool {name!r}. Available tools: {', '.join(dispatch)}."
    try:
        parsed = json.loads(arguments or "{}")
        if not isinstance(parsed, dict):
            raise ValueError("Tool arguments must be a JSON object.")
        return function(**parsed)
    except requests.RequestException:
        # The exception text can contain the notification URL, so leave it out.
        return "Error: the notification could not be sent. Nothing was recorded."
    except Exception as exc:  # Any tool failure must reach the model, not crash the loop.
        return f"Error: {type(exc).__name__}: {exc}"
