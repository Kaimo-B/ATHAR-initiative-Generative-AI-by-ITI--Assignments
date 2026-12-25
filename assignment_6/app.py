"""Streamlit interface. Run with: streamlit run app.py

State rules:
- The model's draft in `st.session_state.draft` is never modified.
- The reviewer's edits live in widgets whose keys include `draft_id`, so a new
  draft always starts with clean widgets.
- The approval checkbox key includes a hash of the text, so any edit after
  approval clears the approval.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd
import streamlit as st
from pydantic import ValidationError

from checks import review_flags
from config import load_settings
from export import to_markdown, topic_heading
from models import ModelError, Usage, build_model
from pipeline import PipelineError, draft_minutes
from schemas import ActionItem, MinutesDraft, Topic

HERE = Path(__file__).parent
SAMPLES = {"English": "sample_notes_en.txt", "Arabic": "sample_notes_ar.txt"}
INITIAL_STATE = {
    "notes": "",
    "draft": None,
    "draft_id": 0,
    "draft_notes": "",
    "draft_language": "Arabic",
    "usage": Usage(),
    "calls": 0,
    "error": None,
}


def init_state() -> None:
    for key, value in INITIAL_STATE.items():
        st.session_state.setdefault(key, value)


def load_sample() -> None:
    path = HERE / SAMPLES[st.session_state.language]
    st.session_state.notes = path.read_text(encoding="utf-8")


def reset_session() -> None:
    draft_id = st.session_state.draft_id
    for key, value in INITIAL_STATE.items():
        st.session_state[key] = value
    st.session_state.draft_id = draft_id + 1


def generate(settings) -> None:
    """Call the pipeline and store either a draft or an error, never both."""
    state = st.session_state
    state.error = None
    try:
        result = draft_minutes(
            build_model(settings),
            state.notes,
            state.language,
            max_prompt_tokens=settings.max_prompt_tokens,
        )
    except (PipelineError, ModelError) as exc:
        state.error = str(exc)
        return
    state.draft = result.draft
    state.draft_id += 1
    state.draft_notes = state.notes
    state.draft_language = state.language
    state.usage = state.usage + result.usage
    state.calls += result.calls


def sidebar(settings) -> None:
    with st.sidebar:
        st.header("Session")
        if settings.demo_mode:
            st.warning(
                f"Demo mode: {settings.provider.key_variable} is not set. "
                "Notes are split by rules, not by an LLM."
            )
        else:
            st.success(f"Using {settings.model} on {settings.provider.name}")
        st.radio("Minutes language", ["Arabic", "English"], key="language", horizontal=True)
        usage = st.session_state.usage
        st.metric("Model calls", 0 if settings.demo_mode else st.session_state.calls)
        st.metric("Tokens (in / out)", f"{usage.input_tokens:,} / {usage.output_tokens:,}")
        st.metric("Estimated cost", f"${usage.cost(settings.model):.5f}")
        st.button("Start over", on_click=reset_session, width="stretch")


def edit_topic(number: int, topic: Topic, language: str) -> Topic:
    """Show one topic as editable widgets and return its current value."""
    prefix = f"d{st.session_state.draft_id}_t{number}"
    with st.expander(topic_heading(number, topic.title, language), expanded=number == 1):
        title = st.text_input("Title", topic.title, key=f"{prefix}_title")
        discussion = st.text_area("Discussion", topic.discussion, key=f"{prefix}_discussion")
        decision = st.text_area(
            "Decision",
            topic.decision or "",
            key=f"{prefix}_decision",
            placeholder="No decision in the notes",
        )
        st.caption("Actions")
        # dtype=str keeps the columns editable when a topic has no actions yet.
        table = pd.DataFrame(
            [(a.task, a.owner or "", a.deadline or "") for a in topic.actions],
            columns=["task", "owner", "deadline"],
            dtype=str,
        )
        edited = st.data_editor(
            table,
            num_rows="dynamic",
            width="stretch",
            key=f"{prefix}_actions",
            column_config={
                "task": st.column_config.TextColumn("Task", width="large"),
                "owner": st.column_config.TextColumn("Owner"),
                "deadline": st.column_config.TextColumn("Deadline"),
            },
        )
    rows = edited.fillna("").itertuples(index=False)
    actions = [
        ActionItem(task=task, owner=owner or None, deadline=deadline or None)
        for task, owner, deadline in rows
        if task.strip()
    ]
    return Topic(title=title, discussion=discussion, decision=decision or None, actions=actions)


def review(draft: MinutesDraft) -> MinutesDraft | None:
    language = st.session_state.draft_language
    st.subheader("2. Review the draft")
    if st.session_state.notes != st.session_state.draft_notes:
        st.info("The notes changed after this draft was made. Draft again to include the changes.")
    title = st.text_input(
        "Meeting title", draft.meeting_title, key=f"d{st.session_state.draft_id}_meeting"
    )
    try:
        topics = [edit_topic(i, topic, language) for i, topic in enumerate(draft.topics, 1)]
        current = MinutesDraft(meeting_title=title, topics=topics)
    except ValidationError:
        st.error("The meeting title and every topic title need some text.")
        return None

    flags = review_flags(st.session_state.draft_notes, current)
    if flags:
        st.warning("Look at these first:\n\n" + "\n".join(f"- {flag}" for flag in flags))
    else:
        st.success("The automatic checks found nothing. They cannot confirm the draft is right.")
    return current


def approve_and_export(current: MinutesDraft) -> None:
    st.subheader("3. Approve and download")
    reviewer = st.text_input("Reviewed by (role)", key="reviewer", placeholder="Council secretary")
    text = to_markdown(current, st.session_state.draft_language, reviewer.strip())
    digest = hashlib.sha256(text.encode()).hexdigest()[:12]
    approved = st.checkbox(
        "I checked every decision, owner and date against my notes.",
        key=f"approved_{st.session_state.draft_id}_{digest}",
        disabled=not reviewer.strip(),
    )
    st.download_button(
        "Download minutes (.md)",
        text,
        file_name="minutes.md",
        mime="text/markdown",
        disabled=not approved,
        type="primary",
    )


def main() -> None:
    st.set_page_config(page_title="Minutes Drafter", page_icon="📝", layout="centered")
    init_state()
    try:
        settings = load_settings()
    except ValueError as exc:
        st.error(f"Configuration error: {exc}")
        st.stop()

    sidebar(settings)
    if st.session_state.language == "Arabic":
        st.html("<style>textarea, .stMain input {direction: rtl; text-align: right;}</style>")

    st.title("Minutes Drafter")
    st.write("Turns meeting notes into a draft of formal minutes. You check it and approve it.")

    st.subheader("1. Paste your notes")
    st.caption(
        "Use roles, not names. Emails, mobile numbers and national IDs are blocked, "
        "but the app cannot recognise a person's name."
    )
    st.text_area("Notes", key="notes", height=260, label_visibility="collapsed")
    left, right = st.columns(2)
    left.button("Load sample notes", on_click=load_sample, width="stretch")
    if right.button(
        "Draft minutes",
        type="primary",
        width="stretch",
        disabled=not st.session_state.notes.strip(),
    ):
        with st.spinner("Drafting…"):
            generate(settings)
        st.rerun()

    if st.session_state.error:
        st.error(st.session_state.error)
    if st.session_state.draft is not None:
        current = review(st.session_state.draft)
        if current is not None:
            approve_and_export(current)


main()
