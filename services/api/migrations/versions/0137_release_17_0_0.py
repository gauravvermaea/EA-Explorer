"""Version 17.0.0: Release 17, the videos and operating models (records the version only).

Revision ID: 0137_release_17_0_0
Revises: 0136_r17_operating_models
Create Date: 2026-12-07

The SQL lives in migrations/sql/0137_release_17_0_0.sql. The upgrade from 16.5.0 runs 0136 and this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0137_release_17_0_0"
down_revision = "0136_r17_operating_models"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0137_release_17_0_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '17.0.0'")
