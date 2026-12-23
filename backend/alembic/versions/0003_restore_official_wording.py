"""restore official wording of catalogue entries

Revision ID: 0003_restore_official_wording
Revises: 0002_current_openai_models
Create Date: 2026-12-23 00:00:01

"""
from typing import Sequence, Union

from alembic import op


revision: str = "0003_restore_official_wording"
down_revision: Union[str, None] = "0002_current_openai_models"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "UPDATE cards SET "
        "front_text = replace(front_text, 'bleiben)? einer', 'bleiben)?'), "
        "answer_text = replace(answer_text, 'Sonne in Ebene', 'Sonne in einer Ebene') "
        "WHERE card_id = 'navigation_70'"
    )
    op.execute(
        "UPDATE navigation_tasks SET "
        "solution_text = solution_text || E'\\n\\n[beides muss genannt sein]' "
        "WHERE task_id = 'nav_8_15' "
        "AND solution_text NOT LIKE '%beides muss genannt sein%'"
    )
    op.execute(
        "UPDATE navigation_tasks SET "
        "solution_text = replace(solution_text, '**Aussehen:**', '**Aussehen (bei Tage):**') "
        "WHERE task_id = 'nav_9_2'"
    )


def downgrade() -> None:
    pass
