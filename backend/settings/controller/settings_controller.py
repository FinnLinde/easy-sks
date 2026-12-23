"""FastAPI router for application settings."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, StringConstraints

from settings.model.app_settings import AppSettings
from settings.service.settings_service import SettingsService

router = APIRouter(tags=["Settings"])


class SettingsOut(BaseModel):
    ai_enabled: bool
    openai_api_key_set: bool
    openai_chat_model: str
    openai_transcription_model: str


ApiKey = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=512, pattern=r"^[\x21-\x7e]*$"),
]
ModelName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, max_length=128, pattern=r"^[A-Za-z0-9._:/-]*$"
    ),
]


class SettingsIn(BaseModel):
    """Request body for `PUT /settings`.

    `openai_api_key` semantics: omit to leave unchanged; pass `null` or `""`
    to clear the stored key; pass a string to replace it.
    """

    ai_enabled: bool | None = None
    openai_api_key: ApiKey | None = None
    openai_chat_model: ModelName | None = None
    openai_transcription_model: ModelName | None = None


def _to_out(settings: AppSettings) -> SettingsOut:
    return SettingsOut(
        ai_enabled=settings.ai_enabled,
        openai_api_key_set=bool(settings.openai_api_key),
        openai_chat_model=settings.openai_chat_model,
        openai_transcription_model=settings.openai_transcription_model,
    )


def get_settings_service() -> SettingsService:
    raise NotImplementedError("Must be overridden via app.dependency_overrides")


@router.get("/settings", response_model=SettingsOut)
async def get_settings(
    service: SettingsService = Depends(get_settings_service),
) -> SettingsOut:
    return _to_out(await service.get())


@router.put("/settings", response_model=SettingsOut)
async def update_settings(
    body: SettingsIn,
    service: SettingsService = Depends(get_settings_service),
) -> SettingsOut:
    key_provided = "openai_api_key" in body.model_fields_set
    updated = await service.update(
        ai_enabled=body.ai_enabled,
        openai_api_key=body.openai_api_key or None,
        clear_openai_api_key=key_provided and not body.openai_api_key,
        openai_chat_model=body.openai_chat_model,
        openai_transcription_model=body.openai_transcription_model,
    )
    return _to_out(updated)
