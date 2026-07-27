"""Deterministic Google Calendar operations. No LLM involvement.

Auth flow: reuse token.json if valid -> refresh it if expired and
refreshable -> otherwise run the browser OAuth consent flow using
credentials.json and save the result to token.json.
"""

from datetime import datetime
from typing import cast
from zoneinfo import ZoneInfo

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from calendar_agent import config


def get_credentials() -> Credentials:
    creds = None

    if config.TOKEN_PATH.exists():
        creds = cast(
            Credentials,
            Credentials.from_authorized_user_file(
                str(config.TOKEN_PATH), config.GOOGLE_CALENDAR_SCOPES
            ),
        )

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            config.TOKEN_PATH.write_text(creds.to_json())
            return creds
        except RefreshError as exc:
            raise RefreshError(
                "Google Calendar token could not be refreshed (it may have "
                "been revoked). Delete token.json and re-authenticate."
            ) from exc

    if not config.CREDENTIALS_PATH.exists():
        raise FileNotFoundError(
            f"credentials.json not found at {config.CREDENTIALS_PATH}. "
            "Download an OAuth Desktop app client from Google Cloud "
            "Console and place it there before authenticating."
        )

    flow = InstalledAppFlow.from_client_secrets_file(
        str(config.CREDENTIALS_PATH), config.GOOGLE_CALENDAR_SCOPES
    )
    creds = flow.run_local_server(port=0)
    config.TOKEN_PATH.write_text(creds.to_json())
    return creds


def get_calendar_service():
    return build("calendar", "v3", credentials=get_credentials())


def list_events(
    service,
    time_min: datetime | None = None,
    time_max: datetime | None = None,
    max_results: int = 10,
) -> list[dict]:
    resolved_time_min = time_min or datetime.now(ZoneInfo(config.APP_TIMEZONE))
    params = {
        "calendarId": "primary",
        "timeMin": resolved_time_min.isoformat(),
        "maxResults": max_results,
        "singleEvents": True,
        "orderBy": "startTime",
    }
    if time_max is not None:
        params["timeMax"] = time_max.isoformat()

    result = service.events().list(**params).execute()
    return result.get("items", [])


def create_event(
    service,
    summary: str,
    start: datetime,
    end: datetime,
    description: str | None = None,
    location: str | None = None,
) -> dict:
    body = {
        "summary": summary,
        "start": {"dateTime": start.isoformat(), "timeZone": config.APP_TIMEZONE},
        "end": {"dateTime": end.isoformat(), "timeZone": config.APP_TIMEZONE},
    }
    if description is not None:
        body["description"] = description
    if location is not None:
        body["location"] = location

    return service.events().insert(calendarId="primary", body=body).execute()


def update_event(service, event_id: str, **fields) -> dict:
    body = {}
    for key in ("summary", "description", "location"):
        if key in fields:
            body[key] = fields[key]
    if "start" in fields:
        body["start"] = {
            "dateTime": fields["start"].isoformat(),
            "timeZone": config.APP_TIMEZONE,
        }
    if "end" in fields:
        body["end"] = {
            "dateTime": fields["end"].isoformat(),
            "timeZone": config.APP_TIMEZONE,
        }

    return (
        service.events()
        .patch(calendarId="primary", eventId=event_id, body=body)
        .execute()
    )


def delete_event(service, event_id: str) -> None:
    service.events().delete(calendarId="primary", eventId=event_id).execute()
