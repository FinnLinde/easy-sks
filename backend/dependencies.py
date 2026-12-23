"""FastAPI dependency injection wiring.

AI adapters are built per request based on the current `app_settings` row,
so toggling AI in the settings page takes effect without restarting the server.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ai.openai_client import OpenAiStructuredClient, get_openai_client
from card.db.card_repository import CardRepository
from database import async_session_factory
from exam.adapter.heuristic_exam_evaluator import HeuristicExamEvaluator
from exam.adapter.openai_exam_evaluator import OpenAiExamEvaluator
from exam.db.exam_repository import ExamRepository
from exam.service.exam_evaluator_port import ExamEvaluatorPort
from exam.service.exam_service import ExamService
from navigation.adapter.heuristic_navigation_evaluator import HeuristicNavigationEvaluator
from navigation.adapter.openai_navigation_evaluator import OpenAiNavigationEvaluator
from navigation.db.navigation_repository import NavigationRepository
from navigation.service.navigation_evaluator_port import NavigationEvaluatorPort
from navigation.service.navigation_service import NavigationService
from scheduling.db.scheduling_repository import SchedulingRepository
from scheduling.service.scheduling_service import SchedulingService
from settings.db.settings_repository import SettingsRepository
from settings.model.app_settings import AppSettings
from settings.service.settings_service import SettingsService
from study.adapter.exam_evaluator_adapter import ExamBackedStudyAnswerEvaluator
from study.service.study_service import StudyService
from transcription.adapter.openai_audio_transcriber import OpenAiAudioTranscriber
from transcription.service.audio_transcription_service import AudioTranscriptionService

OPENAI_CHAT_TIMEOUT_SECONDS = 25.0
OPENAI_TRANSCRIPTION_TIMEOUT_SECONDS = 30.0
TRANSCRIPTION_DEFAULT_LANGUAGE = "de"
TRANSCRIPTION_MAX_FILE_BYTES = 10 * 1024 * 1024


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async SQLAlchemy session that is committed/rolled-back automatically."""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


SessionDep = Annotated[AsyncSession, Depends(get_db_session)]


async def get_settings_service(session: SessionDep) -> SettingsService:
    return SettingsService(SettingsRepository(session))


async def get_app_settings(
    service: Annotated[SettingsService, Depends(get_settings_service)],
) -> AppSettings:
    return await service.get()


AppSettingsDep = Annotated[AppSettings, Depends(get_app_settings)]


def _build_llm(settings: AppSettings) -> OpenAiStructuredClient | None:
    if not settings.ai_ready:
        return None
    return OpenAiStructuredClient(
        client=get_openai_client(settings.openai_api_key or ""),
        model=settings.openai_chat_model,
        timeout_seconds=OPENAI_CHAT_TIMEOUT_SECONDS,
    )


def _build_exam_evaluator(settings: AppSettings) -> ExamEvaluatorPort:
    heuristic = HeuristicExamEvaluator()
    llm = _build_llm(settings)
    return OpenAiExamEvaluator(llm, fallback=heuristic) if llm else heuristic


def _build_navigation_evaluator(settings: AppSettings) -> NavigationEvaluatorPort:
    heuristic = HeuristicNavigationEvaluator()
    llm = _build_llm(settings)
    return OpenAiNavigationEvaluator(llm, fallback=heuristic) if llm else heuristic


async def get_card_repository(session: SessionDep) -> CardRepository:
    return CardRepository(session)


async def get_study_service(
    session: SessionDep, settings: AppSettingsDep
) -> StudyService:
    return StudyService(
        card_repo=CardRepository(session),
        scheduling_repo=SchedulingRepository(session),
        scheduling_service=SchedulingService(),
        answer_evaluator=ExamBackedStudyAnswerEvaluator(_build_exam_evaluator(settings)),
    )


async def get_exam_service(
    session: SessionDep, settings: AppSettingsDep
) -> ExamService:
    return ExamService(
        exam_repo=ExamRepository(session),
        card_repo=CardRepository(session),
        evaluator=_build_exam_evaluator(settings),
    )


async def get_navigation_service(
    session: SessionDep, settings: AppSettingsDep
) -> NavigationService:
    return NavigationService(
        repository=NavigationRepository(session),
        evaluator=_build_navigation_evaluator(settings),
    )


async def get_audio_transcription_service(
    settings: AppSettingsDep,
) -> AudioTranscriptionService:
    transcriber = None
    if settings.ai_ready:
        transcriber = OpenAiAudioTranscriber(
            client=get_openai_client(settings.openai_api_key or ""),
            model=settings.openai_transcription_model,
            timeout_seconds=OPENAI_TRANSCRIPTION_TIMEOUT_SECONDS,
        )
    return AudioTranscriptionService(
        transcriber=transcriber,
        default_language=TRANSCRIPTION_DEFAULT_LANGUAGE,
        max_file_bytes=TRANSCRIPTION_MAX_FILE_BYTES,
    )
