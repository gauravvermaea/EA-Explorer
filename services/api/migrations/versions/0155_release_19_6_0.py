"""Version 19.6.0: the 19.6 tests and the full tests' fixes, the EA capability key questions, architecture trade-offs,
XML exchange and the security fixes (records the version only).

Revision ID: 0155_release_19_6_0
Revises: 0154_r19_8_xml_exchange
Create Date: 2026-12-23

The SQL lives in migrations/sql/0155_release_19_6_0.sql. The upgrade from 19.5.0 runs 0152 to this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0155_release_19_6_0"
down_revision = "0154_r19_8_xml_exchange"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0155_release_19_6_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '19.6.0'")
