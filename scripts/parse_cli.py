"""Temporary CLI for inspecting structured calendar request parsing.

Not part of the application package. Run:
uv run python scripts/parse_cli.py

This never connects to Google Calendar -- it only exercises the
Gemini -> Pydantic -> Python-validation parsing pipeline (Phase 2B).
"""

from calendar_agent import config
from calendar_agent.parser import parse_calendar_request


def main() -> None:
    print("Calendar request parser (Phase 2B). Type a request, or 'quit' to exit.")
    print("No Google Calendar action will be executed.\n")

    while True:
        try:
            text = input("> ").strip()
        except EOFError:
            break
        if text.lower() in {"quit", "exit"}:
            break
        if not text:
            continue

        result = parse_calendar_request(text)

        print(f"intent: {result.intent.value}")

        if result.event:
            print(f"title: {result.event.title}")
            print(f"start: {result.event.start.isoformat()}")
            print(f"end: {result.event.end.isoformat()}")
            print(f"duration_minutes: {result.event.duration_minutes}")

        if result.target_event:
            print(f"target title hint: {result.target_event.title_hint}")
            print(f"target date hint: {result.target_event.date_hint}")
            print(f"target time hint: {result.target_event.time_hint}")

        if result.changes:
            print(f"change title: {result.changes.title}")
            print(f"change start: {result.changes.start}")
            print(f"change end: {result.changes.end}")

        if result.date_range:
            print(f"date range start: {result.date_range.start.isoformat()}")
            print(f"date range end: {result.date_range.end.isoformat()}")

        print(f"timezone: {config.APP_TIMEZONE}")
        print(f"missing fields: {result.missing_fields}")
        if result.clarification_question:
            print(f"clarification question: {result.clarification_question}")

        print("No Google Calendar action was executed.\n")


if __name__ == "__main__":
    main()
