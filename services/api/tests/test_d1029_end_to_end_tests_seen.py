"""D1029 (owner, 30 Nov 2026: "describe the end to end scenario testing we have done, ensure it has its own tab + it runs
in full. People should be able to view it"): the story and the API scenarios each have a Self-test tab that shows them
with or without a run (the story's plan, every scenario "not run"); both run in every full test; and
docs/end-to-end-tests.md describes both for everyone signed in, reached from the Documentation menus."""
import os
import re
import types
from pathlib import Path

import pytest

from eax.testing import api_scenarios, story

ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / "services" / "web" / "src"
DOC = ROOT / "docs" / "end-to-end-tests.md"


def _src(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


# ---------------------------------------------------------------- both run in full
def test_both_are_suites_of_every_full_test():
    from eax.testing import FULL_SUITES, ON_DEMAND, WEB_FULL_SUITES
    for s in ("story", "api-scenario"):
        assert s in FULL_SUITES and s in WEB_FULL_SUITES and s not in ON_DEMAND, s


def test_a_full_run_asks_for_no_suites_so_it_gets_both():
    from eax.testing import FULL_SUITES, store
    line = store.command_line({"level": "detailed", "suites": list(FULL_SUITES)})
    assert "--suite" not in line                       # the full test: every full suite, the story and the scenarios too


def test_a_full_run_asked_with_no_suites_gets_both():
    from eax.testing import store
    for asked in ([], None, "all"):
        got = store.clean_suites(asked)
        assert "story" in got and "api-scenario" in got, asked


def test_asking_for_one_alone_runs_only_that_one():
    from eax.testing import store
    assert store.clean_suites("story") == ["story"] and store.clean_suites(["api-scenario"]) == ["api-scenario"]


# ---------------------------------------------------------------- the story's plan, with no run
def test_the_plan_has_every_part_and_scene_in_order():
    p = story.plan()
    assert p["title"] == story.TITLE and p["planned"] is True and p["cast"] == story.CAST
    assert [x["title"] for x in p["parts"]] == [x["title"] for x in story.PARTS]
    flat = [e for x in p["parts"] for e in x["scenes"]]
    assert len(flat) == len(story.scenes()) and [e["n"] for e in flat] == list(range(1, len(flat) + 1))
    assert {e["outcome"] for e in flat} == {"planned"} and {x["outcome"] for x in p["parts"]} == {"planned"}
    assert all(e["who_name"] == story.CAST[e["who"]] and e["caption"] for e in flat)


def test_the_plan_has_no_placeholder_left_and_no_picture():
    flat = [e for x in story.plan()["parts"] for e in x["scenes"]]
    assert not [e["caption"] for e in flat if re.search(r"\{[a-z_]+\}", e["caption"])]
    assert all(e["shot"] == "" and e["ms"] == 0 and e["detail"] == "" for e in flat)
    assert any("the run's test model" in e["caption"] for e in flat)


def test_the_plan_names_the_screens_and_what_is_left_out():
    p = story.plan()
    assert p["screens"]["planned"] == story.planned_screens() and p["screens"]["reached"] == []
    assert [x["screen"] for x in p["screens"]["left_out"]] == list(story.LEFT_OUT)
    assert sum(1 for x in p["parts"] for e in x["scenes"] if e["screen"]) > 50


def test_the_plan_reads_as_a_story_json_would_for_the_captions():
    text = story.captions(story.plan())
    assert text.startswith(story.TITLE) and "Part 9: Wrap-up" in text and "[planned]" in text and "[passed]" not in text


# ---------------------------------------------------------------- the API scenarios, with and without a run
def test_overview_has_every_scenario_not_run_without_results():
    rows = api_scenarios.overview()
    cat = api_scenarios.catalogue(api_scenarios.DOC_IDS)
    assert [r["id"] for r in rows] == [s["id"] for s in cat]
    assert {r["outcome"] for r in rows} == {"not run"} and all(r["steps"] and r["roles"] for r in rows)
    assert sum(r["kind"] == "positive" for r in rows) == 105 and sum(r["kind"] == "negative" for r in rows) == 75   # AS-177 to AS-180 (D1345); AS-173 to AS-176 (D1269); AS-148 to AS-172 (D1267); AS-142, AS-143 (D1262); AS-144, AS-145 (D1263); AS-146, AS-147 (D1255)


def test_overview_takes_each_scenarios_outcome_by_its_id():
    rows = api_scenarios.overview({"AS-01": {"outcome": "passed", "detail": "9 steps", "ms": 1200},
                                   "AS-02": {"outcome": "failed", "detail": "step 3: 500", "ms": None}})
    by = {r["id"]: r for r in rows}
    assert by["AS-01"]["outcome"] == "passed" and by["AS-01"]["ms"] == 1200 and by["AS-01"]["detail"] == "9 steps"
    assert by["AS-02"]["outcome"] == "failed" and by["AS-02"]["ms"] == 0
    assert by["AS-03"]["outcome"] == "not run"


def test_a_recorded_name_gives_back_its_scenario_id():
    for sc in api_scenarios.catalogue(api_scenarios.DOC_IDS)[:10]:
        assert api_scenarios.result_id(api_scenarios.name_of(sc)) == sc["id"]
    assert api_scenarios.result_id("") == "" and api_scenarios.result_id(None) == ""


def test_a_steps_words_never_hold_a_password_or_token():
    for r in api_scenarios.overview():
        for x in r["steps"] + r["cleanup"]:
            assert not re.search(r"password=|token=|Bearer ", x, re.I), x


def test_counts_add_up():
    from eax.api.platform_tests import scenario_counts
    rows = api_scenarios.overview({"AS-01": {"outcome": "passed"}, "AS-02": {"outcome": "failed"}})
    c = scenario_counts(rows)
    assert c["scenarios"] == len(rows) == c["positive"] + c["negative"]
    assert c["passed"] == 1 and c["failed"] == 1 and c["not run"] == len(rows) - 2
    assert scenario_counts([]) == {"scenarios": 0, "positive": 0, "negative": 0}


# ---------------------------------------------------------------- the endpoints
class _Conn:
    """A connection that answers the endpoint's three queries."""
    def __init__(self, latest=7, exists=True, rows=()):
        self.latest, self.exists, self.rows, self.asked = latest, exists, list(rows), []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def execute(self, sql, params=None):
        q = str(getattr(sql, "text", sql))
        self.asked.append((q, params))
        me = self

        class R:
            def scalar(self):
                return me.latest

            def first(self):
                return (1,) if me.exists else None

            def mappings(self):
                return types.SimpleNamespace(all=lambda: me.rows)
        return R()


def _call(monkeypatch, conn, run_arg):
    from eax.api import platform_tests as pt
    monkeypatch.setattr(pt, "text", lambda s: s)
    return pt.scenarios_of_run(conn, run_arg)


def test_the_endpoint_takes_the_latest_run_with_the_scenarios(monkeypatch):
    rows = [{"name": "AS-01 Models: x (positive)", "outcome": "failed", "detail": "first", "duration_ms": 5},
            {"name": "AS-01 Models: x (positive)", "outcome": "passed", "detail": "repeat", "duration_ms": 6}]
    conn = _Conn(latest=7, rows=rows)
    out = _call(monkeypatch, conn, None)
    assert out["run"] == 7 and "ANY(suites)" in conn.asked[0][0] and conn.asked[0][1] == {"s": "api-scenario"}
    assert conn.asked[1][1] == {"id": 7, "s": "api-scenario"}
    by = {r["id"]: r for r in out["scenarios"]}
    assert by["AS-01"]["outcome"] == "passed" and by["AS-01"]["detail"] == "repeat"      # a repeat's later row wins
    assert out["counts"]["passed"] == 1


def test_a_chosen_run_is_read_not_the_latest(monkeypatch):
    conn = _Conn(latest=7, rows=[])
    out = _call(monkeypatch, conn, "3")
    assert out["run"] == 3 and "ANY(suites)" not in conn.asked[0][0] and conn.asked[1][1]["id"] == 3


def test_the_endpoint_with_no_run_yet_shows_every_scenario_not_run(monkeypatch):
    conn = _Conn(latest=None)
    out = _call(monkeypatch, conn, "")
    assert out["run"] is None and {r["outcome"] for r in out["scenarios"]} == {"not run"} and len(conn.asked) == 1


def test_the_endpoint_refuses_a_run_that_is_not_a_number(monkeypatch):
    with pytest.raises(ValueError, match="Choose a run by its number"):
        _call(monkeypatch, _Conn(), "abc")


def test_the_endpoint_refuses_a_run_that_does_not_exist(monkeypatch):
    with pytest.raises(LookupError, match="No run 99999: choose one of the runs History lists"):
        _call(monkeypatch, _Conn(exists=False), "99999")


def test_the_refusals_become_422_and_404():
    api = _src("services/api/eax/api/platform_tests.py")
    i = api.index('@blp.route("/tests/api-scenarios")')
    body = api[i:i + 1200]
    assert "except ValueError as e:\n                abort(422" in body.replace("\r\n", "\n")
    assert "except LookupError as e:\n                abort(404" in body.replace("\r\n", "\n")


def test_both_endpoints_are_for_whoever_runs_the_self_test():
    api = _src("services/api/eax/api/platform_tests.py")
    for route in ('@blp.route("/tests/story/plan")', '@blp.route("/tests/api-scenarios")'):
        i = api.index(route)
        assert '@require_auth("system.operate")' in api[i:i + 700], route
    assert "GET  /api/v1/admin/tests/story/plan" in api and "GET  /api/v1/admin/tests/api-scenarios?run=<id>" in api


# ---------------------------------------------------------------- the tabs
def test_each_has_its_own_tab():
    jsx = _src("services/web/src/TestRuns.jsx")
    assert '["story", "Story"], ["demos", "Demos"], ["tutorials", "Tutorials"], ["api-scenarios", "API scenarios"]]' in jsx
    assert '{tab === "api-scenarios" && data && <ApiScenariosTab runs={data.runs} />}' in jsx
    assert 'import ApiScenariosTab from "./ApiScenariosTab";' in jsx
    assert '["story", "Story"], ["demos", "Demos"], ["tutorials", "Tutorials"], ["api-scenarios", "API scenarios"]] }' in _src("services/web/src/adminNav.js")


def test_the_story_tab_shows_the_plan_with_no_run():
    tab = _src("services/web/src/StoryTab.jsx")
    assert '"/api/v1/admin/tests/story/plan"' in tab and "The plan: the story as it will be told" in tab
    assert "No run with the story yet: below is the plan" in tab
    assert "data.planned ?" in tab and 'planned: ["quiet", "○"]' in tab
    assert "{data && id > 0 && <button" in tab                     # no zip of a plan
    assert "disabled" not in tab


def test_the_api_scenarios_tab_reads_its_endpoint_and_finds():
    tab = _src("services/web/src/ApiScenariosTab.jsx")
    assert "/api/v1/admin/tests/api-scenarios" in tab and 'includes("api-scenario")' in tab
    for want in ("Kind", "How it went", "Id, screen or words", "not run", "#/documentation/api-scenarios", "s.steps.map", "s.cleanup"):
        assert want in tab, want
    assert "disabled" not in tab and "dangerouslySetInnerHTML" not in tab


def test_the_tabs_have_on_screen_help():
    import json
    cat = json.loads(_src("services/web/src/help/catalogue.json"))
    assert {"tab:API scenarios", "tab:Story", "field:How it went", "field:Id, screen or words"} <= set(cat)
    assert "The plan" in " ".join(cat["tab:Story"]["how"])


# ---------------------------------------------------------------- everyone can read it
def test_the_documentation_menus_link_it():
    menu = _src("services/web/src/menu.js")
    assert menu.count('{ label: "End-to-end tests: the story and the API scenarios", href: "#/documentation/end-to-end-tests" }') == 2


def test_the_document_ships_for_everyone_signed_in():
    os.environ["EAX_SHIPPED_DOCS"] = str(ROOT)
    from eax import shipped_docs as D
    keys = {k: D.group_of(k) for k, _p in D._sources(D.root())}
    assert keys["end-to-end-tests"] == "Using EA Explorer" and keys["story"] == "Using EA Explorer"
    assert "api-scenarios" in keys
    doc = (ROOT / "services/api/eax/api/documentation.py").read_text(encoding="utf-8")
    assert '@require_auth("system.operate")' not in doc


def test_the_document_matches_the_story_and_the_scenarios():
    text = DOC.read_text(encoding="utf-8")
    doc = DOC.read_bytes()
    assert b"\r\n" not in doc or b"\n" not in doc.replace(b"\r\n", b"")  # one line ending throughout (git keeps LF, a Windows checkout CRLF: either is right, never a mix)
    assert text.startswith("# End-to-end tests: the story and the API scenarios")
    assert f"{len(story.PARTS)} parts, {len(story.scenes())} scenes" in text
    for n, part in enumerate(story.PARTS, 1):
        assert f"{n}. {part['title']} ({len(part['scenes'])} scenes)" in text, part["title"]
    cat = api_scenarios.catalogue(api_scenarios.DOC_IDS)
    pos = sum(s["kind"] == "positive" for s in cat)
    assert f"{len(cat)} scenarios: {pos} positive, {len(cat) - pos} negative" in text
    for where in ("Self-test › Story", "Self-test › API scenarios", "[The story](story.md)", "[API scenarios](api-scenarios.md)",
                  "eax test story", "eax test api-scenario", "eax test full"):
        assert where in text, where


def test_the_document_names_no_password_or_secret():
    text = DOC.read_text(encoding="utf-8").lower()
    assert "password" not in text and "token" not in text


def test_the_decision_is_recorded():
    assert "| D1029 | **" in _src("docs/decisions.md")
