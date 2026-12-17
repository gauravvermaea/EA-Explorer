"""D1035 (owner, 1 Dec 2026, 07:28 to 07:31): a start with OCR on read only the documents that came after, not those
already there ("ensure the ocr will index documents before the load"); OCR is now a config file setting,
EAX_DOCUMENTS_OCR, the start value (the screen may change it until the next start), off on a laptop and on elsewhere; and
the start-up list in the header shows how far OCR has got."""
import re
from pathlib import Path

import pytest

from eax import documents_ocr as docr
from eax import mayan
from eax import settings as S
from eax import startup_status as ss

ROOT = Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------- the config file's value
@pytest.mark.parametrize("env,want", [
    ({"EAX_DOCUMENTS_OCR": "on"}, True), ({"EAX_DOCUMENTS_OCR": "OFF"}, False), ({"EAX_DOCUMENTS_OCR": "true"}, True),
    ({"EAX_DOCUMENTS_OCR": "0"}, False), ({"EAX_DOCUMENTS_OCR": "'on'"}, True),
    ({"EAX_DOCUMENTS_OCR": "off", "EAX_DEPLOYMENT": "server"}, False), ({"EAX_DOCUMENTS_OCR": "on", "EAX_DEPLOYMENT": "laptop"}, True),
    ({}, False), ({"EAX_DEPLOYMENT": "laptop"}, False), ({"EAX_DEPLOYMENT": "server"}, True), ({"EAX_DEPLOYMENT": "cloud"}, True),
    ({"EAX_DOCUMENTS_OCR": "maybe", "EAX_DEPLOYMENT": "server"}, True), ({"EAX_DOCUMENTS_OCR": "", "EAX_DEPLOYMENT": "laptop"}, False),
])
def test_the_config_file_decides_and_otherwise_the_kind_of_installation(env, want):
    assert docr.env_choice(env) is want


def test_the_templates_say_off_on_a_laptop_and_on_on_a_server():
    t = ROOT / "deploy" / "templates"
    assert re.search(r"^EAX_DOCUMENTS_OCR=off$", (t / "eaexplorer.laptop.env").read_text(encoding="utf-8"), re.M)
    assert re.search(r"^EAX_DOCUMENTS_OCR=on$", (t / "eaexplorer.server.env").read_text(encoding="utf-8"), re.M)


# ---------------------------------------------------------------- applied at the start, before the packs
@pytest.fixture
def start(monkeypatch):
    seen = {"stored": [], "types": [], "asked": 0, "cleared": 0, "state": {}}
    monkeypatch.setattr(S, "store", lambda conn, clean: seen["stored"].append(clean))
    monkeypatch.setattr(mayan, "set_auto_ocr", lambda on: seen["types"].append(on) or 3)

    def ocr_existing():
        seen["asked"] += 1
        return 120
    monkeypatch.setattr(mayan, "ocr_existing", ocr_existing)
    monkeypatch.setattr(docr, "clear", lambda: 7)
    monkeypatch.setattr(docr, "_read", lambda conn: seen["state"])
    monkeypatch.setattr(docr, "_write", lambda conn, st: seen.__setitem__("state", st))
    return seen


def test_on_asks_the_documents_already_there_once(start):
    docr.start_pending(None)                                  # a start (D1044)
    said = docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "on"})
    assert start["stored"] == [{"documents_ocr": True}] and start["types"] == [True] and start["asked"] == 1
    assert "120 document(s) already there asked to be read" in said and start["state"]["existing_asked"] is True
    docr.start_pending(None)                                  # a start (D1044)
    said = docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "on"})       # the next start: not asked again
    assert start["asked"] == 1 and "asked before" in said


def test_off_clears_the_waiting_jobs_and_a_later_on_asks_again(start):
    docr.start_pending(None)                                  # a start (D1044)
    docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "on"})
    docr.start_pending(None)                                  # a start (D1044)
    said = docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "off"})
    assert start["types"][-1] is False and "7 OCR job(s) waiting cleared" in said and start["state"]["state"] == "off"
    docr.start_pending(None)                                  # a start (D1044)
    docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "on"})
    assert start["asked"] == 2                                              # switched on again: everything read again


def test_a_laptop_without_the_setting_is_off(start):
    docr.start_pending(None)                                  # a start (D1044)
    said = docr.apply_at_start(None, {"EAX_DEPLOYMENT": "laptop"})
    assert start["stored"] == [{"documents_ocr": False}] and start["asked"] == 0 and "OCR off" in said


def test_it_is_applied_before_the_packs_load():
    src = (ROOT / "services/api/eax/industry_packs.py").read_text(encoding="utf-8")
    body = src[src.index("def load_shipped_each("):]
    assert body.index("docr.apply_at_start(c)") < body.index("out = load_folder(")
    assert "mayan.apply_ocr(" not in body


def test_the_screen_says_the_config_file_sets_it_at_every_start():
    assert "EAX_DOCUMENTS_OCR" in S.REGISTRY["documents_ocr"][5]


# ---------------------------------------------------------------- the start-up list
def _status(monkeypatch, st):
    monkeypatch.setattr(docr, "status", lambda conn, values: st)
    monkeypatch.setattr(S, "values", lambda conn=None: {})
    monkeypatch.setattr(docr, "queue", lambda: {})   # never the live broker: a running Documents may have pages queued (D1215)
    return ss._ocr(None)


def test_the_list_shows_how_far_ocr_has_got(monkeypatch):
    p = _status(monkeypatch, {"on": True, "state": "running", "words": "37% done, 1200 page(s) to go", "documents": 500,
                              "waiting": 1200, "parked": 0, "percent": 37})
    assert p["key"] == "ocr" and p["status"] == "working" and p["percent"] == 37
    assert p["detail"] == "37% done, 1200 page(s) to go; 500 document(s) asked to be read"


def test_working_is_never_counted_as_starting(monkeypatch):
    p = _status(monkeypatch, {"on": True, "state": "running", "words": "x", "documents": 1, "waiting": 5, "parked": 0,
                              "percent": 10})
    got = ss._finish({"parts": [{"status": "up"}], "later": None, "packs": None, "ocr": p})
    assert got["overall"] == "up" and p in got["all"]


def test_off_and_done_and_unreadable(monkeypatch):
    off = _status(monkeypatch, {"on": False, "state": "off", "words": "OCR is off", "documents": None, "waiting": 0,
                                "parked": 0, "percent": 0})
    assert off["status"] == "off" and "EAX_DOCUMENTS_OCR" in off["detail"]
    done = _status(monkeypatch, {"on": True, "state": "done", "words": "every page read", "documents": 9, "waiting": 0,
                                 "parked": 0, "percent": 100})
    assert done["status"] == "up"

    def broken(conn, values):
        raise RuntimeError("no settings table yet")
    monkeypatch.setattr(docr, "status", broken)
    assert ss._ocr(None) is None


def test_the_header_shows_working_with_its_percent():
    jsx = (ROOT / "services/web/src/StartupStatus.jsx").read_text(encoding="utf-8")
    assert 'working: "amber"' in jsx and 'working: "working"' in jsx
    assert 'p.key === "ocr" && p.status === "working" ? `${p.percent || 0}% done`' in jsx
    assert 'p.status === "starting" || p.status === "down" || p.status === "warning"' in jsx   # working is not "to look at"
