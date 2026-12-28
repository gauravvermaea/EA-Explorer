"""D1311: no red banner for a container switched off in the config file (ClamAV off).

The owner, 27 Dec 2026, 19:29, with a screenshot of "Not working: Container clamav has stopped; Container clamav is
unhealthy (its health check fails)": "clam av shows red banner, when its off. I had asked to fix this". D1292 took the
warning off the file screens and the Antivirus page; this banner is the container watch's alerts (services/ops/
hostwatch.py), which still counted a switched-off ClamAV as stopped and unhealthy. Now a container marked switched_off
(ops.containers, D1279) is never an alert, and an alert already open for it goes quietly, with no "working again".
What can be abused: nothing; switching a part off already needs System Admin, and a part switched on that stops is
still an alert.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]


@pytest.fixture()
def hw(tmp_path):
    sys.path.insert(0, str(REPO / "services" / "ops"))
    spec = importlib.util.spec_from_file_location("hostwatch_d1311", REPO / "services" / "ops" / "hostwatch.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.STATE_FILE = str(tmp_path / "alerts.json")
    mod.HISTORY_FILE = str(tmp_path / "history.jsonl")
    mod.hooks.update(values=lambda: {}, console_on=lambda: True, token="t")
    return mod


OFF = {"key": "clamav", "service": "clamav", "state": "exited", "exit_code": 0, "health": "unhealthy",
       "status": "Exited (0) 2 hours ago", "switched_off": True}


def test_switched_off_and_stopped_is_no_alert(hw):
    assert hw.assess([OFF]) == []


def test_switched_off_but_still_running_or_restarting_is_no_alert(hw):
    assert hw.assess([{**OFF, "state": "running"}, {**OFF, "key": "x", "service": "x", "state": "restarting"}]) == []


def test_switched_on_and_stopped_is_still_an_alert(hw):
    kinds = {p["kind"] for p in hw.assess([{**OFF, "switched_off": False}])}
    assert kinds == {"stopped", "unhealthy"}
    assert {p["kind"] for p in hw.assess([{k: v for k, v in OFF.items() if k != "switched_off"}])} == {"stopped", "unhealthy"}


def test_other_containers_still_watched(hw):
    rows = [OFF, {"key": "api", "service": "api", "state": "exited", "exit_code": 1}]
    assert [(p["service"], p["kind"]) for p in hw.assess(rows)] == [("api", "stopped")]


def test_an_open_alert_goes_quietly(hw):
    open_ = {"clamav:stopped": {"service": "clamav", "kind": "stopped", "since": 1, "told": 1, "times": 1},
             "clamav:unhealthy": {"service": "clamav", "kind": "unhealthy", "since": 1, "told": 1, "times": 1},
             "api:stopped": {"service": "api", "kind": "stopped", "since": 1, "told": 1, "times": 1}}
    gone = hw.drop_switched_off(open_, [OFF, {"key": "api", "service": "api", "switched_off": False}])
    assert sorted(gone) == ["clamav:stopped", "clamav:unhealthy"] and list(open_) == ["api:stopped"]
    # nothing left to recover for ClamAV: no "working again" told
    events = hw.step(hw.assess([OFF]), open_, 100, 60)
    assert not [e for e in events if e["service"] == "clamav"]


def test_the_watch_drops_them_before_it_tells():
    src = (REPO / "services" / "ops" / "hostwatch.py").read_text(encoding="utf-8")
    i = src.index("def watch_once")
    body = src[i:src.index("\ndef ", i + 10)]
    assert body.index("drop_switched_off(s[\"open\"], rows)") < body.index("events = step(problems, s[\"open\"]")


def test_the_container_list_marks_them():
    src = (REPO / "services" / "ops" / "ops.py").read_text(encoding="utf-8")
    assert 'r["switched_off"] = r["service"] in off' in src
    assert '"antivirus": ("EAX_SERVICE_ANTIVIRUS", ["clamav"])' in src
