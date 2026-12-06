"""SonarQube that does not come up is shown and started afresh once (owner, 6 Dec 2026, 07:28: "Check and fix sonar
qube"; D1105): the full tests of 4 and 5 Dec 2026 said "SonarQube is not ready". The scan pulls the newest SonarQube
each time, onto the data an older one left, whose embedded database it cannot upgrade; its own data is only its scans,
so the scan now shows SonarQube's last words, deletes that data and tries once more, by itself."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from eaxcli import sonar as S  # noqa: E402
from eaxcli.core import Failure  # noqa: E402


def _fake(monkeypatch, tmp_path, prepares: list[int]):
    calls = {"compose": [], "reset": 0}
    token = tmp_path / "token"

    def compose(args, no_throw=False):
        calls["compose"].append(list(args))
        if "prepare" in args:
            got = prepares.pop(0)
            if got == 0:
                token.write_text("t", encoding="utf-8")
            return got
        return 0

    def reset():
        calls["reset"] += 1
    monkeypatch.setattr(S, "compose", compose)
    monkeypatch.setattr(S, "capture", lambda *a, **k: (0, ""))
    monkeypatch.setattr(S, "reset", reset)
    monkeypatch.setattr(S, "stop", lambda: True)
    monkeypatch.setattr(S, "TOKEN", token)
    monkeypatch.setattr(S, "compose_args", lambda args: list(args))
    monkeypatch.setattr(S, "start_args", lambda rest: ["up", "-d", "sonarqube"])
    monkeypatch.setattr(S, "runner", lambda args: ["run", "testrunner", *args])
    monkeypatch.setattr(S, "scanner_args", lambda: ["run", "sonar-scanner"])
    return calls


def test_not_ready_shows_its_logs_and_starts_afresh_once(monkeypatch, tmp_path):
    calls = _fake(monkeypatch, tmp_path, [2, 0])
    assert S._scan([]) == 0
    assert calls["reset"] == 1
    assert any("logs" in c and "sonarqube" in c for c in calls["compose"])


def test_still_not_ready_afresh_fails_saying_so(monkeypatch, tmp_path):
    calls = _fake(monkeypatch, tmp_path, [2, 2])
    with pytest.raises(Failure, match="even started afresh"):
        S._scan([])
    assert calls["reset"] == 1 and sum("logs" in c for c in calls["compose"]) == 2


def test_ready_at_once_touches_nothing(monkeypatch, tmp_path):
    calls = _fake(monkeypatch, tmp_path, [0])
    assert S._scan([]) == 0 and calls["reset"] == 0
