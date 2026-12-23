import pytest
from fastapi.testclient import TestClient

import main
from settings.controller.settings_controller import get_settings_service
from settings.model.app_settings import AppSettings
from settings.service.settings_service import SettingsService


class InMemorySettingsRepository:
    def __init__(self) -> None:
        self.settings = AppSettings()

    async def get(self) -> AppSettings:
        return self.settings

    async def upsert(self, settings: AppSettings) -> AppSettings:
        self.settings = settings
        return settings


@pytest.fixture
def repository(monkeypatch) -> InMemorySettingsRepository:
    repository = InMemorySettingsRepository()
    monkeypatch.setitem(
        main.app.dependency_overrides,
        get_settings_service,
        lambda: SettingsService(repository),
    )
    return repository


@pytest.fixture
def client(repository) -> TestClient:
    return TestClient(main.app, base_url="http://localhost:8000")


def test_key_is_stored_but_never_returned(client, repository):
    response = client.put("/settings", json={"openai_api_key": " sk-secret "})
    assert response.json()["openai_api_key_set"] is True
    assert "sk-secret" not in response.text
    assert "sk-secret" not in client.get("/settings").text
    assert repository.settings.openai_api_key == "sk-secret"
    assert "sk-secret" not in repr(repository.settings)


@pytest.mark.parametrize("cleared", [None, ""])
def test_key_is_kept_when_omitted_and_removed_when_cleared(client, repository, cleared):
    client.put("/settings", json={"openai_api_key": "sk-secret"})
    client.put("/settings", json={"ai_enabled": True})
    assert repository.settings.openai_api_key == "sk-secret"
    client.put("/settings", json={"openai_api_key": cleared})
    assert repository.settings.openai_api_key is None


def test_malformed_values_are_rejected(client):
    assert client.put("/settings", json={"openai_api_key": "schlüssel"}).status_code == 422
    assert client.put("/settings", json={"openai_chat_model": "a b"}).status_code == 422
