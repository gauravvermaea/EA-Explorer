"""D1349: eax gives the exit code of the command it ran; the tests read an older release's answer too; the content
snapshot waits for the background; and the release pack's pulls wait out the network.

The full test of 29 Dec 2026: the lifecycle test's L6 said "the content made after the backup is gone: still there"
although the restore had removed it, and every "content reads back" check passed while it said "differs: documents:
47 before, 175 after". eax drill returned 1, and eax's main dropped it. The release pack's pull failed with
"no output" when the internet went down."""

from __future__ import annotations

import json

import pytest
from eaxcli import drill as D
from eaxcli import main as M
from eaxcli import release_test as RT
from eaxcli import releasepack as P
from eaxcli import upgrade_test as UT
from eaxcli.core import Failure

GREW = "documents: {'rows': 47, 'sum': 'ca7e7ab3ea9b61e5'} before, {'rows': 175, 'sum': '9dc7fa9215fb7a47'} after"


# ---------------------------------------------------------------- the exit code
@pytest.mark.parametrize(("failed", "code", "want"), [
    (False, None, 0), (False, 0, 0), (False, 1, 1), (False, 3, 3), (True, 0, 1), (True, None, 1), (False, True, 0)])
def test_eax_exits_with_the_commands_own_code(failed, code, want):
    assert M.exit_code(failed, code) == want


def test_eax_drill_that_differs_exits_1_through_main(monkeypatch):
    monkeypatch.setattr(M, "start_log", lambda *a, **k: None)
    monkeypatch.setattr(M, "stop_log", lambda: None)
    monkeypatch.setattr(M, "log_path", lambda: "")
    monkeypatch.setattr(D, "main", lambda rest: 1)
    assert M.main(["drill", "content-check", "x.json"]) == 1
    monkeypatch.setattr(D, "main", lambda rest: 0)
    assert M.main(["drill", "content-check", "x.json"]) == 0


# ---------------------------------------------------------------- an older eax read by its answer
def test_an_answer_that_says_error_is_a_failure_whatever_the_exit_code():
    assert RT.said_error('eax drill content-check: differs\n{"error": "differs: x"}\n')
    assert not RT.said_error('{"kinds": 12, "same": true}\n')
    assert not RT.said_error("nothing like json\n")
    assert not RT.said_error('{"error": ""}')
    assert RT.said_error('{"error": "old"}\n{not json}\n') is True       # the last JSON line that parses


def test_the_test_harness_turns_an_exit_0_that_said_error_into_1(tmp_path):
    t = RT.Test(tmp_path / "f", tmp_path / "rep", True, run=None)
    t.run_ = lambda cmd, cwd, env, seconds: (0, '{"error": "differs: documents"}\n')
    assert t.sh("x", ["eax", "drill", "content-check", "s"])[0] == 1
    t.run_ = lambda cmd, cwd, env, seconds: (0, '{"same": true}\n')
    assert t.sh("x", ["eax", "drill", "content-check", "s"])[0] == 0


# ---------------------------------------------------------------- only the documents grew
def test_only_the_documents_grew_is_told_apart():
    assert D.documents_grew([GREW]) == (47, 175)
    assert D.documents_grew([GREW, "tags: 1 before, 2 after"]) is None
    assert D.documents_grew([GREW.replace("175", "40")]) is None                # fewer: lost, a failure
    assert D.documents_grew(["self_test_x_1 is missing"]) is None


def test_a_snapshot_that_waited_is_held_to_every_row():
    assert D.grew_warning({}, [GREW]).startswith("the test project's documents: 47 in the snapshot, 175 now")
    assert D.grew_warning({"snapshot_idle": True}, [GREW]) == ""


def _state(tmp_path, idle=None):
    p = tmp_path / "state.json"
    p.write_text(json.dumps({"sid": "x", **({"snapshot_idle": idle} if idle is not None else {})}), encoding="utf-8")
    return p


def test_read_back_passes_warns_or_fails(tmp_path):
    old = _state(tmp_path)
    said = f'eax drill content-check: differs\n{json.dumps({"error": "differs: " + GREW})}\n'
    assert UT.read_back(0, '{"same": true}', old)[0] is True
    ok, why = UT.read_back(1, said, old)
    assert ok == RT.WARN and "before D1349" in why
    assert UT.read_back(1, said, _state(tmp_path, True))[0] is False                       # waited: a failure
    lost = json.dumps({"error": "differs: self_test_x_1 is missing"})
    assert UT.read_back(1, lost, old)[0] is False


