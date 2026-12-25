"""Render an approved draft as Markdown."""

from __future__ import annotations

from schemas import Language, MinutesDraft

ORDINALS = (
    "الأول الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر"
).split()

LABELS = {
    "Arabic": {
        "decision": "القرار",
        "none": "لم يُسجَّل قرار",
        "actions": "التكليفات",
        "owner": "المسئول",
        "deadline": "الموعد",
        "unset": "غير محدد",
        "note": "صيغت هذه المسودة بمساعدة الذكاء الاصطناعي، وراجعها",
    },
    "English": {
        "decision": "Decision",
        "none": "No decision recorded",
        "actions": "Actions",
        "owner": "Owner",
        "deadline": "Deadline",
        "unset": "not set",
        "note": "Drafted with AI assistance and reviewed by",
    },
}


def topic_heading(number: int, title: str, language: Language) -> str:
    if language == "English":
        return f"Topic {number}: {title}"
    ordinal = ORDINALS[number - 1] if number <= len(ORDINALS) else str(number)
    return f"الموضوع {ordinal}: {title}"


def to_markdown(draft: MinutesDraft, language: Language, reviewer: str) -> str:
    label = LABELS[language]
    lines = [f"# {draft.meeting_title}", ""]
    for number, topic in enumerate(draft.topics, start=1):
        lines += [f"## {topic_heading(number, topic.title, language)}", ""]
        if topic.discussion:
            lines += [topic.discussion, ""]
        lines += [f"**{label['decision']}:** {topic.decision or label['none']}", ""]
        if topic.actions:
            lines += [f"**{label['actions']}:**", ""]
            for action in topic.actions:
                owner = action.owner or label["unset"]
                deadline = action.deadline or label["unset"]
                lines.append(
                    f"- {action.task} ({label['owner']}: {owner}، {label['deadline']}: {deadline})"
                    if language == "Arabic"
                    else f"- {action.task} ({label['owner']}: {owner}; {label['deadline']}: {deadline})"
                )
            lines.append("")
    lines += ["---", "", f"{label['note']}: {reviewer}"]
    return "\n".join(lines) + "\n"
