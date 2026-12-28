"""D1294 (owner, 27 Dec 2026, 07:39): "each batch should have a GUID or some sort of ID, That should be checked before
applying the batch. The batches should live in a DB table ... A duplicate batch should be rejected by saying already in
queue or something but still placed in the DB table as received with duplicate or something. As the queue can be very
large ensure that 1. The GUID is time ordered 2. Its has is also stored for easy comparison ... On the GUI we need a
mechanism to clear commited batches from DB. There should be a job running every 10 min to clean up as well."

And D1295 (07:45 to 07:46): "there is no seperate tab for demo", "Remove the Github Demo".

What can be abused here: a holder of a pairing key sending the same batch, or junk under numbers already taken, over and
over: each is answered without being read or kept (no file), and recorded on one row per number (its count grows), so
the table cannot be filled; Clear and the job only ever delete batches done with, and only files under the sync folder;
Clear is for Super Admins on the receiving site and is in the audit log. A batch claiming an id its batch.json does not
carry is refused. The pure parts run anywhere; the flow runs on a migrated database (EAX_MIGRATED_TEST_DSN)."""

from __future__ import annotations

import os
import uuid
from datetime import UTC, datetime
from pathlib import Path

import pytest

from eax import pairing as sp
from eax.metamodel_edit import EditError

ROOT = Path(__file__).resolve().parents[3]
DSN = os.environ.get("EAX_MIGRATED_TEST_DSN", "")
real_db = pytest.mark.skipif(not DSN, reason="needs EAX_MIGRATED_TEST_DSN (a database every migration has run on)")


