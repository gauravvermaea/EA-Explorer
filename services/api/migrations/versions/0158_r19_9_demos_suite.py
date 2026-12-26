"""Release 19.9: the self-test's demos suite (D1286): the test runs' and results' constraints name it, so a run with it
is recorded.

Revision ID: 0158_r19_9_demos_suite
Revises: 0157_r19_9_impact_analysis
Create Date: 2026-12-26

The SQL lives in migrations/sql/0158_r19_9_demos_suite.sql.
"""

from pathlib import Path

from alembic import op

revision = "0158_r19_9_demos_suite"
down_revision = "0157_r19_9_impact_analysis"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0158_r19_9_demos_suite.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    pass                    # a run with the demos suite would no longer fit the older constraint: kept
