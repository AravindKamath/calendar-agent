"""Environment configuration for the Calendar Agent."""

import os

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
APP_TIMEZONE = os.getenv("APP_TIMEZONE", "Asia/Kolkata")
