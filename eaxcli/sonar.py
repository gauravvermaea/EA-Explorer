"""eax test sonar (Release 8, R8; D740, D792): the whole repository scanned by SonarQube, every issue in a report.

  eax test sonar            pull the newest SonarQube and scanner (the last ones when offline), start SonarQube in the
                            test profile, scan, write work/tests/sonar-<time>/ (report.md, issues.json, hotspots.json,
                            summary.json), remove SonarQube (its data kept); fails when an issue is not accepted in
                            writing (services/api/eax/testing/sonar_accepted.json)
  eax test sonar --keep     the same, SonarQube left running afterwards (eax logs sonarqube)
  eax test sonar --open     the same, SonarQube left running with its own pages at http://localhost:9000 on this
                            computer only (EAX_SONAR_PORT to change the port), until eax down (D805)
  eax test sonar --reset    SonarQube's own data deleted first (a fresh SonarQube; nothing of EA Explorer is touched)

The SonarQube steps run in the test runner on the internal network (eax/testing/sonar.py); nothing gets a port but
SonarQube's own pages with --open, and those only on this computer. Every
fix made from a report is tested before and after (owner, 19 Nov 2026, 00:09: "For every fix you plan to make we need a
test case to ensure it works exactly as planned before and after"): run every test first, scan, fix, run every test
again and scan again."""

from __future__ import annotations

import os
import time

from .core import WORK, Failure, capture, compose, compose_args, docker_ok, heading, ok, say, warn

TOKEN = WORK / "tests" / "sonar" / "token"
LOCK = WORK / "tests" / "sonar" / "running"     # one scan at a time (R14.16)
LOCK_HOURS = 3                                  # a lock older than this is from a scan that stopped without its clean-up
OPEN_FILE = "deploy/compose/test/docker-compose.sonar-open.yml"     # --open: SonarQube's port, on 127.0.0.1 only
# the test runner's steps of the scan without the certificates' volume (D1239): clean-restart-full-test scans before
# EA Explorer has ever started, when that volume has no api folder yet and Docker refuses to start a container that
# mounts it ("cannot access path .../eax-certs/_data/api"); the scan's steps talk to SonarQube only
RUNNER_FILE = "deploy/compose/test/docker-compose.sonar-runner.yml"
SONAR_VOLUMES = ("eax-sonar-data", "eax-sonar-extensions")


def folder_name(now: float | None = None) -> str:
    """The report's folder in work/tests: sonar-<date>-<time>."""
    return "sonar-" + time.strftime("%Y%m%d-%H%M%S", time.localtime(now))


def runner(args: list[str]) -> list[str]:
    """A step in the test runner: its own Python, on the internal network, nothing else started; on Linux as this
    folder's user, who owns work/tests (D1358: the server, 30 Dec 2026: "Permission denied: '/results/sonar/admin'")."""
    from .dev_cli import as_host_user
    return ["-f", RUNNER_FILE, "--profile", "test", "run", "--rm", "--no-deps", *as_host_user(), "--entrypoint", "python",
            "testrunner", "-m", "eax.testing.sonar", *args]


def scanner_args() -> list[str]:
    """The scanner, with the token from the environment (never on the command line)."""
    return ["--profile", "test", "run", "--rm", "--no-deps", "-e", "SONAR_TOKEN", "sonar-scanner"]


def project_name() -> str:
    """This installation's Docker name, for its volumes."""
    f = WORK / "compose-project"
    return f.read_text(encoding="utf-8").strip() if f.is_file() else "eaexplorer"


def start_args(rest: list[str]) -> list[str]:
    """Starting SonarQube for the scan; with --open its pages on this computer too (the extra file gives the port)."""
    extra = ["-f", OPEN_FILE] if "--open" in rest else []
    return [*extra, "--profile", "test", "up", "-d", "--no-deps", "sonarqube"]


def open_address() -> str:
    """Where SonarQube's own pages are with --open."""
    return f"http://localhost:{os.environ.get('EAX_SONAR_PORT') or '9000'}"


