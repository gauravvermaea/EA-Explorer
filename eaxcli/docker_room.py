"""Room made before the tests that stop this installation (D1296; owner, 27 Dec 2026, 10:38: "You should delete all
containers or restart docker before these tests where paging is an issue").

The full test of 27 Dec 2026 had run for 13 hours when the upgrade test began. Its first step, eax stop, failed before
Docker even answered: "Program 'docker.exe' failed to run: The paging file is too small for this operation to
complete". So this installation kept running, and every upgrade path after it stopped at the basic install's "Another
EA Explorer is running on this computer". The memory Docker Desktop's virtual machine takes during a long run is not
given back when containers stop; only a restart of Docker Desktop, which restarts that machine, gives it back.

Docker's own commands only, the same on every computer (owner, 10:52: "How do you know I may not in future run the tests
on linux. Please use only docker api and nothing else"): no operating system is looked at and no other program run.
Before each of the release, upgrade, release pack and lifecycle tests (D1234: they stop this installation anyway):
  1. every container of this installation removed, of every profile, leftovers too (eax drill shutdown, docker compose
     and docker rm: the volumes, so the data, and the images kept);
  2. docker desktop restart, then waited for until docker info answers (up to 10 minutes; owner, 10:49: "docker can
     take 3-5 min"). Where Docker has no desktop command (Docker Engine on its own, as on a Linux server) nothing is
     restarted: there the containers' memory goes back when they are removed.
EAX_TEST_DOCKER_RESTART=off leaves Docker as it is (the containers are still removed). Never asks anything."""

from __future__ import annotations

import os
import subprocess
import time

RESTART = "EAX_TEST_DOCKER_RESTART"
WAIT = 600                       # seconds Docker has to answer again


def _run(args: list[str], seconds: int = 120) -> tuple[int, str]:
    try:
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=seconds)
        return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, f"{type(exc).__name__}: {exc}"


def answers(run=_run) -> bool:
    """Whether Docker answers (its engine, not only the command)."""
    code, out = run(["docker", "info", "--format", "{{.ServerVersion}}"], 30)
    return code == 0 and bool(out.strip())


def wait_for(run=_run, seconds: int = WAIT, sleep=time.sleep, clock=time.time) -> bool:
    """Whether Docker answers within the given seconds, asked every 5 seconds."""
    end = clock() + seconds
    while clock() < end:
        if answers(run):
            return True
        sleep(5)
    return answers(run)


NOT_THERE = ("unknown command", "is not a docker command", "unknown flag")


def restart(run=_run, wait=wait_for) -> tuple[bool, str]:
    """docker desktop restart, then Docker waited for; (Docker answers, what was done)."""
    code, out = run(["docker", "desktop", "restart"], WAIT)
    if code != 0 and any(w in out.lower() for w in NOT_THERE):
        return answers(run), "Docker not restarted: it has no docker desktop command (Docker Engine gives back the memory itself)"
    if wait(run):
        return True, "Docker Desktop restarted (docker desktop restart)" + ("" if code == 0 else f", though it said: {out[-200:]}")
    return False, f"docker desktop restart: {out[-200:] or code}; Docker did not answer within {WAIT // 60} minutes"


def make_room(say=print, shutdown=None, run=_run) -> tuple[bool, str]:
    """Steps 1 and 2 above; (Docker answers afterwards, what was done)."""
    if shutdown is None:
        from .drill import shutdown
    try:
        out = shutdown() or {}
        gone = ("this installation's containers removed, the data kept"
                + (f" ({out['removed_directly']} that compose left, removed directly)" if out.get("removed_directly") else "")
                + (f"; NOT all: {out['error']}" if out.get("error") else ""))
    except Exception as exc:  # noqa: BLE001 - said; the restart below frees what it can
        gone = f"this installation's containers not all removed: {type(exc).__name__}: {exc}"
    say(gone)
    if os.environ.get(RESTART, "").strip().lower() in ("off", "0", "no", "false"):
        return answers(run), gone + f"; Docker not restarted ({RESTART}=off)"
    say("Docker Desktop restarted, to give back the memory a long run takes (up to 10 minutes)")
    ok, how = restart(run)
    return ok, f"{gone}; {how}"
