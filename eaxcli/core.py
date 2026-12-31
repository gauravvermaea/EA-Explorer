"""The basics every command uses: the folders, this run's log, the config file, docker compose, diagnostics."""

from __future__ import annotations

import os
import platform
import re
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
def host_gid() -> str:
    """The group the setup step shares the backups, imports and exports with (D1371, D1372): eax-operators (or
    EAX_OPERATORS_GROUP) when this session has it, as ./eax.sh gives it; else this user's own group. "" on Windows."""
    if not hasattr(os, "getgid"):
        return ""
    try:
        import grp
        gid = grp.getgrnam(os.environ.get("EAX_OPERATORS_GROUP") or "eax-operators").gr_gid
        if gid in os.getgroups():
            return str(gid)
    except (ImportError, KeyError, OSError):
        pass
    return str(os.getgid())


if host_gid():                   # for docker compose: the setup step shares the folders with it (D1371, D1372)
    os.environ.setdefault("EAX_HOST_GID", host_gid())
ENV_FILE = WORK / "eaexplorer.env"
ENV_REL = "work/eaexplorer.env"
# work/compose-project: this installation's own Docker name (R5.6-B2: a DR copy beside the original keeps its own
# containers and volumes); not in the config file, so a restore never changes it
if (WORK / "compose-project").is_file():
    os.environ["COMPOSE_PROJECT_NAME"] = (WORK / "compose-project").read_text(encoding="utf-8").split("\n")[0].strip()
LOG_DIR = WORK / "logs"
STAMP = datetime.now().astimezone().strftime("%Y%m%d-%H%M%S")   # local time, as the old scripts
WINDOWS = os.name == "nt"
MAC = sys.platform == "darwin"
# how this command is typed here (for messages): eax.ps1 and eax.sh say so when they hand a command over (EAX_TYPED, R14:
# "packs ocr" told the owner to type .\eaxpy when he had typed .\eax)
EAX = os.environ.get("EAX_TYPED") or (".\\eaxpy" if WINDOWS else "./eaxpy.sh")
OFF = ("off", "false", "0", "no", "disabled")


class Failure(Exception):
    """A command stops with a plain message (shown in red, written to the log)."""


# ---------------------------------------------------------------- colours and this run's log
_COLOURS = {"red": "31", "green": "32", "yellow": "33", "cyan": "36", "grey": "90"}
_log = {"file": None, "path": None}


def _colour_ok() -> bool:
    """Colour only on a terminal (R2.10): never when piped or redirected, in CI, or with --no-color / NO_COLOR set,
    so logs and scripts read the same plain text as before."""
    if os.environ.get("NO_COLOR") or os.environ.get("EAX_NO_COLOR") or os.environ.get("CI") or "--no-color" in sys.argv:
        return False
    if not sys.stdout.isatty():
        return False
    if WINDOWS:
        os.system("")     # switches on colour codes in a Windows console
    return True


_USE_COLOUR = _colour_ok()


def paint(text: str, colour: str = "") -> str:
    """Text in a colour (when the terminal shows colours)."""
    return f"\033[{_COLOURS[colour]}m{text}\033[0m" if colour and _USE_COLOUR else text


def no_colour() -> None:
    """--no-color: plain text from here on (R2.10)."""
    global _USE_COLOUR
    _USE_COLOUR = False


# the state words of a container line, as the web's start-up chip and Health page colour them (R2.10)
_RED = ("exited (1", "exited (2", "exited (125", "exited (126", "exited (127", "exited (137", "exited (139", "exited (143",
        "unhealthy", "dead", "restarting", "oomkilled")
_AMBER = ("health: starting", "starting", "created", "paused", "removing")
_GREY_ONE_SHOT = ("setup", "reports-init")


def state_colour(line: str) -> str:
    """The colour of one `docker compose ps` line: red when down or failing, amber while starting, grey for a one-shot
    set-up container that finished, green when up (and healthy)."""
    low = line.lower()
    if any(x in low for x in _GREY_ONE_SHOT) and "exited (0" in low:
        return "grey"
    if any(x in low for x in _RED) or ("exited" in low and "exited (0" not in low):
        return "red"
    if any(x in low for x in _AMBER):
        return "yellow"
    if "up " in low or "running" in low or "(healthy)" in low:
        return "green"
    if "exited (0" in low:
        return "grey"
    return ""


def say_status_lines(lines: list[str]) -> None:
    """`eax status`'s container lines, each in its state's colour (the header line plain)."""
    for i, line in enumerate(lines):
        say(line, "" if i == 0 else state_colour(line))


