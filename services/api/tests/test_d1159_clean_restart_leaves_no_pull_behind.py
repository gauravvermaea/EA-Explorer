"""D1159 (Release 18; owner, 11 Dec 2026, 14:59, the release test: "FAIL 4 the basic install (ea-explorer-basic.cmd,
silent): ... STOPPED: EA Explorer did not start"; its log: "Not every image could be pulled"): `.\\eax clean-restart`
set EAX_BUILD_PULL=1 in the PowerShell window itself ($env: is the window's, not the script's) and left it there, so a
`.\\eax test full` run in the same window handed it to the release test's basic install, which then pulled every image
of 18.0.0 from the registry (not published yet) instead of using the images just built. The clean restart now takes it
away however its steps end, and the release test never hands it to the install."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


def test_the_clean_restart_takes_the_pull_away_again():
    ps = (ROOT / "eax.ps1").read_text(encoding="utf-8-sig")
    at = ps.index('$env:EAX_BUILD_PULL = "1"')
    block = ps[at:at + 2600]                 # the steps grew with the scan before the full test's start (D1232, D1254)
    assert "try {" in block and "} finally {" in block
    assert "if (-not $fullTest) { Remove-Item Env:EAX_BUILD_PULL" in block


def test_the_release_tests_install_never_gets_it(monkeypatch):
    src = (ROOT / "eaxcli" / "release_test.py").read_text(encoding="utf-8")
    assert '{k: v for k, v in os.environ.items() if k != "EAX_BUILD_PULL"}' in src
    env_line = src[src.index("# 4. the basic install"):src.index("cmd = basic_command(f)")]
    assert "**os.environ" not in env_line
