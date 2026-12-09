"""The self-test's tutorials suite (D1131, D1133): the suites' constraints take it; no version change.

Revision ID: 0141_selftest_tutorials_suite
Revises: 0140_release_17_1_0
Create Date: 2026-12-09

The SQL lives in migrations/sql/0141_selftest_tutorials_suite.sql.
"""

from pathlib import Path

from alembic import op

revision = "0141_selftest_tutorials_suite"
down_revision = "0140_release_17_1_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0141_selftest_tutorials_suite.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM tests.test_results WHERE suite = 'tutorials'")
    raw.execute("UPDATE tests.test_runs SET suites = array_remove(suites, 'tutorials') WHERE 'tutorials' = ANY(suites)")
    raw.execute("DELETE FROM tests.test_runs WHERE cardinality(suites) = 0")
    raw.execute((SQL_DIR / "0131_selftest_story_suite.sql").read_text(encoding="utf-8"))
