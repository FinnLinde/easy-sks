from __future__ import annotations

from typing import Protocol

from settings.model.app_settings import AppSettings


class SettingsRepositoryPort(Protocol):
    """Port for persisting the single application settings record."""

    async def get(self) -> AppSettings: ...

    async def upsert(self, settings: AppSettings) -> AppSettings: ...
