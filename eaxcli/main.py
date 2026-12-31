"""The eax commands (phase 13.9, D331): help, the dispatch, starting again, the console."""

from __future__ import annotations

import contextlib
import os
import shutil
import sys
import time
from pathlib import Path

from . import help as help_
from . import info, stack
from .core import (
    EAX,
    ENV_FILE,
    ENV_REL,
    ROOT,
    WINDOWS,
    WORK,
    Failure,
    assert_docker,
    attached,
    capture,
    compose,
    compose_args,
    diagnostics,
    docker_ok,
    kind,
    log_path,
    on_screen,
    say,
    setting,
    start_log,
    stop_log,
    version,
)

DOCKER_COMMANDS = {"check", "up", "start-later", "debug", "status", "logs", "down", "backup", "backups", "restore", "restores", "databases", "footprint",
                   "restore-log", "delete-backup", "delete-restore", "app-backup", "restore-model", "restore-app",
                   "model-backup", "project-backup", "restore-project", "check-backup",
                   "stop-backup", "services", "service", "import", "update", "rollback", "test", "standby"}
KEEP = ("tls",)                       # in work/data: the local certificate, kept by cleanup (D107)
KEEP_WORK = ("data", "tools")         # in work: data (its tls kept) and tools (uv and its Python, D331)


def _fill_config() -> None:
    """A newer release's new settings (and their passwords, made here) added before anything starts (R6)."""
    try:
        from . import secrets
        secrets.fill(say_=say)
    except Exception as exc:  # noqa: BLE001 - a start never fails because of it; eax secrets fill says why
        say(f"The config file could not be brought up to date ({exc}): {EAX} secrets fill", "yellow")


def _packs_auto() -> None:
    """Every full start copies what is new or changed in the pack sources first (owner, 11 Nov 2026, D584)."""
    try:
        from . import packs
        packs.auto()
    except Exception as exc:  # noqa: BLE001 - a start never fails because of the packs
        say(f"Industry packs: not copied ({exc}); the packs already in library/industry-packs are used.", "yellow")


def help_text(name: str = "") -> str:
    """The help from eaxcli/help.txt (the one source for every form, D331): the overview, one command, or --all."""
    return help_.render("py", EAX, WINDOWS, name)[0]


def show_help(name: str = "", arg: str = "") -> int:
    """eax help: one command's help, or all."""
    text, code = help_.render("py", EAX, WINDOWS, name, arg)
    print(text)
    return code


def document(options: list[str]) -> None:
    """eax document: every command in full, in the console (a menu, page by page) or as a web page (asks which)."""
    mode = "console" if "--console" in options else "web" if "--web" in options else ""
    if not mode:
        answer = input("Show the commands (1) here in the console or (2) as a web page in your browser? [1/2] ").strip()
        mode = "web" if answer in ("2", "w", "web") else "console"
    if mode == "web":
        import os
        import webbrowser
        out = WORK / "docs" / "eax-commands.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(help_.document_html("py", EAX, WINDOWS).encode("utf-8"))
        say(f"The commands as a web page: {out}")
        if not os.environ.get("EAX_NO_BROWSER"):
            webbrowser.open(out.resolve().as_uri())
        return
    while True:
        say("")
        say(f"EA Explorer commands ({EAX} document)", "cyan")
        print(help_.render("py", EAX, WINDOWS, "--groups")[0])
        try:
            answer = input("Number, s to search, q to quit: ").strip()
        except EOFError:
            return
        if answer in ("q", "Q"):
            return
        if answer in ("s", "S"):
            try:
                word = input("Search for: ").strip()
            except EOFError:
                return
            _paged(help_.render("py", EAX, WINDOWS, "--search", word)[0])
        elif answer.isdigit():
            _paged(help_.render("py", EAX, WINDOWS, "--group", answer)[0])
        elif answer:
            say("Choose a number, s or q.")


def _paged(text: str) -> None:
    rows = max(10, shutil.get_terminal_size((80, 24)).lines - 2)
    for i, line in enumerate(text.splitlines(), 1):
        print(line)
        if i % rows == 0 and sys.stdout.isatty():      # pages only on a terminal (piped or tested: all of it)
            try:
                if input("-- Enter for more, q to stop -- ").strip() == "q":
                    return
            except EOFError:
                return


# ---------------------------------------------------------------- the full test's steps (D823)
def dev_cli_main(args: list[str]) -> int:
    """eax dev check, as the full test's first step (imported only when it runs)."""
    from . import dev_cli
    return dev_cli.main(args)


NARROW = ("--role", "--area", "--journey", "--pages-only")


def narrowed(rest: list[str]) -> bool:
    """A full test told to run only part of the self-test: --suite with anything but all, --role, --area, --journey or
    --pages-only (owner, 25 Nov 2026, 10:41: "full --detailed --suite ui" went on to the backup and restore test). Such a
    run is the dev check and that part of the self-test; the backup and restore test, SonarQube and the DR drill are left
    out, as --suite S says (only that suite)."""
    suites: set[str] = set()
    for i, a in enumerate(rest):
        if a == "--suite" and i + 1 < len(rest):
            suites |= {x.strip().lower() for x in rest[i + 1].split(",") if x.strip()}
        elif a.startswith("--suite="):
            suites |= {x.strip().lower() for x in a.split("=", 1)[1].split(",") if x.strip()}
    return bool(suites - {"all"}) or any(a.split("=", 1)[0] in NARROW for a in rest)


STEP_TIMES: dict[str, tuple[float, float]] = {}   # each step's start and end (owner, 1 Dec 2026, 14:28, D1045)
AGAIN: dict = {"redo": None, "before": None}       # eax test full --failed: the steps to run again, and that full test (D1209)


def full_step(title: str, run) -> tuple[str, bool, str]:
    """One step of the full test: (title, passed, why not); a step that breaks never stops the next one. Its start and
    end are kept in STEP_TIMES for the summary."""
    if AGAIN["redo"] is not None and title not in AGAIN["redo"]:   # --failed: it passed last time (D1209)
        from . import full_again
        say(f"\n=== the full test: {title}: passed last time, not run again")
        return full_again.not_again(title, AGAIN["before"])
    say(f"\n=== the full test: {title}")
    t0 = time.time()
    try:
        code = run()
    except Failure as exc:
        return title, False, str(exc)
    except Exception as exc:  # noqa: BLE001 - said, and the next step runs
        return title, False, f"{type(exc).__name__}: {exc}"
    finally:
        STEP_TIMES[title] = (t0, time.time())
    return title, code in (0, None), "" if code in (0, None) else f"ended with {code}"


KEEP_STOPPED = "EAX_KEEP_STOPPED"     # release_test.KEEP_STOPPED: those tests leave this installation stopped (D1234)


def docker_abilities() -> None:
    """Before a full test, or a clean restart for one, starts (D1296; owner, 27 Dec 2026, 10:55: "Before anything starts
    ensure you have permissions to run the docker commands"): Docker asked whether this user may use it; Failure with
    what to do when not."""
    from . import docker_room
    try:
        docker_room.require(say=say)
    except RuntimeError as exc:
        raise Failure(str(exc)) from exc


def folder_permissions() -> None:
    """Before a full test starts, on Linux (D1354; owner, 30 Dec 2026, 07:59: "add a test that would check all the
    permission it needs to start, if permissions are not there then fail"): the API's folders writable by it, this
    user's by this user (permissions_check); a Failure naming each, with the command that sets it right."""
    from . import permissions_check
    found = permissions_check.check(ROOT, setting, say=say)
    if found:
        raise Failure(f"The full test did not start: {len(found)} place(s) it could not write in (listed above, each "
                      "with the command that sets it right). Nothing was changed.")


def room_once(before: str, make=None, clock=time.time) -> tuple[str, bool, str]:
    """Room made before each of the release, upgrade, release pack and lifecycle tests (D1296; owner, 27 Dec 2026, 10:46:
    "would it make sense to restart docker before every upgrade test, update tests etc?"): every container of this
    installation removed (the data kept) and, on Windows, Docker Desktop restarted, as a step of the full test; run
    before each of those that runs, also with --failed (a test run again needs the memory too)."""
    from . import docker_room
    title = f"room made before the {before}: containers removed, Docker restarted"
    say(f"\n=== the full test: {title}")
    t0 = clock()
    try:
        ok, how = (make or (lambda: docker_room.make_room(say=say)))()
    except Exception as exc:  # noqa: BLE001 - said, and the tests after it still run
        ok, how = False, f"{type(exc).__name__}: {exc}"
    STEP_TIMES[title] = (t0, clock())
    say(("  ok   " if ok else "  FAIL ") + how)
    return title, ok, "" if ok else how


def start_once(run=None, clock=time.time) -> tuple[str, bool, str]:
    """This installation started once after the release, upgrade, release pack and lifecycle tests (D1234), as a step
    of the full test; always run, also with --failed (the summary needs EA Explorer up)."""
    title = "EA Explorer started again"
    say(f"\n=== the full test: {title} (once, after the tests that stop it)")
    t0 = clock()
    code = (run or run_self)(["up", "--wait-all"])
    STEP_TIMES[title] = (t0, clock())
    return title, code == 0, "" if code == 0 else f"eax up --wait-all ended with {code}"


