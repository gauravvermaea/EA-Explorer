"""D1010 (owner, 29 Nov 2026, 21:10: "lets do seperate screen journey for each popup, I also think UI tests would be
more"; 21:11: "Please be as comprhensive as you can"): the self-test's pop-up sweep (eax/testing/ui_popups.py) opens
every pop-up of every screen, one result line each, with nothing saved; popups.json lists every pop-up of the code."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eax.testing import repeat  # noqa: E402
from eax.testing import ui_popups as P  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
WEB = REPO / "services/web/src"
API = REPO / "services/api/eax"


# ---------------------------------------------------------------- popups.json: every pop-up of the code, kept in step
def test_popups_json_lists_every_popup_of_the_screens():
    code = [(x["file"], x["title"], x["alts"]) for x in P.scan_web(WEB)]
    kept = [(x["file"], x["title"], x["alts"]) for x in P.inventory()]
    assert code == kept, "a pop-up was added, changed or taken away: make popups.json again (ui_popups.scan_web)"


def test_every_modal_of_the_screens_is_counted():
    n = sum(len(re.findall(r"<Modal\b", f.read_text(encoding="utf-8"))) for f in WEB.glob("*.jsx"))
    assert n == len(P.inventory()) and n >= 150


def test_a_popup_with_no_title_in_the_code_says_why():
    for it in P.inventory():
        assert it["title"] or it["reach"], it


def test_every_popup_left_to_a_journey_names_a_journey_that_exists():
    from eax.testing import ui_flows
    names = " ".join(j["name"] for j in ui_flows.JOURNEYS)
    for it in P.inventory():
        if "drawn-view journey" in it["reach"]:
            assert "drawn view" in names
        if "merge journey" in it["reach"]:
            assert "merge" in names


def test_most_popups_are_opened_by_the_sweep_itself():
    items = P.inventory()
    own = [x for x in items if not x["reach"]]
    assert len(own) >= 0.8 * len(items), f"only {len(own)} of {len(items)} pop-ups are the sweep's own"


@pytest.mark.parametrize("title,shown,ok", [
    ("Delete ${m.name}", "Delete self_test_ab model", True),
    ("Delete ${m.name}", "Rename self_test_ab model", False),
    ("Upload a model", "Upload a model", True),
    ("Upload a model", "Upload a model twice", False),
    ("Reject ${partial ? ", "Reject 3 of the changes of anna", True),
    ("${title}: ${m.name}", "Lock: Model A", True),
    ("", "anything", False),
])
def test_a_title_in_the_code_matches_the_pop_up_shown(title, shown, ok):
    assert bool(P.title_pattern(title).match(shown)) is ok


def test_titles_are_read_from_the_code_the_way_it_writes_them():
    assert P.titles_of('isNew ? "A new event" : ev.topic') == ["A new event"]
    assert P.titles_of('ask === "reject" ? `Reject ${x}` : `Send back to ${s.author}`') == ["Reject ${x}", "Send back to ${s.author}"]
    assert P.titles_of("title") == []
    assert P._attr('<Modal title="Upload a model" onClose={c}>', "title") == '"Upload a model"'
    assert P._attr("<Modal title={`Tag ${m.name}`} wide>", "title") == "`Tag ${m.name}`"


def test_the_inventory_line_counts_what_was_opened():
    items = [{"file": "A.jsx", "title": "Upload a model", "alts": [], "reach": ""},
             {"file": "B.jsx", "title": "Delete ${m.name}", "alts": [], "reach": ""},
             {"file": "C.jsx", "title": "What is this ${t}?", "alts": [], "reach": "inside draw.io"}]
    name, outcome, detail, _ = P.coverage_line(items, ["Upload a model", "Delete Model A"])
    assert name == "pop-ups opened" and outcome == "passed" and detail.startswith("2 of 3") and "1 opened by" in detail
    _, outcome, detail, _ = P.coverage_line(items, ["Upload a model"])
    assert outcome == "warning" and "B.jsx: Delete ${m.name}" in detail
    assert P.coverage_line([], [])[1] == "warning"


# ---------------------------------------------------------------- nothing is ever saved
def test_the_reads_go_through_and_every_write_is_refused_by_the_test():
    assert P.answer_for("GET", "https://h/api/v1/models", {}) is None
    assert P.answer_for("POST", "https://h/api/v1/models/1/search", {}) is None
    for m in ("POST", "PUT", "PATCH", "DELETE"):
        got = P.answer_for(m, "https://h/api/v1/models/1?x=1", {"label": "Name", "field": "name"})
        assert got["status"] == 422 and got["path"] == "/api/v1/models/1"
        assert got["body"]["message"] == P.STOPPED
        assert got["body"]["fields"] == [{"field": "name", "label": "Name", "problem": P.POINT}]
    assert P.answer_for("POST", "https://h/api/v1/x", {})["body"]["fields"] == []


def test_the_reads_are_the_same_as_the_screens_say():
    auth = (WEB / "auth.js").read_text(encoding="utf-8")
    js = re.search(r"const READ_POSTS = /(.*)/;", auth).group(1).replace("\\/", "/")
    assert js == P.READ_POSTS.pattern.replace("\\/", "/"), "auth.js READ_POSTS changed: ui_popups.READ_POSTS too"


def test_the_refusal_is_in_the_shape_the_screens_show_on_top():
    body = P.answer_for("POST", "/api/v1/x", {"label": "Name"})["body"]
    auth = (WEB / "auth.js").read_text(encoding="utf-8")
    assert "Array.isArray(body.fields) ? body.fields" in auth and '"eax:api-error"' in auth
    assert isinstance(body["fields"], list) and body["message"] and body["code"] == 422
    errs = (WEB / "errorText.js").read_text(encoding="utf-8")
    assert "message" in errs


def test_the_sweep_answers_every_api_call_itself():
    src = (API / "testing/ui_popups.py").read_text(encoding="utf-8")
    # on every page the sweep is given, its first and each new one in a Chromium started afresh (watch, D1231)
    assert 'p.route("**/api/**", answer)' in src and "route.continue_()" in src and "route.fulfill(" in src
    assert src.index('p.route("**/api/**", answer)') < src.index("watch(page)") < src.index("for route in routes:")


# ---------------------------------------------------------------- which buttons open a pop-up
@pytest.mark.parametrize("text,ok", [
    ("Change…", True), ("Plan a downtime...", True), ("＋ Log an ADR", True), ("+ New model", True),
    ("Rename", True), ("Delete", True), ("🗑 Delete", True), ("Versions", True), ("New service account", True),
    ("Sign out", False), ("?", False), ("✕", False), ("Save", False), ("Search", False), ("", False),
    ("x" * 80 + "…", False),
])
def test_an_opener_is_known_by_its_words(text, ok):
    assert P.is_opener(text) is ok


def test_an_icon_only_button_is_known_by_its_aria_label_or_title():
    assert P.key({"text": "🗑", "label": "Delete Model A"}) == "Delete Model A"
    assert P.key({"text": "Rename", "label": "x"}) == "Rename"
    assert P.wanted({"text": "✎", "label": "Edit the stakeholder"})          # an icon with a name: tried
    assert P.wanted({"text": "⚙", "label": "Settings"})
    for b in ({"text": "?", "label": "Help"}, {"text": "✕", "label": "Close"}, {"text": "⧉", "label": "Copy the address"},
              {"text": "▾", "label": "Expand all"}, {"text": "", "label": ""}, {"text": "Save", "label": ""}):
        assert not P.wanted(b), b
    assert P.wanted({"text": "Anything", "label": "", "pop": True})


def test_the_openers_of_one_kind_are_opened_once():
    assert P.same_kind("Delete Model A") == P.same_kind("Delete Model B") == "delete"
    assert P.same_kind("Tag 1 of 3") == P.same_kind("Tag 2 of 3")
    assert P.same_kind("Change…") != P.same_kind("Plan a downtime…")


# ---------------------------------------------------------------- what each pop-up must do
OK = {"opened": True, "title": "Upload a model", "errors": [], "unnamed": [], "help": "ok", "closed": True}


def test_a_greyed_main_button_that_says_why_passes():
    out, d = P.judge({**OK, "primary": {"text": "Upload", "disabled": True, "why": "Choose a file first."}})
    assert out == "passed" and "Choose a file first." in d


@pytest.mark.parametrize("why", ["", "Not available", "disabled."])
def test_a_greyed_main_button_that_says_nothing_or_nothing_useful_fails(why):
    out, d = P.judge({**OK, "primary": {"text": "Upload", "disabled": True, "why": why}})
    assert out == "failed" and "Upload" in d


def test_pressed_empty_the_problem_shows_on_top_with_a_red_pointer():
    pr = {"text": "Create", "disabled": False}
    out, d = P.judge({**OK, "primary": pr, "pressed": {"wrote": True, "named": True, "problem": True, "pointer": True}})
    assert out == "passed" and "red pointer" in d
    out, d = P.judge({**OK, "primary": pr, "pressed": {"wrote": True, "named": True, "problem": True, "pointer": False}})
    assert out == "warning" and "no red pointer" in d
    out, d = P.judge({**OK, "primary": pr, "pressed": {"wrote": False, "named": False, "problem": True, "pointer": False}})
    assert out == "passed"                                 # the form's own check, before any save


def test_a_refusal_that_shows_nowhere_fails():
    out, d = P.judge({**OK, "primary": {"text": "Create", "disabled": False}, "pressed": {"wrote": True, "problem": False}})
    assert out == "failed" and "nothing showed on top" in d


def test_pressed_empty_and_nothing_said_is_a_warning():
    out, _ = P.judge({**OK, "primary": {"text": "Create", "disabled": False}, "pressed": {"wrote": False}})
    assert out == "warning"


def test_a_wizard_step_and_a_read_only_popup_pass():
    assert P.judge({**OK, "primary": {"text": "Next", "disabled": False}, "pressed": {"stepped": True}})[0] == "passed"
    assert P.judge({**OK, "primary": {"text": "Download", "disabled": False}, "pressed": {"closed": True}})[0] == "passed"
    assert P.judge({**OK, "primary": None})[0] == "passed"


def test_no_title_a_script_error_or_not_closing_fails():
    assert P.judge({**OK, "title": "", "primary": None})[0] == "failed"
    assert P.judge({**OK, "errors": ["script error: x"], "primary": None})[0] == "failed"
    assert P.judge({**OK, "closed": False, "primary": None})[0] == "failed"
    assert P.judge({"opened": False})[0] == "failed"


def test_fields_with_no_words_and_no_help_are_warnings():
    out, d = P.judge({**OK, "unnamed": ["input"], "primary": None})
    assert out == "warning" and "no words" in d
    out, d = P.judge({**OK, "help": "empty", "primary": None})
    assert out == "warning" and "no help" in d


def test_a_save_offered_to_a_role_that_may_only_read_is_a_warning():
    out, d = P.judge({**OK, "primary": {"text": "Create", "disabled": False},
                      "pressed": {"wrote": True, "problem": True}, "viewer_wrote": ["POST /api/v1/models"]})
    assert out == "warning" and "may only read" in d and "POST /api/v1/models" in d


def test_every_popup_of_the_code_gets_a_line_of_its_own():
    items = [{"file": "A.jsx", "title": "Upload a model", "alts": [], "reach": ""},
             {"file": "B.jsx", "title": "Decline this delivery", "alts": [], "reach": ""},
             {"file": "C.jsx", "title": "What is this ${t}?", "alts": [], "reach": "inside draw.io"},
             {"file": "D.jsx", "title": "", "alts": [], "reach": "its title is set by what opens it"},
             {"file": "E.jsx", "title": "", "alts": [], "reach": "a wizard's own name: it has its own line in the sweep"},
             {"file": "F.jsx", "title": "Add a relationship", "alts": [], "reach": "the drawn-view journey opens it"}]
    lines = P.each_popup(items, ["Upload a model"])
    # one another line tests (its own line in the sweep, or a journey) has no line of its own here (D1387)
    assert [(n, o) for n, o, _d, _ms in lines] == [
        ("pop-up in the code: A.jsx: Upload a model", "passed"),
        ("pop-up in the code: B.jsx: Decline this delivery", "warning"),
        ("pop-up in the code: C.jsx: What is this ${t}?", "skipped"),
        ("pop-up in the code: D.jsx: (its title is set by what opens it)", "skipped")]
    assert "test data" in lines[1][2] and lines[2][2] == "inside draw.io"
    inv = P.inventory()
    assert len(P.each_popup(inv, [])) == len([x for x in inv if not P.ELSEWHERE.search(x.get("reach") or "")])
    assert "opened by their journeys" in P.coverage_line(items, ["Upload a model"])[2]


def test_the_sweep_runs_again_as_a_role_that_may_only_read():
    j = (API / "testing/ui_journeys.py").read_text(encoding="utf-8")
    assert 'sweeping("report-viewer", "the pop-up sweep, read only")' in j          # its windows renewed (D1231)
    assert 'role="report-viewer",\n                        coverage=False, read_only=True' in j


def test_a_new_tab_is_closed_and_a_confirm_box_is_noted():
    src = (API / "testing/ui_popups.py").read_text(encoding="utf-8")
    assert 'ctx.on("page", lambda q: _shut(q))' in src and 'p.on("dialog", lambda d: state["asked"]' in src
    j = (API / "testing/ui_journeys.py").read_text(encoding="utf-8")
    # the context accepts it: the save is then the test's (a window.prompt answered with the journey's answer, D1222)
    assert 'page.on("dialog", lambda d: d.accept(page._eax_answer) if d.type == "prompt"' in j and "else d.accept())" in j


# ---------------------------------------------------------------- the browser side, run on a page that is not one
class FakeRoute:
    def __init__(self, method, url):
        self.request = type("Q", (), {"method": method, "url": url})()
        self.answered = None

    def continue_(self):
        self.answered = "api"

    def fulfill(self, status, content_type, body):
        self.answered = (status, json.loads(body))


class FakePage:
    """A page with one opener; its pop-up's main button sends a save when pressed (enabled) or is greyed with why."""

    def __init__(self, enabled: bool, shows_problem: bool = True):
        self.enabled, self.shows_problem = enabled, shows_problem
        self.open = False
        self.problem = False
        self.handler = None
        self.routes_answered: list = []
        self.hash = "#/surveys"
        self.keyboard = type("K", (), {"press": lambda _s, k: self._key(k)})()

    def _key(self, k):
        if k == "Escape":
            self.open = False

    def on(self, *_a):
        pass

    def route(self, _pattern, handler):
        self.handler = handler

    def unroute(self, *_a):
        self.handler = None

    def goto(self, *_a, **_k):
        pass

    def wait_for_selector(self, *_a, **_k):
        pass

    def wait_for_function(self, *_a, **_k):     # opened_page waits for the header or a drawn view's page (D1388)
        pass

    def wait_for_timeout(self, *_a):
        pass

    def wait_for_load_state(self, *_a, **_k):
        pass

    def screenshot(self, **_k):
        return b""

    def evaluate(self, js, arg=None):
        if js == P.OPENERS_JS:
            return [] if self.open else [{"i": 0, "text": "＋ New survey", "label": "", "pop": False},
                                         {"i": 1, "text": "Save", "label": "", "pop": False}]
        if js == P.CLICK_JS:
            self.open = True
            return True
        if js == P.DIALOG_JS:
            if not self.open:
                return None
            return {"title": "A new survey", "unnamed": [], "first": "Name", "firstName": "name", "count": 1,
                    "primary": {"text": "Create", "disabled": not self.enabled,
                                "why": "" if self.enabled else "Give it a name first."},
                    "problem": self.problem, "pointer": self.problem}
        if js == P.HELP_JS:
            return "ok"
        if "location.hash" in js:
            return self.hash
        return None

    def locator(self, sel):
        page = self

        class L:
            last = None

            def filter(self, **_k):
                return self

            def click(self, **_k):
                if "help-q" in sel:
                    return
                if "Close" in sel:
                    page.open = False
                    return
                r = FakeRoute("POST", "https://h/api/v1/surveys")
                page.handler(r)
                page.routes_answered.append(r.answered)
                page.problem = page.shows_problem and r.answered != "api"
        L.last = L()
        return L.last


