"""D1241: .\\eax and ./eax.sh keep their own list of the optional services (D191), and virus scanning was only in the
Python form (D1236), so they started ClamAV on a laptop as if it were part of the core (owner, 18 Dec 2026, 21:14:
"why is clamav up by default?").

What can be abused here: nothing new; the launchers now follow the same switch as the API and the System screen, so
virus scanning is on only where it is meant to be and in Lite and the Lab it is not even pulled."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import stack  # noqa: E402


def _ps() -> str:
    return (REPO / "eax.ps1").read_text(encoding="utf-8")


def _sh() -> str:
    return (REPO / "eax.sh").read_text(encoding="utf-8")


def test_both_launchers_list_every_optional_service_the_python_form_has():
    ps = _ps()
    block = ps[ps.index("$Services = [ordered]@{"):ps.index("}", ps.index("$Services = [ordered]@{"))]
    ps_names = set(re.findall(r'^\s+"([a-z_]+)"\s+=', block, re.M))
    sh_names = set(re.search(r'^SERVICE_NAMES="([^"]+)"', _sh(), re.M).group(1).split())
    assert ps_names == set(stack.SERVICES) == sh_names
    assert '"antivirus"  = @("EAX_SERVICE_ANTIVIRUS", @("clamav"))' in block


def test_the_same_defaults_as_the_python_form():
    assert stack.OFF_BY_DEFAULT == {"antivirus"} and stack.NOT_IN == {"antivirus": ("lite",)}
    ps = _ps()
    assert '$OffByDefault = @{ "antivirus" = @("laptop") }' in ps and '$NotIn = @{ "antivirus" = @("lite") }' in ps
    assert "if (-not (Test-ServiceUsed $Name)) { return $false }" in ps
    sh = _sh()
    assert 'service_used() { [ "$1" != antivirus ] || [ "$(kind | tr \'[:upper:]\' \'[:lower:]\')" != lite ]; }' in sh
    assert '[ "$1" = antivirus ] && [ "$(kind | tr \'[:upper:]\' \'[:lower:]\')" = laptop ] && d=off' in sh


def test_unused_containers_are_never_started_nor_pulled():
    ps = _ps()
    tiers = ps[ps.index("function Get-Tiers"):ps.index("function Write-DockerMiss")]
    assert "$_ -notin $off -and $_ -notin $unused" in tiers
    up = ps[ps.index("function Invoke-Up"):ps.index("$t = Get-Tiers", ps.index("function Invoke-Up"))]
    assert 'Invoke-Compose (@("pull", "--ignore-buildable", "--quiet") + $wanted)' in up
    sh = _sh()
    assert 'case " $OFF $unused " in *" $s "*) continue ;; esac' in sh
    assert "compose pull --ignore-buildable --quiet $wanted" in sh


def _sh_switches(tmp_path: Path, kind: str, line: str = "") -> dict[str, str]:
    """The shell form's own functions, run in bash with a config of this kind."""
    sh = _sh()
    funcs = sh[sh.index('SERVICE_NAMES="'):sh.index("# work/services.env")]
    script = f"""
kind() {{ echo {kind}; }}
setting() {{ case "$1" in EAX_SERVICE_ANTIVIRUS) [ -n "{line}" ] && echo "{line}" || echo "$2" ;; *) echo "$2" ;; esac; }}
{funcs}
for n in $SERVICE_NAMES; do echo "$n=$(service_on "$n" && echo on || echo off) used=$(service_used "$n" && echo y || echo n)"; done
echo "unused=$(unused_containers)"
"""
    out = subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True).stdout
    got = dict(x.split("=", 1) for x in out.splitlines())
    return got


def test_the_shell_form_switches_as_meant(tmp_path):
    lap = _sh_switches(tmp_path, "laptop")
    assert lap["antivirus"] == "off used=y" and lap["reports"] == "on used=y" and lap["unused"].strip() == ""
    assert _sh_switches(tmp_path, "laptop", "on")["antivirus"] == "on used=y"
    assert _sh_switches(tmp_path, "server")["antivirus"] == "on used=y"
    lite = _sh_switches(tmp_path, "lite", "on")
    assert lite["antivirus"] == "off used=n" and lite["unused"].strip() == "clamav"


def test_switched_on_and_off_from_the_command_line_too_but_never_in_lite():
    ps = _ps()
    setsvc = ps[ps.index("function Set-Service"):ps.index("# ------------------------------------------------------------------ output helpers")]
    assert "if (-not (Test-ServiceUsed $Name)) { throw" in setsvc
    sh = _sh()
    assert 'service_used "$n" || { err "this kind of installation' in sh[sh.index("set_service() {"):]