def drill_folders(root: Path = ROOT) -> tuple[Path, Path]:
    """The DR drill's two folders in the full test (R9.10): beside the installation, never inside it, the same every time
    (the drill empties both at its start and keeps only its own leftovers in them)."""
    return root.parent / f"{root.name}-drill-dr", root.parent / f"{root.name}-drill-temp"


def dr_drill(run=None) -> int:
    """The full test's last step (R9.10): the restore drill (dr/eax-drill) on this installation, the smoke test on the
    DR copy, then the DR copy stopped and kept and this installation started again and signed in to (--then-back)."""
    import subprocess

    from . import jenkins as J
    dr, temp = drill_folders()
    say(f"The restore drill: this installation backed up and shut down, a DR copy built in {dr} and restored, the smoke "
        "test on it, then the DR copy stopped (kept) and this installation started again. About 30 to 60 minutes.")
    argv = J.command_line(["eax-drill", "--install", str(ROOT), "--dr", str(dr), "--temp", str(temp),
                           "--smoke-after", "--then-back"])
    return (run or subprocess.run)(argv, cwd=ROOT, check=False).returncode


def full_summary(steps: list[tuple[str, bool, str]], began: float | None = None, keep=None, containers=None,
                 publish=None) -> int:
    """Every step of the full test in one list at the end; 1 when any failed. With began: the summary page too
    (work/tests/full-<time>/index.html, D825), kept in the database by keep(folder) (the api container's). A real run
    (no keep given) also keeps the run's public copy in releases/tests and publishes it (publish_run.publish, D1325); a
    caller that keeps the page itself (a test) gets neither unless it gives publish: no test leaves a report in the
    repository or on the website. Publishing never changes the exit code: a run that passed stays passed."""
    if began is not None:                                 # every test container gone once the steps are done (14:40)
        left = (containers or stack.test_containers)()
        steps = [*steps, ("no test container left running", not left,
                          f"still there: {', '.join(left)} (eax down removes them)" if left else "")]
    say("\nThe full test, step by step:")
    for title, passed, why in steps:
        say(f"  {'ok    ' if passed else 'FAILED'} {title}" + (f": {why}" if why else ""))
    published = (True, "")
    if began is not None:
        try:
            from . import fullreport
            who = os.environ.get("USERNAME") or os.environ.get("USER") or ""
            sonar_since = (sonar_done_before() or (0, "", None))[2]    # its folder made before the test (D1232)
            from . import resource_watch
            used = resource_watch.summary(resource_watch.read(WORK / "tests" / resource_watch.FILE), STEP_TIMES)
            summary = fullreport.gather(WORK / "tests", began, steps, version=version(), by=who, times=STEP_TIMES,
                                        sonar_since=sonar_since, resources=used)
            from . import publish_run
            summary["build"] = publish_run.build(ROOT)          # the build it tested: number, commit, branch (D1325)
            folder = fullreport.write(WORK / "tests", summary)
            try:                                       # the journeys it had: what eax test full --new compares with (D1209)
                from . import full_again
                full_again.keep_journeys(folder, ROOT)
            except Exception as exc:  # noqa: BLE001 - the summary stands without it; --new then asks for a whole run
                say(f"The list of journeys could not be kept: {exc}", "yellow")
            for line in fullreport.console(summary, str(folder / "failures.md")):    # the two tables (D1158)
                say(line)
            say(f"The summary page: {folder / 'index.html'} (System admin > Self-test > Summary)")
            kept = None
            real = keep is None
            try:                                       # the public copy for the website's Releases › Test reports (D1301)
                from . import published_tests
                kept = published_tests.record(summary, ROOT / "releases" / "tests") if real or publish else None
                if kept:
                    say(f"For the website: {kept.relative_to(ROOT).as_posix()} (eax site build puts it on Releases › Test "
                        "reports; commit and push it with the site)")
            except Exception as exc:  # noqa: BLE001 - the summary stands without it; eax site build picks the run up
                say(f"The run could not be kept for the website: {exc}", "yellow")
            try:                                       # every run published, with its build (D1325)
                if real or publish:
                    published = (publish or publish_run.publish)(summary, kept)
            except Exception as exc:  # noqa: BLE001 - the run stands; publish-now.ps1 publishes it later
                published = (False, f"{exc}: run .\\work\\publish-now.ps1 later")
            if real or publish:
                say(f"  {'ok    ' if published[0] else 'FAILED'} publish the results: {published[1]}")
            (keep or (lambda f: stack.interactive(["api", "python", "-m", "eax.testing.cli", "full-save"], [f])))(folder.name)
        except Exception as exc:  # noqa: BLE001 - every step's own report is still there
            say(f"The summary page could not be made or kept: {exc}", "yellow")
    return 0 if all(p for _t, p, _w in steps) else 1


# ---------------------------------------------------------------- starting again (no log: the logs folder goes)
def cleanup(options: list[str]) -> None:
    """eax clean: removes the stack (and its data with --all, asked first)."""
    all_, yes, cert = "--all" in options, "--yes" in options or "-y" in options, "--certificate" in options
    unknown = [o for o in options if o not in ("--all", "--yes", "-y", "--certificate")]
    if unknown:
        raise Failure(f"Unknown option {unknown[0]}")
    say(f"This deletes everything in {WORK}: the config file, all logs, the laptop data folders, and every backup and "
        "restore log (work/backups).", "yellow")
    if all_:
        say("With --all it also deletes the Docker volumes: the databases and documents start empty.", "yellow")
    if not yes and input("Type yes to continue: ").strip() != "yes":
        say("Nothing deleted.")
        return
    if (WORK / "jenkins" / "agent.pid").exists():   # the Jenkins agent holds its log open in work/logs (18 Nov 2026)
        with contextlib.suppress(Exception):  # noqa: BLE001 - never stops the cleanup
            from . import jenkins
            say(jenkins.stop_agent())
    try:                                   # the logs first, where no reset deletes them (R2.30)
        from . import logkeep
        base = logkeep.folder(WORK.parent)
        out = logkeep.backup(base, WORK / "logs", logkeep.kept_backups(base), "before-cleanup")
        say(f"Logs backed up first: {logkeep.kept_backups(base) / out['file']}")
        logkeep.clear(base)                # then cleaned too (R5.6: "Logs get cleaned in clean-run"); the backup stays
        say("The container logs and the web log are deleted (the backup above keeps them).")
        kept = logkeep.keep_tests(base, WORK / "tests", "before-cleanup")    # the last 3 runs' test reports (D1258)
        if kept["folder"]:
            say(f"The test reports kept: {logkeep.kept_backups(base) / kept['folder']}")
    except Exception as exc:  # noqa: BLE001 - a log backup never stops the cleanup
        say(f"The logs could not be backed up first: {exc}", "yellow")
    if ENV_FILE.exists():
        attached(compose_args(["down", "-v", "--remove-orphans"] if all_ else ["down", "--remove-orphans"]))
    elif all_:
        say(f"No {ENV_REL}, so the Docker volumes cannot be found by name; list them with: docker volume ls")
    if WORK.exists():
        for p in WORK.iterdir():
            if p.name in KEEP_WORK and not (cert and p.name == "data"):
                if p.name == "data":
                    for q in p.iterdir():
                        if q.name not in KEEP:
                            _remove(q)
                continue
            _remove(p)
    for b in (WORK / "backups", WORK / "data" / "backups"):
        _remove(b)
    if not WINDOWS and ((WORK / "backups").exists() or (WORK / "data" / "backups").exists()) and docker_ok():
        # the backups are written by containers as root: removed by a container too (as eax.sh does)
        attached(["docker", "run", "--rm", "-v", f"{WORK}:/w", "--entrypoint", "sh",
                  setting("EAX_IMAGE_POSTGRES", "postgres:17-alpine"), "-c", "rm -rf /w/backups /w/data/backups"])
    if (WORK / "backups").exists():
        say("WARNING: work/backups could not be deleted completely (a file is in use?): delete it by hand.", "yellow")
    else:
        say("Every backup and restore log is deleted.")
    kept = "uv and its Python (work/tools)" + ("" if cert else " and the local certificate (work/data/tls)")
    say(f"The work folder is empty apart from {kept}. Run {EAX} init laptop to start again.")


def _remove(p: Path) -> None:
    try:
        if p.is_dir() and not p.is_symlink():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    except OSError:
        pass


