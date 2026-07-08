"""Manual end-to-end verification for Google Calendar integration.

Not part of the application package. Safe to re-run any time:
uv run python scripts/verify_calendar_integration.py

Creates a uniquely-named test event, verifies it, updates it, verifies
the update, deletes it, and verifies the deletion. Never touches any
event by title -- only by the event ID returned at creation time.
"""

from datetime import datetime, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

from googleapiclient.errors import HttpError

from calendar_agent import config
from calendar_agent.tools.google_calendar import (
    create_event,
    delete_event,
    get_calendar_service,
    list_upcoming_events,
    update_event,
)


def main() -> None:
    print("1. Authenticating and building the Calendar service...")
    service = get_calendar_service()
    print("   OK")

    print("2. Listing upcoming events...")
    upcoming = list_upcoming_events(service, max_results=10)
    print(f"   Found {len(upcoming)} upcoming event(s)")

    tz = ZoneInfo(config.APP_TIMEZONE)
    start = datetime.now(tz) + timedelta(days=1)
    end = start + timedelta(hours=1)
    test_summary = f"[TEST] Calendar Agent Verification {uuid4().hex[:8]}"

    print(f"3. Creating test event: {test_summary!r}")
    created = create_event(service, summary=test_summary, start=start, end=end)
    event_id = created["id"]
    print(f"   Created event id={event_id}")

    print("4. Verifying the test event exists...")
    fetched = service.events().get(calendarId="primary", eventId=event_id).execute()
    assert fetched["summary"] == test_summary
    print("   OK: event found with expected summary")

    print("5. Updating the test event...")
    updated_summary = test_summary + " (updated)"
    update_event(service, event_id, summary=updated_summary)
    print("   Update request sent")

    print("6. Verifying the update succeeded...")
    fetched = service.events().get(calendarId="primary", eventId=event_id).execute()
    assert fetched["summary"] == updated_summary
    print("   OK: event summary reflects the update")

    print("7. Deleting the test event...")
    delete_event(service, event_id)
    print("   Delete request sent")

    print("8. Verifying the test event no longer exists...")
    try:
        fetched = service.events().get(calendarId="primary", eventId=event_id).execute()
        # Google Calendar soft-deletes: get() can still return the event
        # with status "cancelled" instead of 404ing right away.
        assert fetched.get("status") == "cancelled", "Event still exists after deletion"
        print("   OK: event is marked cancelled")
    except HttpError as exc:
        if exc.resp.status != 404:
            raise
        print("   OK: event is gone (404 as expected)")

    print("\nAll Google Calendar integration checks passed.")


if __name__ == "__main__":
    main()
