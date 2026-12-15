"""Version 19.5.0: release packs (install and upgrade with no internet), eax update on Windows, the test runner on a
release installation and the lifecycle test (records the version only).

Revision ID: 0148_release_19_5_0
Revises: 0147_release_19_0_2
Create Date: 2026-12-15

The SQL lives in migrations/sql/0148_release_19_5_0.sql. The upgrade from 19.0.2 runs this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0148_release_19_5_0"
down_revision = "0147_release_19_0_2"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0148_release_19_5_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '19.5.0'")
