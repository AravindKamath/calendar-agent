"""Deterministic validation/normalization on top of Gemini's structured
extraction. No Google Calendar connection happens here -- this module
only ever imports models, config, and llm.gemini.

Pipeline: user text -> Gemini extraction -> Pydantic model ->
Python validation and normalization -> validated CalendarRequest.
"""

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from calendar_agent import config
from calendar_agent.llm.gemini import extract_calendar_request
from calendar_agent.models import (
    CalendarIntent,
    CalendarRequest,
    CalendarRequestExtraction,
    ExtractedEventDetails,
    ExtractedTargetEvent,
    ValidatedDateRange,
    ValidatedEvent,
    ValidatedEventChanges,
    ValidatedTargetEvent,
)

_DEFAULT_CLARIFICATION_QUESTION = "Could you clarify what you'd like me to do?"


def parse_calendar_request(user_text: str) -> CalendarRequest:
    tz = ZoneInfo(config.APP_TIMEZONE)
    now = datetime.now(tz)

    extraction = extract_calendar_request(user_text, now=now, timezone=config.APP_TIMEZONE)

    return _normalize(extraction, tz=tz)


def _parse_datetime(value: str | None, *, tz: ZoneInfo) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=tz)
    return parsed


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _parse_time(value: str | None) -> time | None:
    if not value:
        return None
    try:
        return time.fromisoformat(value)
    except ValueError:
        return None


def _normalize(extraction: CalendarRequestExtraction, *, tz: ZoneInfo) -> CalendarRequest:
    missing_fields: list[str] = []

    event = None
    target_event = None
    changes = None
    date_range = None

    reported_missing = extraction.missing_fields

    if extraction.intent == CalendarIntent.CREATE_EVENT:
        event, missing_fields = _validate_new_event(
            extraction.event, tz=tz, reported_missing=reported_missing
        )

    elif extraction.intent == CalendarIntent.UPDATE_EVENT:
        target_event, target_missing = _validate_target_event(extraction.target_event)
        changes, changes_missing = _validate_changes(
            extraction.changes, tz=tz, reported_missing=reported_missing
        )
        missing_fields = target_missing + changes_missing

    elif extraction.intent == CalendarIntent.DELETE_EVENT:
        target_event, missing_fields = _validate_target_event(extraction.target_event)

    elif extraction.intent == CalendarIntent.LIST_EVENTS:
        if extraction.date_range is not None:
            start = _parse_datetime(extraction.date_range.start_date, tz=tz)
            end = _parse_datetime(extraction.date_range.end_date, tz=tz)
            if start is not None and end is not None:
                date_range = ValidatedDateRange(start=start, end=end)
        # No range given -> left as None; callers default to "upcoming".

    clarification_question = extraction.clarification_question
    if missing_fields and not clarification_question:
        clarification_question = _DEFAULT_CLARIFICATION_QUESTION
    if extraction.intent in (CalendarIntent.CLARIFICATION, CalendarIntent.UNKNOWN):
        clarification_question = clarification_question or _DEFAULT_CLARIFICATION_QUESTION

    return CalendarRequest(
        intent=extraction.intent,
        event=event,
        target_event=target_event,
        changes=changes,
        date_range=date_range,
        missing_fields=missing_fields,
        clarification_question=clarification_question,
    )


def _flagged(reported_missing: list[str], *tokens: str) -> bool:
    """True if Gemini's own missing_fields self-report mentions any of
    these tokens. A field the LLM flags as missing must never also be
    trusted as a real value, even if it happens to parse (guards against
    Gemini filling a "missing" field with a placeholder like midnight)."""
    reported = " ".join(reported_missing).lower()
    return any(token in reported for token in tokens)


def _validate_new_event(
    details: ExtractedEventDetails | None,
    *,
    tz: ZoneInfo,
    reported_missing: list[str],
) -> tuple[ValidatedEvent | None, list[str]]:
    missing: list[str] = []

    title = details.title if details else None
    if _flagged(reported_missing, "title"):
        title = None

    start_raw = (
        details.start_datetime if details and not _flagged(reported_missing, "start") else None
    )
    start = _parse_datetime(start_raw, tz=tz)

    end_raw = details.end_datetime if details and not _flagged(reported_missing, "end") else None
    end = _parse_datetime(end_raw, tz=tz)

    duration = (
        details.duration_minutes
        if details and not _flagged(reported_missing, "duration")
        else None
    )

    if not title:
        missing.append("title")
    if start is None:
        missing.append("start_datetime")
    if end is None and duration is not None and start is not None:
        end = start + timedelta(minutes=duration)
    if end is None:
        missing.append("end_datetime_or_duration")

    if missing:
        return None, missing

    assert title is not None and start is not None and end is not None
    computed_duration = int((end - start).total_seconds() // 60)
    return (
        ValidatedEvent(title=title, start=start, end=end, duration_minutes=computed_duration),
        [],
    )


def _validate_target_event(
    target: ExtractedTargetEvent | None,
) -> tuple[ValidatedTargetEvent | None, list[str]]:
    if target is None or not (target.title_hint or target.date_hint):
        return None, ["target_event"]

    return (
        ValidatedTargetEvent(
            title_hint=target.title_hint,
            date_hint=_parse_date(target.date_hint),
            time_hint=_parse_time(target.time_hint),
        ),
        [],
    )


def _validate_changes(
    details: ExtractedEventDetails | None,
    *,
    tz: ZoneInfo,
    reported_missing: list[str],
) -> tuple[ValidatedEventChanges | None, list[str]]:
    if details is None:
        return None, ["changes"]

    title = None if _flagged(reported_missing, "title") else details.title
    start_raw = None if _flagged(reported_missing, "start") else details.start_datetime
    end_raw = None if _flagged(reported_missing, "end") else details.end_datetime
    duration = None if _flagged(reported_missing, "duration") else details.duration_minutes
    new_time_of_day_raw = (
        None if _flagged(reported_missing, "time_of_day") else details.new_time_of_day
    )

    start = _parse_datetime(start_raw, tz=tz)
    end = _parse_datetime(end_raw, tz=tz)
    if end is None and duration is not None and start is not None:
        end = start + timedelta(minutes=duration)
    new_time_of_day = _parse_time(new_time_of_day_raw)

    result = ValidatedEventChanges(
        title=title, start=start, end=end, new_time_of_day=new_time_of_day
    )
    if (
        result.title is None
        and result.start is None
        and result.end is None
        and result.new_time_of_day is None
    ):
        return None, ["changes"]

    return result, []
