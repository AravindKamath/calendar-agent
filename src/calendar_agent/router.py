"""Routes a validated CalendarRequest to the correct deterministic
Calendar tool and executes it.

No Gemini code lives here, and no natural-language understanding
happens here -- parser.py already produced a validated CalendarRequest
before this module is ever called. This module's only job is deciding
which tools/google_calendar.py function to call and, for update/delete,
resolving a target_event's descriptive hints (title/date/time) into a
real Google Calendar event ID by matching against real Calendar data --
the LLM is never trusted with a real event ID, so this is where one
first enters the picture.
"""

from datetime import datetime

from calendar_agent.models import (
    CalendarIntent,
    CalendarRequest,
    ValidatedEventChanges,
    ValidatedTargetEvent,
)
from calendar_agent.tools.google_calendar import (
    create_event,
    delete_event,
    get_calendar_service,
    list_events,
    update_event,
)


class CalendarRequestError(Exception):
    """Raised when a validated request cannot be executed as-is."""


def execute_calendar_request(request: CalendarRequest) -> dict | list[dict]:
    if request.needs_clarification:
        raise CalendarRequestError(
            request.clarification_question or "Request is missing required information."
        )

    service = get_calendar_service()

    if request.intent == CalendarIntent.CREATE_EVENT:
        assert request.event is not None
        return create_event(
            service,
            summary=request.event.title,
            start=request.event.start,
            end=request.event.end,
        )

    if request.intent == CalendarIntent.LIST_EVENTS:
        if request.date_range is not None:
            return list_events(
                service,
                time_min=request.date_range.start,
                time_max=request.date_range.end,
                max_results=50,
            )
        return list_events(service)

    if request.intent == CalendarIntent.UPDATE_EVENT:
        assert request.target_event is not None and request.changes is not None
        matched = _resolve_target_event(service, request.target_event)
        fields = _resolve_changes(matched, request.changes)
        return update_event(service, matched["id"], **fields)

    if request.intent == CalendarIntent.DELETE_EVENT:
        assert request.target_event is not None
        matched = _resolve_target_event(service, request.target_event)
        delete_event(service, matched["id"])
        return matched

    raise CalendarRequestError(f"No Calendar action defined for intent {request.intent}")


def _resolve_changes(matched: dict, changes: ValidatedEventChanges) -> dict:
    """Turn validated changes into update_event() kwargs, completing a
    time-only change against the matched event's real current date and
    preserving its duration when only the start time is being moved."""
    fields: dict = {}
    if changes.title is not None:
        fields["summary"] = changes.title

    new_start = changes.start
    if new_start is None and changes.new_time_of_day is not None:
        original_start_str = matched.get("start", {}).get("dateTime")
        if original_start_str:
            original_start = datetime.fromisoformat(original_start_str)
            new_start = original_start.replace(
                hour=changes.new_time_of_day.hour,
                minute=changes.new_time_of_day.minute,
                second=changes.new_time_of_day.second,
            )

    if new_start is not None:
        fields["start"] = new_start

    if changes.end is not None:
        fields["end"] = changes.end
    elif "start" in fields:
        original_start_str = matched.get("start", {}).get("dateTime")
        original_end_str = matched.get("end", {}).get("dateTime")
        if original_start_str and original_end_str:
            original_start = datetime.fromisoformat(original_start_str)
            original_end = datetime.fromisoformat(original_end_str)
            fields["end"] = fields["start"] + (original_end - original_start)

    return fields


def _resolve_target_event(service, target: ValidatedTargetEvent) -> dict:
    candidates = list_events(service, max_results=50)
    matches = [event for event in candidates if _matches(event, target)]

    if not matches:
        raise CalendarRequestError("Could not find a matching event on your calendar.")
    if len(matches) > 1:
        raise CalendarRequestError(
            f"Found {len(matches)} matching events -- cannot tell which one you mean."
        )
    return matches[0]


def _matches(event: dict, target: ValidatedTargetEvent) -> bool:
    if target.title_hint:
        summary = event.get("summary", "")
        if target.title_hint.lower() not in summary.lower():
            return False

    if target.date_hint or target.time_hint:
        start_str = event.get("start", {}).get("dateTime")
        if not start_str:
            return False
        event_start = datetime.fromisoformat(start_str)
        if target.date_hint and event_start.date() != target.date_hint:
            return False
        if target.time_hint and (event_start.hour, event_start.minute) != (
            target.time_hint.hour,
            target.time_hint.minute,
        ):
            return False

    return True
