"""Release 19.9, the security fixes (D1264; owner, 19 Dec 2026, 08:12: "SQL we will fix as you proposed / Own code checks we
will fix / API we will fix / Web front we will fix / Gitleak we will fix / Flawed packes from base images we will not fix";
"for each item where possible add a new test case to ensure the fix works"; 20 Dec 2026, 07:31: "can we check them for sql
injection"; 22 Dec 2026, 11:56: "Ensure they have positive negetive, api and other kinds of tests").

What can be abused here, each tested below: a value a person sends reaching a query's text (the static check, the payloads
on the report designer's SQL, and the live injection check's judging); a slow or never-answering address (a default
timeout); XML with entities read by the test runner (defusedxml); a weak hash taken for security (marked not for security);
the front door's missing browser headers (now sent); the application's login able to drop tables (a database check)."""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
sys.path.insert(0, str(API))

from eax import report_designer as rd  # noqa: E402
from eax.metamodel_edit import EditError  # noqa: E402
from eax.testing import injection, sql_review  # noqa: E402

PAYLOADS = ["'", "' OR '1'='1", "x' --", "x'; DROP TABLE core.models; --", "\\", "%_%", "' || pg_sleep(6) || '",
            "1; SELECT pg_sleep(6); --", "Ō'Brien \u202e", "a" * 900]


# ---------------------------------------------------------------- 1. every query built from code is reviewed
def test_every_query_built_from_code_is_reviewed_with_why_it_is_safe():
    assert sql_review.problems() == []
    rev = json.loads(sql_review.REVIEWED.read_text(encoding="utf-8"))["reviewed"]
    assert len(rev) >= 100 and all(len(r["why"]) >= 15 for r in rev)
    assert len({r["key"] for r in rev}) == len(rev)


def test_a_new_query_with_a_value_in_its_text_fails_the_check(tmp_path):
    """Negative: code that puts a person's value into a query's text is found and named, with what to do."""
    (tmp_path / "bad.py").write_text('''from sqlalchemy import text
def find(conn, name):
    return conn.execute(text(f"SELECT * FROM core.models WHERE name = '{name}'"))
def ok(conn, name):
    return conn.execute(text("SELECT * FROM core.models WHERE name = :n"), {"n": name})
''', encoding="utf-8")
    rev = tmp_path / "reviewed.json"
    rev.write_text(json.dumps({"reviewed": []}), encoding="utf-8")
    got = sql_review.problems(tmp_path, rev)
    assert len(got) == 1 and "bad.py:3 (find) puts name into a query's text" in got[0] and ":parameter" in got[0]
    # reviewing it with no reason, or one that is gone from the code, or a request's own data: each named
    rev.write_text(json.dumps({"reviewed": [{"key": "bad.py::find::name", "why": "ok"},
                                            {"key": "gone.py::f::x", "why": "a constant table name of the module"},
                                            {"key": "bad.py::g::request.args['q']", "why": "a constant table name of the module"}]}),
                   encoding="utf-8")
    got = " | ".join(sql_review.problems(tmp_path, rev))
    assert "reviewed with no reason: bad.py::find::name" in got
    assert "no longer in the code" in got and "a request's own data in a query's text" in got


def test_the_scanner_sees_each_way_a_query_is_built(tmp_path):
    (tmp_path / "m.py").write_text('''from sqlalchemy import text
def a(conn, t):
    conn.execute(text("SELECT * FROM " + t))
def b(conn, t):
    conn.execute(text("SELECT * FROM {}".format(t)))
def c(conn, t):
    conn.exec_driver_sql(f"DELETE FROM {t}")
def d(conn):
    conn.execute(text("SELECT 1 FROM x WHERE a = :a"), {"a": 1})
''', encoding="utf-8")
    found = sql_review.found(tmp_path)
    assert {v["function"] for v in found.values()} == {"a", "b", "c"}


# ---------------------------------------------------------------- 2. the report designer's SQL (kept as text, checked)
def _outside_literals(sql: str) -> str:
    return re.sub(r"'(?:[^']|'')*'", "''", sql)


@pytest.mark.parametrize("payload", PAYLOADS[:-1])
def test_a_filters_words_stay_inside_one_string_whatever_they_hold(payload):
    """Positive: every payload is kept as words: outside the one string literal nothing of it is left."""
    for op in ("equals", "not-equals", "contains"):
        sql = rd._condition('"name"', "text", op, payload)
        rest = _outside_literals(sql)
        assert "DROP" not in rest and "pg_sleep" not in rest and "OR '1'" not in rest and "--" not in rest, (op, sql)
        assert sql.count("'") % 2 == 0


