"""Release 19.9: DR-04 Dependency counts and hot spots counts each entity's dependencies once for all entities, not
with two sub-queries per entity (D1313).

Revision ID: 0160_r19_9_dr04_counted_once
Revises: 0159_r19_9_sync_batch_ids
Create Date: 2026-12-27

The SQL lives in migrations/sql/0160_r19_9_dr04_counted_once.sql.
"""

from pathlib import Path

from alembic import op

revision = "0160_r19_9_dr04_counted_once"
down_revision = "0159_r19_9_sync_batch_ids"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0160_r19_9_dr04_counted_once.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    pass                    # the same answers, only faster: kept
