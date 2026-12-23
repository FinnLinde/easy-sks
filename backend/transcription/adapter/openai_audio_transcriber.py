"""OpenAI-backed speech-to-text adapter."""

from __future__ import annotations

from openai import AsyncOpenAI, OpenAIError

from transcription.service.audio_transcriber_port import AudioTranscriptionFailedError


class OpenAiAudioTranscriber:
    """Transcribes short answer recordings with OpenAI."""

    def __init__(
        self, *, client: AsyncOpenAI, model: str, timeout_seconds: float
    ) -> None:
        self._client = client
        self._model = model
        self._timeout_seconds = timeout_seconds

    async def transcribe_audio(
        self,
        *,
        audio_bytes: bytes,
        filename: str,
        content_type: str | None,
        language: str,
    ) -> str:
        file = (
            (filename, audio_bytes, content_type)
            if content_type
            else (filename, audio_bytes)
        )
        try:
            transcription = await self._client.audio.transcriptions.create(
                model=self._model,
                file=file,
                languages=[language],
                timeout=self._timeout_seconds,
            )
        except OpenAIError as exc:
            raise AudioTranscriptionFailedError(type(exc).__name__) from exc
        return transcription.text
