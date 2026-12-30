"""Starting and stopping: the optional services (D191), the two-tier start (D255), the API servers (D249), disks."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .core import (
    EAX,
    ROOT,
    WINDOWS,
    WORK,
    Failure,
    capture,
    compose,
    compose_args,
    compose_out,
    copy_config,
    say,
    setting,
    write_setting,
)

# name: setting, compose services in start order (mcp and change_log run inside the api container)
SERVICES = {
    "reports": ("EAX_SERVICE_REPORTS", ["reports-init", "reports"]),
    "documents": ("EAX_SERVICE_DOCUMENTS", ["dms-broker", "dms"]),
    "drawio": ("EAX_SERVICE_DRAWIO", ["drawio"]),
    "mcp": ("EAX_SERVICE_MCP", ["api"]),
    "change_log": ("EAX_SERVICE_CHANGE_LOG", ["api"]),
    "backups": ("EAX_SERVICE_BACKUPS", ["backup"]),
    "library": ("EAX_SERVICE_LIBRARY", ["library"]),
    "views": ("EAX_SERVICE_VIEWS", ["views"]),
    "antivirus": ("EAX_SERVICE_ANTIVIRUS", ["clamav"]),      # virus scanning (ClamAV), off on a laptop unless set on (D1236)
}
OFF_BY_DEFAULT = {"antivirus"}          # on a laptop only; on everywhere else (owner, 18 Dec 2026, 19:51)
NOT_IN = {"antivirus": ("lite",)}       # not in Lite or the Lab at all: no container, nothing pulled (owner, 19:54)


def not_used() -> list[str]:
    """The containers of the optional services this kind of installation does not have (D1236: ClamAV in Lite)."""
    kind = setting("EAX_DEPLOYMENT", "laptop").strip().lower()
    return [c for n, (_s, cs) in SERVICES.items() if kind in NOT_IN.get(n, ()) for c in cs]
CORE = ["db", "setup", "proxy", "web", "keycloak", "api"]
STARTUP_PY = ("import json,urllib.request as u; d=json.load(u.urlopen('http://localhost:8000/api/startup',timeout=20)); "
              "print(d['overall']+'|'+', '.join(p['key']+': '+p['status'] for p in d['parts']))")


def service_on(name: str) -> bool:
    """Whether an optional service is switched on in the config file."""
    kind = setting("EAX_DEPLOYMENT", "laptop").strip().lower()
    if kind in NOT_IN.get(name, ()):
        return False
    laptop = kind == "laptop"
    default = setting("EAX_MCP_ENABLED", "on") if name == "mcp" else "off" if name in OFF_BY_DEFAULT and laptop else "on"
    return setting(SERVICES[name][0], default).lower() not in ("off", "false", "0", "no", "disabled")


def write_services_file() -> None:
    """work/services.env: the switches only (no secrets), read by the api container."""
    lines = ["# Written by EA Explorer from eaexplorer.env: the service switches only (D191). Do not edit; change eaexplorer.env."]
    lines += [f"{SERVICES[n][0]}={'on' if service_on(n) else 'off'}" for n in SERVICES]
    (WORK / "services.env").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def write_dms_workers_file() -> None:
    """work/dms/workers.env: Documents' processes only (no secrets), read by Documents as it starts (D1228; the ops helper
    writes it too when they are changed on System Admin > Jobs)."""
    lines = ["# Written by EA Explorer from eaexplorer.env: Documents' processes (D1228). Do not edit; change eaexplorer.env."]
    for key, low in (("EAX_MAYAN_WEB_WORKERS", 1), ("EAX_MAYAN_WORKER_CONCURRENCY", 0)):
        try:
            n = int(setting(key, ""))
        except ValueError:
            continue
        if low <= n <= 16:
            lines.append(f"{key}={n}")
    (WORK / "dms").mkdir(parents=True, exist_ok=True)
    (WORK / "dms" / "workers.env").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


DB_MEMORY = (("EAX_DB_SHARED_BUFFERS_MB", 128, 65536), ("EAX_DB_EFFECTIVE_CACHE_SIZE_MB", 128, 262144))


def write_db_memory_file() -> None:
    """work/db/memory.env: the database's cache memory only (no secrets), read by the database as it starts (D1229;
    deploy/postgres/start/db-start.sh; the ops helper writes it too when it is changed on System Admin > Health and
    monitoring > Containers). Nothing set (a laptop): the file says nothing and PostgreSQL keeps its own defaults."""
    lines = ["# Written by EA Explorer from eaexplorer.env: the database's cache memory (D1229). Do not edit; change eaexplorer.env."]
    for key, low, high in DB_MEMORY:
        try:
            n = int(setting(key, ""))
        except ValueError:
            continue
        if low <= n <= high:
            lines.append(f"{key}={n}")
    (WORK / "db").mkdir(parents=True, exist_ok=True)
    (WORK / "db" / "memory.env").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def off_containers() -> list[str]:
    """The containers of the services switched off."""
    return [c for n, (_s, cs) in SERVICES.items() if not service_on(n) and cs[0] != "api" for c in cs]


def api_servers() -> int:
    """How many API and job servers to run (EAX_API_SERVERS)."""
    try:
        n = int(setting("EAX_API_SERVERS", "1"))
    except ValueError:
        n = 1
    return max(1, min(16, n))


def tiers() -> dict[str, list[str]]:
    """The containers to start first and those after."""
    unused = not_used()
    off = [c for c in off_containers() if c not in unused]
    on = [s for s in compose_out(["config", "--services"]) if s not in off and s not in unused]
    return {"first": [s for s in on if s in CORE], "later": [s for s in on if s not in CORE], "off": off}


def core_ready(parts: list[list[str]], lite: bool) -> bool:
    """Whether the core is up (pure): every API copy healthy, and Keycloak healthy too unless this is EA Explorer Lite or
    the Lab, which have no Keycloak (D1078). It asked for two healthy containers whatever the deployment, so on Lite
    `eax up` waited the full 15 minutes for a Keycloak that is never there (the Lab, 13 Dec 2026, 18:28, D1176)."""
    api = [p for p in parts if "-api-" in p[0]]
    keycloak = [p for p in parts if "-keycloak-" in p[0]]
    if not api or not all(p[2] == "healthy" for p in api):
        return False
    return lite or (bool(keycloak) and all(p[2] == "healthy" for p in keycloak))


STUCK_AFTER = 60          # seconds of "starting" before the logs are read for a known cause (24 Dec 2026)
STUCK_EVERY = 30


def say_stuck(parts: list[list[str]], said: set[str]) -> None:
    """For each core service not yet healthy: a known cause in its log, said once, with the commands (eaxcli.stuck)."""
    from . import stuck
    for p in parts:
        if p[2] == "healthy":
            continue
        service = "keycloak" if "keycloak" in p[0] else "api"
        key, lines = stuck.explain(service, stuck.log_lines(service))
        if key and f"{service}:{key}" not in said:
            said.add(f"{service}:{key}")
            for i, line in enumerate(lines):
                say(line, "red" if i == 0 else "yellow")


def wait_core(minutes: int = 15) -> bool:
    """Until the API (every copy) and Keycloak say healthy; each change shown; False when one stopped or too long. A
    service still starting after a minute, or one that stopped, has its log read: a known cause is said with the
    commands that put it right (owner, 24 Dec 2026: "it should tell us with a log and also print out commands")."""
    t0 = time.time()
    until, last, looked, said = t0 + minutes * 60, "", 0.0, set()
    parts: list[list[str]] = []
    while time.time() < until:
        rows = [r for r in compose_out(["ps", "-a", "--format", "{{.Name}}|{{.State}}|{{.Health}}", "api", "keycloak"]) if "|" in r]
        parts = [r.split("|") for r in rows]
        now = ", ".join(f"{p[0]}: {p[2] or p[1]}" for p in parts)
        if now and now != last:
            say(f"  {now}")
            last = now
        if core_ready(parts, lite=setting("EAX_DEPLOYMENT", "laptop") == "lite"):
            return True
        if any(p[1] in ("exited", "dead") for p in parts):
            say(f"A core container stopped; see {EAX} logs api (or keycloak).", "red")
            say_stuck(parts, said)
            return False
        if time.time() - t0 >= STUCK_AFTER and time.time() - looked >= STUCK_EVERY:
            looked = time.time()
            say_stuck(parts, said)
        time.sleep(5)
    say(f"The API or sign-in was not ready after {minutes} minutes; see {EAX} logs api (or keycloak).", "yellow")
    say_stuck(parts, said)
    return False


def wait_all(minutes: int = 30) -> None:
    """--wait-all: until every part is up (the API's start-up status, D255): Reports, Documents, Diagrams, sample data."""
    until, t0, last = time.time() + minutes * 60, time.time(), ""
    say(f"Waiting for everything: Reports, Documents, Diagrams and the sample data (up to {minutes} minutes)...")
    while time.time() < until:
        rows = [r for r in compose_out(["exec", "-T", "api", "python", "-c", STARTUP_PY]) if "|" in r]
        now = rows[-1] if rows else ""
        if now and now != last:
            say(f"  {now.split('|', 1)[1]}")
            last = now
        if now.startswith("up|"):
            say(f"Everything is up after {int(time.time() - t0)} s.", "green")
            return
        if now.startswith("down|") and "starting" not in now:
            say(f"Started, but not everything is up (see above): {EAX} logs <service>.", "yellow")
            return
        time.sleep(10)
    say(f"Not everything was up after {minutes} minutes (see above); EA Explorer is usable, the rest may still come.", "yellow")


def start_later() -> None:
    """The second tier in a process of its own, with its own log, so this window is free at once."""
    args = [sys.executable, str(ROOT / "eaxpy.py"), "start-later"]
    kw: dict = {"cwd": ROOT, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if WINDOWS:
        kw["creationflags"] = 0x00000008 | 0x08000000      # DETACHED_PROCESS | CREATE_NO_WINDOW
    else:
        kw["start_new_session"] = True
    subprocess.Popen(args, **kw)
    say("Reports, documents, draw.io, backups and the operations helper start now in the background "
        "(log: work/logs/eax-*-start-later.log).")


def _published() -> bool:
    """Whether this installation takes EA Explorer's own images from the registry (D973)."""
    from . import images
    return images.published_mode()


def published_images_wanted() -> bool:
    """Whether this installation takes EA Explorer's own images from the registry instead of building them (D973)."""
    return _published()


def published_images_here() -> int:
    """An installation made from the deploy repository (D973): our images pulled from the registry (those missing), not
    built. 0 when they are all here."""
    from . import images
    if not images.published_mode():
        return 0
    failed = images.pull(images.wanted_version(), images.OURS, only_missing=os.environ.get("EAX_BUILD_PULL") != "1")
    for f in failed:
        say(f"  NOT PULLED {f}", "red")
    return 1 if failed else 0


def testrunner_ready() -> None:
    """The test runner, ready to run: built here, or (an installation from the deploy repository) pulled (D973)."""
    from . import images
    if images.published_mode():
        failed = images.pull(images.wanted_version(), ["testrunner"], only_missing=True)
        if failed:
            raise Failure("The test runner could not be pulled: " + "; ".join(failed))
        return
    compose(["--profile", "test", "build", "testrunner"])


def up(names: list[str], wait_everything: bool, no_throw: bool = False) -> int:
    """Starts the stack (or some parts), first the core then the rest."""
    write_services_file()
    write_dms_workers_file()
    write_db_memory_file()
    if published_images_here() != 0:
        if no_throw:
            return 1
        raise Failure("Not every image could be pulled: eax images pull says which, and why.")
    scale = ["--scale", f"api={api_servers()}"]
    if names:
        return compose(["up", "-d", "--build", *(scale if "api" in names else []), *names], no_throw=no_throw)
    if os.environ.get("EAX_BUILD_PULL") == "1" and not _published():   # a clean rebuild (R3.12, D673); published: pulled above
        say("Fetching the current base images and building on them (a clean rebuild)...", "cyan")
        unused = not_used()               # nothing pulled for a service this installation does not have (D1236)
        wanted = [s for s in compose_out(["config", "--services"]) if s not in unused] if unused else []
        compose(["pull", "--ignore-buildable", "--quiet", *wanted], no_throw=True)
        # --no-cache too (D951): with a base image that had not changed, Docker kept the Debian fixes' layer it built
        # before, so a fix released since (libzstd1, CVE-2026-124851, full test of 26 Nov 2026) never came in
        code = compose(["build", "--pull", "--no-cache"], no_throw=no_throw)
        if code != 0:
            return code
    t = tiers()
    if t["off"]:
        say(f"Switched off (D191): {', '.join(t['off'])}: created, not started.")
    say(f"Starting the core first (D255): {', '.join(t['first'])}", "cyan")
    code = compose(["up", "-d", "--build", *scale, *t["first"]], no_throw=no_throw)
    if code != 0:
        return code
    say("Waiting for the API and sign-in to be ready (the database upgrade and the built-in models come first)...")
    started = time.time()
    ready = wait_core()
    if wait_everything:
        later()
        wait_all()
        return 0
    start_later()
    say(f"(To wait for everything instead: {EAX} up --wait-all.)")
    if ready:
        say(f"EA Explorer is ready after {int(time.time() - started)} s: you can sign in.", "green")
        say("Still starting in the background: Reports, Documents, Diagrams and the sample data; the screens show each in "
            "red, amber or green (down, starting, up).", "green")
        hint = WORK / ".check-hint-shown"
        if not hint.exists():            # the first start: how to check it (D582)
            say("Check your installation: System admin > Self-test > Smoke test > Start (it prepares what it needs);")
            say(f"  or {EAX} test (smoke) or {EAX} test full.")
            say("  Results: Self-test > History and the report. Steps: docs/deployment.md, \"Check your installation\".")
            try:
                hint.touch()
            except OSError:
                pass
    return 0


# Containers that are not part of running EA Explorer (owner, 19 Nov 2026, 05:45: "ensure sonar and other non essential
# containers do not come up during regular operations"): SonarQube and its scanner (eax test sonar), k6 (the load test),
# the platform's always-on test runner (only for a managed platform) and a test run that has finished. A container of a
# profile that is not switched on is left alone by compose's own down and, with a restart policy, comes back whenever
# Docker starts; so up and down remove them (their data volumes kept). A running test is never stopped. In step with
# eax.ps1's Remove-Extras and eax.sh's remove_extras (D331).
EXTRA_CONTAINERS = ("sonarqube", "sonar-scanner", "k6", "testrunner-service")
ALL_PROFILES = ["--profile", "test", "--profile", "platform"]


def extras_to_remove(test_running: bool) -> list[str]:
    """The containers up and down remove: the extras, and the test runner when no test is running."""
    return [*EXTRA_CONTAINERS, *([] if test_running else ["testrunner"])]


TEST_LABEL = "eaexplorer.test"     # the containers a test starts (scanners, k6), its run's folder as the value
BEAT, BEAT_STALE = ".alive", 180   # a run being run touches work/tests/<folder>/.alive every 20 seconds


def stale_tests(listed: list[str], tests_dir, now: float | None = None) -> list[str]:
    """Of `docker ps -a` lines "<name> <folder>", the test containers whose run is no longer going (no heartbeat for
    three minutes): removed by up and down; a run in progress is never touched."""
    now = now or time.time()
    out = []
    for line in listed:
        name, _, folder = line.strip().partition(" ")
        if not name:
            continue
        beat = tests_dir / folder.strip() / BEAT if folder.strip() and "/" not in folder and ".." not in folder else None
        try:
            fresh = beat is not None and now - beat.stat().st_mtime < BEAT_STALE
        except OSError:
            fresh = False
        if not fresh:
            out.append(name)
    return out


def test_containers() -> list[str]:
    """The containers a test started that are still there (none after a run: the full test says so)."""
    try:
        out = subprocess.run(["docker", "ps", "-a", "--filter", f"label={TEST_LABEL}", "--format", "{{.Names}}"],
                             capture_output=True, text=True, timeout=60, check=False).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [n.strip() for n in out.splitlines() if n.strip()]


def remove_extras() -> None:
    """Removes the containers that are not part of running EA Explorer: the test and platform profiles' (but the test
    runner while a run uses it), and any container a test started that its run left behind (owner, 21 Nov 2026,
    14:40: "stray containers are hard on memory")."""
    running = bool(compose_out([*ALL_PROFILES, "ps", "--status", "running", "-q", "testrunner"]))
    compose([*ALL_PROFILES, "rm", "-s", "-f", *extras_to_remove(running)], no_throw=True, quiet=True)
    try:
        listed = subprocess.run(["docker", "ps", "-a", "--filter", f"label={TEST_LABEL}", "--format",
                                 '{{.Names}} {{.Label "' + TEST_LABEL + '"}}'], capture_output=True, text=True,
                                timeout=60, check=False).stdout.splitlines()
    except (OSError, subprocess.TimeoutExpired):
        return
    for name in stale_tests(listed, WORK / "tests"):
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, text=True, timeout=120, check=False)


def later() -> None:
    """start-later: the rest without touching the core, then the switched-off ones created (not started)."""
    t = tiers()
    if t["later"]:
        say(f"Starting after the core (D255): {', '.join(t['later'])}")
        compose(["up", "-d", "--build", "--no-deps", *t["later"]], no_throw=True)
    if t["off"]:
        compose(["create", "--build", *t["off"]], no_throw=True)
        compose(["stop", *t["off"]], no_throw=True, quiet=True)
    remove_extras()        # nothing that is not part of running EA Explorer (test, scan and platform containers)
    say("Everything is started.")


def show_filesystems() -> None:
    """The disks after the containers: Docker's and the work and backups folders (read by the operations helper), and
    this computer's disk the project sits on (read here, so it shows with the helper down too)."""
    say("")
    if compose_out(["ps", "--status", "running", "-q", "ops"]):
        for ln in compose_out(["exec", "-T", "ops", "python3", "/app/ops.py", "filesystems"]):
            say(ln)
    else:
        say("File systems: the operations helper is not running, so Docker's disk is not read (docker system df below).", "yellow")
        for ln in capture(["docker", "system", "df"])[1].splitlines():
            say(f"  {ln}")
    try:
        u = shutil.disk_usage(ROOT)
        pct = round(u.used / u.total * 100, 1)
        colour = "red" if pct >= 90 else "yellow" if pct >= 80 else ""
        say(f"  This computer's disk for the project folder: {u.total / 1e9:,.1f} GB, {u.used / 1e9:,.1f} GB used, "
            f"{u.free / 1e9:,.1f} GB free ({pct}% used)", colour)
    except OSError:
        pass


def show_services() -> None:
    """eax services: each optional service on or off, and the containers."""
    for n, (s, cs) in SERVICES.items():
        say(f"{n:<11} {'on ' if service_on(n) else 'off'}   {s} = {setting(s, 'on')}   containers: {', '.join(cs)}")
    compose(["ps", "-a"])


def set_service(name: str, value: str) -> None:
    """eax service <name> on|off."""
    if name not in SERVICES:
        raise Failure(f"Unknown service '{name}'. One of: {', '.join(SERVICES)}")
    if value not in ("on", "off"):
        raise Failure(f"Say on or off: {EAX} service {name} on")
    copy = copy_config(f"{name}-{value}")
    write_setting(SERVICES[name][0], value, drop="EAX_MCP_ENABLED" if name == "mcp" else "")
    write_services_file()
    write_dms_workers_file()
    write_db_memory_file()
    say(f"{SERVICES[name][0]}={value} written (the config file before is kept as work/config-history/{copy}).")
    names = SERVICES[name][1]
    if names[0] == "api":
        compose(["restart", "api"])
    elif value == "on":
        compose(["up", "-d", *names])
    else:
        compose(["stop", *names])


def servers(args: list[str]) -> None:
    """eax servers: how many API servers run, or sets it."""
    if not args:
        say(f"API and job servers wanted: {api_servers()} (EAX_API_SERVERS). Running:")
        compose(["ps", "api"])
        return
    try:
        n = int(args[0])
    except ValueError:
        n = 0
    if not 1 <= n <= 16:
        raise Failure(f"Usage: {EAX} servers <1 to 16>")
    copy_config(f"servers-{n}")
    write_setting("EAX_API_SERVERS", str(n), section="# ---- API and job servers (D249)")
    say(f"Running {n} API and job server(s); stopping a server lets the jobs it runs finish first.")
    compose(["up", "-d", "--no-deps", "--no-recreate", "--scale", f"api={n}", "api"])


# what a backup, a restore, the backup and restore test, the drill or a DR pack leaves when it is cut off (R5.6; the
# owner, 17 Nov 2026, 11:19: "add another feature in eax that removes the mantainance page, just in case something
# crashed in backup or DR run")
LEFT_BEHIND = (("proxy/maintenance", "the maintenance page"),
               ("maintenance.json", "a restore's record that it is under way"),
               ("quiet.json", "the background paused (recurring jobs and schedules wait)"))
BUSY_IN_BACKUP = "backup.sh|restore.sh|fingerprint.sh|dumpdb.sh|pg_dump|pg_restore|pg_dumpall"


def _left_behind() -> list[tuple[str, str, str]]:
    """(file, what it is, what it says) for each one there."""
    out = []
    for rel, what in LEFT_BEHIND:
        f = WORK / rel
        if f.exists():
            try:
                said = f.read_text(encoding="utf-8").strip().replace("\n", " ")[:200]
            except OSError:
                said = ""
            out.append((rel, what, said))
    return out


def _backup_working() -> list[str]:
    """What the backup container is running now (a backup, a restore, a fingerprint), or [] (also when it is stopped)."""
    lines = compose_out(["exec", "-T", "backup", "sh", "-c", f"pgrep -af '{BUSY_IN_BACKUP}' | grep -v pgrep || true"])
    return [ln for ln in lines if ln.strip()]


def maintenance(arg: str, rest: list[str] | None = None) -> None:
    """eax maintenance on|off|status|clear: the maintenance page at the front door; status and clear also cover what a
    cut-off backup, restore, test, drill or DR pack leaves (the page, a restore's record, the paused background)."""
    flag = WORK / "proxy" / "maintenance"
    rest = rest or []
    if arg not in ("on", "off", "status", "clear"):
        raise Failure(f"Usage: {EAX} maintenance on|off|status|clear [--force]")
    if arg == "on":
        flag.parent.mkdir(parents=True, exist_ok=True)
        flag.write_text("maintenance\n", encoding="utf-8", newline="\n")
        say(f"The maintenance page is shown to everyone until: {EAX} maintenance off")
        return
    if arg == "off":
        if flag.exists():
            flag.unlink()
        say("The maintenance page is off." + ("" if not (WORK / "quiet.json").exists() and not (WORK / "maintenance.json").exists()
                                              else f" Something else is still left: {EAX} maintenance status"))
        return
    left = _left_behind()
    working = _backup_working()
    if not left:
        say("Nothing is left: no maintenance page, no restore under way, the background runs.", "green")
    for rel, what, said in left:
        say(f"  {what} (work/{rel})" + (f": {said}" if said else ""), "yellow")
    if working:
        say("The backup container is working now: " + "; ".join(w[:120] for w in working[:5]), "yellow")
    if arg == "status" or not left:
        if left and arg == "status":
            say(f"To clear it: {EAX} maintenance clear" + (" (after it has finished, or with --force)" if working else ""))
        return
    if working and "--force" not in rest:
        raise Failure("A backup or a restore is still running (above): nothing was cleared. Wait for it to finish, or, if "
                      f"you are sure it is stuck, {EAX} maintenance clear --force (nothing is stopped either way).")
    for rel, what, _ in left:
        (WORK / rel).unlink(missing_ok=True)
        say(f"  cleared: {what}", "green")
    if any(rel == "quiet.json" for rel, _, _ in left):
        # the quiet also stopped Documents' own background (D1145): started again (nothing happens when it runs)
        compose_out(["exec", "-T", "dms", "supervisorctl", "start", "all"])
        say("  Documents' background started again", "green")
    say("EA Explorer is open again and the background runs; what was missed runs at its next turn.", "green")


def upgrade_page(all_services: bool) -> bool:
    """While up rebuilds a running installation (D230) the proxy shows the maintenance page; True when switched on here."""
    flag = WORK / "proxy" / "maintenance"
    if not all_services or flag.exists() or not compose_out(["ps", "--status", "running", "-q", "proxy"]):
        return False
    flag.parent.mkdir(parents=True, exist_ok=True)
    flag.write_text("upgrade\n", encoding="utf-8", newline="\n")
    say("Everyone sees the maintenance page until this has finished.")
    return True


def backup_helpers() -> None:
    """Backups and restores talk to the operations helper and the backup container: started first (with the database)
    when they are not running, never made again when they are (--no-recreate). Run 6 (30 Nov 2026, 03:30): the nightly
    backup, run by the operations helper, recreated the database, the helper and setup in the middle of the full test;
    made from inside a container, their folders pointed at nothing, setup could not start and the database stayed down
    (D1014)."""
    compose(["up", "-d", "--no-recreate", "db", "backup", "ops"], quiet=True)


FULL_MARK = "full-test-running"            # work/tests/<it>: a full test is running (D1014)
BEAT_MINUTES = 3                           # a self-test's .alive is written every minute (testing/alive.py)


def test_running(now: float | None = None) -> str:
    """What test is running now, "" when none: a full test (its mark, younger than a day) or a self-test (its .alive
    written in the last few minutes). A scheduled backup waits while one runs (D1014)."""
    now = time.time() if now is None else now
    tests = WORK / "tests"
    mark = tests / FULL_MARK
    try:
        if mark.is_file() and now - mark.stat().st_mtime < 24 * 3600:
            return "a full test"
    except OSError:
        pass
    try:
        for beat in tests.glob("*/.alive"):
            if now - beat.stat().st_mtime < BEAT_MINUTES * 60:
                return f"the self-test {beat.parent.name}"
    except OSError:
        pass
    return ""


def self_test_running(now: float | None = None) -> str:
    """The self-test running now (its .alive written in the last few minutes), "" when none."""
    now = time.time() if now is None else now
    try:
        for beat in (WORK / "tests").glob("*/.alive"):
            if now - beat.stat().st_mtime < BEAT_MINUTES * 60:
                return beat.parent.name
    except OSError:
        pass
    return ""


def wait_for_self_test(say, minutes: int = 120, pause: float = 30, clock=time.time, sleep=time.sleep) -> bool:
    """Waits (up to `minutes`) while another self-test runs, saying so every few minutes; True when none runs. A test
    started now would build the runner again, which ends the one running, and both would use the same test data (D1016;
    run 7, 30 Nov 2026: the scheduled 08:00 smoke test and the full test's self-test ended each other)."""
    running = self_test_running()
    if not running:
        return True
    t0 = clock()
    say(f"Another self-test is running ({running}): waiting for it to finish (up to {minutes} minutes)...", "yellow")
    last = t0
    while running and clock() - t0 < minutes * 60:
        sleep(pause)
        running = self_test_running()
        if running and clock() - last >= 300:
            say(f"  still running ({running}), {int((clock() - t0) / 60)} minutes so far", "yellow")
            last = clock()
    if running:
        say(f"It is still running after {minutes} minutes: this test goes on beside it.", "yellow")
        return False
    say(f"  it has finished ({int((clock() - t0) / 60)} minutes): this test starts now.")
    return True


COVERAGE_SWITCH = "coverage-on"      # work/coverage-on: the API measures code coverage from its next start (D1231)


def coverage_switch(on: bool) -> None:
    """work/coverage-on written (a test asked for code coverage) or taken away."""
    f = WORK / COVERAGE_SWITCH
    try:
        if on:
            f.write_text(f"asked {time.strftime('%Y-%m-%d %H:%M:%S')}\n", encoding="utf-8", newline="\n")
        else:
            f.unlink(missing_ok=True)
    except OSError:
        pass


def coverage_for_this_run(restart: bool = True) -> None:
    """Code coverage for this test (D1231; on by default since D1232, --no-coverage leaves it out). The switch is written and the API restarted, so it
    measures from its start (a fresh clean restart needs no second one); the switch goes when the test ends. With
    EAX_COVERAGE=on in the config file it is measured always and nothing is restarted."""
    import atexit
    if setting("EAX_COVERAGE", "off").strip().lower() in ("on", "1", "true", "yes"):
        say("Code coverage: measured always here (EAX_COVERAGE=on in the config file).")
        coverage_switch(False)       # one clean-restart-full-test wrote before up: not needed here (D1232)
        return
    coverage_switch(True)
    atexit.register(coverage_switch, False)
    if restart:
        say("Code coverage (on by default): the API restarts to measure from its start (about a minute)...")
        compose(["restart", "api"])
        wait_core(10)
    say("Code coverage is measured for this test (--no-coverage leaves it out).")


COVERAGE_OFF = "coverage-off"      # work/coverage-off: the API does not measure from its next start (D1232)


def coverage_refused(off: bool) -> None:
    """work/coverage-off written (a test ran with --no-coverage) or taken away."""
    f = WORK / COVERAGE_OFF
    try:
        if off:
            f.write_text(f"--no-coverage {time.strftime('%Y-%m-%d %H:%M:%S')}\n", encoding="utf-8", newline="\n")
        else:
            f.unlink(missing_ok=True)
    except OSError:
        pass


def _coverage_back() -> None:
    """After a test run with --no-coverage: the switch taken away and the API restarted, so it measures again as the
    config file says (D1232)."""
    coverage_refused(False)
    say("Code coverage back on: the API restarts to measure again (about a minute)...")
    try:
        compose(["restart", "api"])
    except Exception as exc:  # noqa: BLE001 - said; the next eax up or restart measures again anyway
        say(f"The API was not restarted ({exc}): it measures again from its next start.", "yellow")


def coverage_off_for_this_run(restart: bool = True) -> None:
    """--no-coverage (D1232; owner, 18 Dec 2026, 18:45: "keep code coverage on by default, we will switch it off with
    switch please"): with EAX_COVERAGE=on the API is restarted without measuring for this test (a fresh clean restart
    started it so already), and restarted measuring again once the test ends. With EAX_COVERAGE=off it is not measured
    anyway and nothing is restarted."""
    import atexit
    if setting("EAX_COVERAGE", "off").strip().lower() not in ("on", "1", "true", "yes"):
        say("Code coverage: not measured for this test (--no-coverage).")
        coverage_refused(False)      # one clean-restart-full-test wrote before up: not needed here (D1232)
        return
    coverage_refused(True)
    atexit.register(_coverage_back)
    if restart:
        say("Code coverage switched off (--no-coverage): the API restarts without measuring (about a minute)...")
        compose(["restart", "api"])
        wait_core(10)
    say("Code coverage is not measured for this test (--no-coverage); it is again once the test ends.")


def mark_full_test(on: bool) -> None:
    """The full test's mark, set at its start and taken away at its end however it ends."""
    mark = WORK / "tests" / FULL_MARK
    try:
        if on:
            mark.parent.mkdir(parents=True, exist_ok=True)
            mark.write_text(f"{time.time()} {os.getpid()}\n", encoding="utf-8")   # its process too (D1357)
        elif mark.exists():
            mark.unlink()
    except OSError:
        pass


def process_alive(pid: int) -> bool:
    """True when the process with this id is running (D1357): on Windows asked of the system (os.kill there would end
    it); elsewhere signal 0, which sends nothing. On Linux it must also be EA Explorer's Python, so a process id used
    again after a restart is not taken for a full test."""
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)            # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        try:
            code = ctypes.c_ulong()
            return bool(k.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259   # STILL_ACTIVE
        finally:
            k.CloseHandle(h)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    cmdline = Path(f"/proc/{pid}/cmdline")
    if cmdline.exists():
        try:
            return b"eaxpy" in cmdline.read_bytes()
        except OSError:
            return True
    return True


def full_test_alive(now: float | None = None, alive=None, me: int | None = None) -> int:
    """The process id of a full test running now on this installation, 0 when none (D1357; the server, 30 Dec 2026:
    three full tests ran at once, and a clean restart wiped the database under the other two). Its mark names its
    process; a mark without one (written before D1357), older than a day, or whose process has ended is no full test."""
    now = time.time() if now is None else now
    mark = WORK / "tests" / FULL_MARK
    try:
        words = mark.read_text(encoding="utf-8").split()
        old = now - mark.stat().st_mtime >= 24 * 3600
    except OSError:
        return 0
    if old or len(words) < 2 or not words[1].isdigit():
        return 0
    pid = int(words[1])
    if pid == (os.getpid() if me is None else me):
        return 0
    return pid if (alive or process_alive)(pid) else 0


def another_full_test(what: str, alive=None) -> None:
    """A Failure when another full test is running (D1357): what was asked would stop or wipe what it uses. Not a
    lock: nothing is held; the running test's own mark is read, and it goes away when that test ends."""
    pid = full_test_alive(alive=alive)
    if not pid:
        return
    stop = f"Stop-Process -Id {pid}" if os.name == "nt" else f"kill {pid}"
    raise Failure(f"{what} did not start: a full test is already running here (process {pid}). Two at once break each "
                  f"other (one wipes or restarts what the other uses). Wait for it to finish, or stop it: {stop}. "
                  "Nothing was touched.")


# virus scanning off through the full test (D1279; owner, 26 Dec 2026, 08:51: "when full test starts it should shut down
# AV. It can turn on AV for the AV test"): ClamAV holds about 1 GB; the antivirus check switches it on for its own test
# and off again (D1236); it is switched on again at the end when it was on before, however the test ends (atexit), or
# at the next full test when a test was cut off before it could (this mark)
AV_MARK = "antivirus-on-after-full-test"


def antivirus_off_for_full_test(set_=None) -> bool:
    """Switches virus scanning off (the setting and the container) when it is on; True when it is to be on again after
    the test (it was on, now or before a test that was cut off)."""
    set_ = set_ or set_service
    mark = WORK / "tests" / AV_MARK
    was = service_on("antivirus") or mark.exists()
    if service_on("antivirus"):
        say("Virus scanning (ClamAV) switched off for the full test: its own test switches it on and off; it is on again "
            "at the end (D1279).", "cyan")
        set_("antivirus", "off")
    if was:
        try:
            mark.parent.mkdir(parents=True, exist_ok=True)
            mark.write_text("on\n", encoding="utf-8")
        except OSError:
            pass
    return was


def antivirus_back_after_full_test(set_=None) -> None:
    """Virus scanning on again after the full test, when it was on before it."""
    mark = WORK / "tests" / AV_MARK
    if not mark.exists():
        return
    try:
        say("Virus scanning (ClamAV) switched on again, as it was before the full test (D1279).", "cyan")
        (set_ or set_service)("antivirus", "on")
        mark.unlink()
    except (Failure, OSError) as exc:
        say(f"Virus scanning could not be switched on again: {exc}. Switch it on: {EAX} service antivirus on", "yellow")


def compose_attached(args: list[str]) -> int:
    """docker compose in this terminal."""
    from .core import attached
    return attached(compose_args(args))


def interactive(target: list[str], args: list[str]) -> None:
    """A command in a container with this console attached, so it can ask and show progress."""
    code = compose_attached(["exec", *target, *[a for a in args if a]])
    if code != 0:
        raise Failure(f"{target[0]} {' '.join(target[2:])} ended with exit {code}")
