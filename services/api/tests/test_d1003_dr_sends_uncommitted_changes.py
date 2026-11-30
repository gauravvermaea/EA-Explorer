"""Uncommitted changes go with DR sync only, and on the DR copy stay that person's own (owner, 29 Nov 2026, 17:50:
"Uncommited changes flow only in case of a DR paring where the person is also there and appears only for that person");
content sync sends committed work only (D165)."""
from __future__ import annotations

import inspect
import json

from eax import pairing as sp


def _items(kind: str) -> list[str]:
    class Conn:
        def execute(self, *a, **k):
            return None
    import eax.pairing as P
    rows = {"models": [{"id": "m1", "name": "M"}], "projects": []}
    orig = P._rows
    P._rows = lambda conn, sql, **p: rows["models"] if "core.models" in sql else rows["projects"]
    try:
        return [i["kind"] for i in sp._scope_items(Conn(), Conn(), {"kind": kind, "scope": {"all": True}})]
    finally:
        P._rows = orig


def test_dr_sends_the_drafts_last_and_content_sync_never():
    assert _items("dr") == ["model", "organisation", "users", "drafts"]
    assert "drafts" not in _items("content")


def test_the_drafts_are_sent_as_their_content_changes_and_put_in_as_their_authors():
    assert '"drafts": "items/drafts.json"' in inspect.getsource(sp._item_name)
    assert 'item["kind"] in ("organisation", "users", "drafts")' in inspect.getsource(sp.enqueue)
    assert "drafts_in(core, json.loads(data))" in inspect.getsource(sp.apply_item)
    out = inspect.getsource(sp.drafts_out)
    assert "s.status IN ('open', 'requested', 'returned')" in out and "c.status = 'pending'" in out
    assert "is_test_data" in out                       # the self-test's own models are never sent
    din = inspect.getsource(sp.drafts_in)
    # committed or discarded there; the reason kept where this site has the note column (D1003)
    assert "SET status = 'discarded'{why}" in din and "\", note = 'no longer pending on the sending site'\" if \"note\" in pt" in din
    assert "CAST(:guid AS uuid)" in din                 # the same ids: the next sync brings them in line


def test_a_row_is_bound_with_this_sites_columns_and_types():
    cols, vals, casts = sp._bind({"guid": "g", "id": 9, "author": "anna", "args": {"name": "X"}, "gone_column": 1,
                                  "created_at": "2026-11-29 17:00:00+00"},
                                 {"guid": "uuid", "id": "bigint", "author": "text", "args": "jsonb",
                                  "created_at": "timestamp with time zone"})
    assert cols == ["author", "args", "created_at"]           # its own numbers and unknown columns left out
    assert json.loads(vals["args"]) == {"name": "X"} and casts[1] == "CAST(:args AS jsonb)"
    assert casts[2] == "CAST(:created_at AS timestamp with time zone)"