def test_numbers_and_dates_are_checked_as_their_kind():
    assert rd._literal("1,200.50", "numeric") == "1200.50" and rd._literal("2026-12-22", "date") == "DATE '2026-12-22'"
    for v, t in [("1 OR 1=1", "numeric"), ("NaN", "numeric"), ("Infinity", "bigint"), ("-inf", "integer"), ("1; DROP", "integer"),
                 ("2026-13-45", "date"), ("2026-02-30", "date"), ("2026-12-22' OR '1'='1", "date"), ("yesterday", "date")]:
        with pytest.raises(EditError, match="not a number|not a date"):
            rd._literal(v, t)
    with pytest.raises(EditError, match="NUL"):
        rd._q("a\x00b")
    with pytest.raises(EditError, match="at most 1000"):
        rd._q("a" * 1001)
    with pytest.raises(EditError, match="compare numbers and dates"):
        rd._condition('"x"', "text", "more-than", "1")


# ---------------------------------------------------------------- 3. values go in as parameters (a capturing connection)
class Capture:
    """A connection that keeps every statement and its parameters."""
    def __init__(self):
        self.calls = []

    def execute(self, stmt, params=None):
        self.calls.append((str(stmt), dict(params or {})))
        return SimpleNamespace(rowcount=0, scalars=lambda: [], mappings=lambda: SimpleNamespace(all=lambda: []))


@pytest.mark.parametrize("payload", PAYLOADS)
def test_values_reach_the_database_as_parameters_never_as_text(payload):
    from eax import surveys, tasks
    c = Capture()
    tasks.delete_history(c, SimpleNamespace(username=payload), [payload, "x"])
    surveys._recipient_ids(c, {"guid": payload}, payload)
    for sql, params in c.calls:
        held = [v for v in params.values() if v == payload or v == payload.lower() or (isinstance(v, list) and payload in v)]
        assert (len(payload) < 3 or payload not in sql) and held, (sql, params)


def test_a_period_that_is_not_one_is_refused_before_any_sql():
    from eax import resources
    with pytest.raises(Exception, match="A period"):
        resources.delete(Capture(), "2026-01-01' OR '1'='1", None)


# ---------------------------------------------------------------- 4. the live injection check (its judging)
def _spec():
    return {"paths": {"/api/v1/models/{model_id}/entities": {"get": {"parameters": [
        {"name": "q", "in": "query", "schema": {"type": "string"}}, {"name": "limit", "in": "query", "schema": {"type": "integer"}}]}},
        "/api/v1/admin/settings": {"get": {"parameters": [{"name": "q", "in": "query"}]}},
        "/api/v1/slow": {"get": {"parameters": [{"name": "q", "in": "query"}]}}}}


def _fill(path, ids):
    return path.replace("{model_id}", ids.get("model", "")) if "{" in path else path


def test_a_clean_api_passes_and_admin_paths_are_never_tried():
    seen, got = [], []
    def get(base, path, token):
        seen.append(path)
        return (400, '{"message": "\'' + path[-20:] + '\' is not a number"}', 0.05) if "limit=" in path else (200, "[]", 0.05)
    out = injection.run("https://x", _spec(), "tok", {"model": "m1"}, _fill, lambda *a: got.append(a), get=get)
    assert got[0][0] == "attack: SQL injection" and got[0][1] == "passed", got
    assert out["parameters"] == 3 and out["found"] == 0           # q and limit, and the slow path's q; not the admin path
    assert not any("/admin/" in p for p in seen) and any("%27+OR+%271%27%3D%271" in p for p in seen)


def test_a_server_error_a_database_error_or_a_sleep_that_ran_fails_it():
    got = []
    def get(base, path, token):
        if "pg_sleep" in path and "entities" in path:
            return 200, "[]", 6.4
        if "%27" in path and "limit" in path:
            return 500, "Internal Server Error", 0.1
        if "%5C" in path:
            return 400, 'psycopg.errors.SyntaxError: syntax error at or near "\\"', 0.1
        return 200, "[]", 0.1
    out = injection.run("https://x", _spec(), "tok", {"model": "m1"}, _fill, lambda *a: got.append(a), get=get)
    assert got[0][1] == "failed" and out["found"] >= 3
    words = got[0][2]
    assert "a server error (500)" in words and "a database error in the answer" in words and "may have slept" in words


def test_a_path_slow_on_its_own_is_not_judged_by_time_and_the_limit_is_kept(monkeypatch):
    got = []
    def get(base, path, token):
        return 200, "[]", 6.0 if "/slow" in path else 0.05
    out = injection.run("https://x", _spec(), "tok", {"model": "m1"}, _fill, lambda *a: got.append(a), get=get)
    assert got[0][1] == "passed" and out["found"] == 0
    monkeypatch.setattr(injection, "MAX_CALLS", 5)
    out = injection.run("https://x", _spec(), "tok", {"model": "m1"}, _fill, lambda *a: got.append(a), get=get)
    assert out["cut"] and out["calls"] <= 6 and "stopped at the limit" in got[-1][2]


