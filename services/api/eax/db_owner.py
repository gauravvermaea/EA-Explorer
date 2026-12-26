"""Who owns the repository database (Release 19.9, D1274; the full test of 25 Dec 2026 found "the application's login
cannot drop or change tables" failing: eax_app owned everything; owner, 09:42: "Fix it properly now").

  the installer's login (eax_migrator)   owns the database, its schemas, tables, views, sequences and functions, and
                                         runs the migrations, the job queue's schema and the change log's tables
  the application's login (eax_app)      what every request uses: connects, makes session-only tables, reads and
                                         changes rows, uses the sequences, runs the functions; creates, drops and
                                         alters nothing, so SQL a person got into a query could not change the schema

  python -m eax.db_owner settle   at each start of the API, before and after the migrations, as the database's
                                  superuser (EAX_DB_SUPERUSER_PASSWORD, as the database maintenance, eax/dbmaint.py)

settle() hands over what the application's login owns (REASSIGN OWNED: the database made before Release 19.9 the first
time; anything left over after); gives the application's login its rights on every schema the owner has; takes away
its right to create; gives again, as the owner, the default rights the application's login had given (the reporting
login reading rpt); and opens what the owner makes from now on to the application's login the same way (ALTER DEFAULT
PRIVILEGES). Another database the application's login owns on the same server (one moved out, D630) keeps its owner.
All of it in one transaction: a failure (no superuser on a customer's server, a standby) changes nothing, is said, and
the API still starts; the migrations then run as the application's login as before (split() looks who owns it).

Nothing of this is logic kept in the database (D248): it is a statement run at the start, like a migration.
"""

from __future__ import annotations

import re
import sys
from functools import lru_cache

_NAME = re.compile(r"[a-z_][a-z0-9_]{0,62}")


def logins() -> tuple[str, str]:
    """(owner, application) from the settings (EAX_DB_MIGRATOR_USER, EAX_DB_USER), each a plain lower-case name."""
    from .config import get_settings
    s = get_settings()
    owner, app = (s.db_migrator_user or "eax_migrator"), (s.db_user or "eax_app")
    for n in (owner, app):
        if not _NAME.fullmatch(n):
            raise ValueError(f"the database login {n!r} is not a plain lower-case name")
    if owner == app:
        raise ValueError("the installer's login and the application's login must be two logins")
    return owner, app


def settle_sql(owner: str, app: str) -> str:
    """The one statement settle() runs in the repository database, as its superuser. Names are checked plain names."""
    for n in (owner, app):
        if not _NAME.fullmatch(n):
            raise ValueError(f"the database login {n!r} is not a plain lower-case name")
    return f"""
DO $settle$
DECLARE
    v_owner text := '{owner}';
    v_app   text := '{app}';
    v_db    text := current_database();
    v_keep  text[];
    s record;
    d record;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = v_owner) OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = v_app) THEN
        RAISE NOTICE 'eax.db_owner: % or % is not a login here: nothing changed', v_owner, v_app;
        RETURN;
    END IF;
    -- the default rights the application's login gave (the reporting login reading rpt), given again by the owner
    FOR d IN SELECT a.defaclnamespace AS ns, a.defaclobjtype AS kind, x.grantee, x.privilege_type AS priv
               FROM pg_default_acl a CROSS JOIN LATERAL aclexplode(a.defaclacl) x
              WHERE a.defaclrole = v_app::regrole::oid AND x.grantee NOT IN (v_app::regrole::oid, v_owner::regrole::oid) LOOP
        EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I %s GRANT %s ON %s TO %s', v_owner,
                       CASE WHEN d.ns = 0 THEN '' ELSE format('IN SCHEMA %I', (SELECT nspname FROM pg_namespace WHERE oid = d.ns)) END, d.priv,
                       CASE d.kind WHEN 'r' THEN 'TABLES' WHEN 'S' THEN 'SEQUENCES' WHEN 'f' THEN 'FUNCTIONS'
                                   WHEN 'T' THEN 'TYPES' ELSE 'SCHEMAS' END,
                       CASE WHEN d.grantee = 0 THEN 'PUBLIC' ELSE quote_ident(pg_get_userbyid(d.grantee)) END);
    END LOOP;
    -- what the application's login owns, handed over; another database it owns on this server keeps its owner
    SELECT coalesce(array_agg(datname), ARRAY[]::text[]) INTO v_keep FROM pg_database
     WHERE datdba = v_app::regrole::oid AND datname <> v_db;
    EXECUTE format('REASSIGN OWNED BY %I TO %I', v_app, v_owner);
    EXECUTE format('ALTER DATABASE %I OWNER TO %I', v_db, v_owner);
    FOR d IN SELECT unnest(v_keep) AS name LOOP
        EXECUTE format('ALTER DATABASE %I OWNER TO %I', d.name, v_app);
    END LOOP;
    -- the application's login: connects and makes session-only tables; creates no schema
    EXECUTE format('GRANT CONNECT, TEMPORARY ON DATABASE %I TO %I', v_db, v_app);
    EXECUTE format('REVOKE CREATE ON DATABASE %I FROM %I', v_db, v_app);
    EXECUTE 'REVOKE CREATE ON SCHEMA public FROM PUBLIC';
    -- every schema the owner has (and public): used, rows read and changed, sequences and functions; nothing created
    FOR s IN SELECT nspname FROM pg_namespace
              WHERE nspowner IN (v_owner::regrole::oid, 'pg_database_owner'::regrole::oid) OR nspname = 'public' LOOP
        EXECUTE format('GRANT USAGE ON SCHEMA %I TO %I', s.nspname, v_app);
        EXECUTE format('REVOKE CREATE ON SCHEMA %I FROM %I', s.nspname, v_app);
        EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA %I TO %I', s.nspname, v_app);
        EXECUTE format('GRANT USAGE, SELECT, UPDATE ON ALL SEQUENCES IN SCHEMA %I TO %I', s.nspname, v_app);
        EXECUTE format('GRANT EXECUTE ON ALL ROUTINES IN SCHEMA %I TO %I', s.nspname, v_app);
    END LOOP;
    -- and what the owner makes from now on (the migrations, the job queue, the change log), the same way
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I GRANT USAGE ON SCHEMAS TO %I', v_owner, v_app);
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO %I', v_owner, v_app);
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I GRANT USAGE, SELECT, UPDATE ON SEQUENCES TO %I', v_owner, v_app);
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I GRANT EXECUTE ON FUNCTIONS TO %I', v_owner, v_app);
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE %I GRANT USAGE ON TYPES TO %I', v_owner, v_app);
END
$settle$;
"""


