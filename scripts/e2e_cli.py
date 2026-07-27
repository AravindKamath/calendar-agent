"""End-to-end demonstration of the full pipeline:

user text -> Gemini extraction -> Pydantic validation -> Calendar tool
-> real Google Calendar API call.

Not part of the application package. Run:
uv run python scripts/e2e_cli.py "Schedule DSA practice tomorrow at 7 PM for 90 minutes."

WARNING: unlike scripts/parse_cli.py, this DOES execute real Calendar
operations (create/update/delete) against your primary calendar.
"""

import sys

from calendar_agent.parser import parse_calendar_request
from calendar_agent.router import CalendarRequestError, execute_calendar_request


def main() -> None:
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
    else:
        text = input("Enter a calendar request: ").strip()

    print(f"User input: {text!r}\n")

    result = parse_calendar_request(text)
    print(f"Gemini + Pydantic + validation -> intent: {result.intent.value}")
    print(f"Structured CalendarRequest:\n{result.model_dump_json(indent=2)}\n")

    if result.needs_clarification:
        print(f"Clarification needed: {result.clarification_question}")
        print("No Calendar tool was selected -- nothing executed.")
        return

    print(f"Selected tool: dispatch for intent {result.intent.value}")
    try:
        outcome = execute_calendar_request(result)
    except CalendarRequestError as exc:
        print(f"Could not execute against Google Calendar: {exc}")
        return

    print("Google Calendar API call completed successfully.")
    print(outcome)


if __name__ == "__main__":
    main()
