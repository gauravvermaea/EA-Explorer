"""D1027: what run 7 (30 Nov 2026) and the dev check of 16:01 showed, fixed: the purge of an earlier run's models failed
on a parent link it could not see; Reports' clean-up waited 15 minutes on a busy page; the help catalogue missed the sync
demo's page, five fields and five buttons; the memory watch failed where there is no work folder."""
import importlib.util
import json
from pathlib import Path

from eax.testing import fixtures, reports_check

ROOT = Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------- the purge reads every model as a Super Admin
class _Res:
    def __init__(self, rows=None, scalar=None, rowcount=0):
        self.rows, self._scalar, self.rowcount = rows or [], scalar, rowcount

    def mappings(self):
        return self

    def all(self):
        return self.rows

    def first(self):
        return self.rows[0] if self.rows else None

    def scalar(self):
        return self._scalar


class _Conn:
    def __init__(self):
        self.sql: list[str] = []

    def execute(self, stmt, params=None):
        q = " ".join(str(getattr(stmt, "text", stmt)).split())
        self.sql.append(q)
        if "tgenabled" in q:
            return _Res(scalar="O")
        return _Res()

    def begin_nested(self):
        return type("SP", (), {"commit": lambda self: None, "rollback": lambda self: None})()


def test_the_last_links_to_the_models_are_taken_away_before_they_go(monkeypatch):
    from eax import personal
    monkeypatch.setattr(fixtures, "text", lambda q: q)          # the SQL as written, read back by the fake
    monkeypatch.setattr(fixtures, "_plan", lambda conn: [])
    monkeypatch.setattr(personal, "forget_models", lambda conn, ids: None)
    c = _Conn()
    fixtures._purge_models(c, [70, 69], "svc-self-test-x")
    links = next(i for i, q in enumerate(c.sql) if "WHERE (parent_model_id = ANY(:ids) OR source_model_id = ANY(:ids)) AND id <> ALL(:ids)" in q)
    delete = next(i for i, q in enumerate(c.sql) if q.startswith("DELETE FROM core.models"))
    assert links < delete


def test_the_purge_sets_super_admin_before_it_looks_for_the_models():
    src = (ROOT / "services/api/eax/testing/fixtures.py").read_text(encoding="utf-8")
    part = src[src.index('model_rows = [x for x in rows if x["kind"] == "model"]'):]
    assert part.index("set_config('eax.user_roles', 'super-admin', true)") < part.index("found = conn.execute")
    assert part.index("found = conn.execute") < part.index("_children_of_ours(conn, ok, sid")


# ---------------------------------------------------------------- Reports' test users removed from a quiet page
class _Page:
    def __init__(self, log, fail=False):
        self.log, self.fail = log, fail

    def goto(self, url, **kw):
        self.log.append(("goto", url))
        if self.fail:
            raise RuntimeError("Page.goto: Timeout 60000ms exceeded")


class _Admin:
    base = "https://reports.example"

    def __init__(self, fail=False):
        self.log: list = []
        self.page = _Page(self.log, fail)

    def _fresh_page(self):
        self.log.append(("fresh",))

    def api(self, path):
        self.log.append(("api", path))
        if "csrf" in path:
            return 200, {"result": "tok"}
        return 200, {"result": [{"id": 7}]}

    def call(self, method, path, headers=None):
        self.log.append((method, path, headers.get("X-CSRFToken")))
        return 200, ""


def test_the_superset_users_are_removed_from_a_fresh_page():
    a = _Admin()
    said: list = []
    reports_check._remove_superset_users(a, ["svc-self-test-x-viewer"], said.append)
    assert a.log[0] == ("fresh",) and a.log[1] == ("goto", "https://reports.example/api/v1/security/csrf_token/")
    assert ("DELETE", "/api/v1/security/users/7", "tok") in a.log and said == []


def test_a_page_that_does_not_open_is_said_and_the_run_goes_on():
    a = _Admin(fail=True)
    said: list = []
    reports_check._remove_superset_users(a, ["u"], said.append)
    assert not any(x[0] == "DELETE" for x in a.log)
    assert said and "were not deleted" in said[0] and "Timeout" in said[0]


def test_nothing_to_remove_without_the_admins_session():
    said: list = []
    reports_check._remove_superset_users(None, ["u"], said.append)
    assert said == []


def test_the_other_peoples_browsers_close_before_the_users_go():
    src = (ROOT / "services/api/eax/testing/reports_check.py").read_text(encoding="utf-8")
    i = src.index("                    if s is not admin:")
    assert i < src.index("                _remove_superset_users(admin, [secret[w][0]")