def settle(connect=None) -> str:
    """Runs settle_sql() in the repository database as its superuser, in one transaction. Says what it did; never
    raises (the API starts either way)."""
    from .config import get_settings
    try:
        owner, app = logins()
        if connect is None:
            from . import dbmaint
            connect = dbmaint.connect
        with connect(get_settings().db_name, autocommit=False) as c:
            if c.execute("SELECT pg_is_in_recovery()").fetchone()[0]:
                return "a standby (read only): the primary hands the database over"
            c.execute(settle_sql(owner, app))
            c.commit()
            left = c.execute("SELECT count(*) FROM pg_class WHERE relowner = %s::regrole::oid AND relpersistence <> 't'",
                             (app,)).fetchone()[0]
        return f"owned by {owner}; {app} reads and changes rows only" + (f" ({left} objects still {app}'s)" if left else "")
    except Exception as exc:  # noqa: BLE001 - said, and the API starts as before (the migrations as the application's login)
        return f"not handed over ({str(exc).splitlines()[0][:200] if str(exc) else type(exc).__name__}): the application's login keeps owning it"


def history_deletes(conn, on: bool) -> None:
    """Lets this transaction remove rows of history.row_versions (the history rule, a model's history condensed, a
    self-test's models purged), which is otherwise append-only: its guard (history.refuse_change) lets a DELETE through
    while eax.history_forget is on, for this transaction only; an UPDATE never. Before D1274 the application's login,
    as the table's owner, switched the guard off (ALTER TABLE ... DISABLE TRIGGER), which it may no longer do."""
    from sqlalchemy import text
    conn.execute(text("SELECT set_config('eax.history_forget', :v, true)"), {"v": "on" if on else ""})


@lru_cache(maxsize=1)
def split() -> bool:
    """True when the installer's login owns the repository database (settle() has run): the migrations, the job queue's
    schema and the change log's tables are then made as the owner."""
    from sqlalchemy import create_engine, text

    from .config import get_settings
    s = get_settings()
    if not s.db_migrator_password:
        return False
    try:
        owner, _app = logins()
        engine = create_engine(s.sqlalchemy_url, pool_pre_ping=True, connect_args={"connect_timeout": 10})
        try:
            with engine.connect() as c:
                who = c.execute(text("SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = current_database()")).scalar()
        finally:
            engine.dispose()
        return who == owner
    except Exception:  # noqa: BLE001 - no answer: as before
        return False


def main(argv: list[str]) -> int:
    """python -m eax.db_owner settle | changelog: at the API's start (never fatal: exit code 0). settle before and after
    the migrations; changelog makes the change log's tables as the owner when they are in the repository's database."""
    if argv[:1] == ["settle"]:
        print(f"EA Explorer: the repository database: {settle()}")
        return 0
    if argv[:1] == ["changelog"]:
        from . import change_log
        if not change_log.in_repository_database():
            print("EA Explorer: the change log is in its own database: its tables are made there by the shipper")
        elif change_log.ensure_as_owner():
            print("EA Explorer: the change log's tables are there, owned by the installer's login")
        else:
            print("EA Explorer: the change log's tables were not made as the owner (said above); the shipper tries again")
        return 0
    print("python -m eax.db_owner settle | changelog")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
