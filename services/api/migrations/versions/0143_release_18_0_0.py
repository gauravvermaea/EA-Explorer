"""Version 18.0.0 (Release 18): what 17.1.1 left open, put right (records the version only).

Revision ID: 0143_release_18_0_0
Revises: 0142_release_17_1_1
Create Date: 2026-12-10

The SQL lives in migrations/sql/0143_release_18_0_0.sql. The upgrade from 17.1.1 runs this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0143_release_18_0_0"
down_revision = "0142_release_17_1_1"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0143_release_18_0_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '18.0.0'")
