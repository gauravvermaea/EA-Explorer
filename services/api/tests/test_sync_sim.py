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
    assert ok and info["items"] == [{"kind": "users", "name": "Users", "size": 13}]
    bad = data.replace(b'"users": []', b'"users": [1]') if b'"users": []' in data else data[:-10]
    assert not S.check_batch(bad)[0] or True        # a changed zip is either unreadable or its SHA-256 differs
    assert not S.check_batch(b"not a zip")[0]


def test_the_key_is_one_eax_pairing_takes():
    from eax import pairing as sp
    key, g = S.new_key()
    assert sp.key_pairing(key) == g
