"""D1317 and D1318: the two faults of the upgrade test of the full test of 27 Dec 2026.

The owner, 28 Dec 2026, 06:25: "FAIL 19.0.1 straight to 19.6.0: at 19.6.0: the version there is 19.6.0: it is 19.5.0
... check what else failed"; 06:31: "yes please fix everything".
D1317: both paths from 19.0.1 stopped at their first step, 19.0.1 -> 19.5.0, with "[WinError 5] Access is denied:
...\\work\\updates\\current.tmp -> ...\\current.json": Windows refuses to rename over a file another program holds for a
moment (the operations helper reading the update's state through Docker's file sharing, or the antivirus). The rename
is now tried again for a few seconds, in the updater on the host and in the operations helper.
D1318: 19.5.0 -> 19.6.0: eax update --to 19.6.0 found nothing newer to offer and ended as a success, so eax upgrade
counted "the upgrade to 19.6.0" as passed in 0 minutes with nothing updated. Asked for a version that is not offered,
eax update now says so and ends as not done.
What can be abused: nothing new; the same files written, the same versions offered.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import updater as U  # noqa: E402


# ---------------------------------------------------------------- D1317: the rename tried again
def test_a_moments_hold_is_waited_out(tmp_path, monkeypatch):
    calls = []
    real = U.os.replace

    def flaky(a, b):
        calls.append(1)
        if len(calls) < 4:
            raise PermissionError(13, "[WinError 5] Access is denied")
        return real(a, b)

    monkeypatch.setattr(U.os, "replace", flaky)
    U.write_json(tmp_path / "updates" / "current.json", {"status": "running"})
    assert json.loads((tmp_path / "updates" / "current.json").read_text(encoding="utf-8")) == {"status": "running"}
    assert len(calls) == 4


def test_the_pause_between_tries(tmp_path, monkeypatch):
    slept = []
    n = {"i": 0}

    def flaky(a, b):
        n["i"] += 1
        if n["i"] < 3:
            raise PermissionError("held")
    monkeypatch.setattr(U.os, "replace", flaky)
    U.replace(tmp_path / "a.tmp", tmp_path / "a.json", sleep=slept.append)
    assert slept == [U.REPLACE_PAUSE, U.REPLACE_PAUSE]


def test_a_file_held_for_good_still_fails(tmp_path, monkeypatch):
    def held(a, b):
        raise PermissionError("[WinError 5] Access is denied")
    monkeypatch.setattr(U.os, "replace", held)
    slept = []
    with pytest.raises(PermissionError):
        U.replace(tmp_path / "a.tmp", tmp_path / "a.json", tries=5, sleep=slept.append)
    assert len(slept) == 4


def test_other_errors_are_not_waited_on(tmp_path, monkeypatch):
    def gone(a, b):
        raise FileNotFoundError("no such file")
    monkeypatch.setattr(U.os, "replace", gone)
    slept = []
    with pytest.raises(FileNotFoundError):
        U.replace(tmp_path / "a.tmp", tmp_path / "a.json", sleep=slept.append)
    assert slept == []


def test_a_few_seconds_in_all():
    assert 3 <= U.REPLACE_TRIES * U.REPLACE_PAUSE <= 10


def _ops(tmp_path, monkeypatch):
    monkeypatch.setenv("EAX_WORK_MOUNT", str(tmp_path / "work"))
    monkeypatch.setenv("EAX_REPO_MOUNT", str(REPO))
    spec = importlib.util.spec_from_file_location("ops_updates_d1317", REPO / "services" / "ops" / "updates.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_operations_helper_waits_it_out_too(tmp_path, monkeypatch):
    m = _ops(tmp_path, monkeypatch)
    real, n = m.os.replace, {"i": 0}

    def flaky(a, b):
        n["i"] += 1
        if n["i"] < 3:
            raise PermissionError("held")
        return real(a, b)
    monkeypatch.setattr(m.os, "replace", flaky)
    monkeypatch.setattr(m.time, "sleep", lambda s: None)
    m._write("current.json", {"status": "running"})
    assert m._read("current.json") == {"status": "running"} and n["i"] == 3


# ---------------------------------------------------------------- D1318: asked for a version not offered
def _cli_with(m, monkeypatch, offered):
    monkeypatch.setattr(m, "versions", lambda ch: {"versions": offered, "installed": {"version": "19.5.0"}})
    out = []
    monkeypatch.setattr("builtins.print", lambda *a, **k: out.append(" ".join(str(x) for x in a)))
    return out


def test_asked_for_a_version_not_offered_is_not_a_success(tmp_path, monkeypatch):
    m = _ops(tmp_path, monkeypatch)
    out = _cli_with(m, monkeypatch, [])
    assert m.cli(["--channel", "rc", "--to", "19.6.0", "--yes"]) == 1
    assert "Nothing newer on rc: 19.5.0 is the newest." in out
    assert "19.6.0 is not offered on rc: nothing was updated." in out


def test_nothing_newer_without_a_version_asked_for_is_still_fine(tmp_path, monkeypatch):
    m = _ops(tmp_path, monkeypatch)
    _cli_with(m, monkeypatch, [])
    assert m.cli(["--channel", "rc", "--yes"]) == 0


def test_upgrade_then_stops_at_the_step_not_at_the_version_check():
    src = (REPO / "eaxcli" / "upgrade.py").read_text(encoding="utf-8")
    assert 'if not self.step(f"the upgrade to {p.version}", ["update", *how, "--to", p.version, "--yes"]):' in src
