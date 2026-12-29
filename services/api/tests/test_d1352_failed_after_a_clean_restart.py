"""D1352: eax clean-restart-full-test --failed goes on from the full test the cleanup kept, its self-test run with it.

The owner, 29 Dec 2026, 17:32: "ERROR: No full test to go on from in ...\\work\\tests: run .\\eax test full once, then
--failed." The cleanup had moved work/tests into logs/backups/tests-<time>-before-cleanup (D1258) and wiped the
databases, the self-test's results with them."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from eaxcli import full_again as F
from openpyxl import Workbook

from eax.testing import bring_back as B

ROOT = Path(__file__).resolve().parents[3]
HEAD = ("Suite", "Check", "Outcome", "Details", "Request", "Response", "Browser", "Video", "Took (ms)", "Importance")
ROWS = [("ui", "journey: model copies: self_test_626070c761d1 copy", "failed", "step 51", None, None, None, None, 1, "critical"),
        ("reports", "reports: Data steward dashboard as super-admin", "failed", "HTTP 503", None, None, None, None, 1, "x"),
        ("api", "GET /api/v1/models", "passed", "", None, None, None, None, 1, "x"),
        ("api", "attack: access", "warning", "200", None, None, None, None, 1, "x"),
        ("api", "", "failed", "no name: left out", None, None, None, None, 1, "x")]


def _report(folder: Path, rows=ROWS, summary=None):
    folder.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.active.title = "About"
    ws = wb.create_sheet("Results")
    ws.append(HEAD)
    for r in rows:
        ws.append(r)
    wb.save(folder / "report.xlsx")
    (folder / "summary.json").write_text(json.dumps(summary or {"run": 6, "folder": folder.name, "state": "failed",
                                                                "suites": ["api", "ui", "reports", "nonsense"],
                                                                "level": "detailed", "version": "19.6.0"}),
                                         encoding="utf-8")


# ---------------------------------------------------------------- the report read back
def test_the_results_sheet_is_read_back(tmp_path):
    _report(tmp_path / "20261228T173809Z")
    got = B.read(tmp_path / "20261228T173809Z")
    assert [(r["suite"], r["outcome"]) for r in got["rows"]] == [("ui", "failed"), ("reports", "failed"),
                                                                  ("api", "passed"), ("api", "warning")]
    assert got["summary"]["run"] == 6 and B.sid_of(got["rows"]) == "626070c761d1"


def test_no_report_is_nothing_to_bring_back(tmp_path):
    assert B.read(tmp_path / "none") is None
    (tmp_path / "half").mkdir()
    (tmp_path / "half" / "summary.json").write_text("{}", encoding="utf-8")
    assert B.read(tmp_path / "half") is None


class Conn:
    def __init__(self, there=None):
        self.there = there

    def execute(self, *a, **k):
        there = self.there

        class R:
            def scalar(self):
                return there
        return R()


def test_a_run_still_in_the_database_is_used_as_it_is(tmp_path):
    assert B.into_db(Conn(there=41), tmp_path, "20261228T173809Z") == 41


def test_a_run_no_longer_there_is_brought_back_with_its_checks_and_id(monkeypatch, tmp_path):
    _report(tmp_path / "20261228T173809Z")
    made, results, ids, states = [], [], [], []
    monkeypatch.setattr(B.store, "create_run", lambda conn, *a, **k: made.append(a) or 7)
    monkeypatch.setattr(B.store, "add_result", lambda conn, rid, suite, name, outcome, detail="": results.append(
        (rid, suite, outcome)))
    monkeypatch.setattr(B.store, "set_fixture_ids", lambda conn, rid, i: ids.append(i))
    monkeypatch.setattr(B.store, "set_state", lambda conn, rid, **k: states.append(k))
    assert B.into_db(Conn(), tmp_path, "20261228T173809Z") == 7
    by, trigger, suites, folder, version, level = made[0]
    assert suites == ["api", "ui", "reports"] and folder == "20261228T173809Z" and version == "19.6.0"
    assert level == "detailed" and len(results) == 4 and ids == [{"sid": "626070c761d1"}]
    assert states[0]["state"] == "failed" and "brought back from 20261228T173809Z/report.xlsx" in states[0]["message"]


def test_the_runner_brings_it_back_before_it_repeats():
    src = (ROOT / "services" / "api" / "eax" / "testing" / "run.py").read_text(encoding="utf-8")
    i, j = src.index("bring_back.into_db(conn, RESULTS, args.repeat_from)"), src.index("store.repeat_options(conn, args.repeat")
    assert i < j and '"--repeat-from"' in src


# ---------------------------------------------------------------- eax: the kept full test put back
def _kept(base: Path, stamp: str, full: str, run: str, failed=True):
    d = base / f"tests-{stamp}-before-cleanup"
    (d / full).mkdir(parents=True)
    (d / full / "summary.json").write_text(json.dumps({"folder": full, "steps": [{"title": "self-test", "passed": not failed}],
                                                       "selftest": {"folder": run}}), encoding="utf-8")
    _report(d / run)
    (d / run / "report.html").write_text("big", encoding="utf-8")
    return d


def test_the_newest_kept_full_test_is_found(tmp_path):
    _kept(tmp_path, "20261228T123256Z", "full-20261228T100000Z", "20261228T090000Z")
    _kept(tmp_path, "20261229T142643Z", "full-20261229T120046Z", "20261228T173809Z")
    assert F.kept_full(tmp_path)["_folder"].name == "full-20261229T120046Z"
    assert F.kept_full(tmp_path / "none") is None


def test_it_is_put_back_with_its_self_tests_report_only(tmp_path):
    kept = tmp_path / "kept"
    _kept(kept, "20261229T142643Z", "full-20261229T120046Z", "20261228T173809Z")
    tests = tmp_path / "work" / "tests"
    run = F.bring_back(F.kept_full(kept), tests)
    assert run == "20261228T173809Z"
    assert F.last_full(tests)["_folder"].name == "full-20261229T120046Z"
    assert sorted(p.name for p in (tests / run).iterdir()) == ["report.xlsx", "summary.json"]   # not the big html
    assert (kept / "tests-20261229T142643Z-before-cleanup" / run / "report.html").is_file()      # copies: kept as was
    assert F.failed_steps(F.last_full(tests)) == {"self-test"}


def test_no_self_test_report_still_brings_the_full_test_back(tmp_path):
    kept = tmp_path / "kept"
    d = _kept(kept, "20261229T142643Z", "full-20261229T120046Z", "20261228T173809Z")
    (d / "20261228T173809Z" / "report.xlsx").unlink()
    assert F.bring_back(F.kept_full(kept), tmp_path / "tests") == ""
    assert F.last_full(tmp_path / "tests") is not None


def test_eax_goes_on_from_the_kept_reports_and_names_the_run():
    src = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert "full_again.kept_full(logkeep.kept_backups(logkeep.folder(ROOT)))" in src
    assert '*(["--from", self_from] if self_from else [])' in src
    i, j = src.index("full_again.kept_full("), src.index('raise Failure(f"No full test to go on from')
    assert i < j


def test_ops_passes_the_folder_to_the_runner(monkeypatch):
    sys.path.insert(0, str(ROOT / "services" / "ops"))
    import testruns as T
    got = {}
    monkeypatch.setattr(T, "run_sequence", lambda *a, **k: got.update(k) or {"run_id": 9, "folder": "f", "code": 0})
    assert T._cli_failed(["--new", "--from", "20261228T173809Z", "--version", "19.6.0"]) == 0
    assert got["repeat_from"] == "20261228T173809Z" and got["new"] is True and got["repeat"] == 0
    assert T._cli_failed(["--from", "../etc"]) == 2                      # a folder name only
    src = (ROOT / "services" / "ops" / "testruns.py").read_text(encoding="utf-8")
    assert 'cmd += ["--repeat-from", repeat_from]' in src
