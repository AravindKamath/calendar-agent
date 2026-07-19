"""Environment configuration for the Calendar Agent."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
APP_TIMEZONE = os.getenv("APP_TIMEZONE", "Asia/Kolkata")


def require_gemini_api_key() -> str:
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is not set. Add it to calendar-agent/.env as "
            "GEMINI_API_KEY=your_actual_key."
        )
    return GEMINI_API_KEY

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CREDENTIALS_PATH = BASE_DIR / "credentials.json"
TOKEN_PATH = BASE_DIR / "token.json"
GOOGLE_CALENDAR_SCOPES = ["https://www.googleapis.com/auth/calendar.events"]