def _run(page):
    got = []
    counts = P.sweep(page, lambda r: None, ["#/surveys"], lambda *a, **k: got.append(a))
    return counts, got


def test_the_sweep_opens_the_popup_presses_empty_and_nothing_is_saved():
    page = FakePage(enabled=True)
    counts, got = _run(page)
    assert counts["popups"] == 1 and counts["popups_passed"] == 1, got
    assert page.routes_answered == [(422, page.routes_answered[0][1])] and page.routes_answered[0][1]["message"] == P.STOPPED
    assert page.routes_answered[0][1]["fields"][0]["label"] == "Name"
    assert got[0][0] == "pop-up: A new survey (#/surveys, '＋ New survey')"
    assert got[-1][0] == "pop-ups opened"
    # a line for every pop-up of the code, except one another line already tests (D1387: ELSEWHERE, not shown here)
    assert sum(1 for g in got if g[0].startswith("pop-up in the code: ")) == \
        sum(1 for it in P.inventory() if not P.ELSEWHERE.search(it.get("reach") or ""))


def test_the_sweep_fails_a_popup_whose_refusal_shows_nowhere():
    counts, got = _run(FakePage(enabled=True, shows_problem=False))
    assert counts["popups_failed"] == 1 and "nothing showed on top" in got[0][2]


