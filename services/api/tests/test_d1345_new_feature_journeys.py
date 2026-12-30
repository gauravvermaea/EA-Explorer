"""D1345: the screens of Agile sprints, scenario planning and enterprise discovery walked in the browser (owner, 28 Dec
2026, 23:00: "please always write UI and api test cases for anything new thats developed").

Three journeys: an Agile project made with its target model, its backlog filled and prioritised, a sprint planned and
reviewed, an item taken out; the run's scenario planning study read on its tab, every part and its working; a discovery
project set up, a source added and removed, the project deleted (refused to an Architect). Each word the journeys look
for is the screen's own (checked here against the JSX). A choice named only by its aria-label (the review's radios) is
found by that name.

What can be abused: nothing new; the journeys work on the run's own project and names, removed with its test data.
"""

import re
from pathlib import Path

from eax.testing import fixtures, howdoi_check, sp_study
from eax.testing import ui_flows as U

WEB = Path(__file__).resolve().parents[2] / "web" / "src"


def _j(start: str) -> dict:
    return next(j for j in U.JOURNEYS if j["name"].startswith(start))


def _jsx(name: str) -> str:
    return (WEB / name).read_text(encoding="utf-8")


def test_the_three_journeys_are_in_the_run():
    names = [j["name"] for j in U.NEW_FEATURE_JOURNEYS]
    assert [n.split(":")[0] for n in names] == ["Agile sprints", "scenario planning", "enterprise discovery"]
    assert all(j in U.JOURNEYS for j in U.NEW_FEATURE_JOURNEYS)


def test_agile_walks_the_sprint_from_plan_to_review():
    steps = _j("Agile sprints")["steps"]
    clicks = [s.get("click") for s in steps if s.get("click")]
    for c in ("Create empty", "Add the model", "Create the project", "Set", "Add", "Plan the sprint", "Record the review",
              "Take out"):
        assert c in clicks, c
    chosen = [s["choose"] for s in steps if "choose" in s]
    assert chosen == ["B", U._MAP, U._MAP + ": accepted"]
    assert {"open": "#/projects/{$pid}/sprints", "expect": "The architecture is built sprint by sprint", "timeout": 60000} in steps
    assert steps[-1]["expect"] == "1 sprint(s) · 0 in the backlog · 1 accepted"


def test_agile_words_are_the_screens():
    js = _jsx("Sprints.jsx")
    for w in ("The architecture is built sprint by sprint", "Goal (what the sprint must achieve)", "Who accepts its deliverables",
              "Plan the sprint", "Demo: what was shown, and to whom", "Retrospective: how the team worked, and what changes next sprint",
              "Record the review", "Sprints before", "Take out", "Add an item by its title", "change to", "Prioritised by",
              "✓ accepted", "aria-label={`${i.title}: accepted`}", "sprint(s) · {d.backlog.length} in the backlog · {d.accepted} accepted"):
        assert w in js, w
    assert "The riskiest first: the riskiest parts of the business change" in (
        Path(U.__file__).resolve().parents[1] / "agile.py").read_text(encoding="utf-8")


def test_planning_reads_every_part_of_the_runs_study():
    j = _j("scenario planning")
    said = [s.get("expect") for s in j["steps"]]
    assert j["steps"][0]["open"] == "#/projects/{p}/planning"
    for w in (sp_study.QUESTION, f"Recommendation: {sp_study.BUY}", sp_study.FORCE, sp_study.CHEAP, sp_study.DEAR,
              sp_study.SIGN, sp_study.GAME, sp_study.ROBUST, sp_study.DOMINANT):
        assert w in said, w
    js = _jsx("ScenarioPlanning.jsx")
    for w in ("Read only. The study is made with your AI assistant through MCP", "Driving forces", "The futures", "Signposts",
              "The options across the futures", "The players", "Recommendation"):
        assert w in js, w


def test_discovery_sets_up_and_removes_its_own_and_is_refused_to_an_architect():
    j = _j("enterprise discovery")
    assert j["refused"] == {"role": "architect", "open": "#/discovery-projects",
                            "disabled_or_absent": "＋ Set up a discovery project"}
    clicks = [s.get("click") for s in j["steps"] if s.get("click")]
    assert clicks.index("＋ Add a source") < clicks.index("Remove") < clicks.index("Delete")
    assert j["steps"][-1] == {"expect_not": U._DISCOVERY, "within": "table", "timeout": 30000}   # the list (D1366)
    js = _jsx("DiscoveryProjects.jsx")
    for w in ("Enterprise discovery", "＋ Set up a discovery project", "＋ Add a source", 'label="Where it is"',
              'label="Target model"', ">Remove<", ">Delete<"):
        assert w in js, w
    # its names are the run's own, as the clean-up removes them (fixtures.purge: self_test_<run>_...)
    assert U._DISCOVERY.startswith("self_test_{sid}_") and fixtures.ours(U._DISCOVERY.replace("{sid}", "abc"), "abc")


def test_the_discovery_how_do_i_pages_are_done_by_the_journey():
    j = _j("enterprise discovery")["name"]
    for page in ("set-up-a-discovery-project", "add-a-discovery-source"):
        assert howdoi_check.PAGES[page] == {"how": "journey", "journey": j}
    src = Path(howdoi_check.__file__).read_text(encoding="utf-8")
    assert src.count(f'_j("{j}")') == 2


def test_a_choice_named_by_its_aria_label_is_found():
    src = Path(U.__file__).read_text(encoding="utf-8")
    i = src.index('elif "choose" in s:')
    part = src[i:i + 3500]
    assert 'root.get_by_label(s["choose"], exact=True)' in part
    assert part.index("get_by_label(s[\"choose\"]") < part.index('return f"no choice')
    assert re.search(r'get_attribute\("type"\) in \("radio", "checkbox"\)', part)
