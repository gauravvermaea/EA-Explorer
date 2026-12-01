"""D1032 (the full test of 1 Dec 2026, backup and restore cases, C0: "1 change clash with what was committed since they were
made"): an entity added and then changed before the commit (the backup cases add three applications and tag one through
MCP) is not a clash: nothing committed was deleted, the add is committed first. A change to an entity that really was
deleted since still is one."""
from eax import commits as cm

M = {"_id": 7}


def _change(target="BRC application 3 x", op="entity.update", cid=20):
    return {"id": cid, "guid": "c-1", "op": op, "args": {"entity": target, "tags": ["kept"]}, "base": None,
            "mine": {"tags": ["kept"]}, "label": "Change", "author": "svc", "target_kind": "entity", "target": target}


def _pending(monkeypatch, rows):
    asked = []

    def fake_rows(conn, sql, **p):
        asked.append(p)
        return [r for r in rows if r["id"] < p["me"]] if "pending_changes" in sql else []
    monkeypatch.setattr(cm, "_rows", fake_rows)
    monkeypatch.setattr(cm, "_snap", lambda conn, m, kind, target: None)       # not in the committed model
    return asked


def test_a_change_to_an_entity_added_before_it_is_no_clash(monkeypatch):
    asked = _pending(monkeypatch, [{"id": 11, "target": "g-3", "args": {"data": {"name": "BRC application 3 x"}}}])
    assert cm._conflict(None, M, _change(), None) is None
    assert asked[0]["m"] == 7 and asked[0]["me"] == 20


def test_it_is_found_by_its_guid_too(monkeypatch):
    _pending(monkeypatch, [{"id": 11, "target": "g-3", "args": '{"data": {"name": "other"}}'}])
    assert cm._conflict(None, M, _change(target="g-3"), None) is None


def test_an_entity_deleted_since_is_still_a_clash(monkeypatch):
    _pending(monkeypatch, [])
    got = cm._conflict(None, M, _change(), None)
    assert got["kind"] == "gone" and got["choices"] == ["skip"]


def test_an_add_made_after_the_change_does_not_count(monkeypatch):
    _pending(monkeypatch, [{"id": 30, "target": "g-3", "args": {"data": {"name": "BRC application 3 x"}}}])
    assert cm._conflict(None, M, _change(cid=20), None)["kind"] == "gone"


def test_only_a_change_about_an_entity_is_looked_at(monkeypatch):
    _pending(monkeypatch, [{"id": 1, "target": "r-1", "args": {"data": {"name": "r"}}}])
    ch = {**_change(target="r-1", op="relationship.update"), "target_kind": "relationship"}
    assert cm._made_pending(None, M, ch) is False
