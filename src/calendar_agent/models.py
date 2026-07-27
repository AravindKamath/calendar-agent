"""Pydantic schemas for structured calendar request parsing.

Two tiers:
- Extraction tier: what Gemini fills in via structured output. Datetimes
  are plain strings -- Gemini resolves relative phrases ("tomorrow") into
  concrete ISO 8601 text, but we don't trust the string to be well-formed
  or timezone-aware yet.
- Validated tier: real datetime/date/time typed fields, produced only by
  deterministic Python code in parser.py. Never filled in by Gemini.

Neither tier has an event ID field -- the LLM never sees real Google
Calendar event IDs, so it can't invent one. Existing events are only ever
identified by descriptive hints (title/date/time).
"""

from datetime import date, datetime, time
from enum import Enum

from pydantic import BaseModel, Field


class CalendarIntent(str, Enum):
    CREATE_EVENT = "CREATE_EVENT"
    LIST_EVENTS = "LIST_EVENTS"
    UPDATE_EVENT = "UPDATE_EVENT"
    DELETE_EVENT = "DELETE_EVENT"
    CLARIFICATION = "CLARIFICATION"
    UNKNOWN = "UNKNOWN"


# --- extraction tier ---------------------------------------------------


class ExtractedEventDetails(BaseModel):
    title: str | None = None
    start_datetime: str | None = None
    end_datetime: str | None = None
    duration_minutes: int | None = None
    # UPDATE_EVENT changes only: a bare "HH:MM:SS" time when the user
    # gave a new time but no new date (e.g. "move it to 8 PM") -- Gemini
    # has no Calendar access, so it cannot know what date the existing
    # event is on. The router resolves this against the matched event's
    # real date after identifying it.
    new_time_of_day: str | None = None


class ExtractedTargetEvent(BaseModel):
    title_hint: str | None = None
    date_hint: str | None = None
    time_hint: str | None = None


class ExtractedDateRange(BaseModel):
    start_date: str | None = None
    end_date: str | None = None


class CalendarRequestExtraction(BaseModel):
    intent: CalendarIntent
    event: ExtractedEventDetails | None = None
    target_event: ExtractedTargetEvent | None = None
    changes: ExtractedEventDetails | None = None
    date_range: ExtractedDateRange | None = None
    missing_fields: list[str] = Field(default_factory=list)
    clarification_question: str | None = None


# --- validated tier ------------------------------------------------------


class ValidatedEvent(BaseModel):
    title: str
    start: datetime
    end: datetime
    duration_minutes: int


class ValidatedTargetEvent(BaseModel):
    title_hint: str | None = None
    date_hint: date | None = None
    time_hint: time | None = None


class ValidatedEventChanges(BaseModel):
    title: str | None = None
    start: datetime | None = None
    end: datetime | None = None
    new_time_of_day: time | None = None


class ValidatedDateRange(BaseModel):
    start: datetime
    end: datetime


class CalendarRequest(BaseModel):
    intent: CalendarIntent
    event: ValidatedEvent | None = None
    target_event: ValidatedTargetEvent | None = None
    changes: ValidatedEventChanges | None = None
    date_range: ValidatedDateRange | None = None
    missing_fields: list[str] = Field(default_factory=list)
    clarification_question: str | None = None

    @property
    def needs_clarification(self) -> bool:
        return bool(self.missing_fields)
