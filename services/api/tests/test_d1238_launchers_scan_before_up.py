"""D1238: .\\eax and ./eax.sh run clean-restart-full-test's steps themselves, so the SonarQube scan and code coverage
before up (D1232) were only in the Python form: the owner's run went from init straight to up (owner, 18 Dec 2026,
20:07: "it looks like its starting eax and not first running sonar pelase check"). The launchers now call
`before-full-up` just before up and pass the scan's result to test full through work/sonar-before, deleted once read.

What can be abused here: the file holds only an exit code and two times; it lives in work/ (deleted by every cleanup)
and is deleted once read, and the environment values are taken away after test full, so a later test full in the same
window scans again rather than reporting an old scan."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))


def _main():
    return importlib.import_module("eaxcli.main")


def _quiet(monkeypatch, m, ran):
    monkeypatch.setattr(m, "run_self", lambda step: ran.append(step) or 0)
    monkeypatch.setattr(m, "say", lambda *a, **k: None)
    monkeypatch.setattr(m.stack, "coverage_switch", lambda on: ran.append(["coverage-on", on]))
    monkeypatch.setattr(m.stack, "coverage_refused", lambda off: ran.append(["coverage-off", off]))


def test_before_full_up_scans_and_leaves_the_result_for_the_launcher(monkeypatch, tmp_path):
    m = _main()
    ran: list = []
    _quiet(monkeypatch, m, ran)
    monkeypatch.setattr(m, "WORK", tmp_path)
    monkeypatch.delenv(m.SONAR_BEFORE, raising=False)
    assert m.before_full_up(["laptop"], to_file=True) is None
    assert ["coverage-on", True] in ran and ["test", "sonar"] in ran
    code, t0, t1 = (tmp_path / m.SONAR_BEFORE_FILE).read_text(encoding="utf-8").split()
    assert code == "0" and float(t0) <= float(t1)


def test_no_scan_and_no_file_with_no_sonar(monkeypatch, tmp_path):
    m = _main()
    ran: list = []
    _quiet(monkeypatch, m, ran)
    monkeypatch.setattr(m, "WORK", tmp_path)
    assert m.before_full_up(["--no-sonar", "--no-coverage"], to_file=True) is None
    assert ["test", "sonar"] not in ran and ["coverage-off", True] in ran
    assert not (tmp_path / m.SONAR_BEFORE_FILE).exists()


def test_the_python_form_keeps_it_in_its_environment(monkeypatch, tmp_path):
    m = _main()
    ran: list = []
    _quiet(monkeypatch, m, ran)
    monkeypatch.setattr(m, "WORK", tmp_path)
    monkeypatch.delenv(m.SONAR_BEFORE, raising=False)
    m.before_full_up([])
    assert m.os.environ[m.SONAR_BEFORE].split()[0] == "0" and not (tmp_path / m.SONAR_BEFORE_FILE).exists()


def test_the_command_reaches_it(monkeypatch):
    m = _main()
    got = []
    monkeypatch.setattr(m, "before_full_up", lambda rest, to_file=False: got.append((rest, to_file)))
    assert m.main(["before-full-up", "laptop", "--risky"]) == 0
    assert got == [(["laptop", "--risky"], True)]


def test_eax_ps1_calls_it_just_before_up_and_clears_it_after_test_full():
    ps = (REPO / "eax.ps1").read_text(encoding="utf-8")
    block = ps[ps.index('if ($Command -in @("clean-run", "clean-debug", "clean-restart", "clean-restart-full-test")) {'):]
    block = block[:block.index("# the console (phase 13.5")]
    hook = block.index('if ($fullTest -and $step[0] -eq "up") {')
    assert hook < block.index('Write-Host "=== .\\eax $($step -join \' \')"') < block.index("& $PSCommandPath @step")
    assert '& (Join-Path $PSScriptRoot "eaxpy.ps1") before-full-up @RestArgs' in block
    assert '$env:EAX_SONAR_BEFORE = (Get-Content $sonarFile -Raw).Trim()' in block and "Remove-Item $sonarFile" in block
    assert '$env:EAX_COVERAGE_FRESH = "1"' in block
    assert "Remove-Item Env:EAX_SONAR_BEFORE, Env:EAX_COVERAGE_FRESH" in block.split("@testArgs")[-1]


def test_eax_sh_calls_it_just_before_up():
    sh = (REPO / "eax.sh").read_text(encoding="utf-8")
    block = sh[sh.index("  clean-run|clean-debug|clean-restart|clean-restart-full-test)"):]
    block = block[:block.index("    exit 0 ;;")]
    hook = block.index('if [ "$CMD" = clean-restart-full-test ] && [ "${step%% *}" = up ]; then')
    assert hook < block.index('echo; echo "=== ./eax.sh $step"')
    assert '"$BASH" ./eaxpy.sh before-full-up "${@:2}"' in block and 'rm -f "$WORK_DIR/sonar-before"' in block
    assert "export EAX_COVERAGE_FRESH=1" in block


def test_not_a_command_for_people():
    src = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'BEFORE_FULL_UP = "before-full-up"' in src and "if command == BEFORE_FULL_UP:" in src
