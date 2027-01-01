"""Version 19.6.1: the stabilisation release, the full tests of 24 Dec 2026 to 1 Jan 2027 put right (records the
version only).

Revision ID: 0161_release_19_6_1
Revises: 0160_r19_9_dr04_counted_once
Create Date: 2027-01-01

The SQL lives in migrations/sql/0161_release_19_6_1.sql. The upgrade from 19.6.0 runs 0156 to this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0161_release_19_6_1"
down_revision = "0160_r19_9_dr04_counted_once"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0161_release_19_6_1.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '19.6.1'")
