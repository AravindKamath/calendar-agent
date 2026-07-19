"""Live Gemini API tests for the structured parsing pipeline.

These cost real API quota -- excluded by default (see addopts in
pyproject.toml). Run explicitly:
uv run pytest -m live
"""

import time
from datetime import timedelta

import pytest

from calendar_agent.models import CalendarIntent
from calendar_agent.parser import parse_calendar_request

pytestmark = pytest.mark.live

# The Gemini free tier caps gemini-2.5-flash at 5 requests/minute.
# Space calls out so a full live run doesn't self-trigger 429s.
_SECONDS_BETWEEN_CALLS = 13


@pytest.fixture(autouse=True)
def _respect_free_tier_rate_limit():
    time.sleep(_SECONDS_BETWEEN_CALLS)
    yield


def _assert_tz_aware(dt):
    assert dt is not None
    assert dt.tzinfo is not None


def test_1_create_event_pm_time_and_duration():
    result = parse_calendar_request("Schedule DSA practice tomorrow at 7 PM for 90 minutes.")
    assert result.intent == CalendarIntent.CREATE_EVENT
    assert result.event is not None
    assert "dsa" in result.event.title.lower()
    assert result.event.start.hour == 19
    assert result.event.duration_minutes == 90
    assert result.event.end == result.event.start + timedelta(minutes=90)
    _assert_tz_aware(result.event.start)


def test_2_create_event_am_time_range():
    result = parse_calendar_request("Add a gym session next Monday from 6 AM to 7 AM.")
    assert result.intent == CalendarIntent.CREATE_EVENT
    assert result.event is not None
    assert result.event.start.hour == 6
    assert result.event.end.hour == 7
    assert result.event.start.weekday() == 0  # Monday
    _assert_tz_aware(result.event.start)


def test_3_create_event_missing_time_not_invented():
    result = parse_calendar_request("Schedule a meeting tomorrow.")
    assert result.needs_clarification
    assert result.event is None
    assert result.clarification_question


def test_4_list_events_tomorrow():
    result = parse_calendar_request("What do I have tomorrow?")
    assert result.intent == CalendarIntent.LIST_EVENTS
    if result.date_range is not None:
        assert (result.date_range.end - result.date_range.start) <= timedelta(days=2)
        _assert_tz_aware(result.date_range.start)


def test_5_list_events_next_week():
    result = parse_calendar_request("Show me my events next week.")
    assert result.intent == CalendarIntent.LIST_EVENTS
    if result.date_range is not None:
        assert result.date_range.end > result.date_range.start
        _assert_tz_aware(result.date_range.start)


def test_6_update_event_target_and_change_kept_separate():
    result = parse_calendar_request("Move my DSA session tomorrow from 7 PM to 8 PM.")
    assert result.intent == CalendarIntent.UPDATE_EVENT
    assert result.target_event is not None
    assert result.target_event.title_hint
    assert "dsa" in result.target_event.title_hint.lower()
    assert result.changes is not None
    assert result.changes.start is not None
    assert result.changes.start.hour == 20
    _assert_tz_aware(result.changes.start)


def test_7_update_event_insufficient_information():
    result = parse_calendar_request("Move my meeting.")
    assert result.needs_clarification
    assert result.clarification_question


def test_8_delete_event_no_deletion_executed():
    result = parse_calendar_request("Cancel my gym session tomorrow at 6 AM.")
    assert result.intent == CalendarIntent.DELETE_EVENT
    assert result.target_event is not None
    assert result.target_event.title_hint
    assert "gym" in result.target_event.title_hint.lower()
    # No Calendar tool is imported anywhere in the parsing path (see
    # test_static_checks.py), so no deletion can have been executed here.


def test_9_unknown_request_no_calendar_action():
    result = parse_calendar_request("Explain dynamic programming to me.")
    assert result.intent == CalendarIntent.UNKNOWN
    assert result.event is None
    assert result.target_event is None
    assert result.changes is None


def test_10_create_event_missing_title_and_time():
    result = parse_calendar_request("Schedule something tomorrow.")
    assert result.needs_clarification
    assert result.event is None
    assert result.clarification_question


def test_11_today_and_24_hour_time():
    result = parse_calendar_request("Schedule a call today at 14:00 for 30 minutes.")
    assert result.intent == CalendarIntent.CREATE_EVENT
    assert result.event is not None
    assert result.event.start.hour == 14
    assert result.event.duration_minutes == 30
    _assert_tz_aware(result.event.start)


def test_12_explicit_date():
    result = parse_calendar_request("Schedule a meeting on July 20 at 3 PM for one hour.")
    assert result.intent == CalendarIntent.CREATE_EVENT
    assert result.event is not None
    assert result.event.start.month == 7
    assert result.event.start.day == 20
    assert result.event.start.hour == 15
    assert result.event.duration_minutes == 60
    _assert_tz_aware(result.event.start)