def test_the_read_only_pass_names_its_role_and_warns_on_a_save():
    page = FakePage(enabled=True)
    got = []
    counts = P.sweep(page, lambda r: None, ["#/surveys"], lambda *a, **k: got.append(a), role="report-viewer",
                     coverage=False, read_only=True)
    assert counts["popups_warning"] == 1 and got[0][0].endswith(" as report-viewer") and "may only read" in got[0][2]
    assert not any(g[0] == "pop-ups opened" for g in got)


def test_the_sweep_passes_a_greyed_button_that_says_why():
    counts, got = _run(FakePage(enabled=False))
    assert counts["popups_passed"] == 1 and "Give it a name first." in got[0][2]


# ---------------------------------------------------------------- where it runs
def test_the_popup_sweep_runs_after_the_page_sweep_on_every_page_that_opened():
    j = (API / "testing/ui_journeys.py").read_text(encoding="utf-8")
    assert "visited=opened" in j and "ui_popups.routes_for(opened, ids)" in j
    assert j.index("ui_pages.sweep(") < j.index("ui_popups.sweep(") < j.index("# the journeys")
    p = (API / "testing/ui_pages.py").read_text(encoding="utf-8")
    assert 'if visited is not None and outcome != "failed":' in p


def test_the_drawn_view_toolbar_is_swept_too():
    assert P.routes_for(["#/a", "#/a"], {"model": "M", "view": "V"}) == ["#/a", "#/metamodel/M/drawn-views/V"]
    assert P.routes_for(["#/a"], {"model": "M"}) == ["#/a"]


