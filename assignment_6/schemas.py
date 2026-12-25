"""Pydantic models for what goes into and comes out of the model."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Language = Literal["Arabic", "English"]


class StrictModel(BaseModel):
    """Trim every string and reject fields that the schema does not define."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class NotesInput(StrictModel):
    """What the user submits."""

    notes: str = Field(min_length=20, max_length=12_000)
    language: Language


class ActionItem(StrictModel):
    task: str = Field(min_length=1)
    owner: str | None = None
    deadline: str | None = None

    @field_validator("owner", "deadline")
    @classmethod
    def blank_means_missing(cls, value: str | None) -> str | None:
        return value or None


class Topic(StrictModel):
    title: str = Field(min_length=1)
    discussion: str = ""
    decision: str | None = None
    actions: list[ActionItem] = Field(default_factory=list)

    @field_validator("decision")
    @classmethod
    def blank_means_missing(cls, value: str | None) -> str | None:
        return value or None


class MinutesDraft(StrictModel):
    meeting_title: str = Field(min_length=1)
    topics: list[Topic] = Field(min_length=1, max_length=30)
