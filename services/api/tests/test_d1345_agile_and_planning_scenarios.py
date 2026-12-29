"""D1345: API scenarios for Agile sprints and scenario planning, positive and negative (owner, 28 Dec 2026, 23:00:
"Please write detailed test cases for these ... please always write UI and api test cases for anything new thats
developed").

AS-177 and AS-178: an Agile project's backlog, sprints and reviews, and every refusal. AS-179 and AS-180: a scenario
planning study through the MCP tools as the person's AI makes it (each change previewed, then confirmed), and every
refusal. The runner gains an MCP step (mc, mbad); the run's project holds a finished study (sp_study.py) for the
Scenario planning tab's journey and AS-180.

What can be abused: nothing new; the scenarios use the run's own tokens on the run's own projects.
"""

import inspect
import json

from eax import scenario_planning as sp
from eax.testing import api_scenarios as A
from eax.testing import sp_study as S

IDS = A.DOC_IDS
CAT = {s["id"]: s for s in A.catalogue(IDS)}


def test_the_four_scenarios_and_their_kinds():
    assert [CAT[i]["kind"] for i in ("AS-177", "AS-178", "AS-179", "AS-180")] == ["positive", "negative", "positive", "negative"]
    assert list(CAT["AS-180"]["needs"]) == ["project"]


def test_agile_positive_plans_and_reviews_two_sprints():
    steps = CAT["AS-177"]["steps"]
    made = next(s for s in steps if s["method"] == "post" and s["path"] == "/api/v1/projects")
    assert made["body"]["template"] == "agile" and made["body"]["models"][0]["role"] == "target"
    plans = [s for s in steps if s["method"] == "post" and s["path"].endswith("/agile/sprints")]
    reviews = [s for s in steps if s["path"].endswith("/review")]
    assert len(plans) == 2 and len(reviews) == 2
    assert reviews[0]["body"]["decisions"] == {"{i1}": {"accepted": True, "note": "agreed by the board"}}
    assert reviews[1]["body"]["decisions"] == {"{i2}": False}
    assert any(s.get("has", {}).get("backlog.0.returned") == 1 for s in steps)        # back to the backlog, counted
    assert any(s["method"] == "delete" and "/backlog/" in s["path"] for s in steps)


def test_agile_negative_says_each_refusal_in_words():
    said = {s.get("says") for s in CAT["AS-178"]["steps"] if s.get("refusal")}
    for words in ("Choose what to add", "A sprint is 1 to 90 days long", "a whole number of days", "Prioritise by one of",
                  "Give the sprint its goal", "Agree the ADM phases", "Name who accepts", "Pick at least one backlog item",
                  "ends on or after the day it starts", "not waiting in the backlog", "A sprint is still open",
                  "an item in a sprint stays until the review", "Decide every item of the sprint", "was reviewed already",
                  "A reviewed sprint keeps its dates"):
        assert words in said, words
    assert any(s.get("refused") and s["who"] == A.NR for s in CAT["AS-178"]["steps"])


def test_planning_positive_goes_through_mcp_each_change_confirmed():
    steps = CAT["AS-179"]["steps"]
    tools = [s["mcp"] for s in steps if s.get("mcp")]
    assert tools[:2] == ["sp_templates", "sp_start"] and tools.count("sp_save") == len(S.PARTS)
    assert tools[-2:] == ["sp_finish", "sp_mark_signposts"]
    assert all(s["confirm"] for s in steps if s.get("mcp") in ("sp_start", "sp_save", "sp_finish", "sp_mark_signposts"))
    read = next(s for s in steps if s["what"].startswith("the tab: version 1 finished"))
    assert S.ROBUST in read["shows"] and S.DOMINANT in read["shows"]


def test_planning_negative_refuses_and_throws_the_draft_away():
    sc = CAT["AS-180"]
    said = [s["says"] for s in sc["steps"] if s.get("refusal")]
    for words in ("No draft study is open", "is not one of the signposts", "seen is true or false",
                  "Say what question the study answers", "A template is one of", "A draft study is open", "A part is one of",
                  "which is not one of the uncertainties saved", "belongs to one of the futures saved",
                  "is for one of the options saved", "A force's kind is one of", "The study still needs"):
        assert words in said, words
    starts = [(s["who"], bool(s.get("refusal"))) for s in sc["steps"] if s.get("mcp") == "sp_start"]
    assert starts.index((A.RV, True)) < starts.index((A.SU, False))      # the Stakeholder before a draft is open
    assert [s.get("mcp") for s in sc["cleanup"]][0] == "sp_discard"
    assert sc["steps"][0]["body"]["project"] == IDS["project"]


def test_the_mcp_step_confirms_after_the_preview(monkeypatch):
    from eax.testing import discovery_projects_check as D
    calls = []

    def fake(url, token, tool, args, timeout=60):
        calls.append((tool, dict(args)))
        if "confirm" not in args:
            return 200, {"preview": {"will": ["x"]}, "confirm": "tok"}, ""
        return 200, {"version": 1, "status": "draft"}, ""
    monkeypatch.setattr(D, "mcp_call", fake)
    step = A.mc("start", "sp_start", {"project": "{p}", "question": "q"}, confirm=True)
    status, answer, req = A._do("https://x", step, "t", {"p": "P1"})
    assert status == 200 and answer == {"version": 1, "status": "draft"}
    assert calls == [("sp_start", {"project": "P1", "question": "q"}), ("sp_start", {"project": "P1", "question": "q", "confirm": "tok"})]
    assert req.startswith("MCP sp_start") and "(then confirmed)" in req


def test_a_tool_refusal_answers_400_and_is_not_confirmed(monkeypatch):
    from eax.testing import discovery_projects_check as D
    calls = []
    monkeypatch.setattr(D, "mcp_call", lambda url, token, tool, args, timeout=60: calls.append(tool) or (200, {"error": "No draft"}, ""))
    step = A.mbad("x", "sp_save", {"project": "P"}, "No draft", confirm=True)
    status, answer, _ = A._do("https://x", step, "t", {})
    assert status == 400 and calls == ["sp_save"]
    assert A.check(step, status, answer, {})[0] == "passed"


def test_the_run_study_holds_together():
    run = {k: [] for k in sp.PARTS} | {"template": "single", "organisation": S.US}
    for part, items in S.PARTS:
        run[part] = items
    w = json.dumps(sp.work(run), ensure_ascii=False)
    assert sp._missing(run) == [] and S.ROBUST in w and S.DOMINANT in w


def test_the_run_study_is_made_with_the_fixtures():
    from eax.testing import fixtures
    src = inspect.getsource(fixtures.models_and_project)
    assert "sp_study.make(pc, str(p[\"project\"]), me)" in src
    made = inspect.getsource(S.make)
    assert made.index("sp.start(") < made.index("sp.save(") < made.index("sp.finish(") and made.count("confirm=True") == 3