def test_a_failed_popup_runs_again_with_its_page():
    name = "pop-up: Delete {model} (#/metamodel/{model}/tags, 'Delete')"
    assert repeat.plan([{"suite": "ui", "name": name}], {})["journeys"] == {name}
    assert P.repeat_routes({name, "journey: x"}) == ["#/metamodel/{model}/tags"]
    j = (API / "testing/ui_journeys.py").read_text(encoding="utf-8")
    assert 'any(n.startswith("pop-up: ") for n in names)' in j and "coverage=False" in j


def test_a_whole_browser_suite_sweeps_the_popups_twice_after_the_pages(monkeypatch, tmp_path):
    import contextlib
    import types

    from eax.testing import ui_flows, ui_journeys, ui_pages

    class Ctx:
        def new_page(self):
            return types.SimpleNamespace(on=lambda *a: None, video=None)

        def close(self):
            pass
    browser = types.SimpleNamespace(version="1", new_context=lambda **k: Ctx(), close=lambda: None)
    pw = types.SimpleNamespace(chromium=types.SimpleNamespace(launch=lambda **k: browser))
    fake = types.ModuleType("playwright.sync_api")
    fake.sync_playwright = lambda: contextlib.nullcontext(pw)
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", fake)
    order = []

    def pages(*a, **k):
        k["visited"].extend(["#/", "#/surveys"])
        order.append("pages")
        return {"pages": 2}

    def popups(page, open_route, routes, rec, role="super-admin", **k):
        order.append((role, tuple(routes), k.get("coverage", True), k.get("read_only", False)))
        return {"popups": 3}
    monkeypatch.setattr(ui_pages, "sweep", pages)
    monkeypatch.setattr(ui_pages, "break_glass_page", lambda *a: "passed")
    monkeypatch.setattr(P, "sweep", popups)
    monkeypatch.setattr(ui_flows, "journeys", lambda *a, **k: [])
    monkeypatch.setattr(ui_flows, "run", lambda factory, js, rec: (order.append("journeys"), {"journeys": 0})[1])
    monkeypatch.setattr(ui_journeys, "screens_result", lambda *a, **k: {})
    counts = ui_journeys.run_all({"model": "M", "view": "V"}, "t", tmp_path, lambda *a, **k: None)
    routes = ("#/", "#/surveys", "#/metamodel/M/drawn-views/V")
    assert order == ["pages", ("super-admin", routes, True, False), ("report-viewer", routes, False, True), "journeys"]
    assert counts["popups"] == 3 and counts["viewer_popups"] == 3
