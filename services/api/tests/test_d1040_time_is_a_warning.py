"""D1040 (owner, 1 Dec 2026, 13:01: "time related failures should be warnings"): a step of the full test that fails
because it ran out of time is a warning, not a failure: the release test, the upgrade test, the backup cases (and their
scheduled backups) and the eax commands test. A warning does not fail the test; a real failure still does."""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import backup_cases as BC  # noqa: E402
from eaxcli import command_tests as CT  # noqa: E402
from eaxcli import release_test as R  # noqa: E402
from eaxcli import upgrade_test as UT  # noqa: E402


def _test(tmp_path, answers):
    """A release Test whose commands answer from the list: (code, output)."""
    it = iter(answers)
    return R.Test(tmp_path / "f", tmp_path / "rep", False, run=lambda cmd, cwd, env, seconds: next(it))


# ---------------------------------------------------------------- the release and upgrade tests
def test_a_step_that_ran_out_of_time_is_a_warning(tmp_path):
    t = _test(tmp_path, [(-1, "it did not end within 90 minutes")])
    code, out = t.sh("slow", ["x"])
    assert t.rec("the step", code == 0, out) is False         # not a pass: what needs it does not run
    assert t.results[-1]["ok"] == R.WARN and "a warning, not a failure" in t.results[-1]["detail"]
    t.rec("another", True)
    rep = R.report(t)
    assert rep["passed"] and rep["warnings"] == 1
    md = (tmp_path / "rep" / "report.md").read_text(encoding="utf-8")
    assert "with 1 warning(s)" in md and "| the step | warn |" in md


def test_a_real_failure_is_still_a_failure(tmp_path):
    t = _test(tmp_path, [(1, "it broke")])
    code, out = t.sh("broken", ["x"])
    assert t.rec("the step", code == 0, out) is False and t.results[-1]["ok"] is False
    assert not R.report(t)["passed"]


def test_the_time_out_counts_only_for_the_next_result(tmp_path):
    t = _test(tmp_path, [(-1, "")])
    t.sh("slow", ["x"])
    t.rec("first", False)
    t.rec("second", False, "a check of its own")             # not after a command: a failure
    assert [r["ok"] for r in t.results] == [R.WARN, False]


def test_a_pass_and_a_skip_are_as_before(tmp_path):
    t = _test(tmp_path, [])
    assert t.rec("passed", True) is True and t.rec("skipped", None) is False
    assert [R.word(r["ok"]) for r in t.results] == ["pass", "skip"] and R.word(False) == "FAIL" and R.word(R.WARN) == "warn"


def _deploy_files(f: Path) -> None:
    """The files tools/deploy_repo.py makes that the release test reads (D1200): the compose file, eax images, the installers."""
    sys.path.insert(0, str(REPO / "tools"))
    import deploy_repo as D
    (f / "downloads").mkdir(parents=True, exist_ok=True)
    (f / "eaxcli").mkdir(parents=True, exist_ok=True)
    (f / "docker-compose.yml").write_text(D.compose_for_deploy((REPO / "docker-compose.yml").read_text(encoding="utf-8")),
                                          encoding="utf-8")
    (f / "eaxcli" / "images.py").write_bytes((REPO / "eaxcli" / "images.py").read_bytes())
    for inst in ("ea-explorer-basic.cmd", "ea-explorer-basic.sh"):
        (f / "downloads" / inst).write_bytes((REPO / "deploy" / "repo" / "downloads" / inst).read_bytes())