def clean(command: str, rest: list[str], wait_all: bool) -> int:
    """clean-run, clean-debug, clean-restart: cleanup --all --yes, init, then up or debug, each a run of its own;
    clean-restart-full-test: clean-restart --wait-all, up to an hour more for the sample data, then test full (D1013)."""
    words = [w for w in rest if not w.startswith("--")]
    kind_ = words[0] if words else "laptop"
    # --certificate or --password passed on to init (R11.2): without either, init keeps the choice made before
    modes = [m for m in ("--certificate", "--password") if m in rest]
    last = ["debug" if command == "clean-debug" else "up", *(["--wait-all"] if wait_all else [])]
    steps = [["cleanup", "--all", "--yes"], ["init", kind_, *modes], last]
    full_test = command == "clean-restart-full-test"
    if full_test:
        steps[-1] = ["up", "--wait-all"]
    if command in ("clean-restart", "clean-restart-full-test"):
        if ENV_FILE.exists():
            steps.insert(0, ["down"])
        else:
            say(f"No {ENV_REL} yet: nothing running to bring down; going straight to clean-run.", "yellow")
    if full_test:                              # first of all: may this user use Docker? (D1296)
        docker_abilities()
    os.environ["EAX_BUILD_PULL"] = "1"         # the last step builds on fresh base images (R3.12, D673)
    watch: list = []
    try:
        return _clean_steps(command, rest, steps, full_test, watch)
    finally:
        for w in watch:
            w.stop()


def _clean_steps(command: str, rest: list[str], steps: list[list[str]], full_test: bool, watch: list) -> int:
    """clean()'s steps, each a run of its own, then (clean-restart-full-test) the wait and test full. The full test's
    memory and CPU are watched from just after the cleanup (which deletes work/) to its summary (D1233)."""
    for step in steps:
        if full_test and step[0] == "init" and not watch:
            from . import resource_watch
            watch.append(resource_watch.Watch(WORK / "tests" / resource_watch.FILE).start(fresh=True))
            os.environ["EAX_WATCH_KEEP"] = "1"     # test full below uses these samples and starts no watch of its own
        if full_test and step[0] == "up":
            before_full_up(rest)
            os.environ["EAX_COVERAGE_FRESH"] = "1"
        say("")
        say(f"=== {EAX} {' '.join(step)}", "cyan")
        code = run_self(step)
        if code != 0:
            say(f"ERROR: {EAX} {' '.join(step)} failed (exit {code}); {command} stopped there.", "red")
            return code
    if full_test:                              # then up to an hour more for the sample data, then test full (D1013)
        say("")
        say(f"=== waiting for the sample data and the rest to load (up to 60 minutes more), then {EAX} test full", "cyan")
        stack.wait_all(60)
        os.environ.pop("EAX_BUILD_PULL", None)
        step = ["test", "full", *[a for a in rest if a.startswith("--") and a not in ("--certificate", "--password")]]
        say("")
        say(f"=== {EAX} {' '.join(step)}", "cyan")
        return run_self(step)
    return 0


BEFORE_FULL_UP = "before-full-up"     # called by .\eax and ./eax.sh only, so not in the help (D1238)
DOCKER_ABILITIES = "docker-abilities"  # called by .\eax and ./eax.sh only, first of all in clean-restart-full-test (D1296)
NO_FULL_TEST = "no-full-test"          # called by .\eax and ./eax.sh only, before the clean commands touch anything (D1357)
SONAR_BEFORE_FILE = "sonar-before"    # the scan's "<exit code> <start> <end>" for .\eax and ./eax.sh to read (D1238)


def before_full_up(rest: list[str], to_file: bool = False) -> None:
    """What clean-restart-full-test does just before up (D1232): code coverage on (by default) or refused with
    --no-coverage, set before the API's first start so test full needs no restart of the API; then the SonarQube scan
    with nothing of EA Explorer running. The Python form keeps the scan's result in its environment for test full; the
    launchers (eax.ps1 and eax.sh), which run the clean restart's steps themselves, call this as `before-full-up` and
    read it from work/sonar-before (to_file), which they delete once read (D1238; owner, 18 Dec 2026, 20:07: "it looks
    like its starting eax and not first running sonar"). First, a test installation left running by a test that did not
    finish is removed: it holds this installation's ports (D1258)."""
    try:
        from . import test_leftovers
        test_leftovers.remove(ROOT, say=say)
    except Exception as exc:  # noqa: BLE001 - never stops the full test: up says what holds the port
        say(f"Test installations left running could not be looked for: {exc}", "yellow")
    if "--no-coverage" in rest:
        stack.coverage_refused(True)
    else:
        stack.coverage_switch(True)
    if not sonar_first(rest):
        return
    scan_before_up()
    if to_file:
        try:
            (WORK / SONAR_BEFORE_FILE).write_text(os.environ.get(SONAR_BEFORE, ""), encoding="utf-8", newline="\n")
        except OSError:
            say("The scan's result could not be kept for test full: it scans again.", "yellow")


def coverage_wanted(rest: list[str], full: bool) -> tuple[bool, bool]:
    """(measured for this test, switched off for it) (D1232): the full test measures unless --no-coverage; another
    self-test measures for this run only with --coverage and otherwise follows the config file, so a scheduled smoke
    test never restarts the API."""
    off = "--no-coverage" in rest
    if full:
        return not off, off
    return "--coverage" in rest and not off, off


def sonar_first(rest: list[str]) -> bool:
    """Whether clean-restart-full-test scans before EA Explorer is started (D1232; owner, 18 Dec 2026, 18:45: "in clean
    restart full test do sonar scan before you bring ea explorer up only if we are doing a full test"): not with
    --no-sonar, nor when only part of the self-test runs, nor with --failed or --new (test full decides those)."""
    return not ("--no-sonar" in rest or "--failed" in rest or "--new" in rest or narrowed(rest))


SONAR_BEFORE = "EAX_SONAR_BEFORE"      # the scan made before up: "<exit code> <start> <end>", read by test full (D1232)


def scan_before_up(run=None, clock=time.time) -> int:
    """The SonarQube scan with nothing of EA Explorer running (D1232): it reads only the source, so its memory (SonarQube,
    its search engine and the scanner, 2 to 3 GB) is never added to the running installation's. A failed scan does not
    stop the clean restart: test full reports it as its SonarQube step and does not scan again."""
    say("")
    say(f"=== {EAX} test sonar (before EA Explorer starts, so it never runs beside it)", "cyan")
    t0 = clock()
    code = (run or run_self)(["test", "sonar"])
    os.environ[SONAR_BEFORE] = f"{code} {t0} {clock()}"
    if code != 0:
        say(f"The SonarQube scan ended with {code}: the clean restart goes on, and test full reports it.", "yellow")
    return code


def sonar_done_before() -> tuple[bool, str, float, float] | None:
    """The scan clean-restart-full-test made before up (D1232), as (passed, why not, start, end); None when there was none."""
    got = (os.environ.get(SONAR_BEFORE) or "").split()
    if len(got) != 3:
        return None
    try:
        code, t0, t1 = int(got[0]), float(got[1]), float(got[2])
    except ValueError:
        return None
    return code == 0, "" if code == 0 else f"ended with {code} (scanned before EA Explorer started)", t0, t1


def restart(wait_all: bool) -> int:
    """restart: down, then up, each a run of its own (its own log). The data is kept."""
    for step in (["down"], ["up", *(["--wait-all"] if wait_all else [])]):
        say("")
        say(f"=== {EAX} {' '.join(step)}", "cyan")
        code = run_self(step)
        if code != 0:
            say(f"ERROR: {EAX} {' '.join(step)} failed (exit {code}); restart stopped there.", "red")
            return code
        if step == ["down"]:   # nothing runs now: a maintenance page or a paused background left behind is stale (18 Nov 2026)
            for f in (WORK / "proxy" / "maintenance", WORK / "quiet.json"):
                if f.exists():
                    f.unlink()
                    say(f"Removed what was left: {f.relative_to(ROOT)} (the maintenance page and the paused background).", "yellow")
    return 0


def run_self(args: list[str]) -> int:
    """This program again, as its own run (its own log), like typing the command."""
    import subprocess
    return subprocess.run([sys.executable, str(ROOT / "eaxpy.py"), *args], cwd=ROOT, check=False).returncode


