"""D1044 (owner, 1 Dec 2026, 14:16: "we need a test to check OCR case, can you build automated and I will run it. We can have
a seperate suite just for OCR"): eax test ocr, a suite of its own; and the bug found building it: the packs job applied the
config file's EAX_DOCUMENTS_OCR every 10 minutes while the packs loaded, so a change made on the screen went back. Now it is
applied once a start (start_pending, then the first load that reaches Documents)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import ocr_test as T  # noqa: E402

from eax import documents_ocr as docr  # noqa: E402
from eax import mayan  # noqa: E402
from eax import settings as S  # noqa: E402


# ---------------------------------------------------------------- applied once a start
@pytest.fixture
def start(monkeypatch):
    seen = {"stored": [], "types": [], "asked": 0, "state": {}}
    monkeypatch.setattr(S, "store", lambda conn, clean: seen["stored"].append(clean))
    monkeypatch.setattr(mayan, "set_auto_ocr", lambda on: seen["types"].append(on) or 3)
    monkeypatch.setattr(mayan, "ocr_existing", lambda: seen.__setitem__("asked", seen["asked"] + 1) or 5)
    monkeypatch.setattr(docr, "clear", lambda: 0)
    monkeypatch.setattr(docr, "_read", lambda conn: dict(seen["state"]))
    monkeypatch.setattr(docr, "_write", lambda conn, st: seen.__setitem__("state", st))
    return seen


def test_the_first_load_of_a_start_applies_it(start):
    docr.start_pending(None)
    said = docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "on"})
    assert start["types"] == [True] and start["asked"] == 1 and "asked to be read" in said
    assert not start["state"].get("apply_pending")


def test_a_later_packs_run_in_the_same_start_leaves_the_screens_choice(start):
    docr.start_pending(None)
    docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "off"})
    said = docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "off"})        # the job, 10 minutes later
    assert start["types"] == [False] and start["stored"] == [{"documents_ocr": False}] and "already applied" in said


def test_nothing_is_applied_without_a_start(start):
    said = docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "on"})
    assert start["types"] == [] and start["stored"] == [] and "already applied" in said


def test_on_again_after_asked_clears_the_mark(start):
    start["state"] = {"existing_asked": True}
    docr.start_pending(None)
    said = docr.apply_at_start(None, {"EAX_DOCUMENTS_OCR": "on"})
    assert "asked before" in said and start["asked"] == 0 and start["state"]["apply_pending"] is False


def test_a_start_marks_it_before_the_load():
    src = (REPO / "services/api/eax/industry_packs.py").read_text(encoding="utf-8")
    body = src[src.index("def load_shipped_each("):]
    assert 'if actor == "system:seed":' in body
    assert body.index("docr.start_pending(c)") < body.index("docr.apply_at_start(c)") < body.index("out = load_folder(")
    assert 'ip.load_shipped_each("system:seed")' in (REPO / "services/api/eax/seed/later.py").read_text(encoding="utf-8")


# ---------------------------------------------------------------- the suite
def _ocr(tmp_path, answers: dict, eax=None):
    calls: list = []

    def api(cmd, state):
        calls.append((cmd, state))
        a = answers[cmd]
        return a.pop(0) if isinstance(a, list) else a
    o = T.Ocr(tmp_path / "r", api=api, eax=eax or (lambda args, s: (0, "ok")), clock=iter(range(0, 10**7, 20)).__next__,
              sleep=lambda s: None)
    return o, calls


ON = {"env": True, "env_raw": "on", "setting": True, "deployment": "laptop",
      "progress": {"existing_asked": True, "state": "running", "documents": 28, "started_at": "2026-12-01T10:00:00+00:00"},
      "types": [{"id": 1, "label": "EA Explorer project document", "auto_ocr": True}],
      "queue": {"waiting": 40, "parked": 0}, "startup": {"status": "working", "detail": "10% done"}, "packs": {"state": "up"}}
GOOD = {"start": ON, "again": {"before": True, "after": True, "said": "already applied", "touched": []},
        "window": {"parked_probe": True, "status_parked": "parked", "back": True, "left_parked": [], "probe_gone": True},
        "read": {"document": 77, "asked": True, "ahead": {"waiting": 40}},
        "wait": [{"where": "not read yet", "found": []}, {"all": True, "found": ["QUOKKA", "7319"]}],
        "finish": {"deleted": True}}


def _fresh(d):
    import copy
    return copy.deepcopy(d)


def test_everything_right_passes(tmp_path):
    o, calls = _ocr(tmp_path, _fresh(GOOD))
    T.run(o)
    rep = T.report(o)
    assert rep["passed"] and rep["counts"]["failed"] == 0, o.results
    assert [r["case"] for r in o.results] == ["O1", "O2", "O3", "O4", "O5", "O6", "O7", "O8"]
    assert ("finish", {"document": 77}) in calls
    assert "| O7 a scanned page of the test's own is read | pass |" in (tmp_path / "r" / "report.md").read_text(encoding="utf-8")


def test_the_case_of_1_december_fails_on_a_restart(tmp_path):
    """OCR on in the config file, eax down then up: the setting stayed off and nothing was asked."""
    a = _fresh(GOOD)
    a["start"] = {**ON, "setting": False, "progress": {}, "types": [{"id": 1, "label": "t", "auto_ocr": False}],
                  "startup": {"status": "off"}}
    o, _ = _ocr(tmp_path, a)
    T.run(o, restart=True)
    by = {r["case"]: r["ok"] for r in o.results if r["name"] != "O1 EA Explorer restarted (eax restart --wait-all)"}
    assert by["O1"] is False and by["O2"] is True and not T.report(o)["passed"]   # the types follow the setting, both off


def test_without_a_restart_a_screen_change_is_a_warning(tmp_path):
    a = _fresh(GOOD)
    a["start"] = {**ON, "setting": False, "types": [{"id": 1, "label": "t", "auto_ocr": False}], "queue": {},
                  "startup": {"status": "off"}}
    o, _ = _ocr(tmp_path, a)
    T.run(o)
    assert o.results[0]["ok"] == T.WARN and "--restart" in o.results[0]["detail"]


def test_a_type_not_reading_and_a_wrong_line_fail(tmp_path):
    a = _fresh(GOOD)
    a["start"] = {**ON, "types": [{"id": 1, "label": "A", "auto_ocr": True}, {"id": 2, "label": "B", "auto_ocr": False}],
                  "startup": {"status": "off"}}
    o, _ = _ocr(tmp_path, a)
    T.run(o)
    by = {r["case"]: r for r in o.results}
    assert by["O2"]["ok"] is False and "B: False" in by["O2"]["detail"] and by["O4"]["ok"] is False


def test_on_but_not_asked_fails(tmp_path):
    a = _fresh(GOOD)
    a["start"] = {**ON, "progress": {"state": "running"}}
    o, _ = _ocr(tmp_path, a)
    T.run(o)
    assert {r["case"]: r["ok"] for r in o.results}["O3"] is False


def test_a_packs_run_that_puts_it_back_fails(tmp_path):
    a = _fresh(GOOD)
    a["again"] = {"before": True, "after": False, "said": "OCR off", "touched": ["automatic OCR off"]}
    o, _ = _ocr(tmp_path, a)
    T.run(o)
    r = {x["case"]: x for x in o.results}["O5"]
    assert r["ok"] is False and "automatic OCR off" in r["detail"]


def test_a_page_not_read_in_time_is_a_warning_and_still_removed(tmp_path):
    a = _fresh(GOOD)
    a["wait"] = {"where": "not read yet", "found": [], "text": ""}
    o, calls = _ocr(tmp_path, a)
    T.run(o)
    by = {r["case"]: r for r in o.results}
    assert by["O7"]["ok"] == T.WARN and "40 page(s) were waiting before it" in by["O7"]["detail"]
    assert by["O8"]["ok"] is True and T.report(o)["passed"]


def test_off_with_jobs_waiting_fails(tmp_path):
    a = _fresh(GOOD)
    a["start"] = {**ON, "env": False, "env_raw": "off", "setting": False, "types": [{"id": 1, "label": "t", "auto_ocr": False}],
                  "queue": {"waiting": 3, "parked": 0}, "startup": {"status": "off"}}
    o, _ = _ocr(tmp_path, a)
    T.run(o)
    assert {r["case"]: r["ok"] for r in o.results}["O3"] is False


def test_the_helper_unreachable_fails_and_stops(tmp_path):
    o, calls = _ocr(tmp_path, {"start": {"error": "api did not start"}})
    T.run(o)
    assert o.results == [{"case": "O1", "name": "O1 what the start did, read", "ok": False, "detail": "api did not start"}]


def test_it_is_a_command_of_its_own_never_in_the_full_test():
    main = (REPO / "eaxcli/main.py").read_text(encoding="utf-8")
    assert 'rest[:1] == ["ocr"]' in main and "ocr_test.main(rest[1:])" in main
    full = main.split('last = "full" in rest and "--ci" not in rest', 1)[1].split("elif command ==", 1)[0]
    assert "ocr" not in full.replace("preflight", "")
    assert "  ocr     the OCR suite (D1044)" in (REPO / "eaxcli/help.txt").read_text(encoding="utf-8")


def test_the_helper_has_its_commands_and_its_page():
    src = (REPO / "services/api/eax/testing/ocr_check.py").read_text(encoding="utf-8")
    for c in ("start", "again", "window", "read", "wait", "finish"):
        assert f'"{c}": {c}' in src
    assert (REPO / "services/api/eax/testing/ocr_page.png").stat().st_size > 1000
    assert "tx.rollback()" in src and "docr.mayan.set_auto_ocr = lambda" in src   # again: Documents never touched
