"""D1281: the ClamAV container and the check of uploads are two controls on System Admin › Settings › Antivirus (owner,
26 Dec 2026, 10:56: "On the anti virus page give me seperate control to turn the clam av on and off from GUI").
What can be abused here: the setting can only lessen checking (an admin's choice, Super Admin only, as every setting);
a file with a virus is never kept while both are on, and the full test's virus check turns the check on for itself and
puts it back."""

from __future__ import annotations

from pathlib import Path

from eax import antivirus as AV
from eax import settings as ST

ROOT = Path(__file__).resolve().parents[3]


def _set(monkeypatch, container: bool, checks: bool):
    monkeypatch.setattr(AV, "container_on", lambda: container)
    monkeypatch.setattr(AV, "scan_uploads", lambda: checks)
    monkeypatch.setattr(AV, "engine", lambda connect=None: "ClamAV 1.4.1")


def test_the_setting_is_on_by_default():
    assert ST.REGISTRY["antivirus_scan_uploads"][2:4] == ("bool", True)


def test_on_needs_both(monkeypatch):
    for c, k, want in ((True, True, True), (True, False, False), (False, True, False), (False, False, False)):
        _set(monkeypatch, c, k)
        assert AV.on() is want


def test_status_says_which_is_off(monkeypatch):
    _set(monkeypatch, True, False)
    st = AV.status()
    assert st["on"] is False and st["container_on"] is True and st["answering"] is True and "Checking uploads" in st["warning"]
    _set(monkeypatch, False, True)
    st = AV.status()
    assert st["on"] is False and st["container_on"] is False and st["scan_uploads"] is True
    _set(monkeypatch, True, True)
    assert AV.status()["on"] is True


def test_no_check_no_scan(monkeypatch):
    _set(monkeypatch, True, False)
    assert AV.scan(b"x", "a.txt", connect=lambda *a, **k: 1 / 0)["scanned"] is False      # ClamAV never asked


def test_the_page_has_two_controls():
    jsx = (ROOT / "services" / "web" / "src" / "AntivirusAdmin.jsx").read_text(encoding="utf-8")
    assert "ClamAV container: <b>" in jsx and "Check uploads for viruses: <b>" in jsx
    assert '"/api/v1/admin/services/antivirus"' in jsx and "antivirus_scan_uploads" in jsx


def test_the_full_tests_check_turns_the_check_on_and_back():
    from eax.testing import antivirus_check as C
    calls, record = [], []

    def ask(base, method, path, token, body=None, timeout=60, files=None):
        calls.append((method, path, body))
        if path == "/api/v1/antivirus":
            return 200, {}, b'{"on": false, "container_on": true, "scan_uploads": false, "answering": true}'
        if path == "/api/v1/admin/services":
            return 200, {}, b'{"services": [{"key": "antivirus", "on": true}]}'
        return 500, {}, b"stop here"

    import eax.testing.antivirus_check as mod
    orig = mod.ask
    mod.ask = ask
    try:
        C.run("b", {"super-admin": "t", "architect": "t"}, {"project": "p"}, lambda *a: record.append(a), wait=0,
              sleep=lambda s: None)
    finally:
        mod.ask = orig
    puts = [c for c in calls if c[0] == "PUT" and c[1] == "/api/v1/admin/settings"]
    assert puts[0][2] == {"antivirus_scan_uploads": True}
