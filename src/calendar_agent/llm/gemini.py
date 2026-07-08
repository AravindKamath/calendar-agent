"""Minimal Gemini client. All direct Gemini API calls live here."""

from google import genai

from calendar_agent import config

MODEL_NAME = "gemini-2.5-flash"


def get_client() -> genai.Client:
    return genai.Client(api_key=config.require_gemini_api_key())


def generate_text(prompt: str) -> str:
    client = get_client()
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text
