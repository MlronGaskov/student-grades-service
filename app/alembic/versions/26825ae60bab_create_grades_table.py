"""create grades table

Revision ID: 26825ae60bab
Revises:
Create Date: 2026-02-14 11:39:30.686974

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "26825ae60bab"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id BIGSERIAL PRIMARY KEY,
            student_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS groups (
            id BIGSERIAL PRIMARY KEY,
            group_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS grades (
            id BIGSERIAL PRIMARY KEY,
            grade_date DATE NOT NULL,
            student_id BIGINT NOT NULL REFERENCES students(id),
            group_id BIGINT NOT NULL REFERENCES groups(id),
            grade SMALLINT NOT NULL CHECK (grade BETWEEN 2 AND 5)
        );
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP TABLE IF EXISTS grades;
        DROP TABLE IF EXISTS groups;
        DROP TABLE IF EXISTS students;
        """
    )
