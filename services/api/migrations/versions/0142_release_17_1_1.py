"""Version 17.1.1: the Tutorials tab, and the full test put right (records the version only).

Revision ID: 0142_release_17_1_1
Revises: 0141_selftest_tutorials_suite
Create Date: 2026-12-09

The SQL lives in migrations/sql/0142_release_17_1_1.sql. The upgrade from 17.1.0 runs 0141 and this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0142_release_17_1_1"
down_revision = "0141_selftest_tutorials_suite"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0142_release_17_1_1.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '17.1.1'")
