"""Shapes of the task requests and replies."""

from datetime import date, datetime, time
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Difficulty(StrEnum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class _TaskInput(BaseModel):
    # An unknown field is an error, so a misspelled name is not silently lost.
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    description: str = Field(default="", max_length=10_000)
    tag: str | None = Field(default=None, max_length=50)
    due_date: date | None = None
    due_time: time | None = None

    @field_validator("due_time")
    @classmethod
    def local_time_only(cls, value: time | None) -> time | None:
        if value is not None and value.tzinfo is not None:
            raise ValueError("due_time is local time, without a time zone")
        return value


class TaskCreate(_TaskInput):
    title: str = Field(min_length=1, max_length=200)
    difficulty: Difficulty = Difficulty.MEDIUM


class TaskUpdate(_TaskInput):
    """Only the fields that are sent are changed."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    difficulty: Difficulty | None = None

    @field_validator("title", "difficulty", "description", mode="before")
    @classmethod
    def cannot_be_emptied(cls, value: object) -> object:
        if value is None:
            raise ValueError("this field cannot be null")
        return value


class TaskReply(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    difficulty: Difficulty
    tag: str | None
    due_date: date | None
    due_time: time | None
    created_at: datetime
    completed_at: datetime | None
    deleted_at: datetime | None
    pinned_position: int | None


class RankedTaskReply(TaskReply):
    """The ranking fields are empty for finished tasks."""

    group: str | None = None
    why: str | None = None
    xp: int | None = None


class FileReply(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str = Field(validation_alias="original_name")
    size: int


class PinRequest(BaseModel):
    """Where to drop the task among the pinned ones. Left out means the end."""

    model_config = ConfigDict(extra="forbid")

    position: int | None = Field(default=None, ge=0)
