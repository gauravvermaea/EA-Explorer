"""D1199: the How do I test (Release 19.5; owner, 14 Dec 2026: "let's also add a how do I testing each how do I gets
tested"; 15 Dec 2026, 10:22: "do this now"): every How do I page says how its task is tested, and the browser suite runs
those done on the screens."""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "services" / "api"))


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


H = _load("howdoi_check_d1199", "services/api/eax/testing/howdoi_check.py")
F = _load("ui_flows_d1199", "services/api/eax/testing/ui_flows.py")
TEST_ROLES = {"super-admin", "it-admin", "model-creator", "library-admin", "model-admin", "model-sub-admin", "committer",
              "architect", "history-viewer", "report-viewer"}
IDS = {"sid": "abc123", "model": "m1", "project": "p1", "model_name": "M", "project_name": "P"}


def test_every_how_do_i_page_says_how_it_is_tested_and_nothing_else_is_listed():
    pages = {p.stem for p in (REPO / "docs" / "site" / "how-do-i").glob("*.md")}
    assert pages - set(H.PAGES) == set(), "a How do I page with no entry in howdoi_check.PAGES: say how it is tested"
    assert set(H.PAGES) - pages == set(), "an entry for a How do I page that is not there"
    assert set(H.counts()) <= {"journey", "steps", "view", "suite", "manual", "not yet"}


def test_each_entry_is_complete():
    journeys = {j["name"] for j in F.JOURNEYS}
    for page, e in H.PAGES.items():
        if e["how"] == "journey":
            assert any(n == e["journey"] or n.startswith(e["journey"] + " (part ") for n in journeys), \
                f"{page}: no journey called {e['journey']!r}"
        elif e["how"] in ("steps", "view"):
            assert e["role"] in TEST_ROLES, f"{page}: {e['role']} is not a test role"
            assert e["steps"][0].get("open", "").startswith("#/"), page
            assert all(next(iter(s)) in F.STEP_KINDS for s in e["steps"]), page
        elif e["how"] == "suite":
            assert e["where"].strip(), page
        elif e["how"] == "manual":
            assert e["why"].strip(), page
        else:
            assert e["area"].strip(), page


def test_the_pages_run_as_journeys_with_the_runs_ids():
    js = H.journeys(IDS, F.fill_text)
    assert js and all(j["name"].startswith("how do i: ") for j in js)
    kpis = next(j for j in js if j["name"] == "how do i: see-the-model-kpis")
    assert kpis["steps"][0] == {"open": "#/metamodel/m1/kpis"} and kpis["role"] == "super-admin"   # every page as the Super Admin (owner, 15 Dec 2026, 11:34)
    assert {"no_load_error": True} in kpis["steps"]                         # no read refused and said in red
    health = next(j for j in js if j["name"] == "how do i: see-the-health-of-every-part")
    assert not any("no_load_error" in s for s in health["steps"])             # System admin shows the installation's own reds
    assert len(H.journeys({**IDS, "project": ""}, F.fill_text)) < len(js)      # no project: those pages left out


def test_a_page_a_journey_does_takes_that_journeys_result_from_this_run():
    seen = [("journey: project tasks: add one, change its status, delete it", "passed"),
            ("journey: survey: make, send, answer, Excel as super-admin", "passed"),
            ("journey: survey: make, send, answer, Excel as architect", "failed"),
            ("journey: project tasks: add one, change its status, delete it: refused to no-role", "failed")]
    got = H.journey_results(seen)
    assert got["project tasks: add one, change its status, delete it"] == "passed"   # its refusal is not its result
    assert got["survey: make, send, answer, Excel"] == "failed"                     # every run of it must pass
    lines = []
    tally = H.record_the_rest(got, lambda name, outcome, detail, ms: lines.append((name, outcome, detail)))
    by = {n: (o, d) for n, o, d in lines}
    assert by["how do i: add-a-task"][0] == "passed" and by["how do i: design-a-survey"][0] == "failed"
    assert by["how do i: back-up-now"][0] == "skipped" and "backup-cases" in by["how do i: back-up-now"][1]
    assert by["how do i: try-ea-explorer-in-the-lab"][1].startswith("by hand:")
    assert by["how do i: draw-a-view"] == ("skipped", 'the journey "drawn view: drop, bind, create, line, undo, save" did not run here')
    assert tally["failed"] == 4 and tally["on the screens"] == 1               # the four survey pages, their journey failed
    assert H.of_journey({"a (part 1 of 2)": "passed", "a (part 2 of 2)": "failed"}, "a") == "failed"
    assert H.of_journey({"a (part 1 of 2)": "passed", "a (part 2 of 2)": "passed"}, "a") == "passed"
    assert H.of_journey({"ab": "passed"}, "a") == ""
    outcome, detail = H.coverage_line(tally, {"steps passed": 0, "view passed": 30, "failed": 0})
    assert outcome == "failed" and f"of {len(H.PAGES)} How do I pages done on the screens, 30 opened" in detail


