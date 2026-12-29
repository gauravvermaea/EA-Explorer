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
        "ask": {"asked": True}, "finish": {"deleted": True}}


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


def test_it_is_a_command_of_its_own_and_a_step_of_the_full_test():
    main = (REPO / "eaxcli/main.py").read_text(encoding="utf-8")
    assert 'rest[:1] == ["ocr"]' in main and "ocr_test.main(rest[1:])" in main
    full = main.split('last = "full" in rest and "--ci" not in rest', 1)[1].split("elif command ==", 1)[0]
    # D1057 (owner, 1 Dec 2026, 20:00: "add ocr to full test"): after every safe eax command, before the backups
    assert full.count('full_step("OCR test", lambda: ocr_test.main([]))') == 1
    assert full.index('full_step("every safe eax command"') < full.index('full_step("OCR test"') < full.index('full_step("backup and restore test"')
    assert 'if not no_ocr and not part:' in full and '"--no-ocr" in rest' in full and '"--no-mirror", "--no-ocr", "--no-release-pack",' in full
    assert "--restart" not in full.split('full_step("OCR test"', 1)[1].split("\n", 1)[0]   # never restarts the site there
    assert "  ocr     the OCR suite (D1044); in eax test full after every safe eax command" in (REPO / "eaxcli/help.txt").read_text(encoding="utf-8")


def test_the_full_summary_has_an_ocr_card_and_a_line(tmp_path):
    import json

    from eaxcli import fullreport as F
    assert ("ocr", "OCR test", "ocr-", "OCR") in F.MORE and F.KINDS["OCR test"] == "ocr"
    d = tmp_path / "ocr-20261201T200000Z"
    d.mkdir()
    (d / "report.json").write_text(json.dumps({"passed": False, "results": [
        {"case": "O1", "name": "O1 the setting", "ok": True}, {"case": "O5", "name": "O5 a later packs run", "ok": False},
        {"case": "O8", "name": "O8 a page read", "ok": "warn"}]}), encoding="utf-8")
    m = F.part_summary(d, "ocr", "OCR")
    assert m["counts"] == {"passed": 1, "failed": 1, "warning": 1, "skipped": 0} and m["failures"] == ["O5 a later packs run"]
    assert F.failed_of({"more": [m]}, "ocr", {}) == (1, 3)    # a warning counts in the total, never as failed


def test_a_full_summary_without_the_ocr_step_has_no_ocr_line():
    from eaxcli import fullreport as F
    assert F.failed_of({"more": []}, "ocr", {}) is None


def test_the_helper_has_its_commands_and_its_page():
    src = (REPO / "services/api/eax/testing/ocr_check.py").read_text(encoding="utf-8")
    for c in ("start", "again", "window", "read", "wait", "finish"):
        assert f'"{c}": {c}' in src
    assert (REPO / "services/api/eax/testing/ocr_page.png").stat().st_size > 1000
    assert "tx.rollback()" in src and "docr.mayan.set_auto_ocr = lambda" in src   # again: Documents never touched


# ---------------------------------------------------------------- D1055: the wrappers send eax test ocr to the Python CLI
def _ps1_python_route():
    line = next(x for x in (REPO / "eax.ps1").read_text(encoding="utf-8").splitlines()
                if x.startswith("if (($Command -in @(\"init\"") and '"site-mirror"' in x)
    return line.split('($Command -eq "test" -and', 1)[1]


def _sh_route(args):
    import shutil
    import subprocess
    bash = shutil.which("bash")
    if not bash:
        pytest.skip("no bash here")
    line = next(x for x in (REPO / "eax.sh").read_text(encoding="utf-8").splitlines()
                if x.startswith('if [ "$CMD" = "test" ]; then case'))
    script = 'CMD=test; set -- ' + " ".join(args) + "; " + line.replace('exec "$BASH" ./eaxpy.sh "$@"', "echo python")
    return subprocess.run([bash, "-c", script], capture_output=True, text=True, timeout=10).stdout.strip()


def test_eax_ps1_sends_test_ocr_to_the_python_cli():
    route = _ps1_python_route()
    assert '$RestArgs[0] -eq "ocr"' in route


def test_eax_ps1_still_sends_the_self_test_and_the_story_to_ops():
    route = _ps1_python_route()
    assert '"story"' not in route and '-eq "test"' not in route   # plain eax test and eax test story stay in ops


def test_eax_sh_sends_test_ocr_to_the_python_cli():
    assert _sh_route(["test", "ocr"]) == "python"
    assert _sh_route(["test", "ocr", "--restart"]) == "python"


