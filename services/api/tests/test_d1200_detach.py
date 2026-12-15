"""D1200 (owner, 15 Dec 2026, 11:35: "please write ... detach"): eax test full --detach starts the full test on its own,
its output in a log, and returns; eax test status says whether it still runs and shows the log's last lines."""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import detach as D  # noqa: E402


class Proc:
    pid = 4242


def test_the_command_is_the_full_test_a_person_types_without_detach():
    win = D.full_command(["full", "--no-upgrade", "--detach"], Path("C:/EA"), windows=True)
    assert win[:5] == ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
    assert win[5].endswith("eax.ps1") and win[6:] == ["test", "full", "--no-upgrade"]
    assert D.full_command(["full", "--detach"], Path("/srv/ea"), windows=False) == ["bash", "/srv/ea/eax.sh", "test", "full"]


def test_detach_starts_it_asking_nothing_and_writes_where_its_log_is(tmp_path, monkeypatch):
    seen = {}

    def popen(cmd, **kw):
        seen.update(cmd=cmd, **kw)
        return Proc()
    monkeypatch.setattr(D, "running", lambda pid, run=None: False)
    when = datetime(2026, 12, 15, 20, 0, tzinfo=UTC)
    assert D.start(["full", "--detach"], work=tmp_path, popen=popen, now=when) == 0
    assert seen["env"]["EAX_NONINTERACTIVE"] == "1" and seen["env"]["EAX_NO_BROWSER"] == "1"
    assert "--detach" not in seen["cmd"] and seen["cmd"][-2:] == ["test", "full"]
    st = json.loads((tmp_path / "tests" / "full-detached.json").read_text(encoding="utf-8"))
    assert st["pid"] == 4242 and st["log"].endswith("full-detached-20261215T200000Z.log")


def test_a_second_detach_while_one_runs_starts_nothing(tmp_path, monkeypatch):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "full-detached.json").write_text(json.dumps({"pid": 7, "started": "x"}), encoding="utf-8")
    monkeypatch.setattr(D, "running", lambda pid, run=None: True)
    started = []
    assert D.start(["full", "--detach"], work=tmp_path, popen=lambda *a, **k: started.append(a)) == 1 and not started


def test_status_says_running_or_ended_with_the_log_and_the_summary(tmp_path, capsys):
    assert D.status(work=tmp_path) == 1                                   # nothing started this way
    tests = tmp_path / "tests"
    tests.mkdir()
    log = tests / "full-detached-20261215T200000Z.log"
    log.write_text("\n".join(f"line {i}" for i in range(40)), encoding="utf-8")
    (tests / "full-detached.json").write_text(json.dumps({"pid": 5, "log": str(log), "command": "test full",
                                                         "started": "2026-12-15T20:00:00+00:00"}), encoding="utf-8")
    assert D.status(work=tmp_path, alive=lambda pid: True) == 0
    out = capsys.readouterr().out
    assert "RUNNING" in out and "line 39" in out and "line 10" not in out
    (tests / "full-20261215T190000Z").mkdir()                             # an earlier run's: not this one's
    (tests / "full-20261215T200514Z").mkdir()
    D.status(work=tmp_path, alive=lambda pid: False)
    out = capsys.readouterr().out
    assert "ENDED" in out and "full-20261215T200514Z" in out


def test_eax_routes_test_status_to_the_command_on_the_computer():
    assert '$RestArgs[0] -eq "status"' in (REPO / "eax.ps1").read_text(encoding="utf-8")
    assert '*" test status "*' in (REPO / "eax.sh").read_text(encoding="utf-8")
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'detach.start(rest)' in main and 'detach.status()' in main
