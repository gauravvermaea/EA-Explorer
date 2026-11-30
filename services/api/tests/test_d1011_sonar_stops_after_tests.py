"""D1011 (owner, 29 Nov 2026, 22:07: "moving forward ensure sonar stops after tests are done"): SonarQube is removed when
its scan ends (eax test sonar, the full test's step), checked gone, and removed at the start and at the end of a full
test however it ends, unless a scan is running at that moment; its data is kept."""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eaxcli import sonar as S  # noqa: E402

RM = ["--profile", "test", "rm", "-sf", "sonarqube"]


def _fake(monkeypatch, there: list[bool]):
    """compose records; docker ps answers from `there` (one answer per look, the last one repeated)."""
    calls, looks = [], list(there)
    monkeypatch.setattr(S, "compose", lambda args, **k: calls.append(args) or 0)
    monkeypatch.setattr(S, "capture", lambda args: (0, "eaxexplorer-sonarqube-1\n" if (looks.pop(0) if len(looks) > 1
                                                                                         else looks[0]) else ""))
    monkeypatch.setattr(S, "project_name", lambda: "eaxexplorer")
    return calls


def test_stop_removes_sonarqube_and_checks_it_is_gone(monkeypatch):
    calls = _fake(monkeypatch, [False])
    assert S.stop() is True and calls == [RM]


def test_stop_tries_once_more_and_says_how_when_it_is_still_there(monkeypatch, capsys):
    calls = _fake(monkeypatch, [True, False])
    assert S.stop() is True and calls == [RM, RM]
    calls = _fake(monkeypatch, [True])
    said = []
    monkeypatch.setattr(S, "warn", lambda m: said.append(m))
    assert S.stop() is False and calls == [RM, RM]
    assert "docker rm -f eaxexplorer-sonarqube-1" in said[0] and "data is kept" in said[0]


def test_docker_not_answering_is_not_taken_for_gone_or_there(monkeypatch):
    monkeypatch.setattr(S, "capture", lambda args: (127, ""))
    assert S.running() is None


def test_after_tests_removes_a_sonarqube_left_running(monkeypatch, tmp_path):
    monkeypatch.setattr(S, "LOCK", tmp_path / "running")
    calls = _fake(monkeypatch, [True, False])
    S.after_tests()
    assert calls == [RM]


def test_after_tests_leaves_a_scan_that_is_running_now(monkeypatch, tmp_path):
    lock = tmp_path / "running"
    lock.write_text(f"{time.time()} 1\n")
    monkeypatch.setattr(S, "LOCK", lock)
    calls = _fake(monkeypatch, [True])
    S.after_tests()
    assert calls == []
    lock.write_text(f"{time.time() - (S.LOCK_HOURS + 1) * 3600} 1\n")       # a lock left by a scan that stopped
    S.after_tests()
    assert calls == [RM, RM]                                                  # still there: tried twice, then said


def test_after_tests_does_nothing_when_sonarqube_is_not_there(monkeypatch, tmp_path):
    monkeypatch.setattr(S, "LOCK", tmp_path / "running")
    calls = _fake(monkeypatch, [False])
    S.after_tests()
    assert calls == []


def test_the_scan_ends_by_stopping_sonarqube_unless_kept_or_open():
    src = (ROOT / "eaxcli/sonar.py").read_text(encoding="utf-8")
    block = src.split("def _scan(")[1]
    assert 'if "--keep" not in rest and "--open" not in rest:\n            stop()' in block
    assert block.index("finally:") < block.index("stop()")


def test_the_full_test_removes_sonarqube_at_its_start_and_at_its_end_however_it_ends():
    src = (ROOT / "eaxcli/main.py").read_text(encoding="utf-8")
    block = src.split('elif command == "test":')[1].split('elif command == "standby":')[0]
    start = block.index("_sonar.after_tests()")
    assert start < block.index("preflight.check()")                          # before anything else of the full test
    assert "atexit.register(_sonar.after_tests)" in block                    # a failure or Ctrl+C
    assert block.index("_sonar.after_tests()               # SonarQube stops") < block.index("return full_summary(steps, began)")
