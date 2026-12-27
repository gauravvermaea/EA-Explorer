"""D1274 (Release 19.9): the installer's login (eax_migrator) owns the repository database and runs the migrations; the
application's login (eax_app) reads and changes rows only, so SQL a person got into a query could not drop or change a
table (the full test of 25 Dec 2026: "the application's login cannot drop or change tables" failed; owner, 09:42: "Fix
it properly now").

What can be abused here, each tested: the application's login creating, dropping or altering a table, switching the
history guard off or truncating; another login (the reports') using the row-security bypass; the history being changed
(an UPDATE is always refused, a DELETE only in a transaction that asked); a login name with SQL in it reaching the
hand-over's statement; another database the application's login owns on the server being taken from it.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

API = Path(__file__).resolve().parents[1]
EAX = API / "eax"
PG = Path("/usr/lib/postgresql/16/bin")


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


# ---------------------------------------------------------------- the code
def test_the_statement_takes_plain_names_only():
    from eax import db_owner
    s = db_owner.settle_sql("eax_migrator", "eax_app")
    for want in ("REASSIGN OWNED BY %I TO %I", "GRANT CONNECT, TEMPORARY ON DATABASE", "REVOKE CREATE ON SCHEMA %I FROM %I",
                 "GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA", "ALTER DEFAULT PRIVILEGES FOR ROLE %I GRANT",
                 "pg_default_acl", "v_keep"):
        assert want in s, want
    for bad in ("eax_app'; DROP TABLE core.models; --", "Eax", "a b", "", "x" * 64):
        with pytest.raises(ValueError):
            db_owner.settle_sql("eax_migrator", bad)
    assert "GRANT ALL" not in s.upper() and "GRANT CREATE" not in s.upper()


def test_settle_never_stops_the_start():
    from eax import db_owner

    def refused(*_a, **_k):
        raise RuntimeError("permission denied to reassign objects")
    said = db_owner.settle(connect=refused)
    assert said.startswith("not handed over (permission denied") and "keeps owning it" in said


def test_the_start_hands_over_before_the_migrations_and_settles_after():
    s = _read(API / "entrypoint.sh")
    line = next(ln for ln in s.splitlines() if "alembic upgrade head" in ln)
    steps = [x.strip() for x in line.split('sh -c "', 1)[1].rstrip('"').split("&&")]
    assert steps[0] == "python -m eax.db_owner settle" and steps[1] == "alembic upgrade head"
    assert steps[-1] == "python -m eax.db_owner settle" and "python -m eax.jobs_schema" in steps


def test_the_migrations_run_as_the_owner_once_it_owns_the_database():
    s = _read(API / "migrations" / "env.py")
    assert "db_owner.split()" in s and "migrator_sqlalchemy_url" in s
    assert "create_engine(_url())" in s and "url=_url()" in s


def test_split_is_false_without_the_installers_password(monkeypatch):
    from eax import db_owner
    db_owner.split.cache_clear()
    monkeypatch.setenv("EAX_DB_MIGRATOR_PASSWORD", "")
    try:
        assert db_owner.split() is False
    finally:
        db_owner.split.cache_clear()


def test_nothing_switches_the_history_guard_off_any_more():
    for p in EAX.rglob("*.py"):
        if p.name not in ("db_owner.py", "db_checks.py"):     # which say what it replaced, and try it as eax_app
            assert "DISABLE TRIGGER" not in _read(p), p.name
    for name in ("optimise.py", "operations.py", "library_models.py", "testing/fixtures.py"):
        s = _read(EAX / name)
        assert s.count("db_owner.history_deletes(conn, True)") == 1 and s.count("db_owner.history_deletes(conn, False)") == 1, name
        assert "tgenabled" in s, name        # the guard is still checked on


def test_history_deletes_is_for_this_transaction_only():
    from eax import db_owner
    seen = []

    class Conn:
        def execute(self, stmt, params=None):
            seen.append((str(stmt), params))
    db_owner.history_deletes(Conn(), True)
    db_owner.history_deletes(Conn(), False)
    assert seen[0] == ("SELECT set_config('eax.history_forget', :v, true)", {"v": "on"}) and seen[1][1] == {"v": ""}


def _change_log_fakes(monkeypatch, owner_fails: str = ""):
    from eax import change_log, config, db
    # no Docker secret behind the variables just set: in the dev check's container an empty EAX_CHANGELOG_DB_URL fell
    # back to that installation's own (config._env, R2.44), so these 3 failed there (dev check of 27 Dec 2026)
    monkeypatch.setattr(config, "secret", lambda name: "")
    made = []
    monkeypatch.setattr(change_log, "_do_ensure", lambda c: made.append(c))

    class Owner:
        def __enter__(self):
            if owner_fails:
                raise RuntimeError(owner_fails)
            return "owner"

        def __exit__(self, *a):
            return False

    class Engine:
        def begin(self):
            return Owner()
    monkeypatch.setattr(db, "installer_engine", lambda: Engine())

    class Url:
        def render_as_string(self, hide_password=True):
            return "postgresql+psycopg://eax_app@db/eaexplorer"

    class Cl:
        engine = type("E", (), {"url": Url()})()
    change_log._ENSURED.clear()
    return change_log, made, Cl


def test_the_change_log_is_made_by_the_owner_in_the_repository_database(monkeypatch):
    # the full test of 25 Dec 2026: made as eax_app ("permission denied for database eaexplorer"), the screen a 500;
    # it no longer depends on db_owner.split(): the owner tries whenever the change log is in the repository's database
    monkeypatch.setenv("EAX_CHANGELOG_DB_URL", "")
    monkeypatch.setenv("EAX_DB_MIGRATOR_PASSWORD", "x")
    change_log, made, Cl = _change_log_fakes(monkeypatch)
    change_log.ensure(Cl())
    assert made == ["owner"]
    change_log.ensure(Cl())
    assert made == ["owner"]                # once per process
    change_log._ENSURED.clear()


def test_the_change_log_falls_back_to_the_application_when_the_owner_cannot(monkeypatch, capsys):
    monkeypatch.setenv("EAX_CHANGELOG_DB_URL", "")
    monkeypatch.setenv("EAX_DB_MIGRATOR_PASSWORD", "x")
    change_log, made, Cl = _change_log_fakes(monkeypatch, owner_fails="permission denied for database eaexplorer")
    cl = Cl()
    change_log.ensure(cl)
    assert made == [cl] and "not made as the owner: permission denied" in capsys.readouterr().out
    change_log._ENSURED.clear()


def test_a_change_log_in_its_own_database_is_made_there(monkeypatch):
    monkeypatch.setenv("EAX_CHANGELOG_DB_URL", "postgresql://x:y@elsewhere/cl")
    monkeypatch.setenv("EAX_DB_MIGRATOR_PASSWORD", "x")
    change_log, made, Cl = _change_log_fakes(monkeypatch)
    cl = Cl()
    change_log.ensure(cl)
    assert made == [cl] and change_log.in_repository_database() is False
    change_log._ENSURED.clear()


def test_the_start_makes_the_change_log_as_the_owner(monkeypatch, capsys):
    line = next(ln for ln in _read(API / "entrypoint.sh").splitlines() if "alembic upgrade head" in ln)
    steps = [x.strip() for x in line.split('sh -c "', 1)[1].rstrip('"').split("&&")]
    assert steps.index("python -m eax.db_owner changelog") > steps.index("alembic upgrade head")
    from eax import db_owner
    monkeypatch.setenv("EAX_CHANGELOG_DB_URL", "")
    monkeypatch.setenv("EAX_DB_MIGRATOR_PASSWORD", "x")
    _change_log_fakes(monkeypatch)
    assert db_owner.main(["changelog"]) == 0 and "owned by the installer's login" in capsys.readouterr().out
    _change_log_fakes(monkeypatch, owner_fails="no")
    assert db_owner.main(["changelog"]) == 0 and "not made as the owner" in capsys.readouterr().out


def test_the_job_queue_is_made_by_the_owner():
    s = _read(EAX / "jobs_schema.py")
    assert "db_owner.split()" in s and "settings.migrator_conninfo" in s and "search_path=jobs,public" in s


def test_the_migration_puts_in_the_application_login_checked():
    import importlib.util
    spec = importlib.util.spec_from_file_location("m0156", API / "migrations" / "versions" / "0156_r19_9_database_owner.py")
    try:
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
    except ModuleNotFoundError:
        pytest.skip("alembic is not installed here")
    s = m.sql()
    assert "__APP_LOGIN__" not in s and "current_user::text = 'eax_app'" in s
    assert m.revision == "0156_r19_9_database_owner" and m.down_revision == "0155_release_19_6_0"


def test_the_migration_keeps_updates_refused():
    s = _read(API / "migrations" / "sql" / "0156_r19_9_database_owner.sql")
    assert "IF TG_OP = 'DELETE' AND current_setting('eax.history_forget', true) = 'on' THEN" in s
    assert "' refused';" in s and "__APP_LOGIN__" in s


def test_the_check_leaves_out_a_sessions_temporary_tables():
    s = _read(EAX / "testing" / "db_checks.py")
    assert "c.relpersistence <> 't'" in s


# ---------------------------------------------------------------- the self-test tries each login for real
class _Engine:
    """A fake engine whose statements are answered by answer(sql): '' runs, else raises with that message."""

    def __init__(self, answer):
        self.answer, self.ran, self.rolled_back = answer, [], 0

    def connect(self):
        eng = self

        class Tx:
            def rollback(self):
                eng.rolled_back += 1

        class Conn:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def begin(self):
                return Tx()

            def execute(self, stmt, params=None):
                s = str(stmt)
                eng.ran.append(s)
                said = eng.answer(s)
                if said:
                    raise RuntimeError(said)
        return Conn()


def _refused(sql: str) -> str:
    if sql.startswith("SET LOCAL"):
        return ""
    return "permission denied for schema core" if sql.startswith("CREATE") else "must be owner of table models"


def test_the_self_test_passes_when_the_application_is_refused_and_the_owner_is_not():
    from eax.testing import db_checks as D
    app, owner = _Engine(_refused), _Engine(lambda s: "")
    outcome, detail = D.logins_tried(app, owner, split=True)
    assert outcome == "passed" and f"refused all {len(D.APP_TRIES)}" in detail
    assert app.rolled_back == len(D.APP_TRIES) and owner.rolled_back == 1        # every try rolled back
    assert any("ALTER TABLE core.models" in s for s in app.ran) and any("ALTER TABLE core.eax_probe_d1274" in s for s in owner.ran)
    assert "SET LOCAL lock_timeout = '3s'" in app.ran


def test_the_self_test_fails_when_the_application_may_alter_a_table():
    from eax.testing import db_checks as D
    outcome, detail = D.logins_tried(_Engine(lambda s: ""), _Engine(lambda s: ""), split=True)
    assert outcome == "failed" and "may change a table (ALTER TABLE)" in detail and "rolled back" in detail


def test_the_self_test_fails_when_the_owner_cannot_alter_its_own_table():
    from eax.testing import db_checks as D
    outcome, detail = D.logins_tried(_Engine(_refused), _Engine(lambda s: "" if s.startswith("SET") else "permission denied for schema core"),
                                     split=True)
    assert outcome == "failed" and "the owner (the installer's login) could not" in detail


def test_the_self_test_fails_before_the_hand_over_and_warns_on_another_answer():
    from eax.testing import db_checks as D
    assert D.logins_tried(_Engine(_refused), _Engine(lambda s: ""), split=False)[0] == "failed"
    odd = _Engine(lambda s: "" if s.startswith("SET") else "canceling statement due to lock timeout")
    outcome, detail = D.logins_tried(odd, _Engine(lambda s: ""), split=True)
    assert outcome == "warning" and "lock timeout" in detail


def test_the_self_test_is_in_the_database_checks():
    s = _read(EAX / "testing" / "db_checks.py")
    assert "the application's login is refused changing tables and the owner is not (tried)\", logins_tried" in s


# ---------------------------------------------------------------- a real database
def _check_sql() -> str:
    s = _read(EAX / "testing" / "db_checks.py")
    i = s.index("the application's login cannot drop or change tables")
    return re.search(r'"""(.*?)"""', s[i:], re.S).group(1)


BEFORE = """
CREATE SCHEMA core; CREATE SCHEMA history; CREATE SCHEMA rpt; CREATE SCHEMA jobs; CREATE SCHEMA proj; CREATE SCHEMA tests;
CREATE SCHEMA operations; CREATE SCHEMA files; CREATE SCHEMA farm; CREATE SCHEMA library_models;
CREATE TABLE public.alembic_version (version_num text PRIMARY KEY);
INSERT INTO public.alembic_version VALUES ('0155_release_19_6_0');
CREATE TABLE core.models (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, name text NOT NULL, kind_code text NOT NULL DEFAULT 'model');
CREATE FUNCTION core.sees_every_model() RETURNS boolean LANGUAGE sql STABLE AS $$ SELECT false $$;
CREATE FUNCTION core.readable_models() RETURNS bigint[] LANGUAGE sql STABLE AS $$ SELECT ARRAY[]::bigint[] $$;
CREATE FUNCTION core.may_read_model(p_model bigint) RETURNS boolean LANGUAGE sql STABLE AS $$
    SELECT (current_setting('eax.rls_bypass', true) = 'on'
            AND current_user::regrole = (SELECT relowner::regrole FROM pg_class WHERE oid = 'core.models'::regclass))
        OR core.sees_every_model() OR p_model = ANY (core.readable_models())
