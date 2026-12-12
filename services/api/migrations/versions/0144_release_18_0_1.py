"""Version 18.0.1: the DNS guide in the printed guides (records the version only).

Revision ID: 0144_release_18_0_1
Revises: 0143_release_18_0_0
Create Date: 2026-12-12

The SQL lives in migrations/sql/0144_release_18_0_1.sql. The upgrade from 18.0.0 runs this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0144_release_18_0_1"
down_revision = "0143_release_18_0_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0144_release_18_0_1.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '18.0.1'")
