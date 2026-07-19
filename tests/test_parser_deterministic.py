"""White-box tests of parser.py's Python-side validation/normalization.
No Gemini API calls -- extraction inputs are hand-built. Run by default.
"""

from zoneinfo import ZoneInfo

from calendar_agent.models import (
    CalendarIntent,
    CalendarRequestExtraction,
    ExtractedEventDetails,
    ExtractedTargetEvent,
)
from calendar_agent.parser import _normalize

TZ = ZoneInfo("Asia/Kolkata")


def _extraction(**kwargs) -> CalendarRequestExtraction:
    kwargs.setdefault("missing_fields", [])
    return CalendarRequestExtraction(**kwargs)


def test_end_time_computed_from_duration_when_end_missing():
    extraction = _extraction(
        intent=CalendarIntent.CREATE_EVENT,
        event=ExtractedEventDetails(
            title="DSA practice",
            start_datetime="2026-07-10T19:00:00+05:30",
            duration_minutes=90,
        ),
    )
    result = _normalize(extraction, tz=TZ)
    assert result.event is not None
    assert result.event.end.isoformat() == "2026-07-10T20:30:00+05:30"


def test_duration_minutes_always_recomputed_from_start_end():
    extraction = _extraction(
        intent=CalendarIntent.CREATE_EVENT,
        event=ExtractedEventDetails(
            title="Gym",
            start_datetime="2026-07-13T06:00:00+05:30",
            end_datetime="2026-07-13T07:00:00+05:30",
            duration_minutes=999,  # deliberately wrong -- must be ignored
        ),
    )
    result = _normalize(extraction, tz=TZ)
    assert result.event is not None
    assert result.event.duration_minutes == 60


def test_naive_datetime_gets_app_timezone_attached():
    extraction = _extraction(
        intent=CalendarIntent.CREATE_EVENT,
        event=ExtractedEventDetails(
            title="Call",
            start_datetime="2026-07-10T19:00:00",  # no offset
            duration_minutes=30,
        ),
    )
    result = _normalize(extraction, tz=TZ)
    assert result.event is not None
    assert result.event.start.tzinfo is not None
    assert result.event.start.utcoffset() == TZ.utcoffset(result.event.start.replace(tzinfo=None))


def test_malformed_datetime_treated_as_missing_not_raised():
    extraction = _extraction(
        intent=CalendarIntent.CREATE_EVENT,
        event=ExtractedEventDetails(
            title="Call",
            start_datetime="not-a-real-datetime",
            duration_minutes=30,
        ),
    )
    result = _normalize(extraction, tz=TZ)
    assert result.event is None
    assert "start_datetime" in result.missing_fields


def test_llm_flagged_missing_field_is_never_trusted_even_if_it_parses():
    # Regression test for the Phase 2B bug: Gemini filled start_datetime
    # with a placeholder while also listing it in missing_fields.
    extraction = _extraction(
        intent=CalendarIntent.CREATE_EVENT,
        event=ExtractedEventDetails(
            title=None,
            start_datetime="2026-07-10T00:00:00+05:30",  # fabricated placeholder
            duration_minutes=None,
        ),
        missing_fields=["title", "start_datetime", "duration_minutes"],
    )
    result = _normalize(extraction, tz=TZ)
    assert result.event is None
    assert "start_datetime" in result.missing_fields
    assert result.needs_clarification


def test_create_event_missing_title_only():
    extraction = _extraction(
        intent=CalendarIntent.CREATE_EVENT,
        event=ExtractedEventDetails(
            start_datetime="2026-07-10T19:00:00+05:30",
            duration_minutes=30,
        ),
    )
    result = _normalize(extraction, tz=TZ)
    assert result.event is None
    assert result.missing_fields == ["title"]


def test_create_event_missing_end_and_duration():
    extraction = _extraction(
        intent=CalendarIntent.CREATE_EVENT,
        event=ExtractedEventDetails(
            title="Meeting",
            start_datetime="2026-07-10T19:00:00+05:30",
        ),
    )
    result = _normalize(extraction, tz=TZ)
    assert result.event is None
    assert "end_datetime_or_duration" in result.missing_fields


def test_update_event_with_no_actual_change_is_flagged_missing():
    extraction = _extraction(
        intent=CalendarIntent.UPDATE_EVENT,
        target_event=ExtractedTargetEvent(title_hint="DSA session"),
        changes=ExtractedEventDetails(),  # nothing actually changed
    )
    result = _normalize(extraction, tz=TZ)
    assert result.changes is None
    assert "changes" in result.missing_fields


def test_update_event_separates_target_from_changes():
    extraction = _extraction(
        intent=CalendarIntent.UPDATE_EVENT,
        target_event=ExtractedTargetEvent(
            title_hint="DSA session",
            date_hint="2026-07-10",
            time_hint="19:00:00",
        ),
        changes=ExtractedEventDetails(start_datetime="2026-07-10T20:00:00+05:30"),
    )
    result = _normalize(extraction, tz=TZ)
    assert result.target_event is not None
    assert result.target_event.title_hint == "DSA session"
    assert result.changes is not None
    assert result.changes.start.isoformat() == "2026-07-10T20:00:00+05:30"
    assert not result.missing_fields


def test_target_event_requires_title_or_date_hint():
    extraction = _extraction(
        intent=CalendarIntent.DELETE_EVENT,
        target_event=ExtractedTargetEvent(),
    )
    result = _normalize(extraction, tz=TZ)
    assert result.target_event is None
    assert "target_event" in result.missing_fields