def dashboard(rest: list[str]) -> int:
    """eax sonar open | close (owner, 19 Nov 2026, 21:28: "i wanna only execute it not run a test"; D805): SonarQube's
    own pages with the last scan's results, on this computer only, nothing scanned; close removes SonarQube again (its
    data kept, and eax down removes it too)."""
    what = rest[:1]
    if what not in (["open"], ["close"]):
        raise Failure("eax sonar open (SonarQube's pages with the last scan) or eax sonar close")
    if not docker_ok():
        raise Failure("Docker does not answer (EAX-STACK-003): start Docker Desktop, then eax sonar open again.")
    if what == ["close"]:
        compose(["--profile", "test", "rm", "-sf", "sonarqube"], no_throw=True)
        ok("SonarQube closed (its data and the last scan kept).")
        return 0
    heading("SonarQube's pages (the last scan's results; nothing is scanned)")
    say("The test runner (seconds when it is current)...")
    compose(["--profile", "test", "build", "testrunner"])     # its "ready" step is new in D805: an older runner lacks it
    compose(start_args(["--open"]))
    say("Waiting for SonarQube (a minute or two; longer the first time)...")
    got = compose(runner(["ready"]), no_throw=True)
    if got == 3:
        raise Failure("SonarQube's admin password is not the one kept in work/tests/sonar/admin: "
                      "eax test sonar --reset starts SonarQube afresh and scans")
    if got != 0:
        raise Failure("SonarQube did not start: eax logs sonarqube")
    where = published_port()
    if not where:
        raise Failure("SonarQube runs but Docker gave it no port, so the browser cannot reach it: eax sonar close, then "
                      f"eax sonar open again (the port comes from {OPEN_FILE})")
    ok(f"SonarQube is open at {open_address()} (Docker: {where}; this computer only). Sign in as admin; the password is in "
       "work/tests/sonar/admin. It shows the last scan (eax test sonar makes a new one). eax sonar close ends it.")
    return 0


def published_port() -> str:
    """Where Docker publishes SonarQube's pages ("127.0.0.1:9000"), or "" when the container has no port (D805: on 20 Nov
    eax sonar open said "open" while the browser showed nothing; it now checks before saying so)."""
    code, out = capture(["docker", "port", f"{project_name()}-sonarqube-1", "9000"])
    return out.strip().splitlines()[0].strip() if code == 0 and out.strip() else ""


def reset() -> None:
    """SonarQube's own data deleted (its volumes and the admin password's copy), so it starts afresh; nothing of EA
    Explorer is touched."""
    compose(["--profile", "test", "rm", "-sf", "sonarqube"], no_throw=True)
    for v in SONAR_VOLUMES:
        capture(["docker", "volume", "rm", "-f", f"{project_name()}_{v}"])
    (WORK / "tests" / "sonar" / "admin").unlink(missing_ok=True)
    say("SonarQube's own data deleted; it starts afresh.")


def running() -> bool | None:
    """Whether SonarQube's container is there (running or stopped); None when Docker does not answer."""
    code, out = capture(["docker", "ps", "-a", "--filter", f"name=^{project_name()}-sonarqube-1$", "--format", "{{.Names}}"])
    if code != 0:
        return None
    return bool(out.strip())


def stop() -> bool:
    """SonarQube removed once its tests are done (owner, 29 Nov 2026, 22:07: "moving forward ensure sonar stops after
    tests are done"; D1011), its data kept, and checked gone; says so when it is not. True when it is gone."""
    compose(["--profile", "test", "rm", "-sf", "sonarqube"], no_throw=True)
    there = running()
    if there:
        compose(["--profile", "test", "rm", "-sf", "sonarqube"], no_throw=True)     # once more: it was still stopping
        there = running()
    if there:
        warn(f"SonarQube is still there after its tests: docker rm -f {project_name()}-sonarqube-1 removes it "
             "(its data is kept).")
        return False
    return True


def scan_running(now: float | None = None) -> bool:
    """Another scan holds the lock (and the lock is not one left by a scan that stopped without its clean-up)."""
    now = time.time() if now is None else now
    if not LOCK.is_file():
        return False
    try:
        since = float(LOCK.read_text(encoding="utf-8").split()[0])
    except (ValueError, IndexError, OSError):
        return False
    return now - since < LOCK_HOURS * 3600


def after_tests() -> None:
    """At the end of a test run, however it ended (failed, stopped with Ctrl+C), and at the start of one (a run cut off
    before, by a closed window or a laptop asleep, left SonarQube behind): SonarQube removed unless a scan is running
    now. eax sonar open's pages close too; eax sonar open opens them again (D1011)."""
    if scan_running():
        return
    if running():
        say("SonarQube was left running: removing it (its data and the last scan kept).")
        stop()