# ---------------------------------------------------------------- the help catalogue
def test_every_part_of_the_screens_has_help_now():
    spec = importlib.util.spec_from_file_location("hi", ROOT / "tools/help_inventory.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert all(not v for v in m.missing().values()), m.missing()


def test_the_sync_demo_page_and_the_new_fields_have_their_own_words():
    cat = json.loads((ROOT / "services/web/src/help/catalogue.json").read_text(encoding="utf-8"))
    for k in ("step:Before you start", "step:eax sync-demo clean", "field:Commit", "field:Notes on *", "field:Result of *",
              "button:Close the message", "button:Tick those shown", "button:Download the steps (Excel)"):
        assert k in cat, k
    assert "Super Admin" in cat["field:Commit"]


def test_a_comment_is_not_taken_for_a_field():
    src = (ROOT / "services/web/src/ModelOps.jsx").read_text(encoding="utf-8")
    assert "any <label> with its words" not in src and "any label element with its words" in src


# ---------------------------------------------------------------- the memory watch without a work folder
def _footprint():
    spec = importlib.util.spec_from_file_location("fp_d1027", ROOT / "services/ops/footprint.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_memory_table_still_reaches_the_runs_folder_without_a_work_folder(tmp_path, monkeypatch):
    fp = _footprint()
    blocked = tmp_path / "file"
    blocked.write_text("not a folder")
    monkeypatch.setattr(fp, "WORK", blocked)                   # mkdir under a file fails, as /eax-work did
    monkeypatch.setattr(fp, "memory_markdown", lambda m: "# memory")
    run = tmp_path / "run"
    run.mkdir()
    fp.save_memory({"containers": []}, run)
    assert (run / "memory.md").read_text() == "# memory" and json.loads((run / "memory.json").read_text()) == {"containers": []}


def test_the_memory_table_is_kept_in_the_work_folder_when_there_is_one(tmp_path, monkeypatch):
    fp = _footprint()
    monkeypatch.setattr(fp, "WORK", tmp_path)
    monkeypatch.setattr(fp, "memory_markdown", lambda m: "# memory")
    fp.save_memory({"containers": []})
    assert (tmp_path / "footprint" / "latest-memory.md").read_text() == "# memory"


# ---------------------------------------------------------------- a value of the wrong kind in the address is refused
def _client(monkeypatch):
    import pytest
    pytest.importorskip("flask_smorest")
    from eax import auth
    from eax.app import create_app
    user = auth.User(username="t", roles=["super-admin"])
    monkeypatch.setattr(auth, "current_user", lambda: user)
    return create_app(testing=True).test_client()


def test_tasks_refuse_a_yes_or_no_that_is_neither(monkeypatch):
    r = _client(monkeypatch).get("/api/v1/tasks?active=not-yes-or-no")
    assert r.status_code == 422 and 'active (in the address) is true or false, not "not-yes-or-no"' in r.get_json()["message"]


def test_tasks_refuse_a_limit_that_is_not_a_number(monkeypatch):
    r = _client(monkeypatch).get("/api/v1/tasks?history=true&limit=abc")
    assert r.status_code == 422 and "limit (in the address) is a whole number" in r.get_json()["message"]


def test_the_change_log_refuses_a_limit_that_is_not_a_number(monkeypatch):
    c = _client(monkeypatch)
    r = c.get("/api/v1/change-log?limit=not-a-number")
    assert r.status_code == 422 and 'limit (in the address) is a whole number, not "not-a-number"' in r.get_json()["message"]
    assert c.get("/api/v1/change-log?offset=-1").status_code == 422


class _Refused(Exception):
    pass


def _ask(monkeypatch, module, args: dict):
    import types
    monkeypatch.setattr(module, "request", types.SimpleNamespace(args=args))

    def abort(status, message=""):
        raise _Refused(status, message)
    monkeypatch.setattr(module, "abort", abort)


def test_good_values_pass_and_bad_ones_are_refused_with_their_name(monkeypatch):
    import pytest

    from eax.api import change_log, tasks
    _ask(monkeypatch, tasks, {"active": "true", "history": "0", "limit": "20", "offset": "0", "yes": "Yes"})
    assert tasks._yes_no("active") is True and tasks._yes_no("history") is False and tasks._yes_no("missing") is False
    assert tasks._yes_no("yes") is True
    assert tasks._whole("limit") == 20 and tasks._whole("offset") == 0 and tasks._whole("missing") is None
    _ask(monkeypatch, tasks, {"active": "not-yes-or-no", "limit": "abc", "offset": "-3"})
    for name, f in (("active", tasks._yes_no), ("limit", tasks._whole), ("offset", tasks._whole)):
        with pytest.raises(_Refused) as e:
            f(name)
        assert e.value.args[0] == 422 and name in e.value.args[1]
    _ask(monkeypatch, change_log, {"limit": "not-a-number", "offset": "5"})
    assert change_log._whole("offset") == 5
    with pytest.raises(_Refused) as e:
        change_log._whole("limit")
    assert e.value.args == (422, 'Check the address: limit (in the address) is a whole number, not "not-a-number".')
