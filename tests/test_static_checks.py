"""Structural checks for the Phase 2 completion checklist. No API calls."""

from datetime import datetime
from enum import Enum
from pathlib import Path
from zoneinfo import ZoneInfo

from pydantic import BaseModel

from calendar_agent import models, prompts

SRC_DIR = Path(__file__).resolve().parent.parent / "src" / "calendar_agent"


def _read_all_py(*, exclude: Path | None = None) -> dict[Path, str]:
    return {
        path: path.read_text()
        for path in SRC_DIR.rglob("*.py")
        if path != exclude
    }


def test_no_openai_dependency_references():
    for path, text in _read_all_py().items():
        assert "openai" not in text.lower(), f"OpenAI reference found in {path}"


def test_no_openai_api_key_references():
    for path, text in _read_all_py().items():
        assert "OPENAI_API_KEY" not in text, f"OPENAI_API_KEY reference found in {path}"


def test_gemini_sdk_isolated_to_llm_gemini_module():
    gemini_file = SRC_DIR / "llm" / "gemini.py"
    for path, text in _read_all_py(exclude=gemini_file).items():
        assert "google.genai" not in text and "from google import genai" not in text, (
            f"Direct Gemini SDK usage found outside llm/gemini.py: {path}"
        )


def test_calendar_intent_is_an_enum():
    assert issubclass(models.CalendarIntent, Enum)


def test_structured_schemas_are_pydantic_models():
    assert issubclass(models.CalendarRequestExtraction, BaseModel)
    assert issubclass(models.CalendarRequest, BaseModel)


def test_prompt_includes_runtime_date_and_timezone():
    now = datetime(2026, 3, 14, 9, 30, tzinfo=ZoneInfo("Asia/Kolkata"))
    prompt = prompts.build_extraction_prompt("anything", now=now, timezone="Asia/Kolkata")
    assert now.isoformat() in prompt
    assert "Asia/Kolkata" in prompt


def test_no_calendar_operations_reachable_from_parsing_path():
    parsing_files = [
        SRC_DIR / "models.py",
        SRC_DIR / "prompts.py",
        SRC_DIR / "parser.py",
        SRC_DIR / "llm" / "gemini.py",
    ]
    for path in parsing_files:
        text = path.read_text()
        assert "google_calendar" not in text, f"Calendar tool reference found in {path}"
        assert "googleapiclient" not in text, f"Calendar API reference found in {path}"