# ---------------------------------------------------------------- the console (phase 13.5, D330)
def console(options: list[str]) -> None:
    """A numbered menu for getting a system that is down back up. It runs in the operations helper; what needs this
    machine (start, stop, diagnostics, any eax command) it hands back here by its exit code. No sign-in on the machine.
    With --server: another installation, through its API."""
    if "--server" in options:
        assert_docker()
        attached(compose_args(["run", "--rm", "--no-deps", "api", "python", "-m", "eax.console_cli", "remote", *options]))
        return
    stopped = False                   # after Stop everything, nothing is started again until asked
    while True:
        ok = docker_ok()
        code = 99
        if ok and ENV_FILE.exists() and not stopped:
            # built first: an ops image from before the console has no console.py (seconds when nothing changed)
            print("Starting the console (the operations helper; the first time it is built, a minute)...", flush=True)
            if capture(compose_args(["up", "-d", "--build", "--no-deps", "ops"]))[0] == 0:
                code = attached(compose_args(["exec", "ops", "python3", "/app/console.py", "--version", version()]))
                if code not in (0, 20, 21, 23, 25):      # it failed: the basic menu, not the same failure again
                    say(f"The console stopped with an error (exit {code}); the basic menu follows. Its log: work/logs/console-*.log", "yellow")
                    code = 99
        if code == 99:                # the helper could not start: only what this machine can do
            say("")
            say(f"EA Explorer console (basic: {'everything is stopped' if stopped else 'the operations helper is not running'})", "cyan")
            if not ok:
                say("Docker is not running: start it, wait for 'Engine running', then choose 1.", "yellow")
            elif not ENV_FILE.exists():
                say(f"Not set up yet: there is no {ENV_REL}. Run {EAX} init laptop first.", "yellow")
            print("  1  Start everything\n  2  Save a diagnostics file for support\n  c  Command prompt (every eax command)\n  q  Quit")
            try:
                a = input("Choose: ").strip().lower()
            except EOFError:
                a = "q"
            code = {"1": 20, "2": 23, "c": 25, "q": 0}.get(a, 98)
        if code == 0:
            return
        if code == 20:
            stopped = False
            run_self(["up"])
        elif code == 21:
            run_self(["down"])
            stopped = True
        elif code == 23:
            run_self(["diag"])
        elif code == 25:
            print("Type an eax command (for example: logs api, services, backups). Empty or back: the menu.")
            while True:
                try:
                    line = input("eax> ").strip()
                except EOFError:
                    break
                if line in ("", "back", "b", "menu"):
                    break
                words = line.split()
                if words[0] == "console":
                    print("You are in the console already.")
                    continue
                run_self(words)


# ---------------------------------------------------------------- init, check, the dispatch
AUTH_MODES = {"certificate": "Certificates: EA Explorer's own, renewed by themselves; no internal passwords (R6-C1)",
              "password": "Passwords: as before, rotated by themselves every 90 days (R6-R1)"}


def auth_mode(rest: list[str], kind_: str, ask=input, tty: bool | None = None) -> tuple[str, str]:
    """How the services sign in to each other (R6-C1, D743): --certificate or --password; with neither, the choice made
    the last time on this machine (persist/, so a clean restart does not ask again), else asked when a person is at the
    keyboard, else password on a laptop and certificate on a server. Returns (mode, how it was decided)."""
    import sys

    from . import persist as P
    if "--certificate" in rest and "--password" in rest:
        raise Failure("--certificate or --password, not both.")
    if kind_ in ("lite", "lab"):            # EA Explorer Lite, and the Lab: passwords only (D1078, D1171)
        if "--certificate" in rest:
            raise Failure("EA Explorer Lite and the Lab use passwords only: leave out --certificate.")
        return "password", "Lite uses passwords only"
    if "--certificate" in rest or "--password" in rest:
        return ("certificate" if "--certificate" in rest else "password"), "given"
    kept = P.read_json(P.folder() / "auth.json", {})[0].get("mode")
    if kept in AUTH_MODES:
        return kept, "as chosen before"
    if tty if tty is not None else sys.stdin.isatty():
        say("How should EA Explorer's services sign in to each other?")
        for i, v in enumerate(AUTH_MODES.values(), 1):
            say(f"  {i}  {v}")
        default = "2" if kind_ == "laptop" else "1"
        try:
            got = (ask(f"Choose 1 or 2 [{default}]: ").strip() or default)
        except EOFError:
            # no one there after all: on Windows an empty input (NUL) passes as a keyboard; the release pack test's
            # install stopped here ("EOFError: EOF when reading a line", the full test of 27 Dec 2026; D1320)
            return ("password" if kind_ == "laptop" else "certificate"), "the default"
        return ("certificate" if got in ("1", "certificate") else "password"), "asked"
    return ("password" if kind_ == "laptop" else "certificate"), "the default"


def init(rest: list[str]) -> None:
    """eax init [laptop|server|lite|lab] [--certificate|--password] [--hostname NAME]: the config file from the laptop,
    server, Lite or Lab template. A server, Lite and the Lab get strong random passwords made here (R6-C1, D1078,
    D1171); a laptop keeps the template's (laptop users carry on as before). Lite is one person on their own desktop, the
    Lab Lite in a codespace (Release 19): localhost only, no name or base folder asked, passwords only."""
    import re

    from . import persist as P
    from .secrets import generate
    words = [w for w in rest if not w.startswith("--")]
    kind_ = words[0] if words else "laptop"
    template = ROOT / "deploy" / "templates" / f"eaexplorer.{kind_}.env"
    if ENV_FILE.exists():
        raise Failure(f"{ENV_REL} already exists; not overwriting. Use {EAX} cleanup to start again.")
    if not template.exists():
        raise Failure(f"Unknown deployment kind: {kind_}")
    mode, how = auth_mode(rest, kind_)
    for d in ("logs", "backups", "proxy", "data/imports", "data/exports", "data/tls"):
        (WORK / d).mkdir(parents=True, exist_ok=True)
    # UTF-8 without BOM and LF endings (Docker Compose reads it cleanly)
    text = "\n".join(template.read_text(encoding="utf-8").splitlines()) + "\n"
    made = 0
    if kind_ != "laptop":                   # every change-me password made here, strong and random (R6-C1)
        keys = [m.group(1) for m in re.finditer(r"^([A-Z0-9_]+)=change-me", text, re.MULTILINE)]
        values = generate(keys)
        text = re.sub(r"^([A-Z0-9_]+)=change-me.*$", lambda m: f"{m.group(1)}={values.get(m.group(1), m.group(0))}", text,
                      flags=re.MULTILINE)
        made = len(values)
    # the name people open it at (D765): --hostname, else asked on a server when someone is at the keyboard
    from . import hostname as H
    given = rest[rest.index("--hostname") + 1] if "--hostname" in rest and rest.index("--hostname") + 1 < len(rest) else ""
    if not given and kind_ not in ("laptop", "lite", "lab") and sys.stdin.isatty() and not os.environ.get("EAX_NONINTERACTIVE"):
        given = input("The name people will open EA Explorer at (e.g. ea.example.org; Enter to set it later with eax hostname set): ").strip()
    if given:
        text = re.sub(r"^EAX_HOSTNAME=.*$", f"EAX_HOSTNAME={H.valid(given)}", text, flags=re.MULTILINE)
    if re.search(r"^EAX_AUTH_MODE=", text, re.MULTILINE):
        text = re.sub(r"^EAX_AUTH_MODE=.*$", f"EAX_AUTH_MODE={mode}", text, flags=re.MULTILINE)
    else:
        text = text.rstrip("\n") + f"\n\n# How the services sign in to each other (R6-C1)\nEAX_AUTH_MODE={mode}\n"
    ENV_FILE.write_text(text, encoding="utf-8", newline="\n")
    try:
        ENV_FILE.chmod(0o600)
    except OSError:
        pass
    with contextlib.suppress(Exception):  # noqa: BLE001 - remembering the choice is a convenience
        P.write_json(P.folder() / "auth.json", {"mode": mode})
    say(f"Created {ENV_REL} ({kind_}) from deploy/templates/eaexplorer.{kind_}.env; the services sign in with "
        f"{'certificates' if mode == 'certificate' else 'passwords'} ({how}; {EAX} init --certificate or --password to choose).")
    if kind_ == "lite":
        say(f"{made} passwords and keys were made, strong and random, and are never shown: EA Explorer Lite asks for no "
            f"sign-in. Start it with {EAX} up, then open https://localhost/.")
    elif kind_ == "lab":
        say(f"{made} passwords and keys were made, strong and random, and are never shown: the Lab asks for no sign-in. "
            f"Start it with {EAX} up; in a codespace lab/start.sh does both and opens it.")
    elif kind_ != "laptop":
        say(f"{made} passwords and keys were made, strong and random; {EAX} secrets shows them by name, never their values.")
        _ask_base_folder()
    else:
        info.show_logins()


BASE_ASK = ("Base folder for all the data (databases, documents, logs, backups, imports, exports, certificates, "
            "reports); mount what you want onto its folders later")


def _ask_base_folder() -> None:
    """A server or platform keeps all its data under one base folder (R5.4, D687; it replaced the backups folder's
    question, R2.44): asked here, kept as EAX_DATA_ROOT (the template's /srv/eax when nothing is typed)."""
    import re
    import sys
    text_ = ENV_FILE.read_text(encoding="utf-8")
    m = re.search(r"(?m)^EAX_DATA_ROOT=(.*)$", text_)
    default = m.group(1).strip() if m else "/srv/eax"
    folder = input(f"{BASE_ASK} [{default}]: ").strip() if sys.stdin.isatty() else ""
    folder = folder or default
    if m:
        text_ = text_[:m.start()] + f"EAX_DATA_ROOT={folder}" + text_[m.end():]
    else:
        text_ = text_.rstrip("\n") + f"\nEAX_DATA_ROOT={folder}\n"
    ENV_FILE.write_text(text_, encoding="utf-8", newline="\n")
    say(f"All the data goes under {folder} (EAX_DATA_ROOT), a folder for each kind, made at the first {EAX} up; "
        f"{EAX} folders shows them.")


