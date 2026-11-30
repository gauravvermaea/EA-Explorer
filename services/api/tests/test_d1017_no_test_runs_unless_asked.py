"""D1017 (owner, 30 Nov 2026, 13:22: "Scheduled tests should be off by default and enabled by user same goes post install
auto tests"): no test runs by itself. The laptop's sample schedule for the weekly smoke test is off; the basic installs
run the smoke test only when asked (/test, --test); the release test asks for it."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DL = ROOT / "deploy/repo/downloads"


def test_no_scheduled_test_is_on_until_a_person_switches_it_on():
    src = (ROOT / "services/ops/commandcentre.py").read_text(encoding="utf-8")
    seeded = src.split("def seed_persist(")[1].split("S.save(items)")[0]
    import re
    for m in re.finditer(r'"argv": \[([^\]]*)\][^\n]*?"enabled": (True|False)', seeded):
        if m.group(1).startswith('"test"'):
            assert m.group(2) == "False", m.group(0)
    system = src.split("SYSTEM_SCHEDULES = [")[1].split("\n]\n")[0]
    for m in re.finditer(r'"argv": \[([^\]]*)\],\s*"cron": "[^"]*", "enabled": (True|False)', system):
        if m.group(1).startswith('"test"'):
            assert m.group(2) == "False", m.group(0)


def test_the_windows_basic_install_runs_the_smoke_test_only_when_asked():
    cmd = (DL / "ea-explorer-basic.cmd").read_text(encoding="utf-8")
    assert "$env:EAX_BASIC_TEST='%~3';" in cmd and '$RunSmoke = $env:EAX_BASIC_TEST -eq "/test"' in cmd
    run = cmd.index('$smoke = Run "eax.cmd test smoke" $Folder')
    assert cmd.rindex("if ($RunSmoke) {", 0, run) > cmd.rindex("$smoke = -1", 0, run)
    assert "READY (no test run; add /test for the smoke test)" in cmd and "exit $(if ($smoke -le 0) { 0 } else { 1 })" in cmd


def test_the_linux_and_mac_basic_install_runs_the_smoke_test_only_when_asked():
    sh = (DL / "ea-explorer-basic.sh").read_text(encoding="utf-8")
    assert 'TEST=""; for a in "$@"; do [ "$a" = "--test" ] && TEST=1; done' in sh
    run = sh.index("if $D bash ./eax test smoke; then")
    assert sh.rindex('if [ -n "$TEST" ]; then', 0, run) > 0
    assert "READY (no test run; add --test for the smoke test)" in sh and 'exit "${SMOKE:-0}"' in sh


def test_the_release_test_asks_the_basic_install_for_its_smoke_test():
    from eaxcli import release_test as R
    assert R.basic_command(Path("C:/t"), windows=True)[-1] == "/test"
    assert R.basic_command(Path("/t"), windows=False)[-1] == "--test"


def test_no_sample_schedule_runs_until_a_person_switches_it_on():
    """D1021 (owner, 30 Nov 2026, 17:19: "Switch them off"): the sample backups start off too."""
    src = (ROOT / "services/ops/commandcentre.py").read_text(encoding="utf-8")
    seeded = src.split("def seed_persist(")[1].split("S.save(items)")[0]
    import re
    states = re.findall(r'"enabled": (True|False)', seeded)
    assert states and set(states) == {"False"}
