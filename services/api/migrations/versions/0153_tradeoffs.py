"""Architecture trade-offs in a project (D1263): proj.tradeoffs and proj.tradeoff_events; no version change.

Revision ID: 0153_tradeoffs
Revises: 0152_ea_capability_questions
Create Date: 2026-12-22

The SQL lives in migrations/sql/0153_tradeoffs.sql.
"""

from pathlib import Path

from alembic import op

revision = "0153_tradeoffs"
down_revision = "0152_ea_capability_questions"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0153_tradeoffs.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DROP TABLE IF EXISTS proj.tradeoff_events")
    raw.execute("DROP TABLE IF EXISTS proj.tradeoffs")
