"""Version 19.0.0 (Release 19): the Lab, EA Explorer to try in the browser (records the version only).

Revision ID: 0145_release_19_0_0
Revises: 0144_release_18_0_1
Create Date: 2026-12-13

The SQL lives in migrations/sql/0145_release_19_0_0.sql. The upgrade from 18.0.1 runs this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0145_release_19_0_0"
down_revision = "0144_release_18_0_1"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0145_release_19_0_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '19.0.0'")