def check() -> None:
    """eax check: Docker and Docker Compose are there."""
    if attached(["docker", "version", "--format", "Docker {{.Server.Version}}"]) != 0:
        raise Failure("Docker is not running.")
    attached(["docker", "compose", "version"])
    if not ENV_FILE.exists():
        raise Failure(f"No {ENV_REL} yet: run {EAX} init")
    say(f"Config: {ENV_REL} ({kind()})")
    compose(["config", "--quiet"])
    say("Compose configuration is valid.")


def need_backups() -> None:
    """Stops when backups are switched off."""
    if not stack.service_on("backups"):
        raise Failure(f"Backups are switched off: {EAX} service backups on")


def dispatch(command: str, rest: list[str], wait_all: bool) -> int | None:
    """Runs one eax command; its exit code when it gives one (None: 0, unless it raised a Failure)."""
    ops = ["ops", "python3", "/app/ops.py"]
    api = ["api", "python", "-m", "eax.backups_cli"]
    from . import commands as cmds
    why = cmds.lab_refusal([command, *rest]) if cmds.lab_on() else None
    if why:                                      # the Lab (Release 19, D1171): what it does not run, refused here too
        raise Failure(why)
    if command in DOCKER_COMMANDS:
        assert_docker()
    if command == "init":
        init(rest)
    elif command == "check":
        check()
    elif command == "up":
        if not rest:                               # the industry packs first (D584); never fatal
            _fill_config()
            _packs_auto()
        page = stack.upgrade_page(not rest)        # an upgrade (D230): the maintenance page while it rebuilds
        try:
            stack.up(rest, wait_all)
        finally:
            if page:
                _remove(WORK / "proxy" / "maintenance")
        if rest:
            info.show_part_urls(rest)
        else:
            info.show_urls()
            info.show_logins()
    elif command == "start-later":
        stack.later()
    elif command == "debug":
        if not rest:
            _fill_config()
            _packs_auto()
        code = stack.up(rest, wait_all, no_throw=True)
        if code != 0:
            say(f"docker compose up failed (exit {code}); recording what is running anyway.", "red")
        diagnostics()
        if rest:
            info.show_part_urls(rest)
        else:
            info.show_urls()
            info.show_logins()
        info.watch_containers(rest)
    elif command == "diag":
        diagnostics()
    elif command == "status" and rest[:1] == ["problems"]:    # the problems only, with their codes (R7.9, D787)
        from . import problems
        problems.show(set(stack.off_containers()))
    elif command == "status":
        from . import core as _core
        _core.heading(f"EA Explorer {_core.release()}, build {_core.build_id()}")
        _core.say_status_lines(_core.compose_out(["ps", "-a"]))    # each container in its state's colour (R2.10)
        stack.show_filesystems()
        from . import problems  # every problem with its code and what to do (R7.9)
        problems.show(set(stack.off_containers()))
    elif command == "logs" and rest[:1] in (["backup"], ["clean"]):   # back up and clean the logs (R2.30)
        from . import logs_cli
        return logs_cli.main(rest)
    elif command == "logs":
        attached(compose_args(["logs", "-f", "--tail=100", *rest]))
    elif command == "down":
        compose(["down"])
        stack.remove_extras()        # the test, scan and platform containers too (owner, 19 Nov 2026, 05:45)
    elif command == "backup" and rest[:1] == ["nightly"] and stack.test_running():
        # the scheduled backup waits while a test runs (D1014): it would stop and start what the test uses
        say(f"{stack.test_running()} is running: tonight's scheduled backup is left out (the next one runs at its "
            f"time; {EAX} backup takes one now).", "yellow")
        return 0
    elif command == "backup":
        need_backups()
        stack.backup_helpers()
        stack.interactive([*ops, "backup"], rest)
    elif command == "backups":
        stack.backup_helpers()
        stack.interactive([*ops, "list"], rest)
    elif command == "footprint" and rest[:1] == ["--history"]:     # the resource history (R3.5-M8), kept by the API
        stack.interactive(["api", "python", "-m", "eax.resources", "history"], rest[1:])
    elif command == "footprint":        # how much each container takes (R2.22): kept in work/footprint
        stack.interactive([*ops, "footprint"], rest)
    elif command == "stop-backup":
        stack.backup_helpers()
        stack.interactive([*ops, "stop-backup"], [])
    elif command == "restore-app":
        stack.interactive([*api, "restore-all"], rest)
    elif command == "maintenance":
        stack.maintenance(rest[0] if rest else "", rest[1:])
    elif command == "restore":
        need_backups()
        stack.backup_helpers()
        stack.interactive([*ops, "restore"], [*rest, "--version", version()])
    elif command == "restores":
        stack.backup_helpers()
        stack.interactive([*ops, "restores"], [])
    elif command == "databases":       # where each database lives and whether it answers (R2.50)
        stack.interactive(["api", "python", "-m", "eax.databases"], rest)
    elif command in ("restore-log", "delete-backup", "delete-restore"):
        stack.backup_helpers()
        stack.interactive([*ops, command], rest)
    elif command == "app-backup":
        stack.interactive([*api, "backup"], rest)
    elif command == "import":           # deliveries dropped in the import folder (phase 34, D466)
        stack.interactive(["api", "python", "-m", "eax.deliveries_cli"], rest)
    elif command in ("update", "rollback"):   # updating to a new release from git (phase 36, D417)
        stack.backup_helpers()
        stack.interactive([*ops, command], rest)
        # Windows: the update the helper prepared (work/updates/host-run.json) runs here, as eax.ps1 does after its
        # own eax update (D1197). eax upgrade and Jenkins come through here, not eax.ps1, so it never ran: the full
        # test of 27 Dec 2026 found 19.5.0 -> 19.6.0 "ok in 0 minutes" and still 19.5.0 (D1321)
        from . import hostupdate
        code = hostupdate.pending(ROOT)
        if code:
            raise Failure(f"The update ended with exit {code}: eax update --status says where it stopped.")
    elif command == "restore-model":
        stack.interactive([*api, "restore"], rest)
    elif command in ("model-backup", "project-backup", "restore-project"):   # one model or project (D970)
        stack.interactive([*api, command], rest)
    elif command == "check-backup":     # every backup file read and checked (D968)
        stack.interactive([*api, "check"], rest)
    elif command == "test" and "full" in rest and "--detach" in rest:   # in the background (D1200)
        from . import detach
        return detach.start(rest)
    elif command == "test" and rest[:1] == ["status"]:   # how far a detached full test has got (D1200)
        from . import detach
        return detach.status()
    elif command == "test" and "--build" in rest:   # only build the test runner image (D570; the Self-test page's button)
        say("Building the test runner (about 1.5 GB, 5 to 15 minutes the first time): base image, Python packages, "
            "Chromium, scanners.")
        compose(["--profile", "test", "build", "testrunner"])
        say("The test runner is built.")
    elif command == "test" and rest[:1] == ["jenkins"]:   # every Jenkins pipeline probed, nothing run (R9.13, D854)
        from . import jenkins_test
        return jenkins_test.run(rest[1:])
    elif command == "test" and rest[:1] == ["commands"]:  # each safe eax command run and checked (R9.14, D854)
        from . import command_tests
        return command_tests.run(rest[1:])
    elif command == "test" and rest[:1] == ["sonar"]:   # the SonarQube scan of the whole repository (Release 8, D792)
        from . import sonar
        sonar.main(rest[1:])
    elif command == "test" and rest[:1] == ["clean"]:   # delete every test run's data, for good (R2.0.1, D593)
        stack.interactive(["api", "python", "-m", "eax.testing.cli", "clean", "all"], rest[1:])
    elif command == "test" and rest[:1] == ["delete"]:  # delete test results for good (R2.43)
        stack.interactive(["api", "python", "-m", "eax.testing.cli", "delete"], rest[1:])
    elif command == "test" and rest[:1] in (["prune"], ["summary"]):   # only the detailed files; the summaries (D825)
        stack.interactive(["api", "python", "-m", "eax.testing.cli", rest[0]], rest[1:])
    elif command == "test" and rest[:1] == ["api"]:     # the API test harness: one call (R3.16)
        stack.interactive(["api", "python", "-m", "eax.testing.cli", "api"], rest[1:])
    elif command == "test" and rest[:1] == ["watch"] and "--browser" in rest:   # the live view in a browser (R5.20)
        import webbrowser
        run = next((a for a in rest[1:] if a.isdigit()), "")
        port = setting("EAX_HTTPS_PORT", "443")
        url = f"https://{setting('EAX_HOSTNAME', 'localhost')}{'' if port == '443' else ':' + port}/#/admin/self-test/watch" \
            + (f"/{run}" if run else "")
        say(f"The live view of the {'run ' + run if run else 'run going on'}: {url}")
        if not os.environ.get("EAX_NO_BROWSER"):
            webbrowser.open(url)
    elif command == "test" and rest[:1] in (["watch"], ["stop"]):   # follow a run live, or stop it (R3.2)
        stack.interactive(["api", "python", "-m", "eax.testing.cli", rest[0]], rest[1:])
    elif command == "dr-pack":          # a DR pack in one command, with its checksums and fingerprint (R5.6-B2)
        from . import drpack
        return drpack.main(rest)
    elif command == "drill":            # the steps of the automated restore drill, run from outside (R5.6-B2)
        from . import drill
        if rest[:1] == ["restore"]:     # the others never start anything: "running" must see a stopped installation
            stack.backup_helpers()
        return drill.main(rest)
    elif command == "upgrade":          # one release up: the DR check, the upgrade, the final check (Release 22, D982)
        from . import upgrade
        return upgrade.main(rest)
    elif command == "update-here":      # Windows: the update run on this computer, in this window (D1197)
        from . import hostupdate
        return hostupdate.main(rest)
    elif command == "release-pack":     # a release whole in one folder, to install or upgrade with no internet (D1196)
        from . import releasepack
        return releasepack.main(rest)
    elif command == "test" and rest[:1] == ["upgrade"]:   # the release before upgraded to this candidate and back (R22.12)
        from . import upgrade_test
        return upgrade_test.main(rest[1:])
    elif command == "test" and rest[:1] == ["release-pack"]:   # release packs made, installed and upgraded from (D1196)
        from . import releasepack_test
        return releasepack_test.main(rest[1:])
    elif command == "test" and rest[:1] == ["lifecycle"]:   # backups, restores, DR and upgrades end to end (D1198)
        from . import lifecycle_test
        return lifecycle_test.main(rest[1:])
    elif command == "test" and rest[:1] == ["release"]:   # the release as people get it, like the DR drill (D980)
        from . import release_test
        return release_test.main(rest[1:])
    elif command == "test" and rest[:1] == ["ocr"]:   # the OCR suite, on its own, never in the full test (D1044)
        from . import ocr_test
        return ocr_test.main(rest[1:])
    elif command == "test" and rest[:1] == ["backup-cases"]:   # the backup and restore use cases from the command line (D971)
        from . import backup_cases
        return backup_cases.main(rest[1:])
    elif command == "test" and rest[:1] in (["backup-restore"], ["restore"]):   # the backup and restore test (R5.6-B1)
        from . import backup_restore
        stack.backup_helpers()
        return backup_restore.main(rest[1:])
    elif command == "test":             # the self-test (phase 36.1, D367, D529): results read in the api container, a
        read = [a for a in rest if a in ("--status", "--last", "--report", "--fixtures", "--clean")]   # run through ops
        if read:
            stack.interactive(["api", "python", "-m", "eax.testing.cli", read[0].removeprefix("--")],
                              [a for a in rest if a != read[0]])
        else:
            # the full test ends with the backup and restore test, which asks nothing (owner, 16 Nov 2026, 16:54: "backup
            # and restore test should not ask me anything"); it runs from eax itself, one command after another
            from . import backup_restore
            last = "full" in rest and "--ci" not in rest
            from . import demo_scripts
            demo_scripts.stage(ROOT, WORK)            # the demos suite's scripts, from the videos folder (D1286)
            # code coverage only when asked for (D1231; owner, 18 Dec 2026, 18:23: "Have full test and code coverage as
            # an option so that we enable it when needed"): the API measures for this test, the dev check measures its
            # unit tests; without --coverage neither does (lighter and quicker)
            # on by default again (D1232; owner, 18 Dec 2026, 18:45: "keep code coverage on by default, we will switch it
            # off with switch please"): --no-coverage leaves it out. Other self-tests (a scheduled smoke test on a server)
            # follow the config file and measure for one run only with --coverage, as before, so nothing restarts the API
            # unasked
            coverage, switched_off = coverage_wanted(rest, last)
            rest = [a for a in rest if a != "--coverage" and a != "--no-coverage"]
            fresh = os.environ.get("EAX_COVERAGE_FRESH") != "1"
            if not switched_off:
                stack.coverage_refused(False)         # one left by a test that was cut off: not this test's
            if coverage:
                stack.coverage_for_this_run(restart=fresh)
            else:
                stack.coverage_switch(False)          # one left by a test that was cut off: not this test's
                if switched_off:
                    stack.coverage_off_for_this_run(restart=fresh)
            # the full test from the command line does everything but the benchmark (owner, 21 Nov 2026, 13:06: "can dev
            # check be part pf full test along with sonar this way one full test will do everything excpt performance
            # ttest. Its ok if we can only do this from command line"; D823): the dev check first (its unit tests'
            # coverage joins the run's own, D807), the self-test with the attack test, SonarQube, the site mirror, every
            # safe eax command; then the backup and restore test and cases, the DR drill (R9.10), the release and upgrade
            # tests (D1041); --no-dev-check, --no-sonar, --no-mirror, --no-commands, --no-dr, --no-release, --no-upgrade
            steps: list[tuple[str, bool, str]] = []
            began = time.time()                       # each step's files made since then go on the summary page (D825)
            if last:                                  # SonarQube left behind by a run cut off before: removed (D1011)
                import atexit

                stack.another_full_test("The full test")   # first of all: no other full test running here (D1357)
                docker_abilities()                     # first of all: may this user use Docker? (D1296)
                folder_permissions()                   # and may everything write where it must? (D1354)

                from . import sonar as _sonar
                _sonar.after_tests()
                atexit.register(_sonar.after_tests)    # and at the end however it ends: a failure, Ctrl+C
                stack.mark_full_test(True)             # a scheduled backup waits until it has finished (D1014)
                atexit.register(stack.mark_full_test, False)
                # virus scanning off until its own test needs it, and on again at the end when it was on (D1279)
                if stack.antivirus_off_for_full_test():
                    atexit.register(stack.antivirus_back_after_full_test)
                if os.environ.get("EAX_WATCH_KEEP") != "1":    # memory and CPU through the run (D1233)
                    from . import resource_watch
                    atexit.register(resource_watch.Watch(WORK / "tests" / resource_watch.FILE).start(fresh=True).stop)
            no_sonar, no_dr, no_release = "--no-sonar" in rest, "--no-dr" in rest, "--no-release" in rest
            # only what failed, or only what is new, since the last full test (D1209)
            from . import full_again
            again = "--failed" if "--failed" in rest else "--new" if "--new" in rest else ""
            # both (D1345; owner, 29 Dec 2026, 08:02: "I will need one command to run all that failed and new stuff"): the
            # steps that failed again, the dev check (every unit test, the new ones with them), and in the self-test its
            # failed checks with the API scenarios and journeys the last one never had
            also_new = again == "--failed" and "--new" in rest
            rest = [a for a in rest if a not in full_again.FLAGS]
            before = full_again.last_full(WORK / "tests") if last and again else None
            self_from = ""
            if last and again and before is None:     # after a clean restart: from the kept test reports (D1352)
                from . import logkeep
                kept = full_again.kept_full(logkeep.kept_backups(logkeep.folder(ROOT)))
                if kept:
                    self_from = full_again.bring_back(kept, WORK / "tests")
                    before = full_again.last_full(WORK / "tests")
                    say(f"The last full test, {kept['_folder'].name}, brought back from the test reports the cleanup "
                        f"kept ({kept['_folder'].parent.name})" + (f", its self-test run {self_from} with it." if self_from
                                                                    else "; its self-test run's report is not there."))
            if last and again and before is None:
                raise Failure(f"No full test to go on from in {WORK / 'tests'}: run {EAX} test full once, then {again}.")
            redo = full_again.failed_steps(before) if again == "--failed" else None
            if again == "--new":
                try:
                    fresh = full_again.new_journeys(before, ROOT)
                except ValueError as exc:
                    raise Failure(str(exc)) from exc
                say(f"Only what is new since {before['_folder'].name}: the dev check, then "
                    + (f"{len(fresh)} new journey(s): {', '.join(fresh)}." if fresh else "no new journey (the self-test is left out)."))
                rest += full_again.self_test_args(fresh)
            if redo is not None and also_new:
                redo |= {"dev check", "self-test"}
                say(f"What failed in {before['_folder'].name} (" + (", ".join(sorted(redo - {'dev check'})) or "nothing failed")
                    + "), the dev check, and the self-test's API scenarios and journeys that are new since it.")
            elif redo is not None:
                say(f"Only what failed in {before['_folder'].name}: " + (", ".join(sorted(redo)) or "nothing failed") + ".")
            AGAIN["redo"], AGAIN["before"] = redo, before   # full_step: with --failed, a step that passed is not run again
            part = last and narrowed(rest)   # only part of the self-test: no backup and restore, Sonar or DR
            part = part or (last and again == "--new")   # --new: only the new journeys (D1209)
            if part:
                say("Only part of the self-test was asked for (--suite, --role, --area, --journey or --pages-only): "
                    "the dev check and that part run; the backup and restore test, SonarQube and the DR drill are left out.")
            if last:                                  # what would slow it down, said first (R14.27, R14.33)
                from . import preflight
                preflight.check()
            if last and "--no-dev-check" not in rest:
                steps.append(full_step("dev check", lambda: dev_cli_main(["check", *([] if coverage else ["--no-coverage"])])))
            if last and not part:                     # EA Explorer at its real name from this computer (D1315)
                from . import name_check
                steps.append(full_step("name check", name_check.run))
            no_upgrade = "--no-upgrade" in rest       # the upgrade test (R22.12, D982); left out inside a DR copy
            no_commands = "--no-commands" in rest     # every safe eax command (R9.14), last (D992); its pipelines are tested on their own
            no_mirror = "--no-mirror" in rest         # the site mirror both ways with the simulator (owner, 29 Nov 2026, 11:52)
            no_ocr = "--no-ocr" in rest               # the OCR suite (owner, 1 Dec 2026, 20:00: "add ocr to full test", D1057)
            no_packs = "--no-release-pack" in rest    # release packs made, installed and upgraded from (D1196)
            no_lifecycle = "--no-lifecycle" in rest   # backups, restores, DR and upgrades end to end (D1198)
            rest = [a for a in rest if a not in ("--no-dev-check", "--no-sonar", "--no-dr", "--no-release", "--no-upgrade",
                                                 "--no-commands", "--no-mirror", "--no-ocr", "--no-release-pack",
                                                 "--no-lifecycle")]
            # a self-test already running (one a schedule started, run 7: the 08:00 smoke test): waited for, never
            # run beside it; building the runner again would end it, and two runs share the test data (D1016)
            stack.wait_for_self_test(say)
            # always prepare the runner first (D584): seconds when it is current, rebuilt when the code or version changed
            say("Preparing the test runner... (the first time about 5 to 15 minutes; seconds when it is current)")
            if stack.published_images_wanted():       # an installation from the deploy repository: pulled (D973)
                stack.testrunner_ready()
            else:
                stack.compose(["--profile", "test", "build", "testrunner"])
            stack.backup_helpers()
            failed = None
            t_self = time.time()
            self_args = [*rest, "--version", version()]
            if redo is not None:                    # --failed: the self-test's failed checks only (eax test failed)
                self_args = ["failed", *(["--new"] if also_new else []), *(["--from", self_from] if self_from else []),
                             "--version", version()]
            skip_self = (redo is not None and "self-test" not in redo) or (again == "--new" and "--journey" not in rest)
            try:
                if not skip_self:
                    stack.interactive([*ops, "test"], self_args)
            except Failure as exc:
                failed = exc
            STEP_TIMES["self-test"] = (t_self, time.time())
            if last:
                steps.append(full_again.not_again("self-test", before) if redo is not None and skip_self
                             else ("self-test", True, "no new journey: not run (--new)") if skip_self
                             else ("self-test", failed is None, str(failed or "")))
                # first what tests the site as it runs, then what stops, copies or installs it (owner, 1 Dec 2026, 13:31:
                # "the tests on the site are done first including mirroring and stuff and we do the backup restore,
                # deployment new site etc later", D1041)
                before_up = sonar_done_before()   # clean-restart-full-test scanned before up (D1232): not again
                if before_up is not None and not no_sonar and not part:
                    STEP_TIMES["SonarQube scan"] = before_up[2:]
                    steps.append(("SonarQube scan", before_up[0], before_up[1]))
                elif not no_sonar and not part:
                    from . import sonar as sonar_
                    steps.append(full_step("SonarQube scan", lambda: sonar_.main([])))
                if not no_mirror and not part:    # the site pairing both ways against the simulator, nothing committed
                    from . import sync_sim
                    steps.append(full_step("site mirror test", lambda: sync_sim.main(["site-mirror"])))
                if not no_commands and not part:  # every safe eax command run for real (R9.14; owner, 29 Nov 2026, D992)
                    from . import command_tests
                    steps.append(full_step("every safe eax command", lambda: command_tests.run([])))
                if not no_ocr and not part:       # the OCR suite on the site as it runs, nothing switched (D1044, D1057)
                    from . import ocr_test
                    steps.append(full_step("OCR test", lambda: ocr_test.main([])))
                # the lifecycle test runs the backup cases (L7) and the DR drill (L8) on an installation made as a site
                # makes it: here they run once, there (D1234; owner, 18 Dec 2026, 19:07: "Fix 1 and 2"); without the
                # lifecycle test (--no-lifecycle) they run on this installation as before
                in_lifecycle = not no_lifecycle and not part and (AGAIN["redo"] is None or "lifecycle test" in AGAIN["redo"])
                if not part:
                    steps.append(full_step("backup and restore test", lambda: backup_restore.main([])))
                    # then every model, project and scheduled backup case (D971)
                    if in_lifecycle:
                        say("\n=== the full test: backup and restore cases: in the lifecycle test (L7), not twice")
                    else:
                        from . import backup_cases
                        steps.append(full_step("backup and restore cases", lambda: backup_cases.main([])))
                if not no_dr and not part:
                    if in_lifecycle:
                        say("\n=== the full test: DR drill: in the lifecycle test (L8), not twice")
                    else:
                        steps.append(full_step("DR drill", dr_drill))
                # the release, upgrade, release pack and lifecycle tests each stop this installation for the ports: it
                # stays stopped between them and is started once after the last (D1234), not after each
                stopped_tests = not part and not (no_release and no_upgrade and no_packs and no_lifecycle)
                if stopped_tests:
                    os.environ[KEEP_STOPPED] = "1"
                    # GitHub's published releases read once for these tests, not by each (D1252: its limit on calls
                    # without a sign-in stopped the release pack and lifecycle tests on 19 Dec 2026)
                    from .releases import MEMO
                    os.environ[MEMO] = str(WORK / "tests" / f"published-releases-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json")
                # before each of them, the memory the run took given back (D1296): only before a test that runs
                again = AGAIN["redo"]

                def room(title: str) -> None:
                    if again is None or title in again:
                        steps.append(room_once(title))
                if not no_release and not part:   # the release images and the basic install, as people get them (D980)
                    from . import release_test
                    room("release test")
                    steps.append(full_step("release test", lambda: release_test.main([])))
                if not no_upgrade and not part:   # the release before upgraded to this candidate and back (R22.12, D982)
                    from . import upgrade_test
                    room("upgrade test")
                    steps.append(full_step("upgrade test", lambda: upgrade_test.main([])))
                if not no_packs and not part:     # release packs, as a site with no internet uses them (D1196)
                    from . import releasepack_test
                    room("release pack test")
                    steps.append(full_step("release pack test", lambda: releasepack_test.main([])))
                if not no_lifecycle and not part:  # backups, restores, DR and upgrades end to end, eax commands only (D1198)
                    from . import lifecycle_test
                    room("lifecycle test")
                    steps.append(full_step("lifecycle test", lambda: lifecycle_test.main([])))
                if stopped_tests:
                    os.environ.pop(KEEP_STOPPED, None)
                    os.environ.pop(MEMO, None)
                    steps.append(start_once())
                _sonar.after_tests()               # SonarQube stops once the tests are done (D1011)
                stack.mark_full_test(False)
                return full_summary(steps, began)
            if failed:
                raise failed
    elif command == "standby":          # the database standby (phase 36.3, D527; EAX_COMPOSE_EXTRA=standby)
        what = rest[0] if rest else "status"
        if what == "status":
            stack.interactive(["db", "psql", "-U", "postgres", "-c"],
                              ["SELECT client_addr, state, sync_state, replay_lag FROM pg_stat_replication"])
            stack.interactive(["db-standby", "psql", "-U", "postgres", "-c"],
                              ["SELECT pg_is_in_recovery() AS following_the_primary, now() - pg_last_xact_replay_timestamp() AS behind_by"])
        elif what == "promote":
            say("The standby becomes the primary: it stops following and accepts changes. Then set EAX_DB_HOST=db-standby "
                f"(or the standby's host) and run {EAX} up.")
            if input("Type PROMOTE to go on: ").strip() != "PROMOTE":
                say("Nothing changed.")
                return
            stack.interactive(["-u", "postgres", "db-standby", "pg_ctl", "promote", "-D"], ["/var/lib/postgresql/data"])
        else:
            raise Failure(f"Usage: {EAX} standby status|promote")
    elif command == "services":
        stack.show_services()
    elif command == "servers":
        stack.servers(rest)
    elif command == "service":
        if len(rest) < 2:
            raise Failure(f"Usage: {EAX} service <name> on|off   (names: {', '.join(stack.SERVICES)})")
        stack.set_service(rest[0], rest[1].lower())
    elif command == "url":
        info.show_urls()
        info.show_logins()
    elif command == "logins":           # on a laptop and on a server, on the screen only (D975)
        if not ENV_FILE.exists():
            raise Failure(f"No {ENV_REL} yet: run {EAX} init first.")
        info.show_logins(admins_only="--admins" in rest, asked=True, args=rest)
    elif command == "trust":
        if not ENV_FILE.exists():
            raise Failure(f"No {ENV_REL} yet: run {EAX} init first.")
        info.trust(rest)
    else:
        raise Failure(help_.unknown(command, EAX))


