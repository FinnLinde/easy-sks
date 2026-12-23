"""Main entry point for the FastAPI application."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

_BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(_BACKEND_DIR / ".env", override=False)
load_dotenv(_BACKEND_DIR / ".env.local", override=False)

from fastapi import APIRouter, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

import dependencies
from card.controller import card_controller
from common.errors import DomainError, NotFoundError
from common.http_security import CrossOriginWriteGuard
from exam.controller import exam_controller
from navigation.controller import navigation_controller
from settings.controller import settings_controller
from study.controller import study_controller
from transcription.controller import transcription_controller


def _get_list_env(name: str, default: str) -> list[str]:
    values = [value.strip() for value in os.getenv(name, default).split(",")]
    return [value for value in values if value] or default.split(",")


_CORS_ORIGINS = _get_list_env("APP_CORS_ORIGINS", "http://localhost:3000")
_ALLOWED_HOSTS = _get_list_env("APP_ALLOWED_HOSTS", "localhost,127.0.0.1")

app = FastAPI(
    title="Easy SKS API",
    version="1.0.0",
    description="Open-source flashcard study app for the Sportkuestenschifferschein (SKS)",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(CrossOriginWriteGuard, allowed_origins=_CORS_ORIGINS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["Content-Type"],
)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=_ALLOWED_HOSTS)


@app.exception_handler(DomainError)
async def handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
    status_code = 404 if isinstance(exc, NotFoundError) else 400
    return JSONResponse({"detail": str(exc)}, status_code=status_code)


# Controllers declare placeholder dependencies so they stay free of infrastructure.
app.dependency_overrides |= {
    card_controller.get_card_repository: dependencies.get_card_repository,
    exam_controller.get_exam_service: dependencies.get_exam_service,
    navigation_controller.get_navigation_service: dependencies.get_navigation_service,
    settings_controller.get_settings_service: dependencies.get_settings_service,
    study_controller.get_study_service: dependencies.get_study_service,
    transcription_controller.get_audio_transcription_service: (
        dependencies.get_audio_transcription_service
    ),
}

app.include_router(study_controller.router)
app.include_router(card_controller.router)
app.include_router(exam_controller.router)
app.include_router(navigation_controller.router)
app.include_router(transcription_controller.router)
app.include_router(settings_controller.router)


public_router = APIRouter(tags=["General"])


@public_router.get("/")
async def root():
    return {"message": "Welcome to Easy SKS API"}


@public_router.get("/health")
async def health_check():
    return {"status": "healthy"}


app.include_router(public_router)
