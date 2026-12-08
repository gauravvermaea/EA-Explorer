"""Version 17.1.0: the tutorials (records the version only).

Revision ID: 0140_release_17_1_0
Revises: 0139_release_17_0_2
Create Date: 2026-12-08

The SQL lives in migrations/sql/0140_release_17_1_0.sql. The upgrade from 17.0.2 runs this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0140_release_17_1_0"
down_revision = "0139_release_17_0_2"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0140_release_17_1_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '17.1.0'")
