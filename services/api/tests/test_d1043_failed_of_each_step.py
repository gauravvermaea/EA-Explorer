"""D1043 (owner, 1 Dec 2026, 14:09: "On summary page can we have one line for how many tests failed in each Step ...
Just step name and number failed out of total, dont tell warnings"): the summary page and the Summary screen start with
a line a step: its name and "N failed of M"; a warning is counted in the total, never named and never as failed."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import fullreport as F  # noqa: E402

STEPS = [("dev check", False, "ended with 1"), ("self-test", False, "exit 1"), ("backup and restore test", True, ""),
         ("backup and restore cases", False, "ended with 1"), ("SonarQube scan", False, "issues"), ("DR drill", True, ""),
         ("release test", True, ""), ("upgrade test", True, ""), ("site mirror test", True, ""),
         ("every safe eax command", True, ""), ("no test container left running", True, "")]


def _tests(tmp_path) -> Path:
    t = tmp_path / "tests"
    t.mkdir()
    (t / "dev-check-20261201-001018.log").write_text(
        "== lint\nF401\n== tests\n==== 6 failed, 4175 passed, 122 skipped, 156 warnings in 1870.14s (0:31:10) ====\n", encoding="utf-8")
    (t / "dev-check-20261201-001018.json").write_text(json.dumps({"log": "dev-check-20261201-001018.log", "passed": False, "steps": [
        {"title": "website", "passed": True}, {"title": "lint", "passed": False}, {"title": "tests", "passed": False},
        {"title": "documents", "passed": True}]}), encoding="utf-8")
    run = t / "20261130T221118Z"
    run.mkdir()
    (run / "summary.json").write_text(json.dumps({"tally": {"passed": 4074, "failed": 24, "warning": 135, "skipped": 140},
                                                  "by_suite": {"story": {"passed": 1, "failed": 1, "warning": 0, "skipped": 7},
                                                               "api-scenario": {"passed": 88, "failed": 18, "warning": 0, "skipped": 2},
                                                               "api": {"passed": 2790, "failed": 2}}}), encoding="utf-8")
    br = t / "backup-restore-20261201T035020Z"
    br.mkdir()
    (br / "report.json").write_text(json.dumps({"passed": True, "results": [{"ok": True}, {"ok": True}]}), encoding="utf-8")
    sq = t / "sonar-20261201-080251"
    sq.mkdir()
    (sq / "summary.json").write_text(json.dumps({"passed": False, "to_fix": 28, "issues": 201, "hotspots": 0}), encoding="utf-8")
    dr = t / "drill-20261201T064530Z"
    dr.mkdir()
    (dr / "report.md").write_text("**Passed** in 46 minutes\n\n| ok | a step | 12 | note |\n| warn | another | 3 | slow |\n", encoding="utf-8")
    bc = t / "backup-cases-20261201T043617Z"
    bc.mkdir()
    (bc / "report.json").write_text(json.dumps({"passed": False, "results": [{"name": "a", "ok": True}, {"name": "b", "ok": False},
                                                                               {"name": "c", "ok": "warn"}, {"name": "d", "ok": None}]}), encoding="utf-8")
    up = t / "upgrade-test-20261201T111421Z"
    up.mkdir()
    (up / "report.json").write_text(json.dumps({"passed": True, "skipped": "no candidate", "results": []}), encoding="utf-8")
    return t


def _by(tmp_path) -> dict:
    s = F.gather(_tests(tmp_path), time.time() - 3600, STEPS)
    return s, {x["title"]: x for x in s["steps"]}


def test_each_step_has_its_failed_of_the_total(tmp_path):
    _s, by = _by(tmp_path)
    assert by["dev check"]["failed_of"] == [7, 4184]                 # 6 unit tests + lint, of 4181 tests + 3 other checks
    assert by["self-test"]["failed_of"] == [24, 4233]                # warnings in the total, skipped left out
    assert by["backup and restore test"]["failed_of"] == [0, 2]
    assert by["backup and restore cases"]["failed_of"] == [1, 3]      # the warning in the total, not failed; the skip out
    assert by["SonarQube scan"]["failed_of"] == [28, 201]
    assert by["DR drill"]["failed_of"] == [0, 2]                       # a warn step is not a failure
    assert by["no test container left running"]["failed_of"] == [0, 1]
    assert by["upgrade test"]["skipped"] == "no candidate"


def test_a_step_with_no_figures_says_passed_or_failed(tmp_path):
    _s, by = _by(tmp_path)
    assert by["release test"]["failed_of"] is None and F.step_line(by["release test"]) == "passed"
    assert F.step_line({"title": "x", "passed": False}) == "failed"


def test_the_page_has_the_steps_as_a_table_with_a_total_and_the_share_passed(tmp_path):
    s, _by_ = _by(tmp_path)
    page = F.page(s)
    head = page.split('<table class="steps">', 1)[1].split("</table>", 1)[0]
    assert "<th>Step</th><th>Failed</th><th>Total</th><th>% passed</th><th>Start</th><th>End</th><th>Time</th>" in head
    assert "<td>dev check</td><td>7</td><td>4,184</td><td>99.8%</td>" in head
    assert "<td>self-test</td><td>24</td><td>4,233</td><td>99.4%</td>" in head
    assert "<td>story (the end-to-end story) (within the self-test)</td><td>1</td><td>2</td><td>50.0%</td>" in head
    assert "<td>upgrade test</td><td>skipped</td>" in head
    assert "warn" not in head.lower()


def test_the_total_adds_each_step_once(tmp_path):
    s, _by_ = _by(tmp_path)
    rows, total = F.step_rows(s["steps"])
    # dev 7/4184, self-test 24/4233 (its story and scenarios not again), backup 0/2, cases 1/3, sonar 28/201,
    # DR 0/2, containers 0/1; release passed with no figures, upgrade skipped
    assert total[:4] == ["Total", "60", "8,626", "99.3%"]
    assert F.pct(0, 0) == "-" and F.pct(1, 4) == "75.0%"


def test_the_screen_shows_the_same_table():
    jsx = (REPO / "services/web/src/FullSummary.jsx").read_text(encoding="utf-8")
    assert "export function StepTable({ s })" in jsx and "<th>% passed</th>" in jsx and '"Total"' in jsx
    assert "if (!x.within) { f += a; t += b; }" in jsx and "<StepTable s={s} />" in jsx
    assert "function withCounts(s)" in jsx      # a summary kept before D1043 gets its figures worked out on the screen
    assert "{x.passed ? \"ok\" : <b>FAILED</b>} {x.title}" not in jsx


def test_the_unit_test_counts_are_read_from_the_log(tmp_path):
    log = tmp_path / "l.log"
    log.write_text("x\n=== 3 failed, 10 passed, 1 error in 2.5s ===\n", encoding="utf-8")
    assert F.unit_counts(log) == (4, 10)
    log.write_text("nothing\n", encoding="utf-8")
    assert F.unit_counts(log) is None and F.unit_counts(tmp_path / "missing.log") is None


def test_the_story_and_the_api_scenarios_have_lines_of_their_own_after_the_self_test(tmp_path):
    s, by = _by(tmp_path)
    titles = [x["title"] for x in s["steps"]]
    i = titles.index("self-test")
    assert titles[i + 1:i + 3] == ["story (the end-to-end story)", "API scenarios (end to end)"]
    assert by["story (the end-to-end story)"]["failed_of"] == [1, 2]
    assert by["API scenarios (end to end)"]["failed_of"] == [18, 106]
    assert "<td>site mirror test</td>" in F.page(s)


def test_no_self_test_no_suite_lines(tmp_path):
    t = tmp_path / "t"
    t.mkdir()
    s = F.gather(t, time.time() - 60, [("dev check", True, "")])
    assert [x["title"] for x in s["steps"]] == ["dev check"]
