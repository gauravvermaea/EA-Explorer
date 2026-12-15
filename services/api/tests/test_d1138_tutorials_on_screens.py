"""D1138 (owner, 9 Dec 2026: "it should have used screens for its work, please fix this. The tutorials should work via
screens"): the tutorials suite always does its loads on the screens, filmed or not; filming only adds the video. With no
browser every load fails and says why, never done through the API instead. Its actions count in the screens' coverage."""

from __future__ import annotations

import json
from pathlib import Path

from eax.testing import screen_coverage, ui_journeys
from eax.testing import tutorials_check as T
from eax.testing import tutorials_film as TF

REPO = Path(__file__).resolve().parents[3]


def _src(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def test_the_suite_always_uses_the_screens_whether_filmed_or_not():
    run = _src("services/api/eax/testing/run.py")
    body = run.split("def tutorial_tests(", 1)[1].split("\ndef ", 1)[0]
    assert "tutorials_film.doer(API, token, ticket, r.dir, r.log, film=film)" in body
    assert "if film:" not in body                       # no longer only when filmed
    assert "tutorials_film.NoScreens(why)" in body      # no browser: every load fails, not done through the API
    assert "ApiDoer" not in body
    assert "r.tutorial_screens = list(getattr(doer, \"acted\", []))" in body


def test_filming_only_decides_the_video_and_the_pauses(monkeypatch):
    made = {}

    class _Browser:
        version = "1"

        def new_context(self, **kw):
            made.update(kw)
            raise RuntimeError("stop here")

    class _Pw:
        chromium = type("C", (), {"launch": staticmethod(lambda **k: _Browser())})()

        def stop(self):
            pass

    class _Sync:
        def start(self):
            return _Pw()

    import sys
    import types
    fake = types.ModuleType("playwright.sync_api")
    fake.sync_playwright = lambda: _Sync()
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", fake)
    monkeypatch.setattr(ui_journeys, "base_url", lambda: "https://eax.local")
    for film in (False, True):
        made.clear()
        d = TF.ScreenDoer("http://x", "t", "ticket", Path("/tmp/eax-d1138"), film=film)
        assert d.filmed is film and d.acted == []
        assert d.pause == (TF.PAUSE if film else 0.0)
        try:
            d.start_chain("starter", "9")
        except RuntimeError:
            pass
        assert ("record_video_dir" in made) is film


def test_without_a_browser_every_load_fails_and_says_why(monkeypatch):
    cat = {"tutorials": [{"id": "R-01", "start": ["protea-portfolio.xlsx"], "answers": []}]}

    def get(url):
        return (200, json.dumps(cat).encode()) if url.endswith("catalogue.json") else (200, b"PK")

    def call(base, method, path, token, body=None, timeout=60):
        if path == "/api/v1/models" and method == "GET":
            return 200, {"models": [{"id": 1, "kind": "template", "name": "ArchiMate 4"}]}
        if path == "/api/v1/models":
            return 201, {"model": {"id": 9}}
        raise AssertionError(f"the API was asked to do a load: {method} {path}")
    monkeypatch.setattr(T, "CHAINS", [("portfolio", [("R-01", "protea-portfolio.xlsx", "load")])])
    monkeypatch.setattr(T, "call", call)
    seen = []
    counts = T.run("http://x", "t", {"sid": "ab"}, lambda *a, **k: seen.append(a), lambda *a: None, version="17.1.1",
                   get=get, doer=TF.NoScreens("Playwright is not in this image"))
    load = [a for a in seen if a[0] == "tutorial: R-01 loads protea-portfolio.xlsx"]
    assert counts["failed"] == 1 and load and load[0][1] == "failed"
    assert "on the screens" in load[0][2] and "Playwright" in load[0][2]


def test_a_lesson_about_mistakes_fails_when_it_is_not_forgotten_on_the_screen(monkeypatch):
    rows = [{"action": "problem", "name": "Claims Archive"}, {"action": "problem", "name": "Claims Dashboard"},
            {"action": "new", "name": "Claims Reports"}]

    class _Doer:
        filmed = False

        def start_chain(self, *a):
            pass

        def end_chain(self, *a):
            return ""

        def upload(self, *a):
            return "5", ""

        def forget(self, load):
            return "forgetting it on the screen: no Forget it button"

        def close(self):
            pass

    monkeypatch.setattr(T, "call", lambda *a, **k: (200, {"status": "previewed", "rows": rows, "summary": {"problem": 2}}))
    seen = []
    T._steps("http://x", "t", "starter", "9", [("M-04", "broken-load.xlsx", "problems")],
             {"M-04/broken-load.xlsx": b"PK"}, _Doer(), lambda *a, **k: seen.append(a))
    assert seen[0][1] == "failed" and "Forget it" in seen[0][2]


def test_the_tutorials_actions_count_in_the_screens_coverage():
    c = screen_coverage.Collector()
    extra = [("#/metamodel/9/import", [{"words": "Upload and preview", "kind": "button"}],
              {"click": TF.UPLOAD_BUTTON}),
             ("#/metamodel/9/changes", [{"words": "Commit all", "kind": "button"}], {"click": TF.COMMIT_BUTTON}),
             ("", [], {"click": "nowhere"})]
    assert ui_journeys.add_actions(c, extra) == 2
    assert ("#/metamodel/{id}/import", "click", "Upload and preview") in c.actions
    assert {"#/metamodel/{id}/import", "#/metamodel/{id}/changes"} <= c.loaded
    assert ui_journeys.add_actions(c, None) == 0


def test_the_full_test_passes_them_to_the_browser_suite_after_the_tutorials():
    run = _src("services/api/eax/testing/run.py")
    assert "pages_only=args.pages_only, extra=r.tutorial_screens, howdoi=howdoi))" in run   # howdoi: D1199
    assert run.index('tutorial_tests(r, tokens, ids, film=bool(getattr(args, "film", False)), ticket=ticket)') < run.index(
        "extra=r.tutorial_screens")
    assert "self.tutorial_screens: list = []" in run
    journeys = _src("services/api/eax/testing/ui_journeys.py")
    assert "add_actions(screens, extra)" in journeys


def test_every_action_the_screens_do_is_noted():
    film = _src("services/api/eax/testing/tutorials_film.py")
    for step in ('{"upload": "input[type=file]", "name": file}', '{"fill": COMMIT_MESSAGE, "text": message}',
                 '"option": m["entity_type"]', '"option": code', 'self._note(seen, {"click": label})'):
        assert step in film, step
    assert all(screen_coverage.acted(s) for s in ({"upload": "input[type=file]"}, {"fill": "x"}, {"select": "x"},
                                                  {"click": "x"}))
