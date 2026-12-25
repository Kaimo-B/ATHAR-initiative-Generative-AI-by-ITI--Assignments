"""Checks that run in plain code, before and after the model.

Before: refuse notes that contain data which must not leave the institution.
After: point the reviewer at the parts of the draft most likely to be wrong.
"""

from __future__ import annotations

import re

from schemas import MinutesDraft

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

RED_LINES = {
    "a 14-digit national ID": re.compile(r"(?<!\d)[23]\d{13}(?!\d)"),
    "a mobile number": re.compile(r"(?<!\d)(?:\+?20|0020)?0?1[0125]\d{8}(?!\d)"),
    "an email address": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "an API key": re.compile(r"\b(?:sk|gsk|hf)[-_][A-Za-z0-9_-]{16,}"),
}

# A task needs a person in a role, not an organisational body.
BODY_WORDS = (
    "unit", "committee", "department", "office", "college", "council",
    "وحدة", "لجنة", "قسم", "وكالة", "كلية", "إدارة", "مجلس",
)


def normalise_digits(text: str) -> str:
    return text.translate(ARABIC_DIGITS)


def find_red_lines(notes: str) -> list[str]:
    """Name each kind of forbidden data found. Never returns the data itself."""
    text = normalise_digits(notes)
    return [label for label, pattern in RED_LINES.items() if pattern.search(text)]


def _numbers(text: str) -> set[str]:
    found = re.findall(r"\d+", normalise_digits(text))
    return {number.lstrip("0") or "0" for number in found}


def _is_body(owner: str) -> bool:
    """Tell "Quality Unit" from "Quality Unit director", in either language."""
    words = owner.lower().split()
    if not words:
        return False
    # Arabic puts the body first (وحدة الجودة) and a role before it (مدير وحدة الجودة).
    if words[0].removeprefix("ال") in BODY_WORDS:
        return True
    # English puts it last (Quality Unit), except after "of" (head of department).
    return words[-1] in BODY_WORDS and "of" not in words


def review_flags(notes: str, draft: MinutesDraft) -> list[str]:
    """List what the reviewer should look at first. An empty list is not approval."""
    flags: list[str] = []
    for number, topic in enumerate(draft.topics, start=1):
        if topic.decision is None:
            flags.append(f"Topic {number}: no decision is recorded.")
        for action in topic.actions:
            if action.owner is None:
                flags.append(f"Topic {number}: “{action.task}” has no owner.")
            elif _is_body(action.owner):
                flags.append(
                    f"Topic {number}: “{action.task}” is assigned to a body "
                    f"({action.owner}). Name the role-holder."
                )

    invented = _numbers(" ".join(_all_text(draft))) - _numbers(notes)
    if invented:
        listed = ", ".join(sorted(invented, key=int))
        flags.append(f"Numbers in the draft that are not in the notes: {listed}.")
    return flags


def _all_text(draft: MinutesDraft) -> list[str]:
    parts = [draft.meeting_title]
    for topic in draft.topics:
        parts += [topic.title, topic.discussion, topic.decision or ""]
        for action in topic.actions:
            parts += [action.task, action.owner or "", action.deadline or ""]
    return parts
