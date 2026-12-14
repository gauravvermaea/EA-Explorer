"""Version 19.0.2: eax upgrade with nothing to type and eax upgrade latest; the website's Deploy button (records the
version only).

Revision ID: 0147_release_19_0_2
Revises: 0146_release_19_0_1
Create Date: 2026-12-14

The SQL lives in migrations/sql/0147_release_19_0_2.sql. The upgrade from 19.0.1 runs this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0147_release_19_0_2"
down_revision = "0146_release_19_0_1"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0147_release_19_0_2.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '19.0.2'")
