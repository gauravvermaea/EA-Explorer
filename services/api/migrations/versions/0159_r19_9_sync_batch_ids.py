"""Release 19.9: site sync's batches get a time-ordered id of their own, and a batch sent twice is recorded as a
duplicate and taken once (D1294).

Revision ID: 0159_r19_9_sync_batch_ids
Revises: 0158_r19_9_demos_suite
Create Date: 2026-12-27

The SQL lives in migrations/sql/0159_r19_9_sync_batch_ids.sql.
"""

from pathlib import Path

from alembic import op

revision = "0159_r19_9_sync_batch_ids"
down_revision = "0158_r19_9_demos_suite"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0159_r19_9_sync_batch_ids.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    pass                    # duplicate rows would not fit the older constraint and index: kept
