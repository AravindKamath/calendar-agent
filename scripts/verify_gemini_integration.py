"""Manual round-trip check for the Gemini text integration.

Not part of the application package. Safe to re-run any time:
uv run python scripts/verify_gemini_integration.py

Proves only: Python -> llm/gemini.py -> Gemini API -> text response.
"""

from calendar_agent.llm.gemini import generate_text


def main() -> None:
    response = generate_text("Reply with exactly: Gemini connection successful")
    print(response)


if __name__ == "__main__":
    main()