def test_eax_sh_still_sends_the_self_test_and_the_story_to_ops():
    assert _sh_route(["test"]) == ""
    assert _sh_route(["test", "story"]) == ""
    assert _sh_route(["test", "--only", "ocrx"]) == ""


# ---------------------------------------------------------------- D1056: O5's helper opens its transaction first
class _Conn:
    """A connection that behaves as SQLAlchemy 2's does: the first statement begins a transaction, and begin() after
    that fails (what O5 hit on the owner's run)."""
    def __init__(self):
        self.begun = False
        self.rolled_back = 0

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def ran(self):
        self.begun = True

    def begin(self):
        if self.begun:
            raise RuntimeError("This connection has already initialized a SQLAlchemy Transaction()")
        self.begun = True
        conn = self

        class _Tx:
            def rollback(self):
                conn.rolled_back += 1
                conn.begun = False
        return _Tx()


@pytest.fixture
def again(monkeypatch):
    from eax.testing import ocr_check as oc
    conn = _Conn()
    st = {"progress": {}, "ocr": True}
    monkeypatch.setattr(oc, "_engine", lambda: type("E", (), {"connect": lambda self: conn})())

    def read(c):
        c.ran()
        return dict(st["progress"])

    def values(c=None, fresh=False):
        c.ran()
        return {"documents_ocr": st["ocr"]}
    monkeypatch.setattr(docr, "_read", read)
    monkeypatch.setattr(S, "values", values)
    monkeypatch.setattr(docr, "apply_at_start", lambda c, env: c.ran() or "left alone")
    return oc, conn, st


def test_again_reads_inside_its_own_transaction_and_rolls_it_back(again):
    oc, conn, _ = again
    real = (docr.mayan.set_auto_ocr, docr.mayan.ocr_existing, docr.clear)
    out = oc.again({})
    assert out == {"before": True, "after": True, "said": "left alone", "touched": []}
    assert conn.rolled_back == 1
    assert (docr.mayan.set_auto_ocr, docr.mayan.ocr_existing, docr.clear) == real   # Documents' calls put back


def test_again_skipped_while_the_start_is_pending_still_rolls_back(again):
    oc, conn, st = again
    st["progress"] = {"apply_pending": True}
    out = oc.again({})
    assert "skipped" in out and conn.rolled_back == 1


def test_a_connection_that_already_ran_a_statement_cannot_begin():
    conn = _Conn()
    conn.ran()
    with pytest.raises(RuntimeError):
        conn.begin()   # the fake behaves as the real one, so the tests above would catch the old order


def test_a_page_not_read_with_nothing_waiting_is_asked_once_more(tmp_path):
    # the full test of 29 Dec 2026, O7: not read in 15 minutes with nothing in the OCR queue; asked once more after
    # ASK_AGAIN, and the warning says so (D1345)
    a = _fresh(GOOD)
    a["wait"] = {"where": "not read yet", "found": [], "text": "", "queue": {"waiting": 0, "parked": 0}}
    o, calls = _ocr(tmp_path, a)
    T.run(o)
    asks = [c for c, _ in calls if c == "ask"]
    assert asks == ["ask"]                                # once, not every look
    assert "asked again: yes" in {r["case"]: r for r in o.results}["O7"]["detail"]


def test_a_page_waiting_in_the_queue_is_not_asked_again(tmp_path):
    a = _fresh(GOOD)
    a["wait"] = {"where": "not read yet", "found": [], "text": "", "queue": {"waiting": 3, "parked": 0}}
    o, calls = _ocr(tmp_path, a)
    T.run(o)
    assert "ask" not in [c for c, _ in calls]


def test_the_page_is_asked_to_be_read_only_once_documents_made_it():
    import inspect

    from eax.testing import ocr_check as C
    src = inspect.getsource(C.read)
    assert src.index("pages = _pages_made(did)") < src.index('"asked": _ask(did)')
    seen = iter(["the document has no page yet", "the document's pages are not made yet", "not read yet"])
    C.page_text, saved = (lambda d: ("", next(seen))), C.page_text
    try:
        assert C._pages_made(1, seconds=60, sleep=lambda s: None, clock=lambda: 0) == "not read yet"
        C.page_text = lambda d: ("", "the document has no page yet")
        t = iter(range(0, 1000, 50))
        assert C._pages_made(1, seconds=100, sleep=lambda s: None, clock=lambda: next(t)) == "the document has no page yet"
    finally:
        C.page_text = saved
