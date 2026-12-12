"""D1154 (Release 18; the backup and restore test of 11 Dec 2026, S1: "the test's Architect account signs in: 599: no
answer: timed out", after the same on 9 Dec): the row-level check on entities and attribute values asks for the
person's models again on every row it looks at, so an Architect's search across every model ran past two minutes once
the full test had filled the repository. A search now asks once which models the person may read and filters on them
first; for those who see every model nothing changes, and the library database's search is not filtered."""

from __future__ import annotations

import os

import pytest

from eax import workspace as W


class _Conn:
    """Answers readable_ids' question and keeps every search SQL and its parameters."""

    def __init__(self, mine, lib=()):
        self.mine, self.lib, self.seen = mine, list(lib), []

    def execute(self, stmt, params=None):
        sql = str(stmt)
        self.seen.append((sql, params or {}))
        conn = self

        class _R:
            def mappings(self):
                return self

            def first(self):
                return {"mine": conn.mine, "lib": conn.lib}

            def all(self):
                return []

            def __iter__(self):
                return iter([])
        return _R()


def _searched(monkeypatch, conn):
    got = {}

    def rows(c, sql, **p):
        got["sql"], got["p"] = sql, p
        return []
    monkeypatch.setattr(W, "_rows", rows)
    W._search(conn, "self", limit=1)
    return got


def test_someone_who_sees_every_model_is_not_filtered(monkeypatch):
    got = _searched(monkeypatch, _Conn(None))
    assert "model_id = ANY (CAST(:mine" not in got["sql"] and got["p"]["mine"] == []


def test_an_architect_is_filtered_on_their_models_and_the_library(monkeypatch):
    got = _searched(monkeypatch, _Conn([7, 3], lib=[1]))
    assert got["sql"].count("model_id = ANY (CAST(:mine AS bigint[]))") == 3   # names, values, types and tags
    assert got["p"]["mine"] == [1, 3, 7]


def test_no_model_at_all_answers_nothing_at_once(monkeypatch):
    called = []
    monkeypatch.setattr(W, "_rows", lambda *a, **k: called.append(1) or [])
    out = W._search(_Conn([], lib=[]), "self")
    assert out["results"] == [] and called == []


def test_the_library_search_is_never_filtered(monkeypatch):
    conn = _Conn([5])
    got = {}
    monkeypatch.setattr(W, "_rows", lambda c, sql, **p: got.update(sql=sql) or [])
    W._search(conn, "self", own_models=False)
    assert "CAST(:mine" not in got["sql"] and not any("readable_models" in s for s, _ in conn.seen)


DSN = os.environ.get("EAX_MIGRATED_TEST_DSN", "")


@pytest.mark.skipif(not DSN, reason="needs a migrated database (EAX_MIGRATED_TEST_DSN)")
def test_on_a_migrated_database_the_filter_is_valid_sql():
    from sqlalchemy import create_engine, text
    eng = create_engine(DSN)
    with eng.connect() as c:
        c.execute(text("SELECT set_config('eax.actor', 'nobody-d1154', false), set_config('eax.user_roles', 'architect', false)"))
        ids = W.readable_ids(c)
        assert ids is None or isinstance(ids, list)
        out = W._search(c, "self", limit=1)
        assert "results" in out
