"""The SonarQube scan before EA Explorer starts in clean-restart-full-test, and code coverage on by default again (D1232;
owner, 18 Dec 2026, 18:45: "in clean restart full test do sonar scan before you bring ea explorer up only if we are
doing a full test. clean restart will just run the product. test full will run sonar but not bring down enviornment";
"keep code coverage on by default, we will switch it off with switch please")."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))


def _main():
    from eaxcli import main
    return main


# ---------------------------------------------------------------- SonarQube before up
def test_scanned_before_up_only_in_a_whole_full_test():
    m = _main()
    assert m.sonar_first([]) is True
    for flags in (["--no-sonar"], ["--failed"], ["--new"], ["--suite", "ui"], ["--journey", "x"]):
        assert m.sonar_first(flags) is False, flags


def test_clean_scans_after_init_and_before_up(monkeypatch):
    m = _main()
    ran = []
    monkeypatch.setattr(m, "run_self", lambda step: ran.append(step) or 0)
    monkeypatch.setattr(m, "docker_abilities", lambda: None)     # D1296: no Docker here
    monkeypatch.setattr(m, "say", lambda *a, **k: None)
    monkeypatch.setattr(m.stack, "wait_all", lambda minutes: ran.append(["wait", minutes]))
    monkeypatch.setattr(m.stack, "coverage_switch", lambda on: ran.append(["coverage-on", on]))
    monkeypatch.setattr(m.stack, "coverage_refused", lambda off: ran.append(["coverage-off", off]))
    monkeypatch.setattr(m, "ENV_FILE", Path("/nonexistent/eaxexplorer.env"))
    monkeypatch.delenv(m.SONAR_BEFORE, raising=False)
    assert m.clean("clean-restart-full-test", [], False) == 0
    names = [s[0] if s[0] != "test" else " ".join(s[:2]) for s in ran]
    assert names.index("init") < names.index("test sonar") < names.index("up") < names.index("test full")
    assert ran[-1][:2] == ["test", "full"]
    assert ["coverage-on", True] in ran                          # coverage measured from the API's first start
    assert m.os.environ[m.SONAR_BEFORE].split()[0] == "0"


def test_clean_restart_alone_only_runs_the_product(monkeypatch):
    m = _main()
    ran = []
    monkeypatch.setattr(m, "run_self", lambda step: ran.append(step) or 0)
    monkeypatch.setattr(m, "docker_abilities", lambda: None)     # D1296: no Docker here
    monkeypatch.setattr(m, "say", lambda *a, **k: None)
    monkeypatch.setattr(m, "ENV_FILE", Path("/nonexistent/eaxexplorer.env"))
    assert m.clean("clean-restart", [], False) == 0
    assert not any(s[:1] == ["test"] for s in ran)


def test_no_sonar_and_no_coverage_in_the_clean_restart_full_test(monkeypatch):
    m = _main()
    ran = []
    monkeypatch.setattr(m, "run_self", lambda step: ran.append(step) or 0)
    monkeypatch.setattr(m, "docker_abilities", lambda: None)     # D1296: no Docker here
    monkeypatch.setattr(m, "say", lambda *a, **k: None)
    monkeypatch.setattr(m.stack, "wait_all", lambda minutes: None)
    monkeypatch.setattr(m.stack, "coverage_switch", lambda on: ran.append(["coverage-on", on]))
    monkeypatch.setattr(m.stack, "coverage_refused", lambda off: ran.append(["coverage-off", off]))
    monkeypatch.setattr(m, "ENV_FILE", Path("/nonexistent/eaxexplorer.env"))
    assert m.clean("clean-restart-full-test", ["--no-sonar", "--no-coverage"], False) == 0
    assert ["test", "sonar"] not in ran and ["coverage-off", True] in ran and ["coverage-on", True] not in ran
    assert "--no-coverage" in ran[-1] and "--no-sonar" in ran[-1]


def test_a_failed_scan_does_not_stop_the_clean_restart_and_test_full_reports_it(monkeypatch):
    m = _main()
    monkeypatch.setattr(m, "say", lambda *a, **k: None)
    ticks = iter([100.0, 400.0])
    assert m.scan_before_up(run=lambda step: 1, clock=lambda: next(ticks)) == 1
    passed, why, t0, t1 = m.sonar_done_before()
    assert passed is False and "ended with 1" in why and (t0, t1) == (100.0, 400.0)
    monkeypatch.setenv(m.SONAR_BEFORE, "garbage")
    assert m.sonar_done_before() is None
    monkeypatch.delenv(m.SONAR_BEFORE)
    assert m.sonar_done_before() is None


def test_test_full_does_not_scan_again():
    text = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert "before_up = sonar_done_before()" in text
    assert 'steps.append(("SonarQube scan", before_up[0], before_up[1]))' in text
    assert "sonar_since=sonar_since" in text


def test_the_summary_finds_a_scan_made_before_the_test_began(tmp_path):
    import os
    import time

    from eaxcli import fullreport
    sq = tmp_path / "sonar-20261218-180000"
    sq.mkdir()
    (sq / "summary.json").write_text('{"passed": true, "to_fix": 0, "issues": 0}')
    old = time.time() - 3600
    os.utime(sq, (old, old))
    began = time.time()
    assert "sonar" not in fullreport.gather(tmp_path, began, [])
    got = fullreport.gather(tmp_path, began, [], sonar_since=old - 10)
    assert got["sonar"]["folder"] == sq.name


# ---------------------------------------------------------------- code coverage on by default
def test_who_measures():
    m = _main()
    assert m.coverage_wanted([], True) == (True, False)                # the full test: on by default
    assert m.coverage_wanted(["--no-coverage"], True) == (False, True)
    assert m.coverage_wanted([], False) == (False, False)              # a smoke test: as the config file says
    assert m.coverage_wanted(["--coverage"], False) == (True, False)
    assert m.coverage_wanted(["--no-coverage"], False) == (False, True)


def test_the_api_does_not_measure_when_switched_off(monkeypatch, tmp_path):
    from eax import coverage_probe as cp
    monkeypatch.setattr(cp, "_cov", {"c": None})
    monkeypatch.setenv("EAX_COVERAGE", "on")
    off = tmp_path / "coverage-off"
    monkeypatch.setenv("EAX_COVERAGE_OFF_SWITCH", str(off))
    monkeypatch.setenv("EAX_COVERAGE_SWITCH", str(tmp_path / "coverage-on"))
    assert cp.enabled() is True and cp.refused() is False
    off.write_text("--no-coverage\n")
    assert cp.enabled() is False and cp.refused() is True
    assert cp.REFUSE == "/eax-work/coverage-off"


def _stack(monkeypatch, tmp_path, coverage):
    from eaxcli import stack
    monkeypatch.setattr(stack, "WORK", tmp_path)
    monkeypatch.setattr(stack, "setting", lambda name, default="": coverage if name == "EAX_COVERAGE" else default)
    monkeypatch.setattr(stack, "say", lambda *a, **k: None)
    calls = []
    monkeypatch.setattr(stack, "compose", lambda args: calls.append(args))
    monkeypatch.setattr(stack, "wait_core", lambda minutes=15: calls.append(["wait", minutes]) or True)
    import atexit
    monkeypatch.setattr(atexit, "register", lambda *a, **k: calls.append(["atexit", a[0].__name__]))
    return stack, calls


def test_switched_off_for_one_test_and_back_on_after(monkeypatch, tmp_path):
    stack, calls = _stack(monkeypatch, tmp_path, "on")
    stack.coverage_off_for_this_run()
    assert (tmp_path / "coverage-off").is_file() and ["restart", "api"] in calls and ["atexit", "_coverage_back"] in calls
    calls.clear()
    stack._coverage_back()
    assert not (tmp_path / "coverage-off").exists() and calls == [["restart", "api"]]


def test_after_a_clean_restart_not_restarted_again(monkeypatch, tmp_path):
    stack, calls = _stack(monkeypatch, tmp_path, "on")
    stack.coverage_off_for_this_run(restart=False)
    assert ["restart", "api"] not in calls and (tmp_path / "coverage-off").is_file()


def test_nothing_to_switch_off_where_it_is_not_measured(monkeypatch, tmp_path):
    stack, calls = _stack(monkeypatch, tmp_path, "off")
    (tmp_path / "coverage-off").write_text("left\n")
    stack.coverage_off_for_this_run()
    assert calls == [] and not (tmp_path / "coverage-off").exists()


def test_a_switch_left_from_before_up_goes_where_it_is_measured_always(monkeypatch, tmp_path):
    stack, calls = _stack(monkeypatch, tmp_path, "on")
    (tmp_path / "coverage-on").write_text("asked\n")
    stack.coverage_for_this_run()
    assert calls == [] and not (tmp_path / "coverage-on").exists()


def test_the_dev_check_measures_by_default():
    dev = (REPO / "eaxcli" / "dev_cli.py").read_text(encoding="utf-8")
    assert 'measure = "--no-coverage" not in rest' in dev
