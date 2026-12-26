"""D1133 (owner, 8 Dec 2026, 22:03: "I need a tab to run these tests with or wothout folming"; "Fllming is not on by
default command line or UI"): the tutorials are a suite of their own, run from the Self-test page's Tutorials tab or
`eax test tutorials`, and in the full test; filmed only when asked (--film, or the tab's "Film it" box), the loads then
done on the screens, a video a chain."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from eax.testing import FULL_SUITES, SUITES, WEB_FULL_SUITES, store
from eax.testing import tutorials_check as T
from eax.testing import tutorials_film as TF

REPO = Path(__file__).resolve().parents[3]


def _src(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def test_the_tutorials_are_a_suite_of_their_own_in_the_full_test():
    assert "tutorials" in SUITES and "tutorials" in FULL_SUITES and "tutorials" in WEB_FULL_SUITES
    assert store.clean_suites("tutorials") == ["tutorials"]
    assert store.estimate_minutes("detailed", ["tutorials"]) == (6, 17)
    spec = importlib.util.spec_from_file_location("ops_testruns_d1133", REPO / "services" / "ops" / "testruns.py")
    assert '"story", "demos", "tutorials", "db"' in _src("services/ops/testruns.py") and spec
    assert '"story", "demos", "tutorials", "db"' in _src("services/web/src/selfTestDriver.js")


def test_the_run_calls_it_as_its_own_suite_not_inside_the_api_suite():
    run = _src("services/api/eax/testing/run.py")
    api_part = run.split('if "api" in suites:', 1)[1].split('if "api-scenario" in suites', 1)[0]
    assert "tutorial_tests" not in api_part
    assert 'if "tutorials" in suites and not area and not role:' in run
    assert 'tutorial_tests(r, tokens, ids, film=bool(getattr(args, "film", False)), ticket=ticket)' in run
    assert 'a.add_argument("--film", action="store_true"' in run
    assert 'WHOLE_AGAIN = ("story", "tutorials")' in run


def test_filming_is_never_on_unless_asked():
    ops = _src("services/ops/testruns.py")
    assert 'film = "--film" in args' in ops and 'if film and "tutorials" in suites:' in ops
    assert '"film": bool(body.get("film"))' in ops
    api = _src("services/api/eax/api/platform_tests.py")
    assert '"film": bool(data.get("film")) and "tutorials" in suites' in api
    tab = _src("services/web/src/TutorialsTab.jsx")
    assert "useState(false);          // never filmed unless asked" in tab
    assert 'suites: ["tutorials"], film' in tab
    assert "def tutorial_tests(r: Run, tokens: dict[str, str], ids: dict[str, str], film: bool = False" in _src(
        "services/api/eax/testing/run.py")


def test_the_tab_is_on_the_self_test_page_and_its_menu():
    jsx = _src("services/web/src/TestRuns.jsx")
    assert 'import TutorialsTab from "./TutorialsTab";' in jsx and '{tab === "tutorials" && data && <TutorialsTab' in jsx
    assert '["tutorials", "Tutorials"]' in _src("services/web/src/adminNav.js")
    api = _src("services/api/eax/api/platform_tests.py")
    assert '@blp.route("/tests/<int:run_id>/tutorials")' in api
    assert 'suite not in ("risky", "replication", "tutorials")' in api
    assert "tutorials [--film]" in _src("eaxcli/help.txt")


def test_every_word_the_film_clicks_is_still_on_its_screen():
    for screen, words in TF.SCREEN_WORDS.items():
        code = _src(f"services/web/src/{screen}")
        for w in words:
            assert w in code, f"{screen}: {w}"
    assert TF.ADD_BUTTON.match("Add 12 changes to my uncommitted changes") and TF.ADD_BUTTON.match(
        "Add 1 change to my uncommitted changes")


class _FakeDoer:
    filmed = True

    def __init__(self):
        self.did = []

    def start_chain(self, chain, mid):
        self.did.append(("start", chain, mid))

    def end_chain(self, chain):
        return f"tutorials/{chain}.webm"

    def upload(self, mid, file, content):
        self.did.append(("upload", file))
        return "5", ""

    def map(self, load):
        return ""

    def forget(self, load):
        self.did.append(("forget", load))

    def add(self, load):
        self.did.append(("add", load))
        return ""

    def commit(self, mid, message):
        self.did.append(("commit", message))
        return ""

    def close(self):
        self.did.append(("close",))


def test_filmed_the_screens_do_the_loads_and_each_chain_keeps_its_video(monkeypatch):
    import json
    cat = {"tutorials": [{"id": "R-01", "start": ["protea-portfolio.xlsx"], "answers": []}]}

    def get(url):
        return (200, json.dumps(cat).encode()) if url.endswith("catalogue.json") else (200, b"PK")

    def call(base, method, path, token, body=None, timeout=60):
        if path == "/api/v1/models" and method == "GET":
            return 200, {"models": [{"id": 1, "kind": "template", "name": "ArchiMate 4"}]}
        if path == "/api/v1/models":
            return 201, {"model": {"id": 9}}
        if path == "/api/v1/loads/5":
            return 200, {"status": "added" if ("add", "5") in doer.did else "previewed", "summary": {"new": 2}, "rows": []}
        if path == "/api/v1/models/9/changes":
            return 200, {"pending_count": 0}
        return 200, {}
    doer = _FakeDoer()
    monkeypatch.setattr(T, "CHAINS", [("portfolio", [("R-01", "protea-portfolio.xlsx", "load")])])
    monkeypatch.setattr(T, "call", call)
    seen = []
    counts = T.run("http://x", "t", {"sid": "ab"}, lambda *a, **k: seen.append((a, k)), lambda *a: None,
                   version="17.1.0", get=get, doer=doer)
    assert counts["failed"] == 0, seen
    assert ("commit", "Tutorial R-01: protea-portfolio.xlsx") in doer.did and doer.did[-1] == ("close",)
    filmed = [x for x in seen if x[0][0] == "tutorial: portfolio: filmed"]
    assert filmed and filmed[0][1] == {"video": "tutorials/portfolio.webm"}


def test_without_a_browser_the_film_says_why_and_nothing_breaks(monkeypatch):
    def no_browser(*a, **k):
        raise ImportError("no playwright")
    monkeypatch.setattr(TF, "ScreenDoer", no_browser)
    d, why = TF.doer("http://x", "t", "ticket", Path("/tmp"))
    assert d is None and "Playwright" in why
    assert T.ApiDoer("http://x", "t").filmed is False


def test_the_database_takes_every_suite_the_code_runs():
    """The full test of 9 Dec 2026 stopped 18 seconds in: the database refused a run with the tutorials suite (its
    constraint, 0131, did not name it). The newest migration that sets the constraints names every suite."""
    import re
    sql_dir = REPO / "services" / "api" / "migrations" / "sql"
    newest = sorted(p for p in sql_dir.glob("*.sql") if "test_runs_suites_check" in p.read_text(encoding="utf-8"))[-1]
    text = newest.read_text(encoding="utf-8")
    runs = set(re.findall(r"'([a-z-]+)'", text.split("test_runs_suites_check", 2)[2].split(";", 1)[0]))
    results = set(re.findall(r"'([a-z-]+)'", text.split("test_results_suite_check", 2)[2].split(";", 1)[0]))
    assert newest.name == "0158_r19_9_demos_suite.sql"           # the demos suite (D1286)
    assert set(SUITES) <= runs, set(SUITES) - runs
    assert set(SUITES) | {"smoke", "risky", "replication"} <= results, (set(SUITES) | {"smoke"}) - results
