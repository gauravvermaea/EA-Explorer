"""D1292: no warning banner when virus scanning was switched off by someone (owner, 27 Dec 2026, 06:42: "if clamav has
stopped because the user has stopped it, please do not show the red banner"). Off is always someone's choice: the ClamAV
container switched off (EAX_SERVICE_ANTIVIRUS) or the check of uploads (antivirus_scan_uploads); both say chosen, and
the file screens and the Antivirus page show no banner for it. Uploads still go by antivirus_unavailable when ClamAV
is on but not answering. What can be abused here: nothing: a banner not shown; what is scanned is unchanged."""

from __future__ import annotations

from pathlib import Path

from eax import antivirus as AV

ROOT = Path(__file__).resolve().parents[3]


def test_switched_off_is_chosen(monkeypatch):
    monkeypatch.setattr(AV, "container_on", lambda: False)
    monkeypatch.setattr(AV, "scan_uploads", lambda: True)
    assert AV.status()["chosen"] is True
    monkeypatch.setattr(AV, "container_on", lambda: True)
    monkeypatch.setattr(AV, "scan_uploads", lambda: False)
    monkeypatch.setattr(AV, "engine", lambda connect=None: "ClamAV 1.4")
    assert AV.status()["chosen"] is True
    monkeypatch.setattr(AV, "scan_uploads", lambda: True)
    assert not AV.status().get("chosen")


def test_no_banner_on_the_screens():
    web = ROOT / "services" / "web" / "src"
    assert "if (!scan || scan.on || scan.chosen) return null;" in (web / "VirusScan.jsx").read_text(encoding="utf-8")
    assert "d.warning && !d.chosen &&" in (web / "AntivirusAdmin.jsx").read_text(encoding="utf-8")
    api = ROOT / "services" / "api" / "eax"
    for f in ("other_uploads.py", "projects.py"):
        assert '"chosen": not antivirus.on()' in (api / f).read_text(encoding="utf-8")
