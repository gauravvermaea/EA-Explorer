"""D1164 (the release test of 12 Dec 2026, 14:10: "FAIL 4 the basic install ... READY, but the smoke test failed"): the
basic install's up --wait-all started the core, then found no services to start after it (no "Starting after the core"
line in its log), said "Everything is started.", and Reports, Documents, its queue, draw.io, the library and the views
were never made: the smoke test's seven connectivity checks failed ("No address associated with hostname"). docker
compose's list of services had come back empty once. It is now asked again (six times, ten seconds apart), and if it
stays empty the rest is said not started and up fails, instead of carrying on."""

from __future__ import annotations

from pathlib import Path

PS = (Path(__file__).resolve().parents[3] / "eax.ps1").read_text(encoding="utf-8")


def _body(name: str) -> str:
    i = PS.index(f"function {name}" + ("(" if f"function {name}(" in PS else " "))
    j = PS.index("\nfunction ", i + 1)
    return PS[i:j]


def test_the_service_list_is_asked_again_when_it_comes_back_empty():
    b = _body("Get-ServiceNames")
    assert "for ($try = 1; $try -le 6; $try++)" in b and "Start-Sleep -Seconds 10" in b
    assert "$all.Count -gt 0 -and $global:QuietExit -eq 0" in b and "return @()" in b
    assert '"config", "--services"' in b
    assert '"config", "--services"' not in _body("Get-Tiers")      # only through Get-ServiceNames


def test_an_unknown_list_still_starts_the_core_and_never_claims_the_rest():
    b = _body("Get-Tiers")
    assert "First = @($CoreServices); Later = @(); Off = @(); Unknown = $true" in b
    later = _body("Invoke-Later")
    assert "$script:LaterFailed = [bool]$t.Unknown" in later
    i, j = later.index("if ($t.Unknown)"), later.index('Write-Log "Everything is started."')
    assert "return" in later[i:j] and i < j                       # it returns before "Everything is started."
    assert "were NOT started" in later


def test_up_wait_all_and_the_background_start_fail_when_the_rest_was_not_started():
    up = _body("Invoke-Up")
    i = up.index("Invoke-Later")
    assert up.index("if ($script:LaterFailed)", i) < up.index("Wait-All", i)
    assert '"start-later" { Invoke-Later; if ($script:LaterFailed) { exit 1 } }' in PS
