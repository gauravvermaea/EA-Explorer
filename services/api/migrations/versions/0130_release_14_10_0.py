"""Version 14.10.0: Release 14.10, EA Explorer on AWS and Azure as native containers; the manual tests' results.

Revision ID: 0130_release_14_10_0
Revises: 0129_release_14_9_0
Create Date: 2026-11-29

The SQL lives in migrations/sql/0130_release_14_10_0.sql. Release 14.10 is deployment scripts only (D995): this
release's database script records its version, as every release's does (D982), and adds tests.manual_results.
"""

from pathlib import Path

from alembic import op

revision = "0130_release_14_10_0"
down_revision = "0129_release_14_9_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0130_release_14_10_0.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DROP TABLE IF EXISTS tests.manual_results")
    raw.execute("DELETE FROM core.schema_versions WHERE version = '14.10.0'")
