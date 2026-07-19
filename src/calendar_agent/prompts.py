"""Prompt templates for the calendar request parsing layer."""

from datetime import datetime


def build_extraction_prompt(user_text: str, *, now: datetime, timezone: str) -> str:
    return f"""You are a calendar request parser. Extract structured information
from the user's request below and classify it into exactly one intent:
CREATE_EVENT, LIST_EVENTS, UPDATE_EVENT, DELETE_EVENT, CLARIFICATION, or UNKNOWN.

Current datetime: {now.isoformat()}
Timezone: {timezone}

Rules:
- Resolve relative dates and times ("today", "tomorrow", "next Monday",
  "this Friday") into concrete ISO 8601 datetimes that include a UTC
  offset, using the current datetime above as the reference point.
- You have no access to real Google Calendar events or event IDs. Never
  invent or guess an event ID. To identify an existing event (for
  UPDATE_EVENT or DELETE_EVENT), only use descriptive hints: title_hint,
  date_hint, time_hint.
- For UPDATE_EVENT, put how the user identified the existing event in
  target_event, and put ONLY the fields the user wants changed in
  changes. Do not repeat unchanged values in changes.
- Never invent or guess missing details (e.g. a start time or duration
  that wasn't stated). If required information is missing, leave the
  corresponding field null, list its name in missing_fields, and write
  one concise clarification_question asking for it.
- This applies even when a date is known but no time of day was stated:
  do NOT default the time to midnight (00:00) or any other placeholder.
  A date without a stated time of day means start_datetime must be left
  null, not filled in with a guessed time. Any field you list in
  missing_fields must also be null -- never both flag a field as
  missing and still populate it with a placeholder value.
- If the request doesn't clearly map to one of the supported intents,
  use UNKNOWN. If the request is too ambiguous to extract anything
  useful, use CLARIFICATION and ask a clarification_question.

User request: "{user_text}"
"""
