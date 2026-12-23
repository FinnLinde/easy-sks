import httpx
import pytest
from fastapi.testclient import TestClient

import main
from tests.ai.fake_openai import openai_client
from transcription.adapter.openai_audio_transcriber import OpenAiAudioTranscriber
from transcription.controller.transcription_controller import (
    get_audio_transcription_service,
)
from transcription.service.audio_transcription_service import AudioTranscriptionService


@pytest.fixture
def post_audio(monkeypatch):
    def post(handler, audio: bytes = b"audio", content_type: str = "audio/webm", **data):
        service = AudioTranscriptionService(
            transcriber=handler
            and OpenAiAudioTranscriber(
                client=openai_client(handler), model="gpt-transcribe", timeout_seconds=1
            ),
            default_language="de",
            max_file_bytes=10,
        )
        monkeypatch.setitem(
            main.app.dependency_overrides,
            get_audio_transcription_service,
            lambda: service,
        )
        client = TestClient(main.app, base_url="http://localhost:8000")
        return client.post(
            "/ai/transcribe-audio",
            files={"audio": ("a.webm", audio, content_type)},
            data=data,
        )

    return post


def test_uses_languages_parameter_required_by_gpt_transcribe(post_audio):
    sent = {}

    def handler(request: httpx.Request) -> httpx.Response:
        sent["body"] = request.read()
        return httpx.Response(200, json={"text": " Backbord "})

    response = post_audio(handler)

    assert response.json() == {"transcript": "Backbord"}
    assert b'name="languages' in sent["body"]
    assert b'name="language"' not in sent["body"]


def test_provider_error_details_are_not_exposed(post_audio):
    response = post_audio(
        lambda _: httpx.Response(401, json={"error": {"message": "bad key sk-secret"}})
    )
    assert response.status_code == 503
    assert "sk-secret" not in response.text


def test_oversized_upload_is_rejected(post_audio):
    response = post_audio(lambda _: httpx.Response(500), audio=b"x" * 11)
    assert response.status_code == 400


def test_unsupported_format_is_rejected(post_audio):
    response = post_audio(lambda _: httpx.Response(500), content_type="text/html")
    assert response.status_code == 400


def test_invalid_language_is_rejected(post_audio):
    assert post_audio(None, language="de\r\nX: y").status_code == 422


def test_missing_configuration_returns_503(post_audio):
    assert post_audio(None).status_code == 503
