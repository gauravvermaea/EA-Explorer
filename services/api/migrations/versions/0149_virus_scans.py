"""Virus scanning of every upload (D1236): core.file_scans; no version change.

Revision ID: 0149_virus_scans
Revises: 0148_release_19_5_0
Create Date: 2026-12-18

The SQL lives in migrations/sql/0149_virus_scans.sql.
"""

from pathlib import Path

from alembic import op

revision = "0149_virus_scans"
down_revision = "0148_release_19_5_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0149_virus_scans.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DROP TABLE IF EXISTS core.file_scans")
