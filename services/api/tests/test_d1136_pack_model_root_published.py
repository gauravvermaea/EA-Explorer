"""D1136 (owner, 9 Dec 2026, 07:41: the full test's AS-111 "install the sample pack ... 500: server error"): a pack's
model that cannot go under this installation's root metamodel gets a root of its own, and that new metamodel starts as
a draft. The database publishes a draft only on a request (D134), so it is asked for, then approved; and a failed
scenario step says what the server said."""

from __future__ import annotations

from eax import pack_sources as ps
from eax.testing import api_scenarios as AS


class _Rows:
    def __init__(self, row):
        self.row = row

    def mappings(self):
        return self

    def first(self):
        return self.row

    def scalar(self):
        return 7


class _Conn:
    def __init__(self, row):
        self.row, self.sql = row, []

    def execute(self, stmt, params=None):
        self.sql.append(str(stmt))
        return _Rows(self.row)


def _events(monkeypatch):
    from eax import model_ops as mo
    seen = []
    monkeypatch.setattr(mo, "_publish_event", lambda conn, mid, what, note, actor: seen.append(what))
    return seen


def test_a_draft_is_asked_for_then_approved(monkeypatch):
    seen = _events(monkeypatch)
    conn = _Conn({"is_draft": True, "approval_state": ""})
    ps._publish(conn, {"_id": 7}, "admin", {"name": "Sample", "version": "1.0.0"})
    asked = next(i for i, s in enumerate(conn.sql) if "approval_state = 'requested'" in s)
    published = next(i for i, s in enumerate(conn.sql) if "library_state = 'published'" in s)
    assert asked < published and seen == ["requested", "approved"]


def test_a_model_already_asked_for_or_published_is_only_approved(monkeypatch):
    for row in ({"is_draft": True, "approval_state": "requested"}, {"is_draft": False, "approval_state": ""}):
        seen = _events(monkeypatch)
        conn = _Conn(row)
        ps._publish(conn, {"_id": 7}, "admin", {"name": "Sample", "version": "1.0.0"})
        assert not any("approval_state = 'requested'" in s for s in conn.sql) and seen == ["approved"]


def test_a_failed_step_says_what_the_server_said():
    out, why = AS.check({"ok": {200}}, 500, {"message": "Sample: its model could not be put in the library (x)"}, {})
    assert out == "failed" and why.startswith("500") and "could not be put in the library" in why
    out, why = AS.check({"ok": {200}}, 500, "", {})
    assert out == "failed" and why.startswith("500")
