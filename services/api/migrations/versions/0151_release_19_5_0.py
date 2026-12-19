"""Version 19.5.0 again, as the newest migration (records the version only): 0149 (virus scans) and 0150 (the 19.7
roles) came after 0148_release_19_5_0 and are published in 19.5.0 (owner, 19 Dec 2026, 14:30: "I want to publish 19.5
then do another test"), so the release's own migration is again the newest, as tools/release.py freeze requires.

Revision ID: 0151_release_19_5_0
Revises: 0150_r19_7_roles
Create Date: 2026-12-19

The SQL lives in migrations/sql/0151_release_19_5_0.sql. The upgrade from 19.0.2 runs 0148 to this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0151_release_19_5_0"
down_revision = "0150_r19_7_roles"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0151_release_19_5_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("UPDATE core.schema_versions SET migration = '0148_release_19_5_0' WHERE version = '19.5.0'")
