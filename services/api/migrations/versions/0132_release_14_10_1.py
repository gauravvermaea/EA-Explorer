"""Version 14.10.1: Release 14.10's testing fixes (records the version only).

Revision ID: 0132_release_14_10_1
Revises: 0131_selftest_story_suite
Create Date: 2026-12-02

The SQL lives in migrations/sql/0132_release_14_10_1.sql. What the full tests of 29 Nov to 1 Dec 2026 found, put right
(D998 to D1058); the upgrade from 14.10.0 runs 0131 (the story and API scenario suites) and this one (D982).
"""

from pathlib import Path

from alembic import op

revision = "0132_release_14_10_1"
down_revision = "0131_selftest_story_suite"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0132_release_14_10_1.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM core.schema_versions WHERE version = '14.10.1'")