$$;
ALTER TABLE core.models ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.models FORCE ROW LEVEL SECURITY;
CREATE POLICY read_by_model ON core.models FOR SELECT USING (kind_code IN ('template', 'reference') OR core.may_read_model(id));
CREATE POLICY write_models ON core.models FOR INSERT WITH CHECK (true);
INSERT INTO core.models (name) VALUES ('Protea'), ('Other');
CREATE TABLE history.row_versions (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, model_id bigint, note text);
CREATE FUNCTION history.refuse_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION USING MESSAGE = 'history.row_versions is append-only: ' || TG_OP || ' refused'; END; $$;
CREATE TRIGGER row_versions_no_change BEFORE UPDATE OR DELETE ON history.row_versions FOR EACH ROW EXECUTE FUNCTION history.refuse_change();
INSERT INTO history.row_versions (model_id, note) VALUES (1, 'a'), (1, 'b'), (2, 'c');
GRANT USAGE ON SCHEMA rpt TO eax_report;
ALTER DEFAULT PRIVILEGES IN SCHEMA rpt GRANT SELECT ON TABLES TO eax_report;
CREATE VIEW rpt.models_v AS SELECT id, name FROM core.models;
CREATE FUNCTION rpt.f_models() RETURNS SETOF text LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = pg_catalog, core AS $$
BEGIN PERFORM set_config('eax.rls_bypass', 'on', true); RETURN QUERY SELECT name FROM core.models ORDER BY id; END; $$;
CREATE TABLE jobs.procrastinate_jobs (id bigserial PRIMARY KEY, task text);
"""


@pytest.mark.skipif(not (PG / "initdb").exists() or os.geteuid() != 0 or not shutil.which("psql"),
                    reason="needs PostgreSQL 16's binaries and root (to run them as postgres)")
def test_a_real_database_made_before_19_9_is_handed_over_and_the_application_only_changes_rows():
    from eax import db_owner
    tmp = Path(tempfile.mkdtemp(prefix="eax-d1274-", dir="/tmp"))
    os.chmod(tmp, 0o755)
    subprocess.run(["chown", "-R", "postgres", str(tmp)], check=True)
    port = "55474"
    su = lambda cmd: subprocess.run(["su", "postgres", "-c", cmd], capture_output=True, text=True)  # noqa: E731
    su(f"{PG}/initdb -D {tmp}/data -U postgres -A trust")
    su(f'{PG}/pg_ctl -D {tmp}/data -l {tmp}/log -o "-p {port} -k {tmp} -c listen_addresses=" -w start')

    def psql(sql: str, user: str = "postgres", db: str = "eaexplorer") -> subprocess.CompletedProcess:
        return subprocess.run(["psql", "-h", str(tmp), "-p", port, "-U", user, "-d", db, "-v", "ON_ERROR_STOP=1", "-qAtX"],
                              input=sql, capture_output=True, text=True)

    def ok(sql: str, user: str = "postgres", db: str = "eaexplorer") -> str:
        r = psql(sql, user, db)
        assert r.returncode == 0, (user, sql, r.stderr)
        return r.stdout.strip()

    def refused(sql: str, user: str = "eax_app") -> str:
        r = psql(sql, user)
        assert r.returncode != 0, (user, sql, r.stdout)
        return r.stderr

    try:
        # as 01-databases.sh makes it, and as every release before 19.9 left it: eax_app owns everything
        ok("CREATE ROLE eax_app LOGIN; CREATE ROLE eax_report LOGIN; CREATE ROLE eax_migrator LOGIN;"
           "CREATE DATABASE eaexplorer OWNER eax_app; CREATE DATABASE eaxtests OWNER eax_app;"
           "REVOKE ALL ON DATABASE eaexplorer FROM PUBLIC; GRANT CONNECT ON DATABASE eaexplorer TO eax_report, eax_migrator;",
           db="postgres")
        ok(BEFORE, "eax_app")
        check = _check_sql()
        assert "may create in schema core" in ok(check)                         # what the full test found

        ok(db_owner.settle_sql("eax_migrator", "eax_app"))                     # python -m eax.db_owner settle
        migration = _read(API / "migrations" / "sql" / "0156_r19_9_database_owner.sql").replace("__APP_LOGIN__", "eax_app")
        ok(migration, "eax_migrator")                                         # the migrations, now as the owner
        ok(db_owner.settle_sql("eax_migrator", "eax_app"))                     # and again after them: no change, no error

        assert ok(check) == ""                                                 # the check passes
        assert ok("SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = 'eaexplorer'") == "eax_migrator"
        assert ok("SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = 'eaxtests'", db="postgres") == "eax_app"

        # the application still does its work: rows, sequences, its own bypass, temporary tables, the version
        ok("INSERT INTO core.models (name) VALUES ('Third'); INSERT INTO history.row_versions (model_id, note) VALUES (3, 'd');"
           "INSERT INTO jobs.procrastinate_jobs (task) VALUES ('t'); UPDATE jobs.procrastinate_jobs SET task = 'u';"
           "DELETE FROM jobs.procrastinate_jobs; CREATE TEMP TABLE mine (x int); INSERT INTO mine VALUES (1);", "eax_app")
        assert ok("SELECT count(*) FROM core.models", "eax_app") == "0"          # row security still applies
        assert ok("SELECT set_config('eax.rls_bypass', 'on', false); SELECT count(*) FROM core.models", "eax_app").endswith("3")
        assert ok("SELECT version_num FROM public.alembic_version", "eax_app") == "0155_release_19_6_0"
        # the reports: their functions run as the owner and see everything; the bypass is nothing to the login itself
        assert ok("SELECT string_agg(n, ',') FROM rpt.f_models() n", "eax_report") == "Protea,Other,Third"
        refused("SELECT set_config('eax.rls_bypass', 'on', false); SELECT count(*) FROM core.models", "eax_report")

        # what SQL a person got into a query can no longer do
        for sql in ("CREATE TABLE core.x (y int)", "CREATE SCHEMA mine", "DROP TABLE core.models", "ALTER TABLE core.models ADD COLUMN z int",
                    "ALTER TABLE history.row_versions DISABLE TRIGGER row_versions_no_change", "TRUNCATE history.row_versions",
                    "DROP FUNCTION history.refuse_change() CASCADE", "CREATE TABLE public.x (y int)", "ALTER TABLE core.models NO FORCE ROW LEVEL SECURITY"):
            refused(sql)
        # what the self-test tries (eax/testing/db_checks.py logins_tried): each refused for its rights; the owner's run
        from eax.testing import db_checks as D
        for _what, sql in D.APP_TRIES:
            said = refused(f"BEGIN; SET LOCAL lock_timeout = '3s'; {sql}; ROLLBACK;").lower()
            assert any(r in said for r in D.REFUSED), (sql, said)
        ok("BEGIN; " + "; ".join(D.OWNER_TRIES) + "; ROLLBACK;", "eax_migrator")
        # the history: a DELETE only in a transaction that asked; an UPDATE never
        assert "append-only: DELETE refused" in refused("DELETE FROM history.row_versions WHERE model_id = 1")
        assert ok("BEGIN; SELECT set_config('eax.history_forget', 'on', true); DELETE FROM history.row_versions WHERE model_id = 1;"
                  "COMMIT; SELECT count(*) FROM history.row_versions", "eax_app").endswith("2")
        assert "append-only: UPDATE refused" in refused(
            "BEGIN; SELECT set_config('eax.history_forget', 'on', true); UPDATE history.row_versions SET note = 'x'; COMMIT;")
        assert "append-only: DELETE refused" in refused("DELETE FROM history.row_versions")      # the flag went with its transaction
        assert ok("SELECT tgenabled FROM pg_trigger WHERE tgname = 'row_versions_no_change'") == "O"

        # what the owner makes from now on is open to the application, and rpt to the reports, the same way
        ok("CREATE TABLE core.later (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, v text); CREATE SCHEMA newer;"
           "CREATE TABLE newer.t (v text); CREATE TABLE rpt.later_report (v text);", "eax_migrator")
        ok("INSERT INTO core.later (v) VALUES ('a'); INSERT INTO newer.t VALUES ('b'); SELECT * FROM rpt.later_report", "eax_app")
        ok("SELECT * FROM rpt.later_report", "eax_report")
        assert ok(check) == ""
    finally:
        su(f"{PG}/pg_ctl -D {tmp}/data -m immediate stop")
        shutil.rmtree(tmp, ignore_errors=True)
