"""Version 14.8.0: Releases 14.6, 14.7 and 14.8 accepted (records the version only).

Revision ID: 0128_release_14_8_0
Revises: 0127_r14_7_monte_carlo
Create Date: 2026-11-28

The SQL lives in migrations/sql/0128_release_14_8_0.sql.
"""

from pathlib import Path

from alembic import op

revision = "0128_release_14_8_0"
down_revision = "0127_r14_7_monte_carlo"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0128_release_14_8_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '14.8.0'")