def test_content_check_warns_on_an_old_snapshot_and_fails_on_a_new_one(monkeypatch, tmp_path):
    p = tmp_path / "s.json"
    monkeypatch.setattr(D, "_api", lambda cmd, st: {"documents": {"rows": 175}})
    monkeypatch.setattr(D.BR, "_differences", lambda a, b: [GREW])
    monkeypatch.setattr(D.BR, "_present", lambda now: ["documents"])
    p.write_text(json.dumps({"snapshot": {}}), encoding="utf-8")
    out = D.content_check(str(p))
    assert "error" not in out and out["warnings"][0].startswith("the test project's documents")
    p.write_text(json.dumps({"snapshot": {}, "snapshot_idle": True}), encoding="utf-8")
    assert D.content_check(str(p))["error"].startswith("differs: documents")


def test_the_snapshot_waits_for_the_background_first(monkeypatch, tmp_path):
    asked = []

    def api(cmd, st):
        asked.append((cmd, st.get("wait")))
        return {"start": {"sid": "x", "made": [{"what": "a model", "ok": True}]},
                "idle": {"idle": True, "waited": 42}, "snapshot": {"kinds": 1}}[cmd]
    monkeypatch.setattr(D, "_api", api)
    monkeypatch.setattr(D, "version", lambda: "19.6.0")
    path = tmp_path / "state.json"
    out = D.content(str(path))
    assert [a[0] for a in asked] == ["start", "idle", "snapshot"] and asked[1][1] == D.IDLE_WAIT
    assert out["waited"] == 42 and json.loads(path.read_text(encoding="utf-8"))["snapshot_idle"] is True


def test_a_busy_background_is_a_warning_and_the_snapshot_still_taken(monkeypatch, tmp_path):
    monkeypatch.setattr(D, "_api", lambda cmd, st: {"start": {"sid": "x", "made": []},
                                                    "idle": {"idle": False, "error": "the background did not finish"},
                                                    "snapshot": {"kinds": 1}}[cmd])
    monkeypatch.setattr(D, "version", lambda: "19.6.0")
    path = tmp_path / "state.json"
    out = D.content(str(path))
    assert "error" not in out and any("while busy" in w for w in out["warnings"])
    assert json.loads(path.read_text(encoding="utf-8"))["snapshot_idle"] is False


def test_every_content_check_in_the_tests_is_read_with_read_back():
    from pathlib import Path
    here = Path(UT.__file__).parent
    for name, n in (("upgrade_test", 2), ("lifecycle_test", 4), ("releasepack_test", 1)):
        src = (here / f"{name}.py").read_text(encoding="utf-8")
        assert src.count("read_back(code, out,") == n, name
    lt = (here / "lifecycle_test.py").read_text(encoding="utf-8")
    assert 'code != 0, "still there" if code == 0 else "gone"' in lt        # L6's "gone" still wants a failure


# ---------------------------------------------------------------- the release pack's pulls
def test_a_pull_waits_out_the_network_and_says_why(monkeypatch):
    slept, tries = [], []
    monkeypatch.setattr(P, "SLEEP", slept.append)

    def run(args):
        tries.append(args)
        return (1, "") if len(tries) == 1 else (1, "net/http: TLS handshake timeout") if len(tries) == 2 else (0, "ok")
    assert P._pull(run, "ghcr.io/x/eaexplorer-api:19.6.0") == "ok"
    assert slept == [30, 60] and tries[0] == ["docker", "pull", "--quiet", "ghcr.io/x/eaexplorer-api:19.6.0"]


def test_a_pull_that_is_refused_stops_at_once(monkeypatch):
    slept = []
    monkeypatch.setattr(P, "SLEEP", slept.append)
    with pytest.raises(Failure, match="manifest unknown"):
        P._pull(lambda a: (1, "manifest unknown"), "ghcr.io/x/eaexplorer-api:9.9.9")
    assert slept == []


def test_a_pull_gives_up_after_the_last_wait(monkeypatch):
    slept = []
    monkeypatch.setattr(P, "SLEEP", slept.append)
    with pytest.raises(Failure, match="i/o timeout"):
        P._pull(lambda a: (1, "dial tcp: i/o timeout"), "r")
    assert slept == list(P.PULL_WAITS)


def test_the_pack_reads_docker_errors_too():
    import inspect
    src = inspect.getsource(P.make)
    assert "capture_both if run is capture else run" in src and src.count("_pull(pull,") == 2
    assert "r.stderr" in inspect.getsource(P.capture_both)
