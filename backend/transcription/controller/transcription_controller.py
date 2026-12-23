"""FastAPI router for speech transcription endpoints."""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from transcription.service.audio_transcriber_port import AudioTranscriptionFailedError
from transcription.service.audio_transcription_service import (
    AudioTranscriptionService,
    AudioTranscriptionUnavailableError,
)

router = APIRouter(tags=["AI"])
logger = logging.getLogger(__name__)


class AudioTranscriptionOut(BaseModel):
    transcript: str


def get_audio_transcription_service() -> AudioTranscriptionService:
    raise NotImplementedError("Must be overridden via app.dependency_overrides")


@router.post("/ai/transcribe-audio", response_model=AudioTranscriptionOut)
async def transcribe_audio(
    audio: Annotated[UploadFile, File(...)],
    language: Annotated[str, Form(pattern=r"^[a-z]{2}$")] = "de",
    transcription_service: AudioTranscriptionService = Depends(
        get_audio_transcription_service
    ),
) -> AudioTranscriptionOut:
    try:
        # One extra byte lets the service detect oversized files without loading them.
        audio_bytes = await audio.read(transcription_service.max_file_bytes + 1)
        transcript = await transcription_service.transcribe_audio(
            audio_bytes=audio_bytes,
            filename=audio.filename or "answer-recording.webm",
            content_type=audio.content_type,
            language=language,
        )
    except AudioTranscriptionUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AudioTranscriptionFailedError as exc:
        logger.warning("Audio transcription failed: %s", exc)
        raise HTTPException(
            status_code=503,
            detail=(
                "Die Aufnahme konnte nicht transkribiert werden. "
                "Bitte API-Key und Modell in den Einstellungen prüfen."
            ),
        ) from exc
    finally:
        await audio.close()

    return AudioTranscriptionOut(transcript=transcript)
