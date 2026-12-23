"""drop pre-seeded schedules of cards that were never reviewed

Revision ID: 0004_drop_untouched_schedules
Revises: 0003_restore_official_wording
Create Date: 2026-12-23 00:00:02

"""
from typing import Sequence, Union

from alembic import op


revision: str = "0004_drop_untouched_schedules"
down_revision: Union[str, None] = "0003_restore_official_wording"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "DELETE FROM card_scheduling_info "
        "WHERE state = 0 AND reps = 0 AND last_review IS NULL"
    )


def downgrade() -> None:
    pass
