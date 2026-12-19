"""D1242: virus scanning has its own tab, System admin › Settings › Antivirus (owner, 18 Dec 2026, 22:08: "antivurus
need its own tab").

What can be abused here: the tab reads through GET /api/v1/admin/antivirus, IT and Super Admins only (system.operate);
it lists the names of refused files and their viruses, never the files (which were not kept); the switch and the setting
are the existing Super Admin calls, audited as before."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]
WEB = REPO / "services/web/src"
sys.path.insert(0, str(API))

from eax import antivirus as AV  # noqa: E402


class _Rows:
    def __init__(self, rows=None, scalar=None):
        self._rows, self._scalar = rows or [], scalar

    def mappings(self):
        return self._rows

    def scalar(self):
        return self._scalar


class _Conn:
    def __init__(self):
        self.sql = []

    def execute(self, q, *_a):
        s = str(q)
        self.sql.append(s)
        if "GROUP BY result" in s:
            return _Rows([{"result": "clean", "n": 12}, {"result": "not scanned", "n": 3}, {"result": "infected", "n": 1}])
        if "max(scanned_at)" in s:
            return _Rows(scalar="2026-12-18T20:00:00")
        return _Rows([{"file_name": "eicar.txt", "virus": "Eicar-Test-Signature", "scanned_at": "2026-12-18T20:00:00"}])


def test_the_summary_says_everything_the_tab_shows(monkeypatch):
    monkeypatch.setattr(AV, "status", lambda: {"on": True, "answering": True, "engine": "ClamAV 1.4"})
    monkeypatch.setattr(AV, "when_down", lambda: "keep")
    monkeypatch.setattr(AV.services, "used", lambda key, deployment=None: True)
    got = AV.summary(_Conn())
    assert got["on"] and got["used"] and got["when_down"] == "keep" and got["engine"] == "ClamAV 1.4"
    assert got["counts"] == {"clean": 12, "unchecked": 3, "infected": 1}
    assert got["last_scan_at"] and got["found"] == [{"file_name": "eicar.txt", "virus": "Eicar-Test-Signature",
                                                      "scanned_at": "2026-12-18T20:00:00"}]


def test_nothing_scanned_yet(monkeypatch):
    class Empty(_Conn):
        def execute(self, q, *_a):
            return _Rows([], None)
    monkeypatch.setattr(AV, "status", lambda: {"on": False, "answering": False, "engine": ""})
    got = AV.summary(Empty())
    assert got["counts"] == {"clean": 0, "unchecked": 0, "infected": 0} and got["found"] == [] and got["last_scan_at"] is None


def test_its_api_is_for_it_and_super_admins():
    admin = (API / "eax/api/admin.py").read_text(encoding="utf-8")
    block = admin.split('@blp.route("/admin/antivirus")')[1].split("@blp.route")[0]
    assert '@require_auth("system.operate")' in block and "antivirus.summary(conn)" in block


def test_the_tab_is_in_settings_and_not_in_lite():
    nav = (WEB / "adminNav.js").read_text(encoding="utf-8")
    settings = nav[nav.index('{ key: "settings", label: "Settings"'):nav.index('{ key: "access", label: "People and access"')]
    assert '{ key: "antivirus", label: "Antivirus", ok: () => ops() || can("settings.manage"), roles: IT }' in settings
    assert len(re.findall(r'\{ key: "[a-z-]+", label: "[^"]+", ok:', settings)) <= 8
    assert '"antivirus",' in (WEB / "lite.js").read_text(encoding="utf-8").split("LITE_FROZEN_ADMIN = [")[1].split("];")[0]
    admin = (WEB / "Admin.jsx").read_text(encoding="utf-8")
    assert 'const AntivirusAdminPage = lazy(() => import("./AntivirusAdmin"));' in admin
    assert ': t[0] === "antivirus" ? <AntivirusAdminPage />' in admin


def test_the_tab_switches_sets_and_shows():
    tab = (WEB / "AntivirusAdmin.jsx").read_text(encoding="utf-8")
    assert 'apiFetch("/api/v1/admin/antivirus")' in tab
    assert 'apiFetch("/api/v1/admin/services/antivirus", { method: "PUT", body: JSON.stringify({ on }) })' in tab
    assert 'JSON.stringify({ antivirus_unavailable: v })' in tab
    assert 'disabled={!mine || busy}' in tab and 'disabled={!mine}' in tab and 'const mine = can("settings.manage");' in tab
    for words in ("Scanned clean", "Kept unchecked", "Refused with a virus", "Viruses found", "While ClamAV is not answering"):
        assert words in tab, words


def test_it_has_its_help_and_the_screens_point_to_it():
    cat = json.loads((WEB / "help/catalogue.json").read_text(encoding="utf-8"))
    assert cat["tab:Antivirus"]["how"] and cat["field:While ClamAV is not answering"]
    assert "Settings › Antivirus" in (WEB / "VirusScan.jsx").read_text(encoding="utf-8")
    assert "Settings › Antivirus" in (API / "eax/antivirus.py").read_text(encoding="utf-8")
    from eax import first_run
    assert next(s for s in first_run.STEPS if s[0] == "antivirus")[3] == "#/admin/antivirus"