def ok(text: str) -> None:
    """Says something in green."""
    say(text, "green")


def warn(text: str) -> None:
    """Says something in yellow."""
    say(text, "yellow")


def heading(text: str) -> None:
    """Says something in cyan."""
    say(text, "cyan")


_STAMPS = {"on": True}     # the date and time before every line on screen (D1239); off for the help, menus and screens


def no_stamps() -> None:
    """The help, the menus and the full screen: their lines as they are (D1239)."""
    _STAMPS["on"] = False


def stamps_on() -> bool:
    """Whether lines on screen get the date and time: in a console, unless EAX_NO_STAMPS is set or no_stamps was called."""
    try:
        tty = sys.stdout.isatty()
    except (AttributeError, ValueError):
        tty = False
    return _STAMPS["on"] and tty and not os.environ.get("EAX_NO_STAMPS")


def on_screen(text: str) -> str:
    """A line (or lines) as shown: each with the date and time to the second in front (owner, 18 Dec 2026, 20:15: "also
    can all lines have time stamp", D1239; program lines already had it, D1225). The log keeps the text as it was."""
    if not stamps_on():
        return text
    return "\n".join(stamped(line) for line in text.split("\n"))


def say(text: str = "", colour: str = "") -> None:
    """To the console (in colour, with the time, D1239) and to this run's log."""
    print(paint(on_screen(text), colour), flush=True)
    log_only(text)


def log_only(text: str) -> None:
    """Writes a line to the command's log only."""
    if _log["file"]:
        _log["file"].write(text + "\n")
        _log["file"].flush()


def start_log(name: str, rest: list[str]) -> None:
    """Starts the command's log in work/logs (two weeks of logs kept)."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    cutoff = time.time() - 14 * 86400          # keep two weeks of logs
    for f in LOG_DIR.glob("*.log"):
        try:
            if f.stat().st_mtime < cutoff:
                f.unlink()
        except OSError:
            pass
    path = LOG_DIR / f"eax-{STAMP}-{name}.log"
    try:
        f = open(path, "a", encoding="utf-8", newline="\n")  # noqa: SIM115 - open for the whole run
    except PermissionError:
        # the PowerShell form holds a log of the same name and second open while it hands the command here (the
        # owner's `.\eax maintenance clear`, 18 Nov 2026, 11:13: "Permission denied: ...-maintenance.log"): a log of its own
        path = LOG_DIR / f"eax-{STAMP}-{name}-py.log"
        f = open(path, "a", encoding="utf-8", newline="\n")  # noqa: SIM115
    _log["path"] = path
    _log["file"] = f
    log_only(f"=== eax {name} {' '.join(rest)}   {datetime.now().astimezone().isoformat()}")
    log_only(f"=== folder {ROOT}   Python {platform.python_version()}   {platform.platform()}   (eaxpy, D331)")
    print(paint(on_screen(f"Log: {path}"), "grey"), flush=True)


def stop_log() -> None:
    """Ends the command's log."""
    if _log["file"]:
        log_only(f"=== end {datetime.now().astimezone().isoformat()}")
        _log["file"].close()
        _log["file"] = None


def log_path() -> str:
    """The command's log file."""
    return str(_log["path"] or "")


# ---------------------------------------------------------------- secrets kept out of logs
_KEYWORDS = ("PASSWORD", "SECRET", "_KEY", "URLENC")
_UPPER = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ_")


def mask_assignment(line: str) -> str:
    """NAME=value or NAME: value where the name holds PASSWORD, SECRET, _KEY or URLENC: the value as ****. String work
    giving the same answers as the regular expression it replaces, without its slow cases (SonarQube python:S8786,
    D804): the first such name whose value runs to the end of the line (or to its last line break)."""
    n = len(line)
    for p in range(n):
        kw = next((k for k in _KEYWORDS if line.startswith(k, p)), None)
        if not kw:
            continue
        j = p + len(kw)
        while j < n and line[j] in _UPPER:
            j += 1
        while j < n and line[j].isspace():
            j += 1
        if j >= n or line[j] not in ":=":
            continue
        j += 1
        w = j
        while w < n and line[w].isspace():
            w += 1
        if w == n:
            return line[:w] + "****"
        nl = line.find("\n", w)
        if nl == -1:
            return line[:w] + "****"
        if nl == n - 1:
            return line[:w] + "****\n"
    return line


_MASKS = [(re.compile(r"(redis://:)[^@]+@"), r"\1****@"),
          (re.compile(r'("PASSWORD"\s*:\s*")[^"]*"'), r'\1****"')]


