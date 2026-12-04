"""Local renderer and completeness checker for role-based meeting notes."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Action:
    description: str
    owner_role: str
    deadline: str


@dataclass(frozen=True)
class AgendaItem:
    title: str
    decision: str
    actions: tuple[Action, ...]


@dataclass(frozen=True)
class Meeting:
    title: str
    meeting_date: str
    agenda: tuple[AgendaItem, ...]


def _text(value: Any, label: str, *, required: bool = True) -> str:
    if value is None and not required:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string.")
    result = value.strip()
    if required and not result:
        raise ValueError(f"{label} must not be empty.")
    return result


def _validate_iso_date(value: str, label: str) -> None:
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"{label} must use YYYY-MM-DD format.") from error
    if parsed.isoformat() != value:
        raise ValueError(f"{label} must use YYYY-MM-DD format.")


def parse_meeting(data: Any) -> Meeting:
    """Validate JSON-shaped meeting notes and convert them to typed records."""
    if not isinstance(data, dict):
        raise ValueError("The JSON root must be an object.")

    title = _text(data.get("meeting_title"), "meeting_title")
    meeting_date = _text(data.get("meeting_date"), "meeting_date")
    _validate_iso_date(meeting_date, "meeting_date")

    raw_agenda = data.get("agenda")
    if not isinstance(raw_agenda, list) or not raw_agenda:
        raise ValueError("agenda must be a non-empty list.")

    agenda: list[AgendaItem] = []
    for index, raw_item in enumerate(raw_agenda, start=1):
        label = f"agenda[{index - 1}]"
        if not isinstance(raw_item, dict):
            raise ValueError(f"{label} must be an object.")

        item_title = _text(raw_item.get("topic"), f"{label}.topic")
        decision = _text(
            raw_item.get("decision"), f"{label}.decision", required=False
        )
        raw_actions = raw_item.get("actions", [])
        if not isinstance(raw_actions, list):
            raise ValueError(f"{label}.actions must be a list.")

        actions: list[Action] = []
        for action_index, raw_action in enumerate(raw_actions, start=1):
            action_label = f"{label}.actions[{action_index - 1}]"
            if not isinstance(raw_action, dict):
                raise ValueError(f"{action_label} must be an object.")
            action_description = _text(
                raw_action.get("description"), f"{action_label}.description"
            )
            owner_role = _text(
                raw_action.get("owner_role"),
                f"{action_label}.owner_role",
                required=False,
            )
            deadline = _text(
                raw_action.get("deadline"),
                f"{action_label}.deadline",
                required=False,
            )
            if deadline:
                _validate_iso_date(deadline, f"{action_label}.deadline")
            actions.append(Action(action_description, owner_role, deadline))

        agenda.append(AgendaItem(item_title, decision, tuple(actions)))

    return Meeting(title, meeting_date, tuple(agenda))


def find_review_flags(meeting: Meeting) -> list[str]:
    """Flag missing fields reviewers should verify before signing."""
    flags: list[str] = []
    for topic_number, item in enumerate(meeting.agenda, start=1):
        if not item.decision:
            flags.append(
                f"Topic {topic_number} ({item.title}): no decision was recorded."
            )
        for action_number, action in enumerate(item.actions, start=1):
            if not action.owner_role:
                flags.append(
                    f"Topic {topic_number}, action {action_number}: "
                    "no responsible role-holder was recorded."
                )
    return flags


def render_minutes(meeting: Meeting, language: str = "ar") -> str:
    """Render notes without paraphrasing or adding facts."""
    if language not in {"ar", "en"}:
        raise ValueError("language must be 'ar' or 'en'.")

    if language == "ar":
        lines = [
            "# مسودة محضر اجتماع — تتطلب مراجعة بشرية",
            "",
            f"**عنوان الاجتماع:** {meeting.title}",
            f"**التاريخ:** {meeting.meeting_date}",
            "",
        ]
        for number, item in enumerate(meeting.agenda, start=1):
            lines.extend(
                [
                    f"## الموضوع {number}: {item.title}",
                    f"**القرار:** {item.decision or '[لم يُسجل قرار]'}",
                    "**الإجراءات:**",
                ]
            )
            if not item.actions:
                lines.append("- لا توجد إجراءات مسجلة.")
            for action in item.actions:
                action_line = f"- {action.description}"
                action_line += (
                    f" — **المسؤول:** {action.owner_role or '[لم يُحدد]'}"
                )
                if action.deadline:
                    action_line += f" — **الموعد النهائي:** {action.deadline}"
                lines.append(action_line)
            lines.append("")

        lines.extend(
            [
                "## قائمة مراجعة قبل الاعتماد",
                "- طابق كل قرار وإجراء مع الملاحظات الأصلية.",
                "- تحقق من الأدوار والتواريخ والمصطلحات.",
                "- يراجع المحضر ويعتمده الممثل المخول.",
            ]
        )
        flags_heading = "## نقاط تتطلب التحقق"
        no_flags = "- لم تُكتشف حقول قرار أو مسؤول ناقصة."
    else:
        lines = [
            "# Meeting minutes draft — human review required",
            "",
            f"**Meeting:** {meeting.title}",
            f"**Date:** {meeting.meeting_date}",
            "",
        ]
        for number, item in enumerate(meeting.agenda, start=1):
            lines.extend(
                [
                    f"## Topic {number}: {item.title}",
                    f"**Decision:** {item.decision or '[No decision recorded]'}",
                    "**Actions:**",
                ]
            )
            if not item.actions:
                lines.append("- No actions recorded.")
            for action in item.actions:
                action_line = f"- {action.description}"
                action_line += (
                    f" — **Owner:** {action.owner_role or '[Not assigned]'}"
                )
                if action.deadline:
                    action_line += f" — **Deadline:** {action.deadline}"
                lines.append(action_line)
            lines.append("")

        lines.extend(
            [
                "## Review checklist before approval",
                "- Check every decision and action against the source notes.",
                "- Verify roles, dates, and terminology.",
                "- The authorized representative reviews and approves the minutes.",
            ]
        )
        flags_heading = "## Items to verify"
        no_flags = "- No missing decision or owner fields were detected."

    flags = find_review_flags(meeting)
    lines.extend(["", flags_heading])
    lines.extend(f"- {flag}" for flag in flags)
    if not flags:
        lines.append(no_flags)
    return "\n".join(lines) + "\n"


def _load_meeting(path: Path) -> Meeting:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read valid UTF-8 JSON from {path}: {error}") from error
    return parse_meeting(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render anonymized, structured meeting notes as review-ready minutes."
    )
    parser.add_argument("--input", type=Path, required=True, help="Path to meeting-notes JSON.")
    parser.add_argument("--output", type=Path, help="Output Markdown path (default: input name with .md).")
    parser.add_argument(
        "--language", choices=("ar", "en"), default="ar", help="Output labels language."
    )
    args = parser.parse_args(argv)

    output_path = args.output or args.input.with_suffix(".md")
    try:
        if args.input.resolve() == output_path.resolve():
            raise ValueError("Input and output paths must be different.")
        meeting = _load_meeting(args.input)
        markdown = render_minutes(meeting, args.language)
        output_path.write_text(markdown, encoding="utf-8")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    flags = find_review_flags(meeting)
    print(f"Draft written to {output_path}")
    print(f"Review flags: {len(flags)}")
    for flag in flags:
        print(f"- {flag}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
