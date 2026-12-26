"""Release 19.9: SR-22 Impact analysis reads each entity's name once (rpt.sr22_impact, the same rows and columns), so it
loads in seconds rather than minutes on a large repository (the full test of 26 Dec 2026).

Revision ID: 0157_r19_9_impact_analysis
Revises: 0156_r19_9_database_owner
Create Date: 2026-12-26

The SQL lives in migrations/sql/0157_r19_9_impact_analysis.sql.
"""

from pathlib import Path

from alembic import op

revision = "0157_r19_9_impact_analysis"
down_revision = "0156_r19_9_database_owner"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0157_r19_9_impact_analysis.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    pass                    # the view as 0009 made it is the same answer, only slower: nothing to undo
