"""What the full test of 16 Dec 2026 (17:50) found in the complex workflows (D1216; owner, 20:54: "more stuff has failed
please check and fix"): a frozen child was pushed to (a product bug), and seven scenarios read the wrong list or expected
what the product does not do."""

from __future__ import annotations

import inspect

from eax import pushdown
from eax.testing import api_scenarios as a

IDS = {"sid": "abc123", "model": "m-1", "other_model": "m-2", "project": "p-1"}
CAT = {s["id"]: s for s in a.catalogue(IDS)}


def test_a_frozen_child_counts_as_read_only_for_a_push():
    """freeze() sets frozen_at and lock_level, never is_locked (the installer's lock): the push skipped only is_locked."""
    src = inspect.getsource(pushdown.children)
    assert "is_locked OR frozen_at IS NOT NULL AS is_locked" in src


class _Conn:
    def __init__(self, kids):
        self.kids = kids

    def execute(self, *_a, **_k):
        class R:
            def scalar_one(self_inner):
                return 7
        return R()


def test_the_push_says_a_frozen_child_was_skipped(monkeypatch):
    kids = [{"id": 2, "guid": "g2", "name": "Frozen kid", "kind_code": "project", "is_locked": True, "is_archived": False}]
    monkeypatch.setattr(pushdown, "_model", lambda c, m: {"_id": 1, "name": "Parent"})
    monkeypatch.setattr(pushdown, "unpushed", lambda c, m: [{"version": 3, "pushable": True}])
    monkeypatch.setattr(pushdown, "children", lambda c, m: kids)
    applied = []
    monkeypatch.setattr(pushdown, "_apply", lambda *x, **k: applied.append(x) or {"status": "applied"})
    out = pushdown.push(_Conn(kids), "m", "admin", "forced")
    assert out["targets"] == [{"model": "Frozen kid", "status": "skipped"}] and applied == []


def _steps(i):
    return CAT[i]["steps"]


def test_a_childs_copy_is_found_by_its_guid_in_the_entity_list():
    """/entities answers each entity's database row number as id; /entity-list answers its guid, which the content
    routes take ("No entity '12190' in this model")."""
    for i in ("AS-123", "AS-124", "AS-125", "AS-126", "AS-127", "AS-132", "AS-135"):
        finds = [s for s in _steps(i) if s.get("find") and s["method"] == "get" and "entit" in s["path"]]
        assert finds, i
        assert all("/entity-list?" in s["path"] for s in finds), i


def test_a_merged_duplicate_s_old_id_leads_to_the_one_kept():
    s = _steps("AS-120")
    old = next(x for x in s if x["path"].endswith("/entities/{b}"))
    assert old.get("has") == {"id": "{a}"} and 404 not in (old.get("ok") or {200})
    assert any(x.get("hides") and x["path"].endswith("/duplicates") for x in s)


def test_what_is_committed_is_read_by_someone_with_nothing_pending():
    s = _steps("AS-122")
    read = next(x for x in s if "committer's words still" in x["what"])
    assert read["who"] == "committer"


def test_each_accepted_delivery_is_committed_by_its_accept():
    """Accepting a delivery commits it at once (deliveries.accept, D465): no commit step follows an accept (D1221; the
    commit added in D1216 found nothing to commit: 409)."""
    for i in ("AS-133", "AS-134", "AS-135"):
        s = _steps(i)
        accepts = [n for n, x in enumerate(s) if x["path"].endswith("/accept")]
        assert len(accepts) == 2, i
        for n in accepts:
            nxt = s[n + 1]
            assert not (nxt["path"].endswith("/changes/commit") and nxt["what"].startswith("commit the")), (i, n)


def test_values_not_winning_still_fill_an_empty_field():
    """good.xlsx leaves the Broker Portal's vendor empty; values-win.xlsx fills it: filled even when EA Explorer's values
    win (D464), so one application changes."""
    s = _steps("AS-133")
    pre = next(x for x in s if "changed" in (x.get("finds") or {}))
    assert pre["finds"]["changed"] == 1
    assert next(x for x in _steps("AS-134") if "changed" in (x.get("finds") or {}))["finds"]["changed"] == 3
