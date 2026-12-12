"""D1158 (Release 18; owner, 11 Dec 2026, 14:56: "when we run tests from command line can at the end we get a summary
table set / Set 1 Test Type, Number of tests, Pass, Fail, Skipped, % With a total line / Set 2 Code Coverage as before
with a total line" and "with a link to file with what failed with logs etc"): eax test full ends with the two tables
and the path of failures.md, written beside the summary page, every failure step by step with its report and logs."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import fullreport as F  # noqa: E402


def _summary() -> dict:
    return {"folder": "full-20261211T120000Z", "finished_at": "2026-12-11T12:00:00Z", "version": "18.0.0", "steps": [],
            "dev": {"file": "dev-check-x.log", "passed": True, "steps": [], "unit": (1, 99), "unit_skipped": 3,
                    "unit_failures": ["FAILED tests/test_a.py::test_b - AssertionError"]},
            "selftest": {"folder": "20261211T014534Z", "tally": {"failed": 2},
                         "by_suite": {"api": {"passed": 90, "failed": 0, "warning": 5, "skipped": 4},
                                      "tutorials": {"passed": 139, "failed": 2, "warning": 0, "skipped": 0}},
                         "failed_lines": ["FAILED tutorialstutorial: X-03 loads cmdb-export.xlsx: the preview"],
                         "coverage": {"percent": 77.3, "goal": 85.0, "lines": 1000, "run": 773, "api": 88.0,
                                      "api_lines": 400, "api_run": 352, "jobs": 90.0, "jobs_lines": 100, "jobs_run": 90},
                         "screens": {"screens": 221, "covered": 200, "percent": 90.5, "bar": 85.0}},
            "backup": {"folder": "backup-restore-x", "passed": False, "checks": 60, "failed": 1, "skipped": 1,
                       "all_failures": ["S7: the document's file downloads: 409, same=False"]},
            "more": [{"kind": "cases", "title": "Backup and restore cases", "folder": "backup-cases-x",
                      "counts": {"passed": 80, "failed": 0, "warning": 2, "skipped": 1}, "failures": []}]}


def test_set_1_counts_each_kind_of_test_with_a_total():
    rows, total = F.test_rows(_summary())
    assert rows[0] == ["Unit tests (dev check)", 103, 99, 1, 3]
    assert ["Self-test: api", 99, 95, 0, 4] in rows                 # a warning counts as passed
    assert ["Backup and restore test", 60, 58, 1, 1] in rows
    assert total == ["Total", sum(r[1] for r in rows), sum(r[2] for r in rows), 4, sum(r[4] for r in rows)]


def test_a_run_with_a_failure_never_shows_100_percent():
    assert F._p(9347, 4) == "99.9%" and F._p(10, 0) == "100.0%" and F._p(0, 0) == "-"


def test_set_2_is_the_coverage_with_our_code_as_the_total():
    rows, total, screens = F.coverage_rows(_summary())
    assert [r[0] for r in rows] == ["The API", "The background jobs", "The rest of our code"]
    assert rows[2][1:3] == [500, 331] and total[:4] == ["Total (our code)", 1000, 773, 77.3]
    assert screens.startswith("Screens: 200 of 221")


def test_the_console_shows_both_sets_and_where_the_failures_are():
    out = "\n".join(F.console(_summary(), "work/tests/full-x/failures.md"))
    assert "Set 1: the tests" in out and "Set 2: code coverage" in out
    assert "Test type" in out and "% passed" in out and "Total" in out and "Total (our code)" in out
    assert "What failed, with where its logs are: work/tests/full-x/failures.md" in out


def test_failures_md_lists_every_failure_with_its_logs(tmp_path):
    md = F.failures_md(_summary(), tmp_path)
    assert "## Dev check" in md and "test_a.py::test_b" in md and "dev-check-x.log" in md
    assert "## Self-test" in md and "X-03" in md and "runner-output.log" in md and "report.html" in md
    assert "## Backup and restore test" in md and "409" in md and "eax restores" in md


def test_nothing_failed_says_so(tmp_path):
    s = {"folder": "full-x", "finished_at": "", "steps": [], "more": []}
    assert "Nothing failed." in F.failures_md(s, tmp_path)


def test_the_full_test_prints_them_and_writes_the_file():
    main = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'fullreport.console(summary, str(folder / "failures.md"))' in main
    src = (ROOT / "eaxcli" / "fullreport.py").read_text(encoding="utf-8")
    assert '(folder / "failures.md").write_text(failures_md(summary, tests)' in src
