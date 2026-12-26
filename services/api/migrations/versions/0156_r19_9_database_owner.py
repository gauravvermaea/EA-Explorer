"""Release 19.9, the repository database owned by the installer's login (D1274): the row-security bypass counts for
the API's own login as well as the tables' owner, and the history guard lets a transaction's DELETE through while
eax.history_forget is on (functions only).

Revision ID: 0156_r19_9_database_owner
Revises: 0155_release_19_6_0
Create Date: 2026-12-25

The SQL lives in migrations/sql/0156_r19_9_database_owner.sql; __APP_LOGIN__ there is the application's login
(EAX_DB_USER, a plain lower-case name, checked).
"""

import re
from pathlib import Path

from alembic import op

revision = "0156_r19_9_database_owner"
down_revision = "0155_release_19_6_0"
branch_labels = None
depends_on = None

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def sql() -> str:
    from eax.config import get_settings
    app = get_settings().db_user or "eax_app"
    if not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", app):
        raise ValueError(f"EAX_DB_USER must be a plain lower-case name, not {app!r}")
    return (SQL_DIR / "0156_r19_9_database_owner.sql").read_text(encoding="utf-8").replace("__APP_LOGIN__", app)


def upgrade() -> None:
    raw = op.get_bind().connection.driver_connection  # the psycopg 3 connection
    raw.execute(sql())


def downgrade() -> None:
    raw = op.get_bind().connection.driver_connection
    raw.execute("""
        CREATE OR REPLACE FUNCTION core.may_read_model(p_model bigint) RETURNS boolean LANGUAGE sql STABLE AS $$
            SELECT (current_setting('eax.rls_bypass', true) = 'on'
                    AND current_user::regrole = (SELECT relowner::regrole FROM pg_class WHERE oid = 'core.models'::regclass))
                OR core.sees_every_model()
                OR p_model = ANY (core.readable_models())
        $$;
        CREATE OR REPLACE FUNCTION history.refuse_change() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION USING MESSAGE = 'history.row_versions is append-only: ' || TG_OP || ' refused';
        END;
        $$;""")
