"""add grades indexes

Revision ID: 2c02c5c31358
Revises: 26825ae60bab
Create Date: 2026-02-14 11:40:31.065916

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "2c02c5c31358"
down_revision: str | Sequence[str] | None = "26825ae60bab"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("""
        CREATE INDEX IF NOT EXISTS ix_grades_twos_by_student
        ON grades (student_id)
        WHERE grade = 2;
    """)


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_grades_twos_by_student;")