def test_the_full_test_runs_it_in_the_attack_suite():
    run = (API / "eax" / "testing" / "run.py").read_text(encoding="utf-8")
    assert "injection.run(API, spec, token, ids, api_matrix.fill, rec)" in run


# ---------------------------------------------------------------- 5. the code's own checks (bandit's kinds)
def _py(*roots):
    for root in roots:
        for p in (REPO / root).rglob("*.py"):
            if "__pycache__" not in p.parts and "tests" not in p.parts:
                yield p, ast.parse(p.read_text(encoding="utf-8"))


def test_no_shell_no_swallowed_exception_and_no_weak_hash_taken_for_security():
    shell, swallowed, weak = [], [], []
    for p, tree in _py("services/api/eax", "services/ops", "eaxcli", "services/library"):
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                f = ast.unparse(n.func)
                kw = {k.arg: ast.unparse(k.value) for k in n.keywords}
                if f.startswith("subprocess.") and kw.get("shell") == "True":
                    shell.append(f"{p}:{n.lineno}")
                if f in ("hashlib.md5", "hashlib.sha1") and kw.get("usedforsecurity") != "False":
                    weak.append(f"{p}:{n.lineno}")
            if isinstance(n, ast.ExceptHandler) and len(n.body) == 1 and isinstance(n.body[0], ast.Pass) \
                    and (n.type is None or ast.unparse(n.type) in ("Exception", "BaseException")):
                swallowed.append(f"{p}:{n.lineno}")
    assert shell == [] and weak == [] and swallowed == [], (shell, weak, swallowed)


def test_an_address_opened_without_its_own_timeout_waits_at_most_a_minute(monkeypatch):
    from eax import httpopen
    seen = {}
    monkeypatch.setattr(httpopen.urllib.request, "urlopen", lambda req, *a, **k: seen.update(k) or "ok")
    assert httpopen.urlopen("https://example.org") == "ok" and seen["timeout"] == httpopen.DEFAULT_TIMEOUT == 60
    httpopen.urlopen("https://example.org", timeout=5)
    assert seen["timeout"] == 5
    with pytest.raises(Exception, match="only http and https"):
        httpopen.urlopen("file:///etc/passwd")


def test_xml_the_test_runner_reads_has_no_entities():
    for m in ("content_checks.py", "odata_check.py"):
        src = (API / "eax" / "testing" / m).read_text(encoding="utf-8")
        assert "from defusedxml import ElementTree as ET" in src and "import xml.etree.ElementTree" not in src
    from defusedxml import DefusedXmlException
    from defusedxml import ElementTree as ET
    with pytest.raises(DefusedXmlException):
        ET.fromstring(b'<!DOCTYPE x [<!ENTITY a "aaaa">]><x>&a;</x>')


def test_the_accepted_low_findings_each_say_why():
    acc = {a["id"]: a for a in json.loads((API / "eax" / "testing" / "security_accepted.json").read_text(encoding="utf-8"))["accepted"]}
    for k in ("bandit:B404", "bandit:B603", "bandit:B607"):
        assert len(acc[k]["reason"]) > 40 and "D1264" in acc[k]["by"]
    assert "sql_reviewed.json" in acc["bandit:B608"]["reason"]


# ---------------------------------------------------------------- 6. the front door and the database
def test_the_front_door_sends_the_browser_headers_zap_asked_for():
    conf = (REPO / "deploy" / "proxy" / "templates" / "default.conf.template").read_text(encoding="utf-8")
    n = conf.count("add_header Referrer-Policy strict-origin-when-cross-origin always;")
    assert n >= 3
    assert conf.count('add_header Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=()') == n
    assert conf.count("add_header Cross-Origin-Opener-Policy same-origin-allow-popups always;") == n
    assert conf.count("add_header Cross-Origin-Resource-Policy same-site always;") == n
    assert "server_tokens off;" in conf
    from eax.testing import security
    names = {h for h, _v, _s in security.HEADERS}
    assert {"permissions-policy", "cross-origin-opener-policy", "cross-origin-resource-policy"} <= names


def test_the_database_check_proves_the_application_cannot_drop_tables():
    from eax.testing import db_checks
    src = (API / "eax" / "testing" / "db_checks.py").read_text(encoding="utf-8")
    assert "the application's login cannot drop or change tables" in src
    assert "rolsuper OR rolcreaterole OR rolcreatedb" in src and "has_schema_privilege('eax_app', n.oid, 'CREATE')" in src
    assert "c.relowner" in src and db_checks is not None
    for f in sorted((API / "migrations" / "sql").glob("*.sql")):
        s = f.read_text(encoding="utf-8").upper()
        for bad in ("GRANT ALL", "GRANT CREATE", "ALTER ROLE EAX_APP SUPERUSER", "OWNER TO EAX_APP"):
            assert not re.search(bad.replace(" ", r"\s+") + r"[^;]*EAX_APP" if bad.startswith("GRANT") else bad.replace(" ", r"\s+"), s), (f.name, bad)
