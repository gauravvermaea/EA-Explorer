"""D1296 (owner, 27 Dec 2026): the full test of 27 Dec, 13 hours in, could not stop EA Explorer before the upgrade test:
"Program 'docker.exe' failed to run: The paging file is too small for this operation to complete", and every upgrade
path then met "Another EA Explorer is running on this computer". 10:38: "You should delete all containers or restart
docker before these tests where paging is an issue". 10:35: "This is too long - UPGRADE PATH 4 of 5: 19.0.0 ===> 19.6.0";
"Always do this for last 3 releases only" (chosen: the last 2 published releases plus the one tested).

What can be abused here: nothing new: Docker Desktop restarted on the owner's own laptop during his own full test, only
this installation's containers removed (the volumes, so the data, kept); EAX_TEST_DOCKER_RESTART=off leaves Docker
alone."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import docker_room as DR  # noqa: E402
from eaxcli import upgrade_test as UT  # noqa: E402


def _src(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def runner(answers_after: int = 0, desktop: str = "ok"):
    calls = []
    state = {"info": 0}

    def run(args, seconds=120):
        calls.append(args)
        if args[:2] == ["docker", "info"]:
            state["info"] += 1
            return (0, "28.0.1") if state["info"] > answers_after else (1, "error during connect")
        if args[:3] == ["docker", "desktop", "restart"]:
            return {"ok": (0, ""), "none": (1, "docker: 'desktop' is not a docker command."),
                    "broken": (1, "context deadline exceeded")}[desktop]
        return 0, ""
    return run, calls


def only_docker(calls):
    """10:52: "Please use only docker api and nothing else"."""
    return all(c[0] == "docker" for c in calls)


def test_the_containers_go_then_docker_desktop_restarts():
    run, calls = runner()
    said = []
    ok, how = DR.make_room(say=said.append, shutdown=lambda: {"containers_left": 0, "removed_directly": 3}, run=run)
    assert ok and ["docker", "desktop", "restart"] in calls and only_docker(calls)
    assert "containers removed, the data kept (3 that compose left, removed directly)" in how
    assert "Docker Desktop restarted (docker desktop restart)" in how


def test_docker_engine_with_no_desktop_command_is_not_restarted():
    run, calls = runner(desktop="none")
    ok, how = DR.restart(run)
    assert ok and "no docker desktop command" in how and only_docker(calls)


def test_docker_that_never_answers_again_fails_the_step():
    run, calls = runner(desktop="broken")
    ok, how = DR.restart(run, wait=lambda r: False)
    assert not ok and "did not answer within 10 minutes" in how and only_docker(calls)


def test_a_slow_docker_is_waited_for():
    run, _calls = runner(answers_after=40)                       # 40 checks, 5 s apart: over 3 minutes
    t = {"now": 0.0}
    assert DR.wait_for(run, sleep=lambda s: t.__setitem__("now", t["now"] + s), clock=lambda: t["now"])
    assert t["now"] >= 180 and DR.WAIT >= 600                    # 10:49: "docker can take 3-5 min"


def test_switched_off_docker_is_not_restarted(monkeypatch):
    monkeypatch.setenv(DR.RESTART, "off")
    run, calls = runner()
    ok, how = DR.make_room(say=lambda *_: None, shutdown=lambda: {}, run=run)
    assert ok and f"{DR.RESTART}=off" in how and ["docker", "desktop", "restart"] not in calls


def test_a_shutdown_that_breaks_still_restarts_docker():
    run, calls = runner()

    def broken():
        raise RuntimeError("The paging file is too small")
    ok, how = DR.make_room(say=lambda *_: None, shutdown=broken, run=run)
    assert ok and "not all removed: RuntimeError" in how and ["docker", "desktop", "restart"] in calls


def test_no_operating_system_is_looked_at_and_no_other_program_run():
    src = _src("eaxcli/docker_room.py")
    for word in ("os.name", "platform", "taskkill", "wsl", "Program Files", "ProgramFiles", "Popen", ".exe"):
        assert word not in src.split('"""', 2)[2], word        # the code, after the module's own description


def test_the_full_test_makes_room_before_each_test_that_stops_it():
    """10:46: "would it make sense to restart docker before every upgrade test, update tests etc?": before each."""
    main = _src("eaxcli/main.py")
    for name in ("release test", "upgrade test", "release pack test", "lifecycle test"):
        assert main.index(f'room("{name}")') < main.index(f'full_step("{name}"'), name
        assert main.index(f'full_step("{name}"') - main.index(f'room("{name}")') < 120, name
    assert "if again is None or title in again:" in main                   # --failed: only before a test run again
    import eaxcli.main as M
    title, ok, why = M.room_once("upgrade test", make=lambda: (False, "Docker did not answer"))
    assert title == "room made before the upgrade test: containers removed, Docker restarted"
    assert not ok and why == "Docker did not answer"
    assert M.room_once("lifecycle test", make=lambda: (True, "done"))[1:] == (True, "")


