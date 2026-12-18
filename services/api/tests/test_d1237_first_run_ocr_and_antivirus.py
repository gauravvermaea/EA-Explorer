"""D1237: the first-run setup on the home page asks to turn on OCR and antivirus (owner, 18 Dec 2026, 19:59: "When we do
a first time clean-restart the system shows a set of tasks to that add 1. Turn on OCR 2. Turn on antivirus").

What can be abused here: the switch is the same as System admin > System (PUT /api/v1/admin/services/antivirus):
Super Admins only (settings.manage) and audited; the home page only shows it to those who may use it."""

from __future__ import annotations

from pathlib import Path

import pytest

from eax import first_run, services

API = Path(__file__).resolve().parents[1]
WEB = API.parent / "web" / "src"


class _User:
    def __init__(self, name, roles):
        self.username, self.roles = name, roles


def _keys(monkeypatch, used: bool, on: bool) -> dict:
    monkeypatch.setattr(first_run, "_state", lambda conn: {"done": False, "marked": {}})
    monkeypatch.setattr(first_run, "_seen", lambda conn: {"antivirus": on})
    monkeypatch.setattr(services, "used", lambda key, deployment=None: used)
    out = first_run.status(None, _User("admin", ["super-admin"]))
    return {s["key"]: s for s in out["steps"]}


def test_both_steps_named_as_the_owner_asked():
    labels = {k: label for k, label, *_ in first_run.STEPS}
    assert labels["ocr"].startswith("Turn on OCR") and labels["antivirus"].startswith("Turn on antivirus")
    keys = [k for k, *_ in first_run.STEPS]
    assert keys.index("antivirus") == keys.index("ocr") + 1


@pytest.mark.parametrize("on", [True, False])
def test_done_when_scanning_is_on(monkeypatch, on):
    steps = _keys(monkeypatch, used=True, on=on)
    assert steps["antivirus"]["done"] is on and steps["antivirus"]["seen"] is on


def test_not_offered_where_there_is_no_antivirus(monkeypatch):
    steps = _keys(monkeypatch, used=False, on=False)
    assert "antivirus" not in steps and "ocr" in steps


def test_seen_from_the_service_switch():
    src = (API / "eax" / "first_run.py").read_text(encoding="utf-8")
    assert 'seen["antivirus"] = sv.enabled("antivirus")' in src


def test_the_home_page_switches_it_like_the_system_screen():
    web = (WEB / "GuidedWizards.jsx").read_text(encoding="utf-8")
    assert 'apiFetch("/api/v1/admin/services/antivirus", { method: "PUT", body: JSON.stringify({ on: v }) })' in web
    assert '{s.key === "antivirus" && <AntivirusChoice' in web
    assert 'if (on === null || !can("settings.manage")) return null;' in web.split("function AntivirusChoice")[1]
    admin = (API / "eax" / "api" / "admin.py").read_text(encoding="utf-8")
    put = admin.split('@blp.route("/admin/services/<key>")')[1].split("@blp.route")[0]
    assert '@require_auth("settings.manage")' in put and 'action="system.service"' in put
