"""D1239 (owner, 18 Dec 2026, 20:14 to 20:15): the scan before up failed ("cannot access path
.../eax-certs/_data/api": the test runner mounts a folder of the certificates' volume that only exists once EA Explorer
has started), and "also can all lines have time stamp" ("These dont": the launcher's own lines).

What can be abused here: the scan's runner loses only the certificates' volume, which its steps never use; the stamps
are on screen only, the logs keep each line as it came."""

from __future__ import annotations

import importlib
import io
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import core, sonar  # noqa: E402


class _Loader(yaml.SafeLoader):
    pass


_Loader.add_constructor("!override", lambda loader, node: loader.construct_sequence(node))


# ---------------------------------------------------------------- the scan's runner without the certificates
def test_the_scan_s_runner_steps_leave_the_certificates_out():
    args = sonar.runner(["prepare"])
    assert args[:2] == ["-f", sonar.RUNNER_FILE] and args[-1] == "prepare" and "--no-deps" in args
    text = (REPO / sonar.RUNNER_FILE).read_text(encoding="utf-8")
    assert "volumes: !override" in text and "eax-certs" not in text.split("services:")[1]


def test_its_volumes_are_the_test_runner_s_own():
    base = yaml.safe_load((REPO / "docker-compose.yml").read_text(encoding="utf-8"))["services"]["testrunner"]["volumes"]
    mine = yaml.load((REPO / sonar.RUNNER_FILE).read_text(encoding="utf-8"), Loader=_Loader)["services"]["testrunner"]["volumes"]
    assert mine == base
    cert = (REPO / "deploy/compose/auth/docker-compose.certificate.yml").read_text(encoding="utf-8")
    assert "  testrunner:\n    environment: *pg-client\n    volumes:\n      - type: volume\n        source: eax-certs" in cert


# ---------------------------------------------------------------- the date and time on every line
@pytest.fixture(autouse=True)
def _core_as_it_was():
    """eaxcli.core put back as it was after each test: a reload makes a new Failure class, and the modules imported
    before (packs, sonar) raise the old one, so a later test's pytest.raises(core.Failure) caught nothing (the full
    test of 21 Dec 2026's dev check, D1261: test_packs_ocr_command, test_r14_bugs, test_r8_sonar)."""
    saved = dict(core.__dict__)
    yield
    core.__dict__.clear()
    core.__dict__.update(saved)


def _fresh(monkeypatch, tty=True):
    m = importlib.reload(core)
    out = io.StringIO()
    out.isatty = lambda: tty
    monkeypatch.setattr(m.sys, "stdout", out)
    monkeypatch.delenv("EAX_NO_STAMPS", raising=False)
    return m, out


def test_said_lines_have_the_time_and_the_log_keeps_them_as_they_were(monkeypatch, tmp_path):
    m, out = _fresh(monkeypatch)
    log = io.StringIO()
    monkeypatch.setitem(m._log, "file", log)
    m.say("=== .\\eax up --wait-all")
    m.say("")
    shown = out.getvalue().splitlines()
    assert shown[0][:20].count("-") == 2 and shown[0][10] == " " and shown[0].endswith("  === .\\eax up --wait-all")
    assert shown[1] == ""
    assert log.getvalue() == "=== .\\eax up --wait-all\n\n"


def test_every_line_of_a_longer_text(monkeypatch):
    m, out = _fresh(monkeypatch)
    m.say("one\ntwo")
    assert [line.endswith(w) and len(line) == 21 + len(w) for line, w in zip(out.getvalue().splitlines(), ("one", "two"), strict=True)] == [True, True]


def test_not_on_the_help_nor_when_not_in_a_console(monkeypatch):
    m, out = _fresh(monkeypatch, tty=False)
    m.say("plain")
    assert out.getvalue() == "plain\n"
    m, out = _fresh(monkeypatch)
    m.no_stamps()
    m.say("help text")
    assert out.getvalue() == "help text\n"
    m, out = _fresh(monkeypatch)
    monkeypatch.setenv("EAX_NO_STAMPS", "1")
    m.say("x")
    assert out.getvalue() == "x\n"


def test_a_reload_here_leaves_core_as_the_other_modules_know_it():
    """After the tests above, core.Failure is the class packs and sonar raise (D1261)."""
    from eaxcli import packs
    assert core.Failure is packs.Failure and core.Failure is sonar.Failure


def test_main_keeps_the_help_plain():
    src = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'if command in ("help", "-h", "--help", "/?", "console", "document") or any(a in ("--help", "-h", "/?") for a in rest):' in src
    assert "_core.no_stamps()" in src


def test_the_powershell_launcher_stamps_every_write_host():
    ps = (REPO / "eax.ps1").read_text(encoding="utf-8")
    head = ps[:ps.index("$Rest = @($AllArgs")]
    assert head.count("function Write-Host {") == 1 and "if ($script:NoColor) {\n    # every Write-Host" not in head
    assert "if ($script:StampLines -and -not $script:MidLine -and $text.Trim()) { $text = \"$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $text\" }" in head
    assert '$script:StampLines = ($Command -notin @("help", "screen", "menu", "console", "document"))' in head
    assert "Microsoft.PowerShell.Utility\\Write-Host @p" in head
    # docker's own lines reach the screen through Write-Host too (Invoke-Logged), so they are stamped as well
    logged = ps[ps.index("function Invoke-Logged"):ps.index("function Get-StateColour")]
    assert "Write-Host $line" in logged
