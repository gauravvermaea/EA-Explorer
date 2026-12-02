"""Version 15.0.0: Release 15, the pictures and the documentation (records the version only).

Revision ID: 0133_release_15_0_0
Revises: 0132_release_14_10_1
Create Date: 2026-12-02

The SQL lives in migrations/sql/0133_release_15_0_0.sql. The upgrade from 14.10.1 runs this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0133_release_15_0_0"
down_revision = "0132_release_14_10_1"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0133_release_15_0_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '15.0.0'")