def main(argv: list[str]) -> int:
    """eax: the command line's entry point."""
    if "--no-color" in argv:                  # plain text, wherever it is typed (R2.10)
        from . import core as _core
        _core.no_colour()
        argv = [a for a in argv if a != "--no-color"]
    command = argv[0] if argv else ""
    if command == "screen" or (not command and sys.stdin.isatty()):   # the full screen (R3.1); the numbered menu without it
        from . import screen
        return screen.main(argv[1:])
    if command == "measure":                  # how much memory it needs, measured in one go (R3.5-M1)
        from . import measure
        return measure.main(argv[1:])
    if command == "menu":                     # the numbered menu (R2.29), kept as it is (owner: "keep both kinds of menus")
        from . import menu
        return menu.main(argv[1:])
    command = command or "help"
    rest = [a for a in argv[1:] if a]
    if command in ("help", "-h", "--help", "/?", "console", "document") or any(a in ("--help", "-h", "/?") for a in rest):
        from . import core as _core
        _core.no_stamps()                     # the help and the menus as they are; every other line with its time (D1239)
    if command in ("help", "-h", "--help", "/?"):
        return show_help(rest[0] if rest else "", rest[1] if len(rest) > 1 else "")
    if any(a in ("--help", "-h", "/?") for a in rest):
        return show_help(command)     # <command> --help: the help of that command
    if command == "run":
        command = "up"                # run: the everyday start, the same as up
    elif command == "stop":
        command = "down"              # stop: the same as down (the data is kept)
    wait_all = "--wait-all" in rest
    rest = [a for a in rest if a != "--wait-all"]
    try:
        if command in ("clean-run", "clean-debug", "clean-restart", "clean-restart-full-test"):
            return clean(command, rest, wait_all)
        if command == NO_FULL_TEST:             # not typed by people: the launchers' clean commands, first (D1357)
            stack.another_full_test(" ".join(rest) or "This")   # a Failure: the launcher stops before anything is touched
            return 0
        if command == DOCKER_ABILITIES:         # not typed by people: the launchers' clean-restart-full-test, first (D1296)
            docker_abilities()                  # a Failure: the launcher stops before anything is touched
            return 0
        if command == BEFORE_FULL_UP:           # not typed by people: the launchers' clean-restart-full-test calls it (D1238)
            before_full_up(rest, to_file=True)    # never stops the clean restart: test full reports the scan
            return 0
        if command == "restart":
            return restart(wait_all)
        if command == "cleanup":
            cleanup(rest)
            return 0
        if command == "publish-results":        # a full test run on a test server, published from here (D1363)
            from . import publish_results
            return publish_results.main(rest)
        if command == "setup-groups":           # once, at a terminal: the folders set right as root (D1373)
            from . import permissions_check as _perm
            return _perm.setup_groups(rest)
        if command == "kill":                   # everything of this folder stopped, data kept (D1361)
            from . import kill as _kill
            return _kill.run(rest)
        if command == "console":
            console(rest)
            return 0
        if command == "document":
            document(rest)
            return 0
        if command == "jobs":                   # the background job queue (R5.30 to R5.34): every form
            from . import jobs_cli
            return jobs_cli.main(rest)
        if command == "ticket":                 # the service desk's requests (R5.11, D692): every form
            from . import ticket_cli
            return ticket_cli.main(rest)
        if command == "dev":                    # the newcomer's first check (R5.16): every form, nothing running
            from . import dev_cli
            return dev_cli.main(rest)
        if command == "estimate":               # the server sizing estimate (R5.19): every form, nothing running
            from . import estimate_cli
            return estimate_cli.main(rest)
        if command == "optimise":               # the optimisation report (R5.1, D697): every form
            from . import optimise_cli
            return optimise_cli.main(rest)
        if command == "db":                     # database maintenance (R5.12, D691): every form
            from . import db_cli
            return db_cli.main(rest)
        if command in ("sign", "verify"):       # signed deployments, the organisation's own (R5.10, D685): every form
            from . import signing
            return signing.main(command, rest)
        if command == "allow":                  # the IP allow lists from the machine (R5.2, D686): every form
            from . import allow_cli
            return allow_cli.main(rest)
        if command == "stuck":                  # what a service that is not getting ready is stuck on (24 Dec 2026),
            from . import stuck  # called by .\\eax and ./eax.sh while they wait, not typed
            return stuck.main(rest)
        if command == "permissions":            # who may write where, on Linux (D1354, D1355): eax.sh up runs it
            from . import permissions_check
            return permissions_check.main(rest)
        if command == "folders":                # where the data lives (R5.4, D687): every form
            from . import datafolders
            return datafolders.main(rest)
        if command == "persist":                # what persist/ holds, and deleting it (R2.26): every form
            from . import persist_cli
            return persist_cli.main(rest)
        if command == "schedule":               # scheduled eax commands (D559): persist/schedules.json, every form
            from . import schedule_cli
            return schedule_cli.main(rest)
        if command == "sync-sim" or (command == "test" and rest[:1] == ["site-mirror"]):   # the site mirror simulator
            from . import sync_sim  # and its automated test (owner, 29 Nov 2026, 11:51 and 11:52)
            return sync_sim.main(rest)
        if command == "sync-demo":               # site pairing shown live (owner, 29 Nov 2026, 17:15; docs/sync-demo.md)
            from . import sync_demo
            return sync_demo.main(rest)
        if command == "test" and "--url" in rest:   # checks over an address from here (Release 14.10, D995); without
            from . import (
                remote_test,  # --url, eax test is exactly as before (owner, 29 Nov 2026, 09:28)
            )
            return remote_test.main(rest)
        if command == "test" and "--reset-survival" in rest:   # settings outlive a real reset (D561): runs here
            from . import reset_survival
            return reset_survival.main(ROOT, rest)
        if command == "packs":                  # the industry packs (phase 39, D546): one Python program for every form
            from . import packs
            return packs.main(rest)
        if command == "certs":                  # certificate mode (R6-C1, D743)
            from . import certs
            return certs.main(rest)
        if command == "jenkins":                # Jenkins, a pipeline per command (R6.6-J1, D750)
            from . import jenkins
            return jenkins.main(rest)
        if command == "hostname":               # the name people open EA Explorer at (D765)
            from . import hostname
            return hostname.main(rest)
        if command == "settings":               # the settings exported and imported (Release 6.7, D755)
            from . import settings_cli
            return settings_cli.main(rest)
        if command == "sonar":                  # SonarQube's own pages, the last scan's results, nothing scanned (D805)
            from . import sonar
            return sonar.dashboard(rest)
        if command == "images":                 # the images in use and the ones published, every month (R9.12, D841, D1140)
            from . import images
            return images.main(rest)
        if command == "errors":                 # what an error code means and what to do (Release 7.9, D787)
            from . import problems
            return problems.errors_main(rest)
        if command == "site":                   # the website: made, checked, its pictures taken (Release 7.1, D776, D777)
            from . import site_cli
            return site_cli.main(rest)
        if command == "access":                 # an administrator back in, from the machine (R6.6-J1, D762)
            from . import access
            return access.main(rest)
        if command == "setup":                  # the guides, guided (R6.6, D750)
            from . import setup
            return setup.main(rest)
        if command in ("deploy", "secrets"):    # phase 36 (D498, D504): one Python program for every form (D500)
            if command == "deploy":
                from . import deploy
                return deploy.main(rest)
            from . import secrets
            return secrets.main(rest)
    except (Failure, KeyboardInterrupt) as exc:
        say(f"ERROR: {exc}" if isinstance(exc, Failure) else "Stopped.", "red")
        return 1
    start_log(command, rest)
    if Path(ROOT / "eaexplorer.env").exists() and not ENV_FILE.exists():
        say(f"Found eaexplorer.env in the main folder: it is no longer used. The config now lives in {ENV_REL}.", "yellow")
        say(f"Delete the old file and run {EAX} init laptop (or copy your changes into {ENV_REL}).", "yellow")
    failed, code = False, None
    try:
        code = dispatch(command, rest, wait_all)
    except Failure as exc:
        failed = True
        say(f"ERROR: {exc}", "red")
    except KeyboardInterrupt:
        failed = True
        say("Stopped (Ctrl+C).", "yellow")
    finally:
        if log_path():
            print(on_screen(f"Log: {log_path()}"))                # with the time, as every line (D1239)
        stop_log()
    return exit_code(failed, code)


def exit_code(failed: bool, code) -> int:
    """eax's exit code (pure, D1349): 1 after a Failure, else the command's own (eax drill content-check, eax upgrade,
    eax release-pack ... return 1 when they fail). Until D1349 dispatch's answer was dropped and every such command
    exited 0 whatever it said: the lifecycle test of 29 Dec 2026 read "differs" as the same and "gone" as still there."""
    if failed:
        return 1
    return code if isinstance(code, int) and not isinstance(code, bool) else 0


