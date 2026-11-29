"""Version 14.9.0: Release 22, upgrading a running installation (records the version only).

Revision ID: 0129_release_14_9_0
Revises: 0128_release_14_8_0
Create Date: 2026-11-29

The SQL lives in migrations/sql/0129_release_14_9_0.sql. The first release upgraded from the one before (D982): its
database script is this one, recording the version.
"""

from pathlib import Path

from alembic import op

revision = "0129_release_14_9_0"
down_revision = "0128_release_14_8_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0129_release_14_9_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '14.9.0'")
