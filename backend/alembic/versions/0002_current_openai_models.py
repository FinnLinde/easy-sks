"""replace retired OpenAI default models

Revision ID: 0002_current_openai_models
Revises: 0001_initial
Create Date: 2026-12-23 00:00:00

"""
from typing import Sequence, Union

from alembic import op


revision: str = "0002_current_openai_models"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("app_settings", "openai_chat_model", server_default="gpt-6-luna")
    op.alter_column(
        "app_settings", "openai_transcription_model", server_default="gpt-transcribe"
    )
    op.execute(
        "UPDATE app_settings SET openai_chat_model = 'gpt-6-luna' "
        "WHERE openai_chat_model IN ('gpt-4o-mini', 'gpt-4o-mini-2024-07-18')"
    )
    op.execute(
        "UPDATE app_settings SET openai_transcription_model = 'gpt-transcribe' "
        "WHERE openai_transcription_model IN ('whisper-1', 'gpt-4o-transcribe') "
        "OR openai_transcription_model LIKE 'gpt-4o-mini-transcribe%'"
    )


def downgrade() -> None:
    op.alter_column("app_settings", "openai_chat_model", server_default="gpt-4o-mini")
    op.alter_column(
        "app_settings",
        "openai_transcription_model",
        server_default="gpt-4o-mini-transcribe",
    )
