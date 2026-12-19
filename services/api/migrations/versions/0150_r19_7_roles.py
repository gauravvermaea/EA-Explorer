"""Release 19.7, the roles (D1247): the global role User shown as Architect (eax-architect mapped to it) and the project
role Project Manager; no version change.

Revision ID: 0150_r19_7_roles
Revises: 0149_virus_scans
Create Date: 2026-12-19

The SQL lives in migrations/sql/0150_r19_7_roles.sql.
"""

from pathlib import Path

from alembic import op

revision = "0150_r19_7_roles"
down_revision = "0149_virus_scans"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute((SQL_DIR / "0150_r19_7_roles.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("""UPDATE core.app_roles SET name = 'User',
                          description = 'May sign in; sees the models where they have a model role' WHERE code = 'user'""")
    raw.execute("DELETE FROM core.role_mappings WHERE keycloak_role = 'eax-architect' AND app_role = 'user'")
