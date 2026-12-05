"""Version 16.5.0: Release 16.5, testing everything (records the version only).

Revision ID: 0135_release_16_5_0
Revises: 0134_release_16_0_0
Create Date: 2026-12-05

The SQL lives in migrations/sql/0135_release_16_5_0.sql. The upgrade from 16.0.0 runs this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0135_release_16_5_0"
down_revision = "0134_release_16_0_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0135_release_16_5_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '16.5.0'")
