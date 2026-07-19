"""Gemini client. All direct Gemini API calls live here."""

from datetime import datetime
from typing import cast

from google import genai
from google.genai import types

from calendar_agent import config
from calendar_agent.models import CalendarRequestExtraction
from calendar_agent.prompts import build_extraction_prompt

MODEL_NAME = "gemini-2.5-flash"


def get_client() -> genai.Client:
    return genai.Client(api_key=config.require_gemini_api_key())


def generate_text(prompt: str) -> str:
    client = get_client()
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text


def extract_calendar_request(
    user_text: str, *, now: datetime, timezone: str
) -> CalendarRequestExtraction:
    client = get_client()
    prompt = build_extraction_prompt(user_text, now=now, timezone=timezone)
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CalendarRequestExtraction,
        ),
    )
    if response.parsed is None:
        raise ValueError("Gemini did not return a structured response")
    return cast(CalendarRequestExtraction, response.parsed)
