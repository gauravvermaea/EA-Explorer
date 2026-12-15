"""D1097 (Release 16.5): the full test of 4 Dec 2026 began while EA Explorer was still loading, with 27,399 pages queued in
Documents on a laptop where OCR is off, and four checks that needed Documents timed out. Fully loaded is now a status (the
header says All up only then), the full test waits for it however long it takes, the OCR switch-off reaches EA
Explorer's own document type, and a report dashboard whose page never opened is tried once more in a new page."""
from __future__ import annotations

from pathlib import Path

from eax import mayan
from eax import startup_status as ss

REPO = Path(__file__).resolve().parents[3]


def test_fully_loaded_waits_for_documents_reading_pages():
    working = {"key": "ocr", "status": "working"}
    got = ss._finish({"parts": [{"status": "up"}], "later": None, "packs": None, "ocr": working})
    assert got["overall"] == "up" and got["loaded"] is False          # usable, not yet fully loaded
    done = ss._finish({"parts": [{"status": "up"}], "later": None, "packs": None, "ocr": {"key": "ocr", "status": "off"}})
    assert done["overall"] == "up" and done["loaded"] is True
    assert ss._finish({"parts": [{"status": "starting"}], "later": None})["loaded"] is False


def test_the_switch_off_reaches_ea_explorers_own_type_made_on_a_fresh_documents(monkeypatch):
    made: list[str] = []
    types = [{"id": 1, "label": "Default"}]

    def fake(method, path, body=None):
        if method == "GET" and path.startswith("/document_types/?"):
            return {"results": list(types)}
        if method == "POST" and path == "/document_types/":
            made.append(body["label"])
            types.append({"id": 7, "label": body["label"]})
            return {"id": 7}
        return {}
    monkeypatch.setattr(mayan, "_json", fake)
    monkeypatch.setitem(mayan._doc_type, "id", None)
    assert mayan.set_auto_ocr(False) == 2                            # Default and EA Explorer's own, made first
    assert made == ["EA Explorer project document"]


def test_the_public_status_says_whether_everything_has_loaded():
    src = (REPO / "services" / "api" / "eax" / "api" / "startup.py").read_text(encoding="utf-8")
    assert '"loaded": out["loaded"]' in src


def test_the_full_test_waits_until_everything_has_loaded_however_long():
    ps = (REPO / "eax.ps1").read_text(encoding="utf-8")
    assert "Wait-All 0" in ps and "[datetime]::MaxValue" in ps and "d.get('loaded') is False" in ps
    sh = (REPO / "eax.sh").read_text(encoding="utf-8")
    assert "wait_all 0" in sh and "d.get('loaded') is False" in sh


def test_all_up_in_the_header_only_when_fully_loaded():
    jsx = (REPO / "services" / "web" / "src" / "StartupStatus.jsx").read_text(encoding="utf-8")
    assert 'p.status === "working" && data.loaded === false' in jsx


def test_a_dashboard_page_that_never_opened_is_tried_once_more():
    src = (REPO / "services" / "api" / "eax" / "testing" / "reports_check.py").read_text(encoding="utf-8")
    i = src.index("def open(self, dash")
    body = src[i:src.index("def shot(self)")]
    assert body.count("self._goto(") == 2 and "self._fresh_page()" in body       # through _goto (the maintenance wait)