def take_lock(now: float | None = None) -> None:
    """One scan at a time (R14.16, 21 Nov 2026: eax test sonar started while the full test's scan ran; its clean-up
    removed SonarQube under the first, which then could not upload). Refuses while another scan holds the lock."""
    now = time.time() if now is None else now
    if LOCK.is_file():
        try:
            since = float(LOCK.read_text(encoding="utf-8").split()[0])
        except (ValueError, IndexError, OSError):
            since = 0.0
        if now - since < LOCK_HOURS * 3600:
            raise Failure("Another SonarQube scan is running (started " + time.strftime("%H:%M", time.localtime(since))
                          + "; the full test runs one too): wait for it to end, then eax test sonar again. If it stopped "
                          f"without ending, delete {LOCK.relative_to(WORK.parent)}.")
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    LOCK.write_text(f"{now} {os.getpid()}\n", encoding="utf-8")


def sonar_logs(lines: int = 40) -> None:
    """SonarQube's last words, in the scan's output (and so in the full test's log): why it did not come up."""
    compose(["--profile", "test", "logs", "--no-color", "--tail", str(lines), "sonarqube"], no_throw=True)


def main(rest: list[str]) -> int:
    """eax test sonar [--keep] [--open] [--reset]."""
    if not docker_ok():
        raise Failure("Docker does not answer (EAX-STACK-003): start Docker Desktop, then eax test sonar again.")
    take_lock()
    try:
        return _scan(rest)
    finally:
        LOCK.unlink(missing_ok=True)


def _scan(rest: list[str]) -> int:
    """The scan itself, while this one holds the lock."""
    heading("SonarQube scan of the whole repository (Release 8)")
    if "--reset" in rest:
        reset()
    say("The newest SonarQube and scanner (the last ones pulled when offline)...")
    if capture(compose_args(["--profile", "test", "pull", "sonarqube", "sonar-scanner"]))[0] != 0:
        warn("Could not pull (offline?): using the images pulled last time.")
    say("The test runner (seconds when it is current)...")
    compose(["--profile", "test", "build", "testrunner"])
    compose(start_args(rest))
    folder = folder_name()
    try:
        say("Waiting for SonarQube (a few minutes the first time)...")
        got = compose(runner(["prepare"]), no_throw=True)
        if got == 3:      # its admin password's copy is gone (a cleanup deleted work/, e.g. clean-restart): afresh
            say("SonarQube's admin password was lost with the work folder (a cleanup): starting SonarQube afresh.")
            reset()
            compose(start_args(rest))
            got = compose(runner(["prepare"]), no_throw=True)
        if got != 0:      # not up (the full tests of 4 and 5 Dec 2026, D1105): the newest SonarQube pulled onto the
            # data of an older one, whose embedded database it cannot upgrade, or a start that broke; its last words
            # shown, then once afresh (SonarQube's own data only: the accepted findings are in the code)
            sonar_logs()
            say("SonarQube did not come up on its data: starting it afresh (its own data only, nothing of EA Explorer)...")
            reset()
            compose(start_args(rest))
            got = compose(runner(["prepare"]), no_throw=True)
        if got != 0:
            sonar_logs()
            raise Failure("SonarQube is not ready, even started afresh: its last words are above (eax logs sonarqube)")
        os.environ["SONAR_TOKEN"] = TOKEN.read_text(encoding="utf-8").strip()
        say("Scanning (several minutes)...")
        if compose(scanner_args(), no_throw=True) != 0:
            raise Failure("The scanner stopped: see its output above")
        code = compose(runner(["report", folder]), no_throw=True)
    finally:
        os.environ.pop("SONAR_TOKEN", None)
        TOKEN.unlink(missing_ok=True)
        if "--keep" not in rest and "--open" not in rest:
            stop()
        if "--open" in rest:
            ok(f"SonarQube is open at {open_address()} (this computer only) until eax down. Sign in as admin; "
               "the password is in work/tests/sonar/admin.")
    if code == 0:
        ok(f"No issue to fix. Report: work/tests/{folder}/report.md")
        return 0
    if code == 1:
        raise Failure(f"SonarQube found issues to fix: work/tests/{folder}/report.md (and issues.json beside it)")
    raise Failure(f"The report could not be made (exit {code}): eax logs sonarqube")
