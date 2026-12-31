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
EAX_TEST_DOCKER_RESTART=off leaves Docker as it is (the containers are still removed). Never asks anything.

And first of all, before a full test or a clean restart for one starts (owner, 10:55: "Before anything starts ensure you
have permissions to run the docker commands. This will be useful on linux. So first test should be do you have docker
abilities"): abilities() asks Docker whether this user may use it (docker version, docker ps, docker compose version)
and whether docker desktop is there to restart; a missing ability stops everything at once with what to do, rather
than hours later."""

from __future__ import annotations

import os
import re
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


DENIED = ("permission denied", "access is denied", "got permission denied")
NO_ENGINE = ("cannot connect to the docker daemon", "failed to connect to the docker api", "is the docker daemon running", "error during connect",
             "the system cannot find the file specified", "docker_engine")


def abilities(run=_run) -> tuple[bool, list[tuple[str, bool | None, str]]]:
    """Whether this user can use Docker here, each ability with what to do when it is missing; (all needed ones there,
    [(ability, True/False, or None when only good to know, detail)])."""
    out: list[tuple[str, bool | None, str]] = []
    code, said = run(["docker", "version", "--format", "{{.Server.Version}}"], 60)
    low = said.lower()
    if code == 0 and said.strip():
        out.append(("Docker answers this user (docker version)", True, f"Docker {said.strip().splitlines()[-1]}"))
    elif any(w in low for w in DENIED):
        out.append(("Docker answers this user (docker version)", False,
                    "permission denied: this user may not use Docker. On Linux: sudo usermod -aG docker $USER, then sign "
                    "out and in again (or run as a user in the docker group); on Windows or Mac: a user of Docker Desktop"))
    elif code == 127 or "not found" in low or "not recognized" in low:
        out.append(("Docker answers this user (docker version)", False, "the docker command is not installed here"))
    else:
        out.append(("Docker answers this user (docker version)", False,
                    "Docker is not running" + (" (start Docker Desktop, or: sudo systemctl start docker)"
                                               if any(w in low for w in NO_ENGINE) else "") + f": {said[-200:]}"))
    if out[0][1]:
        code, said = run(["docker", "ps", "-q"], 60)
        out.append(("containers can be listed (docker ps)", code == 0, "" if code == 0 else said[-200:]))
    code, said = run(["docker", "compose", "version"], 60)
    out.append(("Docker Compose is there (docker compose version)", code == 0 and bool(said.strip()),
                said.strip()[-80:] if code == 0 else "docker compose is missing: install the Docker Compose plugin"))
    code, said = run(["docker", "desktop", "version"], 60)
    out.append(("Docker Desktop can be restarted before the tests that stop EA Explorer (docker desktop)",
                None if code != 0 else True,
                "yes" if code == 0 else "no docker desktop command (Docker Engine on its own): not needed, nothing restarted"))
    return all(ok is not False for _n, ok, _d in out), out


def require(say=print, run=_run) -> None:
    """abilities(), said; a missing one ends everything at once (RuntimeError with what to do)."""
    ok, found = abilities(run)
    say("Docker abilities (D1296):")
    for name, good, detail in found:
        say(f"  {'ok  ' if good else 'note' if good is None else 'FAIL'} {name}{': ' + detail if detail else ''}")
    if not ok:
        missing = "; ".join(f"{n}: {d}" for n, g, d in found if g is False)
        raise RuntimeError(f"This user cannot use Docker as EA Explorer needs, so nothing was started: {missing}")


# disk room too (D1369; the server's full test, 30 Dec 2026: the release, upgrade and lifecycle tests each stopped at
# "only 25 GB free" (then 23, then 19): EA Explorer needs about 30 GB": each builds or pulls a whole set of images, and
# the build cache and the images no tag names any more were never given back). Only those: never a tagged image, a
# container or a volume.
PRUNE = (("the build cache", ["docker", "builder", "prune", "--force"]),
         ("images no tag names", ["docker", "image", "prune", "--force"]))
_RECLAIMED = re.compile(r"Total(?: reclaimed space)?:?\s*([0-9.]+\s*[kKMGT]?B)")


def disk_room(run=_run) -> str:
    """Docker's build cache and its untagged images removed; what each gave back, said."""
    parts = []
    for what, cmd in PRUNE:
        code, out = run(cmd, 600)
        found = _RECLAIMED.search(out or "")
        parts.append(f"{what}: {found.group(1).replace(' ', '') if found else '0B'} given back" if code == 0
                     else f"{what}: not removed ({(out or '').strip().splitlines()[-1][:120] if out else code})")
    return "disk: " + ", ".join(parts)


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
    freed = disk_room(run)
    say(freed)
    gone = f"{gone}; {freed}"
    if os.environ.get(RESTART, "").strip().lower() in ("off", "0", "no", "false"):
        return answers(run), gone + f"; Docker not restarted ({RESTART}=off)"
    say("Docker Desktop restarted, to give back the memory a long run takes (up to 10 minutes)")
    ok, how = restart(run)
    return ok, f"{gone}; {how}"
