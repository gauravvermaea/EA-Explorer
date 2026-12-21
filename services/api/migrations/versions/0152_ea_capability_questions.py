"""Suggested key questions for a kind of project (D1262): proj.key_questions.template_key, and the 12 key questions of
the shipped "Establish or evolve the EA capability" template; no version change.

Revision ID: 0152_ea_capability_questions
Revises: 0151_release_19_5_0
Create Date: 2026-12-21

The SQL lives in migrations/sql/0152_ea_capability_questions.sql.
"""

from pathlib import Path

from alembic import op

revision = "0152_ea_capability_questions"
down_revision = "0151_release_19_5_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0152_ea_capability_questions.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("UPDATE proj.project_templates SET spec = spec - 'key_questions' WHERE code = 'ea-capability'")
    raw.execute("ALTER TABLE proj.key_questions DROP COLUMN IF EXISTS template_key")
