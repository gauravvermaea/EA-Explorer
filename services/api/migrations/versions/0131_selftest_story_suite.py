"""The self-test's story suite (D1026), with the API scenarios (D1019) and the risky and replication results (D999):
the suites' constraints take them; no version change.

Revision ID: 0131_selftest_story_suite
Revises: 0130_release_14_10_0
Create Date: 2026-11-30

The SQL lives in migrations/sql/0131_selftest_story_suite.sql.
"""

from pathlib import Path

from alembic import op

revision = "0131_selftest_story_suite"
down_revision = "0130_release_14_10_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0131_selftest_story_suite.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("DELETE FROM tests.test_results WHERE suite IN ('story', 'api-scenario', 'risky', 'replication')")
    raw.execute("UPDATE tests.test_runs SET suites = array_remove(array_remove(suites, 'story'), 'api-scenario') "
                "WHERE 'story' = ANY(suites) OR 'api-scenario' = ANY(suites)")
    raw.execute((SQL_DIR / "0110_selftest_attack_suite.sql").read_text(encoding="utf-8"))
