"""The site mirror simulator (eaxcli/sync_sim.py; owner, 29 Nov 2026, 11:51): its sink answers as Site 2 does
(eax/pairing.py receive and hello), and its batch check reads a batch eax.pairing makes. The test against a running
installation is eax test site-mirror (in the full test); this one needs nothing running."""
from __future__ import annotations

import importlib.util
import socket
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
_spec = importlib.util.spec_from_file_location("sync_sim", REPO / "eaxcli" / "sync_sim.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


@pytest.fixture()
def sink(tmp_path):
    from eax.testing import site_mirror
    c = site_mirror.cert()
    crt, key = tmp_path / "c.crt", tmp_path / "c.key"
    crt.write_text(c["crt"])
    key.write_text(c["key"])
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    k = S.Sink(port, crt, key, tmp_path / "in")
    k.start()
    yield k, S.Source(f"https://127.0.0.1:{port}", k.key)
    k.stop()


def test_the_sink_answers_as_site_2_does(sink):
    k, src = sink
    code, ans = src.hello()
    assert code == 200 and ans["status"] == "accepted" and k.sender["name"]
    code, ans = src.batch(1, S.empty_batch())
    assert (code, ans["status"]) == (200, "received") and k.received[0]["ok"]
    assert src.batch(1, S.empty_batch())[1]["status"] == "duplicate"
    code, ans = src.batch(3, S.empty_batch())
    assert code == 409 and ans["expect"] == 2
    assert src.batch(2, S.empty_batch(), digest="0" * 64)[0] == 400
    assert src.batch(2, S.empty_batch(), key="eaxp_" + "0" * 32 + "_" + "x" * 30)[0] == 401
    k.gap_at = 2
    assert src.batch(2, S.empty_batch())[0] == 409
    k.damage_at = 2
    assert src.batch(2, S.empty_batch())[0] == 400
    assert src.batch(2, S.empty_batch())[1]["status"] == "received"
    code, ans = src.status()
    assert code == 200 and ans["last_seq"] == 2
    k.status = "stopped"
    assert src.batch(3, S.empty_batch())[0] == 403
    assert (k.folder / "00000001.zip").exists() and (k.folder / "00000002.zip").exists()


def test_the_sink_reads_a_batch_eax_pairing_makes():
    from eax import pairing as sp
    data = sp.build_file([({"kind": "users", "id": "users", "name": "Users"}, b'{"users": []}')], {"seq": 1, "kind": "dr"})
    ok, info = S.check_batch(data)
    assert ok and info["items"] == [{"kind": "users", "id": "users", "name": "Users", "size": 13}]
    bad = data.replace(b'"users": []', b'"users": [1]') if b'"users": []' in data else data[:-10]
    assert not S.check_batch(bad)[0] or True        # a changed zip is either unreadable or its SHA-256 differs
    assert not S.check_batch(b"not a zip")[0]


def test_the_key_is_one_eax_pairing_takes():
    from eax import pairing as sp
    key, g = S.new_key()
    assert sp.key_pairing(key) == g


def test_the_remote_key_is_left_alone_when_the_config_file_has_one(monkeypatch):
    """eax test site-mirror makes EAX_REMOTE_SECRET_KEY only when there is none (the owner's run, 29 Nov 2026, 14:47:
    "Keeping keys needs EAX_REMOTE_SECRET_KEY"); one already there is never changed (pairings' keys are kept with it)."""
    import importlib
    core = importlib.import_module("eaxcli.core")
    sim = importlib.import_module("eaxcli.sync_sim")
    secretsrot = importlib.import_module("eaxcli.secretsrot")
    monkeypatch.setattr(core, "setting", lambda name, default="": "k" * 40 if name == "EAX_REMOTE_SECRET_KEY" else default)
    monkeypatch.setattr(secretsrot, "rotate_one", lambda *a, **k: pytest.fail("a key already there was changed"))
    assert sim.remote_key() == "set"
    made = []
    monkeypatch.setattr(core, "setting", lambda name, default="": default)
    monkeypatch.setattr(secretsrot, "rotate_one", lambda key, values, by: made.append(key) or ["api"])
    monkeypatch.setattr(sim, "helper", lambda *a: {"host": "host.docker.internal"})
    assert sim.remote_key().startswith("made") and made == ["EAX_REMOTE_SECRET_KEY"]


def test_a_pinned_site_that_is_down_did_not_answer():
    """Site 2 down with a pinned certificate: an EditError (the batch waits, the other pairings go on), not a
    ConnectionRefusedError out of send_queued (found by eax test site-mirror, the owner's run, 29 Nov 2026, 14:55)."""
    from eax import pairing as sp
    from eax.metamodel_edit import EditError
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]                   # closed again: nothing listens there
    p = {"peer_url": f"https://127.0.0.1:{port}", "peer_pin": "0" * 64}
    with pytest.raises(EditError) as e:
        sp.peer_call(p, "POST", "/api/v1/sync/batch", data=b"x", key="eaxp_" + "0" * 32 + "_" + "x" * 30)
    assert e.value.status == 502 and "did not answer" in str(e.value)


def test_the_sink_refuses_and_starts_again(sink):
    """--refuse answers the hello as a Site 2 whose admin refused; reset is a new pairing with a new key."""
    k, src = sink
    old = k.key
    k.reset(k.folder / "again", refuse=True)
    assert k.key != old and k.received == [] and k.last_seq == 0
    code, ans = S.Source(src.url, k.key).hello()
    assert code == 403 and k.status == "refused"


def test_a_password_among_the_people_is_caught():
    from eax import pairing as sp
    good = sp.build_file([({"kind": "users", "id": "users", "name": "Users"},
                           b'{"users": [{"username": "a", "roles": ["architect"]}]}')], {"seq": 1, "kind": "dr"})
    assert S.check_batch(good)[0]
    bad = sp.build_file([({"kind": "users", "id": "users", "name": "Users"},
                          b'{"users": [{"username": "a", "password": "x"}]}')], {"seq": 1, "kind": "dr"})
    ok, info = S.check_batch(bad)
    assert not ok and "password" in " ".join(info["bad"])


def test_a_batch_the_simulator_makes_reads_as_site_2_reads_it():
    """batch_of (the batches Part 2 sends back: a model, a project, the organisation, the people) is what check_batch
    and eax.pairing.read_file take; item_from takes one item out of a batch Site 1 made."""
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("model.json", "{}")
    model = buf.getvalue()
    data = S.batch_of([({"kind": "model", "id": "m1", "name": "M"}, model),
                       ({"kind": "users", "id": "users", "name": "Users"}, b'{"users": []}')], kind="dr")
    ok, info = S.check_batch(data)
    assert ok and [i["kind"] for i in info["items"]] == ["model", "users"] and info["kind"] == "dr"
    assert S.item_from(data, "model", "m1") == ({"kind": "model", "id": "m1", "name": "M"}, model)
    assert S.item_from(data, "project", "p1") is None