def _src(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


# ---------------------------------------------------------------- the id
def test_a_batch_id_is_a_uuid_version_7_with_the_time_it_was_made():
    before = datetime.now(UTC)
    bid = sp.batch_id()
    u = uuid.UUID(bid)
    assert u.version == 7 and u.variant == uuid.RFC_4122
    made = sp.batch_time(bid)
    assert made and abs((made - before).total_seconds()) < 5
    assert sp.batch_time(str(uuid.uuid4())) is None and sp.batch_time("nonsense") is None


def test_ids_sort_as_they_were_made_even_within_one_millisecond_and_when_the_clock_goes_back():
    sp._IDS.update(ms=0, n=0)
    same = [sp.batch_id(now_ms=1_800_000_000_000) for _ in range(5000)]   # more than the 4,096 one millisecond holds
    assert same == sorted(same) and len(set(same)) == len(same)
    back = sp.batch_id(now_ms=1_700_000_000_000)                          # the clock went back: still after the last
    assert back > same[-1]
    later = sp.batch_id(now_ms=1_900_000_000_000)
    assert later > back
    sp._IDS.update(ms=0, n=0)


def test_an_id_sent_is_read_in_its_usual_form_none_is_allowed_and_anything_else_refused():
    bid = sp.batch_id()
    assert sp.clean_batch_id(bid.upper()) == bid and sp.clean_batch_id(f" {bid} ") == bid
    assert sp.clean_batch_id("") == "" and sp.clean_batch_id(None) == ""              # a Site 1 from before 19.9
    with pytest.raises(EditError) as e:
        sp.clean_batch_id("'; DROP TABLE core.sync_batches; --")
    assert e.value.status == 400


# ---------------------------------------------------------------- the wiring
def test_site_1_puts_the_id_in_the_batch_its_row_and_the_header():
    src = _src("services/api/eax/pairing.py")
    assert '"batch": bid, "seq": seq' in src                                    # batch.json
    assert "VALUES (:p, 'out', :s, CAST(:b AS uuid), 'queued'" in src            # its row
    assert 'head["X-Eax-Batch"] = str(b["batch_id"])' in src                     # the header
    api = _src("services/api/eax/api/pairing.py")
    assert 'request.headers.get("X-Eax-Batch", "")' in api


def test_site_2_looks_for_the_id_then_the_sha256_then_the_number_before_it_keeps_a_batch():
    src = _src("services/api/eax/pairing.py")
    body = src[src.index("def receive("):src.index("def already_here(")]
    assert body.index("already_here(") < body.index("read_file(data)") < body.index("write_bytes(data)")
    here = src[src.index("def already_here("):src.index("WORDS = {")]
    assert "batch_id = CAST(NULLIF(:b, '') AS uuid) OR sha256 = :h" in here and "seq <= p[\"last_seq\"]" in here
    dup = src[src.index("def duplicate("):src.index("def clear_batches(")]
    assert "'duplicate'" in dup and "ON CONFLICT (pairing_id, direction, seq) WHERE status = 'duplicate'" in dup
    assert "attempts = core.sync_batches.attempts + 1" in dup and ", '', :h," in dup     # no file kept
    assert "Already in the queue" in dup


def test_the_migration_adds_the_id_the_state_and_the_indexes():
    sql = _src("services/api/migrations/sql/0159_r19_9_sync_batch_ids.sql")
    assert "ADD COLUMN IF NOT EXISTS batch_id uuid" in sql and "'duplicate'));" in sql
    assert "sync_batches_seq ON core.sync_batches (pairing_id, direction, seq)\n    WHERE status <> 'duplicate'" in sql
    assert "sync_batches_seq_duplicate" in sql and "WHERE status = 'duplicate'" in sql
    assert "(pairing_id, direction, batch_id)" in sql and "(pairing_id, direction, sha256)" in sql
    py = _src("services/api/migrations/versions/0159_r19_9_sync_batch_ids.py")
    assert 'down_revision = "0158_r19_9_demos_suite"' in py and "0159_r19_9_sync_batch_ids.sql" in py


def test_a_duplicate_is_never_committed_nor_holds_a_later_batch_back():
    assert "duplicate" not in sp.OPEN_IN
    src = _src("services/api/eax/pairing.py")
    commit = src[src.index("def commit("):src.index("def discard(")]
    assert 'b["status"] not in ("received", "waiting", "failed")' in commit
    mirror = _src("services/api/eax/testing/site_mirror.py")
    assert 'int(x["seq"]) == int(args[1]) and x["status"] != "duplicate"' in mirror


def test_clear_and_the_10_minute_job_delete_only_what_is_done_with():
    assert sp.CLEARABLE == ("committed", "discarded", "duplicate")
    src = _src("services/api/eax/pairing.py")
    clear = src[src.index("def clear_batches("):src.index("def keep_hours(")]
    assert "direction = 'in'" in clear and "status IN ('committed', 'discarded', 'duplicate')" in clear
    assert "if root in f.parents" in clear                                     # files only under the sync folder
    jobs = _src("services/api/eax/jobs.py")
    assert '@app.periodic(cron="*/10 * * * *")\n@app.task(name="eax.sync_cleanup"' in jobs
    assert "sp.clear_batches(core, hours=sp.keep_hours(core))" in jobs
    from eax import job_priorities, jobqueue, settings
    assert "eax.sync_cleanup" in job_priorities.LOW and "eax.sync_cleanup" in jobqueue.WORDS
    reg = settings.REGISTRY["sync_keep_committed_hours"]
    assert reg[2] == "int" and reg[3] == 24 == sp.KEEP_HOURS and reg[4] == (0, 8760)
    api = _src("services/api/eax/api/pairing.py")
    clear_api = api[api.index('@blp.route("/pairings/<pid>/clear")'):api.index('@blp.route("/pairings/<pid>/send")')]
    assert "_super()" in clear_api and 'p["side"] != "receiver"' in clear_api and '_note(c, "pairing.clear"' in clear_api


def test_the_batches_list_says_duplicate_shows_the_id_and_offers_clear():
    jsx = _src("services/web/src/Pairings.jsx")
    assert 'duplicate: "duplicate: already in the queue, not taken again"' in jsx
    assert "`/api/v1/pairings/${p.id}/clear`" in jsx and "Clear those done with now" in jsx
    assert "Batch id ${b.batch_id}" in jsx and "Sent {b.attempts} times." in jsx


def test_the_site_mirror_test_sends_the_same_batch_twice_both_ways():
    sim = _src("eaxcli/sync_sim.py")
    for words in ("the same batch again: answered duplicate, already in the queue, found by its id",
                  "and a third time: still one duplicate row for it, counted twice, with its id",
                  "sent with no id: found by its SHA-256", "an id the batch does not carry: refused",
                  "nothing committed twice: the model as it was, nothing new waiting",
                  "after Clear the same batch is still refused, by its number",
                  "batch 1 sent again keeps its id (the same batch)",
                  "each batch its own id, and the ids sort as the numbers do (time ordered)",
                  "a duplicate answer counts as sent: this site moves on and does not send them again"):
        assert words in sim, words
    assert "duplicates_in(src, 3 if real.get(2) else 2)" in sim


# ---------------------------------------------------------------- D1295: the demos
def test_the_self_test_has_a_demos_tab():
    jsx = _src("services/web/src/TestRuns.jsx")
    assert 'import DemosTab from "./DemosTab";' in jsx and '["demos", "Demos"]' in jsx
    assert '{tab === "demos" && data && <DemosTab runs={data.runs} busy={!!live} onStarted=' in jsx       # D1304: a Run button
    assert '["story", "Story"], ["demos", "Demos"], ["tutorials", "Tutorials"]' in _src("services/web/src/adminNav.js")
    tab = _src("services/web/src/DemosTab.jsx")
    assert "`/api/v1/admin/tests/${id}?suite=demos`" in tab and "/screenshot/${r.id}" in tab


# ---------------------------------------------------------------- the flow, on a real database
@pytest.fixture()
def conn(monkeypatch, tmp_path):
    from sqlalchemy import create_engine, text
    monkeypatch.setenv("EAX_REMOTE_SECRET_KEY", "a-test-key-of-enough-length")
    monkeypatch.setattr(sp, "_local_name", lambda c: "Here")
    monkeypatch.setattr(sp, "_own_url", lambda: "https://here.example")
    monkeypatch.setattr(sp, "purpose", lambda c=None: "PROD")
    monkeypatch.setattr(sp, "folder", lambda: tmp_path)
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


def _receiver(conn):
    key = sp.make_key(conn, SA, "From Site 1")["key"]

    def call(p, method, path, body=None, data=None, headers=None, key=None):
        return sp.hello(conn, body["key"], body)
    sp.pair(conn, SA, {"name": "To Site 2", "url": "https://site2.example", "key": key, "kind": "content"}, call=call)
    receiver = next(p for p in sp.listing(conn)["pairings"] if p["side"] == "receiver")
    sp.decide(conn, SA, receiver["id"], "accept", {"commit_mode": "manual"})
    return key, receiver


@real_db
def test_the_same_batch_twice_is_one_duplicate_row_and_never_committed_again(conn, tmp_path):
    key, receiver = _receiver(conn)
    bid = sp.batch_id()
    b1 = sp.build_file([({"kind": "users", "id": "users", "name": "Users"}, b"{}")], {"batch": bid, "seq": 1})
    status, out = sp.receive(conn, key, 1, sp.sha256(b1), b1, bid)
    assert status == 200 and out["status"] == "received" and out["batch"] == bid
    for _ in range(3):
        status, out = sp.receive(conn, key, 1, sp.sha256(b1), b1, bid)
        assert status == 200 and out["status"] == "duplicate" and out["already"]["by"] == "id"
        assert out["message"].startswith("Already in the queue: this is batch 1 (in the queue, waiting for a Super Admin)")
    assert sp.receive(conn, key, 1, sp.sha256(b1), b1)[1]["already"]["by"] == "SHA-256"
    rows = sp.batches(conn, receiver["id"])
    dup = [b for b in rows if b["status"] == "duplicate"]
    assert len(dup) == 1 and dup[0]["attempts"] == 4 and str(dup[0]["batch_id"]) == bid
    assert len(list(tmp_path.rglob("*.zip"))) == 1                       # the duplicates' bytes are not kept
    with pytest.raises(EditError):
        sp.commit(conn, conn, dup[0]["id"], "sue_admin", apply=lambda *a: "x")
    real = next(b for b in rows if b["status"] == "waiting")
    assert sp.commit(conn, conn, real["id"], "sue_admin", apply=lambda *a: "done")["status"] == "committed"
    assert sp.receive(conn, key, 1, sp.sha256(b1), b1, bid)[1]["message"].startswith(
        "Already in the queue: this is batch 1 (already committed)")
    # an id its batch does not carry
    other = sp.build_file([], {"batch": sp.batch_id(), "seq": 2})
    status, out = sp.receive(conn, key, 2, sp.sha256(other), other, sp.batch_id())
    assert status == 400 and out["status"] == "refused"
    # Clear: what is done with goes, with its file; the batch is still refused by its number
    out = sp.clear_batches(conn, receiver["id"])
    assert out["cleared"] == 2 and out["by_status"] == {"committed": 1, "duplicate": 1} and out["files"] == 1
    assert sp.batches(conn, receiver["id"]) == [] and not list(tmp_path.rglob("*.zip"))
    status, out = sp.receive(conn, key, 1, sp.sha256(b1), b1, bid)
    assert out["status"] == "duplicate" and out["already"]["by"] == "number"


@real_db
def test_the_job_keeps_what_is_newer_than_the_setting_and_never_what_waits(conn):
    key, receiver = _receiver(conn)
    for seq in (1, 2):
        b = sp.build_file([], {"batch": sp.batch_id(), "seq": seq})
        sp.receive(conn, key, seq, sp.sha256(b), b)
    first = min(sp.batches(conn, receiver["id"]), key=lambda b: b["seq"])
    sp.commit(conn, conn, first["id"], "sue_admin", apply=lambda *a: "done")
    assert sp.clear_batches(conn, hours=24)["cleared"] == 0             # committed just now: kept
    assert sp.clear_batches(conn, hours=0)["cleared"] == 1              # 0: at the next run
    assert [b["status"] for b in sp.batches(conn, receiver["id"])] == ["waiting"]
