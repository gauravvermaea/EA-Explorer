"""D1375 (the server's full test, 31 Dec 2026): the tutorials suite returned early (the catalogue not reached) with its
browser still started, so the journeys' Playwright refused to start ("inside the asyncio loop") and the self-test
ended there: no browser, reports, attack or backup suites and no code coverage, and failures.md said nothing of it.
Now the tutorials' browser is always closed, a broken run still keeps the coverage of what ran, and failures.md says
the self-test broke. Also: inside eax's own container (the deploy repository's ./eax) the operators' group is not
checked, and eaxpy setup-groups hands over to eax.sh, which makes the group."""

from __future__ import annotations

from pathlib import Path

from eaxcli import fullreport

from eax.testing import tutorials_check as T

REPO = Path(__file__).resolve().parents[3]


class Doer:
    filmed = False

    def __init__(self):
        self.closed = 0

    def close(self):
        self.closed += 1


def test_the_tutorials_browser_is_closed_when_the_catalogue_is_not_reached(monkeypatch):
    monkeypatch.setattr(T, "catalogue", lambda version, get: ("main", None, "GitHub did not answer: this installation cannot reach it"))
    d, got = Doer(), []
    counts = T.run("http://api", "t", {}, lambda *a, **k: got.append(a), lambda *a: None, log=lambda s: None, doer=d)
    assert d.closed == 1 and counts["skipped"] == 1


def test_the_tutorials_browser_is_closed_when_there_is_no_root_metamodel(monkeypatch):
    monkeypatch.setattr(T, "catalogue", lambda version, get: ("main", {"tutorials": []}, ""))
    monkeypatch.setattr(T, "call", lambda *a, **k: (500, {}))
    d = Doer()
    T.run("http://api", "t", {}, lambda *a, **k: None, lambda *a: None, log=lambda s: None, doer=d)
    assert d.closed == 1


def test_the_tutorials_browser_is_closed_when_the_suite_breaks(monkeypatch):
    def boom(version, get):
        raise RuntimeError("broke")
    monkeypatch.setattr(T, "catalogue", boom)
    d = Doer()
    try:
        T.run("http://api", "t", {}, lambda *a, **k: None, lambda *a: None, log=lambda s: None, doer=d)
    except RuntimeError:
        pass
    assert d.closed == 1


def test_a_broken_run_keeps_the_coverage_of_what_ran():
    src = (REPO / "services/api/eax/testing/run.py").read_text(encoding="utf-8")
    broke = src.split("except Exception as exc:  # noqa: BLE001 - the run itself broke")[1].split("finally:")[0]
    assert "coverage_result(r, got[\"super-admin\"]" in broke


def test_failures_md_says_the_self_test_broke():
    s = {"finished_at": "x", "version": "19.6.0", "folder": "full-1",
         "steps": [{"title": "self-test", "passed": False, "why": "ops /app/ops.py test ended with exit 1",
                    "kind": "selftest"}],
         "selftest": {"folder": "20261231T085326Z", "state": "error", "reason": "3 critical checks with a warning",
                      "tally": {"passed": 3588, "failed": 0}, "failed_lines": []}}
    md = fullreport.failures_md(s, Path("/w/tests"))
    assert "## Self-test" in md and "did not end well (ops /app/ops.py test ended with exit 1" in md
    assert "the code coverage" in md and "/w/tests/20261231T085326Z/run.log" in md


def test_a_self_test_that_passed_says_nothing():
    s = {"finished_at": "x", "folder": "full-1", "steps": [{"title": "self-test", "passed": True, "kind": "selftest"}],
         "selftest": {"folder": "f", "state": "done", "tally": {"failed": 0}}}
    assert "## Self-test" not in fullreport.failures_md(s, Path("/w"))


def test_set_1_never_shows_a_broken_self_test_as_all_passed():
    s = {"selftest": {"state": "error", "tally": {"failed": 0}, "by_suite": {"api": {"passed": 10}}}}
    rows, total = fullreport.test_rows(s)
    assert ["Self-test: stopped before its end (its later suites not run)", 1, 0, 1, 0] in rows and total[3] == 1
    ok = {"selftest": {"state": "done", "tally": {"failed": 0}, "by_suite": {"api": {"passed": 10}}}}
    assert not any("stopped" in r[0] for r in fullreport.test_rows(ok)[0])


def test_the_published_releases_are_cloned_when_the_deploy_folder_is_gone(tmp_path):
    from eaxcli import releases as R
    ran = []
    R.deploy_here(tmp_path / "EA-Explorer-Deploy", run=lambda *a, **k: ran.append(a))
    assert ran == [("clone", "--quiet", "https://github.com/gauravvermaea/EA-Explorer-Deploy.git",
                    str(tmp_path / "EA-Explorer-Deploy"))]
    ran.clear()
    (tmp_path / "there").mkdir()
    R.deploy_here(tmp_path / "there", run=lambda *a, **k: ran.append(a))
    assert ran == []                                                     # a folder that is there is never touched
