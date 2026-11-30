"""D1015: what run 6 (30 Nov 2026) found, fixed. The pop-ups of their own (role="dialog", not Modal) show a refused save
on top with the red pointers and close with Escape; the metamodel's pop-ups and eight more say why their main button is
greyed; a pop-up that closes itself after a refusal leaves it on top of the page; Copy never throws; a manual test step
that does not exist is not found; the page sweep waits for the API rather than failing page after page; the pop-up
sweep checks a pop-up once a run and does not count what it sent as it opened against its main button."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eax.testing import ui_pages  # noqa: E402
from eax.testing import ui_popups as P  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
WEB = REPO / "services/web/src"
API = REPO / "services/api/eax"


def _src(name: str) -> str:
    return (WEB / name).read_text(encoding="utf-8")


def test_pop_ups_of_their_own_show_a_refusal_on_top_and_close_with_escape():
    ops = _src("ModelOps.jsx")
    block = ops.split("export function CustomDialogs()")[1].split("export function PageProblems")[0]
    assert '"eax:api-error"' in block and '"keydown"' in block and 'e.key !== "Escape"' in block
    assert 'box.className = "ed-problem dialog-problem"' in block and "markDom(host" in block
    assert "d.dataset.ownProblems" in block                       # one that shows its own refusal is left alone
    app = _src("App.jsx")
    assert "{signedIn && <CustomDialogs />}" in app
    # every pop-up of its own has a Close, ✕ or Cancel for Escape to press
    import re
    for f in sorted(WEB.glob("*.jsx")):
        s = f.read_text(encoding="utf-8")
        for m in re.finditer(r'role="dialog"', s):
            if "ed-dialog" in s[m.start() - 200:m.start() + 50]:
                continue                                          # Modal's own
            near = s[max(0, m.start() - 150):m.start() + 150]
            if 'aria-modal="true"' not in near and "modal" not in near and "panel" not in near:
                continue                                          # a drop-down, not a pop-up (the start-up status)
            if '"Escape"' in s:
                continue                                          # it handles Escape itself (the quick jump)
            after = s[m.start():m.start() + 6000]
            assert re.search(r'aria-label="Close"|>\s*(Cancel|Close|No|✕)\s*<', after), f"{f.name}: nothing to close it"


def test_a_pop_up_that_closes_itself_after_a_refusal_leaves_it_on_the_page():
    ops = _src("ModelOps.jsx")
    assert "latest.current?.message && openModals === 0" in ops and "pageStore.set({ message: latest.current.message" in ops


def test_the_metamodel_pop_ups_say_why_save_is_greyed():
    s = _src("MetamodelEditor.jsx")
    assert 'const why = busy ? "Wait: it is still working." : missing.length ? `Fill in ${missing' in s
    assert 'title={why || undefined}' in s and '{why && !busy && <p className="ed-why" role="status">{why}</p>}' in s
    assert 'data-own-problems="1"' in s and '<div className="ed-problem" role="alert"><b>⚠ {error}</b></div>' in s


def test_copy_never_throws_where_the_clipboard_is_not_allowed():
    app = _src("App.jsx")
    assert "clip.writeText = (text) => write(text).catch(" in app and 'document.execCommand("copy")' in app


def test_a_manual_test_step_that_does_not_exist_is_not_found():
    s = (API / "api/platform_tests.py").read_text(encoding="utf-8")
    block = s.split('@blp.route("/tests/manual/<string:case_id>")')[1].split("@blp.route")[0]
    assert "abort(404" in block and "manual._ids(manual.cases())" in block and "not history" in block


def test_the_page_sweep_waits_for_the_api_and_opens_the_page_again():
    assert ui_pages.unavailable(["GET https://localhost/api/v1/heartbeat: 503"])
    assert ui_pages.unavailable(["GET /api/v1/a: 502", "GET /api/v1/b: 504"])
    assert not ui_pages.unavailable([])
    assert not ui_pages.unavailable(["GET /api/v1/a: 503", "GET /api/v1/b: 500"])
    assert not ui_pages.unavailable(["GET /api/v1/a: 503", "script error: x"])
    src = (API / "testing/ui_pages.py").read_text(encoding="utf-8")
    assert "again[route] = wait_for_api(page)" in src and "queue.insert(0, route)" in src
    assert 'opened again after {again[route]} s with the API unavailable' in src

    class Page:
        def __init__(self):
            self.answers = [0, 503, 200]

        def evaluate(self, js):
            return self.answers.pop(0)

        def wait_for_timeout(self, ms):
            pass
    assert ui_pages.wait_for_api(Page(), limit=60) >= 0


class _Fake:
    """A page with the same pop-up behind two openers on two pages; its own write as it opens (a link made)."""

    def __init__(self, handler_box):
        self.open = False
        self.box = handler_box

    def evaluate(self, js, arg=None):
        if js == P.DIALOG_JS:
            return None if not self.open else {"title": "Subscribe to this calendar", "unnamed": [], "first": "", "firstName": "",
                                               "count": 1, "primary": {"text": "Done", "disabled": False}, "problem": False,
                                               "pointer": False}
        if js == P.CLICK_JS:
            self.open = True
            self.box["wrote"].append("POST /api/v1/calendar/link")     # what it sends as it opens
            return True
        if js == P.HELP_JS:
            return "ok"
        return None

    def wait_for_timeout(self, *_a):
        pass

    def locator(self, sel):
        page = self

        class L:
            last = None

            def filter(self, **_k):
                return self

            def click(self, **_k):
                if "help-q" in sel:
                    return
                page.open = False                                   # Done (or ✕) closes it

        L.last = L()
        return L.last

    keyboard = type("K", (), {"press": lambda *_a: None})()


def test_what_a_pop_up_sends_as_it_opens_is_not_counted_against_its_main_button():
    state = {"errors": [], "wrote": [], "field": {}}
    seen = P.one(_Fake(state), 0, "🔗 Subscribe…", state, set())
    assert seen["pressed"]["wrote"] is False
    assert P.judge({**seen, "closed": True})[0] == "passed"


def test_the_same_pop_up_from_the_same_button_is_checked_once_a_run():
    state = {"errors": [], "wrote": [], "field": {}}
    once: set = set()
    first = P.one(_Fake(state), 0, "Finish the project…", state, once)
    again = P.one(_Fake(state), 0, "Finish the project…", state, once)
    assert first.get("duplicate") is None and again == {"opened": True, "duplicate": True}
    src = (API / "testing/ui_popups.py").read_text(encoding="utf-8")
    assert "seen = one(page, n, key(b), state, once)" in src and 'if seen.get("duplicate"):' in src


def test_the_derived_model_journey_starts_from_the_models_own_page():
    from eax.testing import ui_flows
    j = next(x for x in ui_flows.JOURNEYS if x["name"] == "new model derived: a child of the run's model")
    assert j["steps"][0]["open"] == "#/model-admin/{m}" and j["steps"][1] == {"click": "Start…", "exact": True, "within": ".wiz-card:has(h4:text-is(\"Copy with the parent-child link\"))"}
    assert not any("select" in s for s in j["steps"])         # the New model list leaves the self-test's models out
