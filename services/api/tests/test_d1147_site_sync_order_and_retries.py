"""D1147 (17.2.0; owner, 10 Dec 2026: "Site sync needs to have more tests for it"; the review of 9 Dec 2026 found two
weak spots): a batch with an item that cannot be taken is failed, not committed, and is tried again (3 times at once,
then every 15 minutes, never dropped); a later batch of the pairing waits while an earlier one is failed, so older
content never goes over newer; a batch Site 2 discards is forgotten as sent on Site 1, so its items go again.

The pure parts run anywhere; the flow runs on a database every migration has run on (EAX_MIGRATED_TEST_DSN), both sides
of a pairing in the one database, everything rolled back (as test_r6_5_pairing). The simulator's test (`eax test
site-mirror`, eaxcli/sync_sim.py partial_in) runs the same against a running installation over HTTPS, and the screen's
words are checked here."""

from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from eax import pairing as sp
from eax.metamodel_edit import EditError

REPO = Path(__file__).resolve().parents[3]
DSN = os.environ.get("EAX_MIGRATED_TEST_DSN", "")
real_db = pytest.mark.skipif(not DSN, reason="needs EAX_MIGRATED_TEST_DSN (a database every migration has run on)")


# ---------------------------------------------------------------- pure
def test_a_failed_batch_is_tried_again_three_times_then_every_15_minutes():
    now = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
    assert sp.retry_due(0, None, now) and sp.retry_due(2, now, now)
    assert not sp.retry_due(3, now - timedelta(minutes=14), now)
    assert sp.retry_due(3, now - timedelta(minutes=15), now) and sp.retry_due(9, now - timedelta(hours=5), now)
    assert sp.retry_due(3, (now - timedelta(minutes=20)).replace(tzinfo=None), now)     # a naive time read as UTC
    assert sp.COMMIT_TRIES == 3 and sp.RETRY_MINUTES == 15


def test_every_open_state_holds_a_later_batch_back():
    assert set(sp.OPEN_IN) == {"received", "waiting", "committing", "failed"}
    src = (REPO / "services" / "api" / "eax" / "pairing.py").read_text(encoding="utf-8")
    assert src.count("status IN ('received', 'waiting', 'committing', 'failed')") == 2      # next_to_commit and commit
    assert 'status = "failed" if failed else "committed"' in src
    assert "attempts = attempts + 1" in src and "forget_sent(core, p[\"_id\"]" in src


def test_the_minute_job_counts_a_commit_that_broke():
    jobs = (REPO / "services" / "api" / "eax" / "jobs.py").read_text(encoding="utf-8")
    part = jobs.split("def _commit(batch: str, by: str)", 1)[1].split("\ndef ", 1)[0]
    assert "attempts = attempts + 1" in part and "committed_at = now()" in part


def test_the_screen_says_failed_and_offers_try_again_or_discard():
    jsx = (REPO / "services" / "web" / "src" / "Pairings.jsx").read_text(encoding="utf-8")
    assert 'b.status === "failed" ? "Try again" : "Commit"' in jsx
    assert "failed: not all of it taken; tried again in order, or discard it" in jsx
    assert '["waiting", "received", "failed"].includes(b.status)' in jsx


def test_the_simulator_test_covers_it():
    sim = (REPO / "eaxcli" / "sync_sim.py").read_text(encoding="utf-8")
    assert "def partial_in() -> None:" in sim and 'section("  an item that cannot be taken' in sim
    for words in ("the later batch waits behind the failed one", "by itself: the failed batch is tried again by the minute job",
                  "Site 1 is told: 1 discarded (its items go again), 2 committed"):
        assert words in sim, words


# ---------------------------------------------------------------- on a real database
@pytest.fixture
def conn():
    from sqlalchemy import create_engine, text
    eng = create_engine(DSN)
    c = eng.connect()
    tx = c.begin()
    c.execute(text("SELECT set_config('eax.rls_bypass', 'on', true)"))
    yield c
    tx.rollback()
    c.close()
    eng.dispose()


class U:
    def __init__(self, name, roles):
        self.username, self.roles = name, list(roles)


SA = U("sue_admin", ["super-admin"])