def test_eax_test_howdoi_runs_only_the_how_do_i_pages_in_the_browser_suite():
    ops = (REPO / "services" / "ops" / "testruns.py").read_text(encoding="utf-8")
    assert 'howdoi = "howdoi" in args and not full and not quick' in ops and '+ ["--suite", "ui"]' in ops
    assert 'cmd.append("--howdoi")' in ops and '"howdoi": bool(body.get("howdoi"))' in ops
    run = (REPO / "services" / "api" / "eax" / "testing" / "run.py").read_text(encoding="utf-8")
    assert 'a.add_argument("--howdoi", action="store_true"' in run
    assert 'howdoi = "only" if getattr(args, "howdoi", False) else (' in run      # with the journeys in a whole suite
    ui = (REPO / "services" / "api" / "eax" / "testing" / "ui_journeys.py").read_text(encoding="utf-8")
    assert 'howdoi: str = ""' in ui and "counts.update(howdoi_pages(factory, ids, seen, rec))" in ui
    assert 'and howdoi != "only"' in ui                                            # no page sweep, no screens' coverage then
    help_txt = (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "$ {eax} test howdoi" in help_txt


def test_the_19_6_journeys_viewpoints_and_industry_packs():
    names = {j["name"]: j for j in F.JOURNEYS}
    vp = names["viewpoints: open one, copy it, a taken code refused, change the copy, delete it"]
    words = " ".join(str(s) for s in vp["steps"])
    assert "OVP-T{sid}" in words and "[role=dialog] .status.bad" in words and "Delete" in words   # collision, then cleaned up
    # written from Views.jsx (the Views tab's Standard views), not Viewpoints.jsx, which no screen shows (full test, 15 Dec)
    assert vp["steps"][0]["open"] == "#/metamodel/{m}/views/standard"
    assert vp["refused"] == {"role": "architect", "open": "#/metamodel/{m}/views/standard", "disabled_or_absent": "+ New standard view"}
    packs = names["industry packs from GitHub: every source checked, each pack's state listed"]
    assert any(s.get("click") == "Check for packs" for s in packs["steps"])
    assert not any(s.get("click") in ("Install", "Remove pack") for s in packs["steps"])   # nothing changed that is not the run's
    assert H.PAGES["use-an-industry-pack"]["journey"] == packs["name"]
    jsx = (REPO / "services" / "web" / "src" / "IndustryPack.jsx").read_text(encoding="utf-8")
    assert 'onClick={check}' in jsx and "Check for packs" in jsx and 'className="packs-github"' in jsx
    vjsx = (REPO / "services" / "web" / "src" / "Views.jsx").read_text(encoding="utf-8")
    assert "+ New standard view" in vjsx and "Copy for everyone</button>" in vjsx and 'className="danger"' in vjsx
    assert '["standard", "Standard views"]' in vjsx and ">Edit</button>" in vjsx
    meta = (REPO / "services" / "web" / "src" / "Metamodel.jsx").read_text(encoding="utf-8")
    assert 'import ViewsTab from "./Views"' in meta and '"./Viewpoints"' not in meta    # the screen the journey uses


def test_every_page_with_a_screen_is_at_least_opened_on_it():
    """D1200 (owner, 15 Dec 2026, 10:57: "There should be nothing left in how do i tests"): a page not done by a journey,
    its own steps, another suite or by hand is opened on its task screen (its "screen:" line) as its role; only a page
    whose screen is not one of EA Explorer's (the API's own docs page) is left, said so."""
    left = [p for p, e in H.PAGES.items() if e["how"] == "not yet"]
    assert left == ["try-the-api-in-the-browser"]
    site = REPO / "docs" / "site" / "how-do-i"
    for page, e in H.PAGES.items():
        if e["how"] == "view" and e["steps"][0]["open"].startswith("#/") and (site / f"{page}.md").is_file():
            screen = re.search(r"^screen:\s*(.*)$", (site / f"{page}.md").read_text(encoding="utf-8"), re.M)
            if screen and e["steps"][1]["expect_sel"].startswith("main h1, main h2, main h3"):
                assert e["steps"][0]["open"] == screen.group(1).strip(), page
        if e["how"] == "view":
            assert e["role"] in TEST_ROLES, (page, e["role"])


def test_the_full_test_of_15_december_put_right():
    """The full test of 15 Dec 2026 (14 failed, all the tests' own mistakes): each step now as the screens have it."""
    names = {j["name"]: j for j in F.JOURNEYS}
    desk = names["service desk: ask for something, take it, answer it, mark it done"]["steps"]
    assert {"fill": "What you need", "value": "self_test_{sid} what is needed"} in desk      # "Something else"'s required field
    sql = (REPO / "services" / "api" / "migrations" / "sql" / "0082_r5_service_desk.sql").read_text(encoding="utf-8")
    assert '"label": "What you need", "kind": "textarea", "required": true' in sql
    up = names["project uploads: upload a file, replace it, read its versions, delete it"]
    assert "refused" not in up and "D461" in up["why_no_refusal"]                          # anyone on the project uploads
    assert up["steps"][-1] == {"expect": "self_test_{sid} upload {role} deleted.", "timeout": 15000}
    assert '"may_upload": p.get("status") not in READ_ONLY' in (REPO / "services" / "api" / "eax" / "other_uploads.py").read_text(encoding="utf-8")
    assert "no_load_error" in F.STEP_KINDS
    src = (REPO / "services" / "api" / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    assert 'if bad and loc.count():' in src and "page.reload()" in src                     # red alone is the screen's advice
