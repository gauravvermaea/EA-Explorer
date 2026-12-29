"""D1345: a site may send a batch twice; the receiver never takes it twice.

The site mirror test of 29 Dec 2026 got six answers for four batches sent again: the test's resend and the minute job
both sent batches 1 and 2. The owner (29 Dec 2026, 07:49): "Its ok for a site to send duplicates, as long as receiver
doesnt pick them. I will call this a valid test and want it to be explictly tested". So the sender is left as it is; the
site mirror check allows a batch answered duplicate more than once, and a new check sends the same new batch twice at the
same moment to this site's real receiver: one taken, the other answered duplicate. No lock (owner, 07:51: "Locks are bad
things always avoid when u can"): the database already refuses a number taken twice (the unique index sync_batches_seq,
D1294); the receiver (Fix) now takes the batch in a savepoint and, refused so, answers "duplicate" like any other
instead of an error.

What can be abused: nothing new; the database's own rule, answered in words.
"""

import inspect
from pathlib import Path

from eax import pairing as sp

SIM = Path(__file__).resolve().parents[3] / "eaxcli" / "sync_sim.py"


def test_the_receiver_takes_a_batch_in_a_savepoint_and_answers_a_clash_as_duplicate():
    src = inspect.getsource(sp.receive)
    i = src.index("with core.begin_nested():")
    assert i < src.index("INSERT INTO core.sync_batches") < src.index("except IntegrityError:")
    assert "return _taken_together(core, key, seq, bid, digest, len(data), file)" in src


def test_no_lock_anywhere_in_pairing():
    s = Path(sp.__file__).read_text(encoding="utf-8")
    assert "FOR UPDATE" not in s and "advisory" not in s.lower()


def test_taken_together_answers_duplicate_and_removes_its_file(monkeypatch, tmp_path):
    f = tmp_path / "in-1" / "00000004-x.zip"
    f.parent.mkdir()
    f.write_bytes(b"zip")
    monkeypatch.setattr(sp, "folder", lambda: tmp_path)
    monkeypatch.setattr(sp, "_by_key", lambda core, key: {"_id": 1, "last_seq": 4})
    monkeypatch.setattr(sp, "already_here", lambda core, p, seq, bid, digest: {"seq": 4, "status": "waiting", "by": "SHA-256"})
    got = {}
    monkeypatch.setattr(sp, "duplicate", lambda core, p, seq, bid, digest, size, had: got.update(had=had, p=p) or (200, {"status": "duplicate"}))
    assert sp._taken_together(None, "k", 4, "", "ab", 3, "in-1/00000004-x.zip") == (200, {"status": "duplicate"})
    assert not f.exists() and got["had"]["by"] == "SHA-256" and got["p"]["last_seq"] == 4


def test_taken_together_found_by_its_number_when_nothing_else_matches(monkeypatch, tmp_path):
    monkeypatch.setattr(sp, "folder", lambda: tmp_path)
    monkeypatch.setattr(sp, "_by_key", lambda core, key: {"_id": 1, "last_seq": 4})
    monkeypatch.setattr(sp, "already_here", lambda *a: None)
    got = {}
    monkeypatch.setattr(sp, "duplicate", lambda core, p, seq, bid, digest, size, had: got.update(had=had) or (200, {}))
    sp._taken_together(None, "k", 4, "", "ab", 3, "in-1/gone.zip")          # its file already gone: no error
    assert got["had"]["by"] == "number" and got["had"]["status"] == "taken before"


def test_the_sender_is_left_to_send_duplicates():
    src = inspect.getsource(sp.send_queued)
    assert "pg_try_advisory" not in src and "being sent by another sender" not in src


def test_site_mirror_allows_a_batch_sent_twice_and_checks_none_is_taken():
    s = SIM.read_text(encoding="utf-8")
    assert "each answered duplicate (some perhaps twice), none taken" in s
    assert "len({a[0] for a in dup}) == queued" in s and "len(sink.received) == before" in s


def test_site_mirror_sends_the_same_batch_twice_at_once_to_the_real_receiver():
    s = SIM.read_text(encoding="utf-8")
    assert "at_once_in(src, 3 if real.get(2) else 2)" in s
    i = s.index("def at_once_in(")
    part = s[i:i + 2200]
    assert "threading.Thread(target=send" in part and "go.set()" in part
    assert 'said == ["duplicate", "received"] and len(taken) == 1' in part
    assert s.index("at_once_in(src,") < s.index('helper("stop", n["in"])')