def test_the_basic_install_out_of_time_warns_and_skips_the_logins(tmp_path):
    """The run of 1 Dec: the basic install ran over its time (a folder-access prompt nobody answered)."""
    folder = tmp_path / "EA-release-test"

    def fake(cmd, cwd, env, seconds):
        line = " ".join(cmd)
        if cmd[:2] == ["docker", "version"]:
            return 0, "amd64\n"
        if cmd[:3] == ["docker", "image", "inspect"]:
            return 1, "No such image"
        if "deploy_repo.py" in line:
            _deploy_files(folder)               # what the release test reads of it (D1200)
        if "ea-explorer-basic" in line:
            return -1, "it did not end within 90 minutes: it and everything it started were stopped"
        if "logins" in cmd:
            raise AssertionError("the logins are not asked of an install that did not finish")
        return 0, ""
    t = R.Test(folder, tmp_path / "rep", False, run=fake)
    R.run(t, "14.8.0")
    rep = R.report(t)
    by = {r["name"].split(":")[0][:30]: r["ok"] for r in t.results}
    assert any(r["ok"] == R.WARN and r["name"].startswith("4 the basic install") for r in t.results)
    assert any(r["ok"] is None and "logins" in r["name"] for r in t.results)
    assert rep["passed"] and rep["warnings"] == 1, by
    assert any(r["name"] == "5 this installation started again" and r["ok"] is True for r in t.results)


def test_the_upgrade_report_counts_a_warning_as_no_failure(tmp_path):
    t = _test(tmp_path, [])
    t.results += [{"name": "4 eax upgrade", "ok": R.WARN, "detail": "ran out of time"}, {"name": "5", "ok": True, "detail": ""}]
    assert UT.write_report(t, "14.8.0", "14.10.0", "") is True
    assert "| 4 eax upgrade | warn |" in (tmp_path / "rep" / "report.md").read_text(encoding="utf-8")
    t.results.append({"name": "6", "ok": False, "detail": "broke"})
    assert UT.write_report(t, "14.8.0", "14.10.0", "") is False


# ---------------------------------------------------------------- the backup cases
def _cases(tmp_path, code):
    return BC.Cases(tmp_path / "bc", api=lambda cmd, state: {}, eax=lambda args, seconds: (code, "out"),
                    clock=lambda: 0.0, sleep=lambda s: None)


def test_a_backup_case_whose_command_ran_out_of_time_warns(tmp_path):
    c = _cases(tmp_path, -1)
    code, _out = c.run(["app-backup"])
    assert c.rec("C1", "the backup", code == 0, "no end") is False and c.results[-1]["ok"] == BC.WARN
    rep = BC.report(c)
    assert rep["passed"] and rep["counts"] == {"passed": 0, "failed": 0, "skipped": 0, "warnings": 1}


def test_a_backup_case_that_fails_in_time_still_fails(tmp_path):
    c = _cases(tmp_path, 1)
    code, _out = c.run(["app-backup"])
    c.rec("C1", "the backup", code == 0, "broke")
    c.helper("fingerprint", {})
    assert c.results[-1]["ok"] is False and not BC.report(c)["passed"]


def test_a_helper_call_clears_the_time_out(tmp_path):
    c = _cases(tmp_path, -1)
    c.run(["app-backup"])
    c.helper("fingerprint", {})
    c.rec("C1", "a comparison", False, "different")
    assert c.results[-1]["ok"] is False


def test_the_scheduled_backups_waited_for_are_warnings():
    src = (REPO / "eaxcli" / "backup_cases.py").read_text(encoding="utf-8")
    assert 'c.rec("C11", "the scheduled backup started", True if began else WARN' in src
    assert 'c.rec("C11", "the scheduled backup ran and finished", True if found else WARN' in src
    assert '"the scheduled command ran and its backup finished", True if found else WARN if ok else False' in src


# ---------------------------------------------------------------- the eax commands test
def test_a_command_out_of_time_is_a_warning_and_does_not_fail(tmp_path):
    assert CT.check(["diag"], [], 0, "", True) == ("warning", "it did not end in time")
    rows = [{"command": "eax diag", "outcome": "warning", "why": "it did not end in time", "seconds": 600},
            {"command": "eax status", "outcome": "passed", "why": "", "seconds": 3}]
    assert CT.report(rows, tmp_path / "c") == 0
    assert "warnings 1" in (tmp_path / "c" / "report.md").read_text(encoding="utf-8")
    rows.append({"command": "eax logs", "outcome": "failed", "why": "it ended with 1", "seconds": 3})
    assert CT.report(rows, tmp_path / "d") == 1