def _receiving(conn, mode="manual"):
    key = sp.make_key(conn, SA, "From Site 1")["key"]

    def call(p, method, path, body=None, data=None, headers=None, key=None):
        return sp.hello(conn, body["key"], body)
    sender = sp.pair(conn, SA, {"name": "To Site 2", "url": "https://site2.example", "key": key, "kind": "content"}, call=call)
    receiver = next(p for p in sp.listing(conn)["pairings"] if p["side"] == "receiver")
    sp.decide(conn, SA, receiver["id"], "accept", {"commit_mode": mode})
    return key, sender, receiver


def _batch(seq, *kinds):
    return sp.build_file([({"kind": k, "id": k, "name": k.title()}, b"{}") for k in kinds], {"seq": seq})


def _apply_failing(kind):
    def apply(core, pc, item, data, who):
        if item["kind"] == kind:
            raise RuntimeError(f"{kind} cannot be taken")
        return "fine"
    return apply


@real_db
def test_a_later_batch_waits_while_an_earlier_one_is_failed(conn):
    key, _s, receiver = _receiving(conn)
    for seq in (1, 2):
        b = _batch(seq, "users", "organisation")
        sp.receive(conn, key, seq, sp.sha256(b), b)
    first, second = sorted(sp.batches(conn, receiver["id"]), key=lambda b: b["seq"])
    assert sp.commit(conn, conn, first["id"], "sue_admin", apply=_apply_failing("organisation"))["status"] == "failed"
    with pytest.raises(EditError) as exc:                       # 2 may not go over 1's older content later
        sp.commit(conn, conn, second["id"], "sue_admin", apply=lambda *a: "fine")
    assert exc.value.status == 409 and "or it failed" in str(exc.value)
    sp.discard(conn, SA, first["id"])                           # an admin gives up on 1: 2 goes in
    assert sp.commit(conn, conn, second["id"], "sue_admin", apply=lambda *a: "fine")["status"] == "committed"


@real_db
def test_by_itself_a_failed_batch_is_picked_up_again_and_the_next_one_waits(conn):
    from sqlalchemy import text
    key, _s, receiver = _receiving(conn, "auto")
    for seq in (1, 2):
        b = _batch(seq, "users", "organisation")
        sp.receive(conn, key, seq, sp.sha256(b), b)
    todo = sp.next_to_commit(conn)
    assert len(todo) == 1                                       # 1 only: 2 waits behind it
    for _ in range(sp.COMMIT_TRIES):
        assert sp.commit(conn, conn, todo[0], "sync", apply=_apply_failing("organisation"))["status"] == "failed"
        assert sp.next_to_commit(conn) in ([todo[0]], [])
    assert sp.next_to_commit(conn) == []                        # three tries made: the next in 15 minutes
    conn.execute(text("UPDATE core.sync_batches SET committed_at = now() - interval '16 minutes' WHERE guid = CAST(:g AS uuid)"),
                 {"g": todo[0]})
    assert sp.next_to_commit(conn) == [todo[0]]                 # never dropped
    assert sp.commit(conn, conn, todo[0], "sync", apply=lambda *a: "fine")["status"] == "committed"
    assert len(sp.next_to_commit(conn)) == 1                    # now 2


@real_db
def test_a_batch_discarded_on_site_2_goes_again_from_site_1(conn, monkeypatch):
    from sqlalchemy import text
    key, sender, receiver = _receiving(conn)
    conn.execute(text("UPDATE core.site_pairings SET status = 'accepted' WHERE guid = CAST(:g AS uuid)"), {"g": str(sender["id"])})
    items = [{"kind": "model", "id": "m1", "name": "Model one"}]
    monkeypatch.setattr(sp, "_scope_items", lambda core, pc, p: items)
    monkeypatch.setattr(sp, "fingerprint", lambda core, pc, item: "same")
    monkeypatch.setattr(sp, "item_bytes", lambda core, pc, item, by: b"bytes")
    assert sp.enqueue(conn, conn, sender["id"], "sync", only_changed=True)["items"] == 1
    assert sp.enqueue(conn, conn, sender["id"], "sync", only_changed=True)["items"] == 0       # sent, unchanged

    def status_call(p, method, path, **kw):
        return {"status": "accepted", "batches": [{"seq": 1, "status": "discarded", "error": ""}]}
    said = sp.check_peers(conn, call=status_call)
    assert any("discarded by Site 2" in s for s in said)
    assert sp.enqueue(conn, conn, sender["id"], "sync", only_changed=True)["items"] == 1       # goes again
