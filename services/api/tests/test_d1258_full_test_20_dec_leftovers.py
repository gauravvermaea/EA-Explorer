"""D1258 (the full test of 20 Dec 2026 and the clean restart after it).

1. SonarQube S8786: check_id's pattern "0*" before "\\d+" could backtrack; the leading zeros now go with int().
2. The run died in the upgrade test's DR check and left its DR copy running; the next clean restart could not start EA
   Explorer ("Bind for 127.0.0.1:80 failed: port is already allocated"). Before a full test starts EA Explorer, the
   containers started from the tests' folders beside this one are removed, chosen by their folder, never by name.
3. That clean restart deleted the dead run's reports. A reset now moves work/tests into the logs folder's backups/,
   the last 3 runs' kept.

What can be abused here: nothing new. Only containers started from the test folders beside this installation are
removed (never EA-Enterpise-drill-dr, never one named like a test's elsewhere); the reports move within the owner's own
folders.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "services/api"))
from eaxcli import logkeep, test_leftovers  # noqa: E402

from eax.testing import security_gate as SG  # noqa: E402

ROOT = Path("C:/Users/gaura/Github/EA-Enterpise")


# ---------------------------------------------------------------- 1. SonarQube's finding
def test_check_ids_come_out_the_same():
    for raw, want in (("DS002", "DS-0002"), ("DS-0002", "DS-0002"), ("ds-2", "DS-0002"), ("AVD-0026", "AVD-0026"),
                      ("DS0", "DS-0000"), ("KSV-0123", "KSV-0123"), ("", "?"), ("not a check", "not a check")):
        assert SG.check_id(raw) == want, raw


def test_the_pattern_has_no_zeros_before_the_digits():
    src = (REPO / "services/api/eax/testing/security_gate.py").read_text(encoding="utf-8")
    assert 're.fullmatch(r"([A-Za-z]+)-?(\\d+)"' in src and "0*(\\d+)" not in src


# ---------------------------------------------------------------- 2. test installations left running
def test_only_the_tests_folders_beside_this_one_count():
    yes = ["C:/Users/gaura/Github/EA-Enterpise-upgrade-test", "C:\\Users\\gaura\\Github\\EA-Enterpise-upgrade-test-upgrade-dr",
           "c:/users/gaura/github/ea-enterpise-upgrade-test-back", "C:/Users/gaura/Github/EA-Enterpise-release-test",
           "C:/Users/gaura/Github/EA-Enterpise-pack-test", "C:/Users/gaura/Github/EA-Enterpise-lifecycle",
           "C:/Users/gaura/Github/EA-Enterpise-lifecycle-back"]
    no = ["C:/Users/gaura/Github/EA-Enterpise-drill-dr", "C:/Users/gaura/Github/EA-Enterpise",
          "C:/Users/gaura/Other/EA-Enterpise-upgrade-test", "C:/Users/gaura/Github/EA-Enterpise-upgrade-testing",
          "C:/Users/gaura/Github/Something-upgrade-test", ""]
    for f in yes:
        assert test_leftovers.is_test_folder(ROOT, f), f
    for f in no:
        assert not test_leftovers.is_test_folder(ROOT, f), f


class _P:
    def __init__(self, code=0, out=""):
        self.returncode, self.stdout = code, out


def test_the_upgrade_tests_dr_copy_goes_and_the_owners_does_not():
    listing = "\n".join([
        "a1|eaexplorer-dr-proxy-1|eaexplorer-dr|C:\\Users\\gaura\\Github\\EA-Enterpise-upgrade-test-upgrade-dr",
        "a2|eaexplorer-dr-db-1|eaexplorer-dr|C:\\Users\\gaura\\Github\\EA-Enterpise-upgrade-test-upgrade-dr",
        "b1|eaexplorer-dr-proxy-1|eaexplorer-dr|C:\\Users\\gaura\\Github\\EA-Enterpise-drill-dr",
        "c1|eaexplorer-api-1|eaexplorer|C:\\Users\\gaura\\Github\\EA-Enterpise",
        "d1|something|other|",
    ])
    calls = []

    def run(cmd, **kw):
        calls.append(cmd)
        return _P(0, listing) if cmd[:2] == ["docker", "ps"] else _P(0)

    said = []
    gone = test_leftovers.remove(ROOT, run=run, say=said.append)
    assert gone == ["eaexplorer-dr-proxy-1", "eaexplorer-dr-db-1"]
    removed = [c[-1] for c in calls if c[:3] == ["docker", "rm", "-f"]]
    assert removed == ["a1", "a2"]                                   # never b1 (the owner's drill) nor c1 (this one)
    assert "eaexplorer-dr" in said[0] and "volumes stay" in said[0]


def test_nothing_found_says_nothing_and_docker_missing_stops_nothing():
    said = []
    assert test_leftovers.remove(ROOT, run=lambda cmd, **kw: _P(0, ""), say=said.append) == [] and said == []

    def boom(cmd, **kw):
        raise OSError("docker not found")

    assert test_leftovers.remove(ROOT, run=boom, say=said.append) == []


def test_one_that_will_not_go_is_said_and_the_rest_go():
    listing = ("a1|x-proxy-1|eaexplorer-release-test|C:/Users/gaura/Github/EA-Enterpise-release-test\n"
               "a2|x-db-1|eaexplorer-release-test|C:/Users/gaura/Github/EA-Enterpise-release-test")

    def run(cmd, **kw):
        if cmd[:2] == ["docker", "ps"]:
            return _P(0, listing)
        return _P(1 if cmd[-1] == "a1" else 0)

    said = []
    assert test_leftovers.remove(ROOT, run=run, say=said.append) == ["x-db-1"]
    assert any("docker rm -f x-proxy-1" in s for s in said)


def test_the_full_test_removes_them_before_eax_starts():
    src = (REPO / "eaxcli/main.py").read_text(encoding="utf-8")
    i = src.index("def before_full_up(")
    j = src.index("test_leftovers.remove(ROOT, say=say)", i)
    assert j < src.index("stack.coverage_switch(True)", i)            # first, before anything else of the full test


# ---------------------------------------------------------------- 3. the reports kept by a reset
def test_a_reset_keeps_the_last_three_runs_reports(tmp_path):
    base = tmp_path / "logs"
    for old in ("tests-20261201T000000Z", "tests-20261210T000000Z", "tests-20261215T000000Z"):
        (base / "backups" / old).mkdir(parents=True)
    (base / "backups" / "20261220T000000Z-logs-before-cleanup.zip").write_bytes(b"zip")     # the log zips: not touched
    tests = tmp_path / "work" / "tests"
    (tests / "upgrade-test-x").mkdir(parents=True)
    (tests / "upgrade-test-x" / "report.md").write_text("the dead run")
    out = logkeep.keep_tests(base, tests, "before-cleanup")
    assert out["folder"].startswith("tests-") and out["folder"].endswith("-before-cleanup") and not tests.exists()
    assert (base / "backups" / out["folder"] / "upgrade-test-x" / "report.md").read_text() == "the dead run"
    assert out["removed"] == ["tests-20261201T000000Z"]                     # the oldest of four goes
    left = sorted(p.name for p in (base / "backups").iterdir())
    assert left == sorted(["20261220T000000Z-logs-before-cleanup.zip", "tests-20261210T000000Z",
                           "tests-20261215T000000Z", out["folder"]])


def test_an_empty_or_missing_tests_folder_moves_nothing(tmp_path):
    (tmp_path / "work" / "tests").mkdir(parents=True)
    assert logkeep.keep_tests(tmp_path / "logs", tmp_path / "work" / "tests")["folder"] == ""
    assert logkeep.keep_tests(tmp_path / "logs", tmp_path / "nowhere")["folder"] == ""


def test_both_resets_keep_them():
    cli = (REPO / "eaxcli/logs_cli.py").read_text(encoding="utf-8")
    assert 'logkeep.keep_tests(base, ROOT / "work" / "tests", tag)' in cli      # .\eax and ./eax.sh: logs backup --then-clear
    main = (REPO / "eaxcli/main.py").read_text(encoding="utf-8")
    assert 'logkeep.keep_tests(base, WORK / "tests", "before-cleanup")' in main
    for launcher in ("eax.ps1", "eax.sh"):
        assert "logs backup before-cleanup --outside-work --then-clear" in (REPO / launcher).read_text(encoding="utf-8")