def hide_secrets(line: str) -> str:
    """A line with passwords, tokens and keys masked."""
    line = mask_assignment(line)
    for rx, rep in _MASKS:
        line = rx.sub(rep, line)
    return line


# ---------------------------------------------------------------- running programs
_CLOCK = re.compile(r"^\d\d:\d\d:\d\d ")


def stamped(line: str, now: datetime | None = None) -> str:
    """A program's line as shown on screen: the date and time it came, to the second, on this machine's clock (owner,
    18 Dec 2026, 06:28: "can we have a time stamp before them? Date and time to seconds?", D1225). A line that starts
    with the test runner's own time (HH:MM:SS, the server's clock) shows this one instead; an empty line stays empty."""
    if not line.strip():
        return line
    return f"{(now or datetime.now()).strftime('%Y-%m-%d %H:%M:%S')}  {_CLOCK.sub('', line, count=1)}"


def run_logged(args: list[str], quiet: bool = False, mask: bool = False) -> int:
    """Runs a program; every output line goes to the console (unless quiet) and to the log; returns its exit code."""
    log_only("")
    log_only("> " + " ".join(args))
    try:
        p = subprocess.Popen(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace")
    except FileNotFoundError:
        log_only(f"< {args[0]} not found")
        if not quiet:
            say(f"{args[0]} is not installed or not on the PATH.", "red")
        return 127
    assert p.stdout is not None
    for raw in p.stdout:
        line = raw.rstrip("\n")
        if mask:
            line = hide_secrets(line)
        if not quiet:
            print(stamped(line), flush=True)
        log_only(line)
    code = p.wait()
    log_only(f"< exit {code}")
    return code


def capture(args: list[str]) -> tuple[int, str]:
    """A program's output (standard output only), not shown; (exit code, text)."""
    try:
        r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    except FileNotFoundError:
        return 127, ""
    return r.returncode, r.stdout


def attached(args: list[str]) -> int:
    """A program with this console attached (it can ask questions and show progress); output not logged."""
    log_only("> " + " ".join(args) + "  (interactive: output in this window, not in this log)")
    try:
        return subprocess.run(args, cwd=ROOT, check=False).returncode
    except FileNotFoundError:
        say(f"{args[0]} is not installed or not on the PATH.", "red")
        return 127


# ---------------------------------------------------------------- the config file
def setting(name: str, default: str = "") -> str:
    """A value of the config file."""
    if not ENV_FILE.exists():
        return default
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{name}="):
            v = line.split("=", 1)[1].strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
                v = v[1:-1]
            return v or default
    return default


CREATING = ("up", "run", "create")           # the compose commands that make containers: they need the values


def kind() -> str:
    """The installation's kind (laptop or server)."""
    return setting("EAX_DEPLOYMENT", "laptop")


def lab() -> bool:
    """Whether this installation is the Lab (Release 19, D1171): EA Explorer Lite in a codespace, EAX_LAB=on."""
    return setting("EAX_LAB", "").lower() == "on"


def copy_config(why: str) -> str:
    """A dated copy of the config file before it changes (work/config-history); its name."""
    hist = WORK / "config-history"
    hist.mkdir(parents=True, exist_ok=True)
    who = re.sub(r"[^A-Za-z0-9_.-]", "-", os.environ.get("USERNAME") or os.environ.get("USER") or "eax")
    name = f"eaexplorer.env.{datetime.now(UTC).strftime('%Y%m%d-%H%M%S')}.{who}.{why}"
    (hist / name).write_bytes(ENV_FILE.read_bytes())
    return name


def write_setting(name: str, value: str, drop: str = "", section: str = "") -> None:
    """Sets one value in the config file (UTF-8, LF line ends, as Compose reads it cleanly)."""
    lines = [ln for ln in ENV_FILE.read_text(encoding="utf-8").splitlines() if not (drop and re.match(rf"^\s*{drop}\s*=", ln))]
    rx = re.compile(rf"^\s*{re.escape(name)}\s*=")
    if any(rx.match(ln) for ln in lines):
        lines = [f"{name}={value}" if rx.match(ln) else ln for ln in lines]
    else:
        lines += ["", *([section] if section else []), f"{name}={value}"]
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- docker compose
def build_id() -> str:
    """The build shown with the release (R2.47): EAX_BUILD as CI sets it, else a number that goes up by one with every
    commit, the count of commits (owner, 23 Nov 2026: "show count of commits, increment the build number each time",
    D882); one more when files differ from the last commit, the build the next commit makes; "dev" outside git. The
    commit's id is shown beside it (EAX_COMMIT)."""
    if os.environ.get("EAX_BUILD"):
        return os.environ["EAX_BUILD"]
    code, c = capture(["git", "rev-list", "--count", "HEAD"])
    if code != 0 or not c.strip().isdigit():
        return "dev"
    code, changed = capture(["git", "status", "--porcelain", "--untracked-files=no"])
    return str(int(c.strip()) + (1 if code == 0 and changed.strip() else 0))


def release() -> str:
    """The release this folder holds (services/api/version.toml)."""
    m = re.search(r'^version\s*=\s*"(.*)"', (ROOT / "services/api/version.toml").read_text(encoding="utf-8"), re.MULTILINE) \
        if (ROOT / "services/api/version.toml").exists() else None
    return m.group(1) if m else "?"


def _build_env() -> None:
    """EAX_BUILD, EAX_COMMIT and EAX_BUILT_AT for docker compose (the API shows them, R2.47); the commit's own time, so
    the API container is made again only when the commit changes."""
    os.environ["EAX_BUILD"] = build_id()
    if not os.environ.get("EAX_COMMIT"):
        code, c = capture(["git", "rev-parse", "HEAD"])
        os.environ["EAX_COMMIT"] = c.strip() if code == 0 else ""
    if not os.environ.get("EAX_BUILT_AT"):
        code, t = capture(["git", "log", "-1", "--format=%cI"])
        os.environ["EAX_BUILT_AT"] = t.strip() if code == 0 else ""


def compose_args(args: list[str]) -> list[str]:
    """docker compose with the config file, the deployment's compose files, the data folders and the profiles switched
    on."""
    if not ENV_FILE.exists():
        raise Failure(f"No {ENV_REL} yet: run {EAX} init first.")
    write_config_env()
    if args and args[0] in CREATING:
        folders_env()
    return _compose_base(args)


# passwords and keys the server template leaves empty rather than change-me (set only when used); eax.ps1, eax.sh and
# docker-compose.yml's secrets name the same (tests/test_r6_secret_files.py); a database's own address (R2.50) holds its
# login's password, so it is one too
EXTRA_SECRET_KEYS = ("EAX_SMTP_PASSWORD", "EAX_MCP_DEV_TOKEN", "EAX_REMOTE_SECRET_KEY", "EAX_REPLICATION_PASSWORD",
                     "EAX_TEST_USER_PASSWORD", "EAX_ARCHIVE_DB_URL",
                     "EAX_CHANGELOG_DB_URL",
                     "EAX_FARM_DB_URL",
                     "EAX_FILES_DB_URL",
                     "EAX_LIBRARY_MODELS_DB_URL",
                     "EAX_OPERATIONS_DB_URL",
                     "EAX_PERSONAL_DB_URL",
                     "EAX_PROJECTS_DB_URL",
                     "EAX_TESTS_DB_URL")


def secret_keys() -> set[str]:
    """The passwords and keys: every key the server template holds as change-me (D504), and EXTRA_SECRET_KEYS."""
    template = (ROOT / "deploy" / "templates" / "eaexplorer.server.env").read_text(encoding="utf-8")
    return {m.group(1) for m in re.finditer(r"^([A-Z0-9_]+)=change-me", template, re.MULTILINE)} | set(EXTRA_SECRET_KEYS)


def config_without_secrets(text: str, keys: set[str]) -> str:
    """The config file without its passwords and keys (pure)."""
    lines = ["# Written by eax from eaexplorer.env without its passwords and keys (R6-F1). Do not edit; change eaexplorer.env."]
    for line in text.splitlines():
        m = re.match(r"^([A-Z0-9_]+)=", line)
        if m and m.group(1) in keys:
            continue
        lines.append(line)
    return "\n".join(lines) + "\n"


def write_config_env() -> Path:
    """work/config.env (R6-F1, D745): the settings the containers read, without the passwords and keys, which reach them
    as files of their own (Docker secrets), never as environment variables. eax.ps1 and eax.sh write the same."""
    out = WORK / "config.env"
    out.write_text(config_without_secrets(ENV_FILE.read_text(encoding="utf-8"), secret_keys()), encoding="utf-8", newline="\n")
    return out


def folders_env() -> None:
    """Where the data lives (R5.4, D687): with a base folder (EAX_DATA_ROOT), each folder made and checked and its
    value put in this process's environment for docker compose; a base folder that is missing or a folder that cannot
    be written stops the start."""
    if os.environ.get("EAX_FOLDERS_RESOLVED"):
        return
    from . import datafolders
    base, places = datafolders.resolve()
    if not base:
        return
    ok, checks = datafolders.check(base, places)
    say(datafolders.table(base, checks))
    if not ok:
        raise Failure("a data folder cannot be used (above): nothing was started.")
    for line in datafolders.env_lines(places):
        k, v = line.split("=", 1)
        os.environ[k] = v
    os.environ["EAX_FOLDERS_RESOLVED"] = "1"


def _compose_base(args: list[str]) -> list[str]:
    _build_env()
    # plain progress and no colour codes, so the log reads cleanly
    # scale-out extra files (phase 36.3, D521): EAX_COMPOSE_EXTRA=standby,shared-storage... (deploy/compose/scale)
    extra: list[str] = []
    for x in [v for v in setting("EAX_COMPOSE_EXTRA", "").replace(",", " ").split() if v]:
        f = f"deploy/compose/scale/docker-compose.{x}.yml"
        if not (ROOT / f).exists():
            raise Failure(f"EAX_COMPOSE_EXTRA names {x}, but there is no {f}.")
        extra += ["-f", f]
    if setting("EAX_AUTH_MODE", "password") == "certificate":      # certificate mode (R6-C1, D743)
        extra += ["-f", "deploy/compose/auth/docker-compose.certificate.yml"]
    if lab():                                    # the Lab (Release 19, D1171): its ports, no backup container
        extra += ["-f", "deploy/compose/docker-compose.lab.yml"]
    return ["docker", "compose", "--ansi", "never", "--progress", "plain", "--env-file", ENV_REL,
            "-f", "docker-compose.yml", "-f", f"deploy/compose/docker-compose.{kind()}.yml", *extra, *args]


def compose(args: list[str], no_throw: bool = False, quiet: bool = False) -> int:
    """Runs docker compose (diagnostics collected when it fails)."""
    code = run_logged(compose_args(args), quiet=quiet)
    if code != 0 and not no_throw:
        say(f"docker compose failed (exit {code}). Collecting diagnostics...", "red")
        diagnostics()
        raise Failure(f"docker compose failed (exit {code}). Full log with diagnostics: {log_path()}")
    return code


def compose_out(args: list[str]) -> list[str]:
    """Lines a compose command prints (not shown, not logged); empty when it fails."""
    code, out = capture(compose_args(args))
    return [ln for ln in out.splitlines() if ln.strip()] if code == 0 else []


def docker_ok() -> bool:
    """Whether Docker's engine answers."""
    return capture(["docker", "info", "--format", "{{.ServerVersion}}"])[0] == 0


def assert_docker() -> None:
    """Stops with what to do when Docker is not running."""
    if not docker_ok():
        raise Failure("Docker is not running (or still starting). Start Docker Desktop (or the Docker service), wait until it "
                      "shows 'Engine running', check with: docker version (it must show a Server section), then run this again.")


def version() -> str:
    """The version in services/api/version.toml."""
    m = re.search(r'^version = "(.*)"', (ROOT / "services/api/version.toml").read_text(encoding="utf-8"), re.MULTILINE)
    return m.group(1) if m else ""


def diagnostics() -> None:
    """Versions, containers, images, every container's recent log and the (masked) config, into the log."""
    say("")
    say(f"==================== DIAGNOSTICS {datetime.now().astimezone().isoformat()} ====================")
    run_logged(["docker", "version"], quiet=True)
    run_logged(["docker", "compose", "version"], quiet=True)
    run_logged(["docker", "info", "--format", "CPUs {{.NCPU}}  Memory {{.MemTotal}}  Storage {{.Driver}}  OS {{.OperatingSystem}}"], quiet=True)
    run_logged(["docker", "system", "df"], quiet=True)
    if ENV_FILE.exists():
        log_only("")
        log_only(f"> settings in {ENV_REL} (images, site, deployment)")
        for ln in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if re.match(r"^EAX_(IMAGE_|DEPLOYMENT|HOSTNAME|HTTPS?_PORT|VERSION)|^COMPOSE_", ln):
                log_only(ln)
        run_logged(compose_args(["ps", "-a"]), quiet=True)
        run_logged(compose_args(["images"]), quiet=True)
        for s in compose_out(["config", "--services"]):
            run_logged(compose_args(["logs", "--no-color", "--timestamps", "--tail", "300", s]), quiet=True, mask=True)
        run_logged(compose_args(["config"]), quiet=True, mask=True)
    else:
        say(f"No {ENV_REL}: run {EAX} init first.")
    say("==================== END DIAGNOSTICS ====================")
    say(f"Diagnostics saved in {log_path()}", "yellow")
