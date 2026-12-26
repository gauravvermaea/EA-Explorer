"""D1279: virus scanning off through the full test except its own test, on again at the end when it was on, and its
state in the start-up list (owner, 26 Dec 2026, 08:51: "when full test starts it should shut down AV. It can turn on AV
for the AV test"; "AV status needs to be shown in this"; "we also need to shut down av container when not in need").

What can be abused here, each tested: a full test cut off leaving virus scanning off for good (the mark puts it on at
the next full test's end); switching it on after a test when it was off before (only when it was on); ClamAV loading its
list holding EA Explorer as not up or not loaded (shown, never counted); Lite showing a scanner it does not have.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import stack as S  # noqa: E402


def _here(monkeypatch, tmp_path, on: bool):
    monkeypatch.setattr(S, "WORK", tmp_path)
    monkeypatch.setattr(S, "say", lambda *a, **k: None)
    state = {"on": on, "calls": []}
    monkeypatch.setattr(S, "service_on", lambda name: state["on"] if name == "antivirus" else True)

    def set_(name, value):
        state["calls"].append((name, value))
        state["on"] = value == "on"
    return state, set_


def test_on_before_the_test_off_through_it_on_after(monkeypatch, tmp_path):
    state, set_ = _here(monkeypatch, tmp_path, True)
    assert S.antivirus_off_for_full_test(set_) is True
    assert state["calls"] == [("antivirus", "off")] and (tmp_path / "tests" / S.AV_MARK).exists()
    S.antivirus_back_after_full_test(set_)
    assert state["calls"][-1] == ("antivirus", "on") and not (tmp_path / "tests" / S.AV_MARK).exists()


def test_off_before_the_test_stays_off(monkeypatch, tmp_path):
    state, set_ = _here(monkeypatch, tmp_path, False)
    assert S.antivirus_off_for_full_test(set_) is False
    S.antivirus_back_after_full_test(set_)
    assert state["calls"] == []


def test_a_cut_off_test_still_puts_it_back(monkeypatch, tmp_path):
    state, set_ = _here(monkeypatch, tmp_path, False)          # left off by a test killed before its end
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / S.AV_MARK).write_text("on\n")
    assert S.antivirus_off_for_full_test(set_) is True and state["calls"] == []
    S.antivirus_back_after_full_test(set_)
    assert state["calls"] == [("antivirus", "on")]


def test_the_full_test_switches_it_off_at_its_start():
    s = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    i = s.index("stack.mark_full_test(True)")
    assert "if stack.antivirus_off_for_full_test():" in s[i:i + 400]
    assert "atexit.register(stack.antivirus_back_after_full_test)" in s[i:i + 500]


def test_its_own_test_switches_it_on_and_off():
    s = (ROOT / "services" / "api" / "eax" / "testing" / "antivirus_check.py").read_text(encoding="utf-8")
    assert "virus scanning switched off again (only when this check switched it on)" in s


def test_switching_off_stops_its_container():
    ops = (ROOT / "services" / "ops" / "ops.py").read_text(encoding="utf-8")
    assert '"antivirus": ("EAX_SERVICE_ANTIVIRUS", ["clamav"])' in ops and 'docker("stop", "--time", "20", c["id"]' in ops
    st = (ROOT / "eaxcli" / "stack.py").read_text(encoding="utf-8")
    assert 'compose(["stop", *names])' in st


def test_the_start_up_list_shows_it(monkeypatch):
    from eax import antivirus as av
    from eax import startup_status as SS
    monkeypatch.delenv("EAX_DEPLOYMENT", raising=False)
    monkeypatch.setattr(av, "status", lambda: {"on": False})
    assert SS._antivirus()["status"] == "off"
    monkeypatch.setattr(av, "status", lambda: {"on": True, "answering": True, "engine": "ClamAV 1.4.1/27490"})
    up = SS._antivirus()
    assert up["status"] == "up" and "ClamAV 1.4.1" in up["detail"] and up["name"] == "Virus scan"
    monkeypatch.setattr(av, "status", lambda: {"on": True, "answering": False, "warning": "not answering"})
    loading = SS._antivirus()
    assert loading["status"] == "working"
    monkeypatch.setenv("EAX_DEPLOYMENT", "lite")
    assert SS._antivirus() is None


def test_loading_its_list_never_holds_ea_explorer_back():
    from eax import startup_status as SS
    data = {"parts": [{"key": "reports", "status": "up"}],
            "antivirus": {"key": "antivirus", "name": "Virus scan", "status": "working"}}
    out = SS._finish(data)
    assert out["overall"] == "up" and out["loaded"] is True and any(p["key"] == "antivirus" for p in out["all"])


def test_the_screen_says_loading():
    jsx = (ROOT / "services" / "web" / "src" / "StartupStatus.jsx").read_text(encoding="utf-8")
    assert 'p.key === "antivirus" && p.status === "working" ? "loading"' in jsx


def test_a_switched_off_container_shows_off_not_starting(monkeypatch):
    # owner, 26 Dec 2026, 10:11: "clam av is starting" with virus scanning off (created, never started, D191)
    from eax import startup_status as SS
    monkeypatch.delenv("EAX_DEPLOYMENT", raising=False)
    assert SS.container_state({"service": "clamav", "state": "created", "status": "Created", "switched_off": True}) == "off"
    assert SS.container_state({"service": "clamav", "state": "exited", "status": "Exited (137)", "switched_off": True}) == "off"
    # created and switched on (reports waiting for its set-up): starting, as before
    assert SS.container_state({"service": "reports", "state": "created", "status": "Created"}) == "starting"
    jsx = (ROOT / "services" / "web" / "src" / "StartupStatus.jsx").read_text(encoding="utf-8")
    assert 'if (c.switched_off && state !== "running") return "off";' in jsx
    ops = (ROOT / "services" / "ops" / "ops.py").read_text(encoding="utf-8")
    assert 'r["switched_off"] = r["service"] in off' in ops


def test_the_ops_helper_marks_the_switched_off_services(monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location("ops_d1279", ROOT / "services" / "ops" / "ops.py")
    ops = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ops)
    laptop = ["EAX_DEPLOYMENT=laptop", "EAX_SERVICE_DRAWIO=off"]
    off = ops.switched_off_services(laptop)
    assert {"clamav", "drawio"} <= off                       # virus scanning off on a laptop by default, drawio set off
    assert "api" not in off and "dms" not in off              # the API serves switches; documents left on
    assert "clamav" not in ops.switched_off_services(laptop + ["EAX_SERVICE_ANTIVIRUS=on"])
    monkeypatch.setattr(ops, "switches", lambda lines=None: 1 / 0)
    assert ops.switched_off_services() == set()               # a config file not readable marks nothing


def test_documents_has_room_for_the_start():
    import yaml
    laptop = yaml.safe_load((ROOT / "deploy" / "compose" / "docker-compose.laptop.yml").read_text(encoding="utf-8"))
    assert laptop["services"]["dms"]["deploy"]["resources"]["limits"]["memory"] == "3584m"


def test_a_test_that_sets_the_local_releases_itself_a():
    # upgrade_test.main and lifecycle_test.main call R.use_local, which writes os.environ directly (D1275)
    os.environ["EAX_RELEASES_LOCAL"] = "/somewhere"


def test_a_test_that_sets_the_local_releases_itself_b():
    assert "EAX_RELEASES_LOCAL" not in os.environ        # put back by the conftest after the test before (D1279)