def test_the_upgrade_test_stops_when_this_installation_could_not_be_stopped():
    src = _src("eaxcli/upgrade_test.py")
    assert src.count('if not t.rec("this installation stopped (its data kept)", code == 0, _last(out)):\n            return') == 2
    assert 'if not t.rec("2 this installation stopped (its data kept)", code == 0, _last(out)):\n                return' in src


def test_the_upgrade_test_goes_from_the_last_two_releases_only():
    assert UT.STARTS == 2 and UT.ALSO_FROM == ()
    rel = [{"version": v, "tag": f"v{v}"} for v in ("19.0.0", "19.0.1", "19.5.0")]
    starts = UT.starts_for(rel, "19.6.0")
    assert starts == ["19.5.0", "19.0.1"] and UT.also_from(rel, "19.6.0", starts) == []


# ---------------------------------------------------------------- first of all: may this user use Docker? (10:55)
def abilities_run(version=(0, "28.0.1"), ps=(0, ""), compose=(0, "2.31.0"), desktop=(0, "4.38.0")):
    calls = []

    def run(args, seconds=120):
        calls.append(args)
        return {"version": version, "ps": ps, "compose": compose, "desktop": desktop}[args[1]]
    return run, calls


def test_docker_abilities_all_there():
    run, calls = abilities_run()
    ok, found = DR.abilities(run)
    assert ok and [g for _n, g, _d in found] == [True, True, True, True] and only_docker(calls)


def test_a_user_not_allowed_to_use_docker_is_told_how_and_nothing_starts():
    run, _calls = abilities_run(version=(1, "permission denied while trying to connect to the Docker daemon socket at "
                                            "unix:///var/run/docker.sock"))
    ok, found = DR.abilities(run)
    assert not ok and "sudo usermod -aG docker $USER" in found[0][2]
    said = []
    import pytest
    with pytest.raises(RuntimeError) as e:
        DR.require(say=said.append, run=run)
    assert "nothing was started" in str(e.value) and any("FAIL" in x for x in said)


def test_docker_not_running_and_compose_missing_are_said():
    run, _ = abilities_run(version=(1, "Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?"),
                           compose=(1, "docker: 'compose' is not a docker command."))
    ok, found = DR.abilities(run)
    names = {n: (g, d) for n, g, d in found}
    assert not ok and "systemctl start docker" in names["Docker answers this user (docker version)"][1]
    assert names["Docker Compose is there (docker compose version)"][0] is False


def test_no_docker_desktop_is_only_a_note():
    run, _ = abilities_run(desktop=(1, "docker: 'desktop' is not a docker command."))
    ok, found = DR.abilities(run)
    assert ok and found[-1][1] is None and "not needed" in found[-1][2]


def test_the_full_test_and_its_clean_restart_ask_docker_first():
    main = _src("eaxcli/main.py")
    clean = main[main.index("def clean(command"):main.index("def _clean_steps(")]
    assert clean.index("docker_abilities()") < clean.index("_clean_steps(command")
    full = main[main.index("if last:                                  # SonarQube left behind"):]
    assert full.index("docker_abilities()") < full.index("_sonar.after_tests()")


def test_the_launchers_ask_docker_before_anything_else_in_clean_restart_full_test():
    """11:04: "Sonar started first thats wrong it should be very first thing", "so that someone can fix and go away"."""
    ps1 = _src("eax.ps1").replace("\r\n", "\n")
    block = ps1[ps1.index('if ($Command -in @("clean-run", "clean-debug", "clean-restart", "clean-restart-full-test"))'):]
    first = block.index('& (Join-Path $PSScriptRoot "eaxpy.ps1") docker-abilities')
    assert first < block.index("foreach ($step in $steps)") < block.index("before-full-up")
    assert "did not start (nothing was touched)" in block[first:first + 400]
    sh = _src("eax.sh")
    block = sh[sh.index("clean-run|clean-debug|clean-restart|clean-restart-full-test)"):]
    first = block.index('"$BASH" ./eaxpy.sh docker-abilities || {')
    assert first < block.index('for step in "${steps[@]}"; do') < block.index("before-full-up")
    main = _src("eaxcli/main.py")
    assert 'DOCKER_ABILITIES = "docker-abilities"' in main and "if command == DOCKER_ABILITIES:" in main


def test_the_hidden_command_fails_when_docker_cannot_be_used(monkeypatch):
    import eaxcli.main as M
    monkeypatch.setattr(DR, "_run", lambda args, seconds=120: (1, "permission denied while trying to connect"))
    monkeypatch.setattr(DR.require, "__defaults__", (print, DR._run))
    assert M.main(["docker-abilities"]) != 0
