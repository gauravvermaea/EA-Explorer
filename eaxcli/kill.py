"""eax kill: stops everything of this installation at once, so a clean restart can follow (D1361; owner, 30 Dec 2026,
13:31: "can u add a new eax kill which kills everything all docker containers of ours and stops everything we can then
do a clean restart").

What it stops:
  - every EA Explorer command running from this folder (eax.sh, eax.ps1, eaxpy: a full test, a clean restart, an up),
    and every process they started (docker compose, uv, Python), but never this command or what started it;
  - every Docker container of this folder: its own and those of the copies its tests make beside it or inside it (the
    release, upgrade and lifecycle tests' folders: EA-Explorer-release-test, work/tests/upgrade-test-..., the DR copy),
    told by the folder Docker Compose was run from (the label com.docker.compose.project.working_dir).
What it keeps: every volume (the databases, documents), the work folder, the images. A full test's mark goes, as its
process has. Then: eax clean-restart (or eax up to carry on).

The processes are asked to end first, then ended after ten seconds; on Windows with taskkill /T /F.
"""

from __future__ import annotations

import contextlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from .core import ROOT, WORK, Failure, say

OURS = ("eaxpy.py", "eaxpy.sh", "eaxpy.ps1", "eax.sh", "eax.ps1")    # the scripts an EA Explorer command runs
RUNNERS = ("bash", "sh", "dash", "uv", "pwsh", "powershell")          # what runs them (python3.12 and the like too)
WAIT = 10                                                           # seconds between asking and ending


def processes() -> list[dict]:
    """Every process of this computer: pid, ppid, its command line and (where it can be read) its folder."""
    if os.name == "nt":
        ps = ("Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,CommandLine | "
              "ConvertTo-Json -Compress")
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], capture_output=True,
                             text=True, encoding="utf-8", errors="replace", check=False).stdout
        rows = json.loads(out or "[]")
        rows = rows if isinstance(rows, list) else [rows]
        return [{"pid": int(r["ProcessId"]), "ppid": int(r.get("ParentProcessId") or 0),
                 "args": r.get("CommandLine") or "", "cwd": ""} for r in rows]
    out = subprocess.run(["ps", "-eo", "pid=,ppid=,args="], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", check=False).stdout
    found = []
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) < 2 or not parts[0].isdigit():
            continue
        pid = int(parts[0])
        cwd = ""
        with contextlib.suppress(OSError):
            cwd = os.readlink(f"/proc/{pid}/cwd")
        found.append({"pid": pid, "ppid": int(parts[1]), "args": parts[2] if len(parts) > 2 else "", "cwd": cwd})
    return found


def belongs(path: str, root: Path) -> bool:
    """Whether a folder or file is this installation's: the folder itself, inside it, or a copy beside it
    (<folder>-release-test, <folder>-drill-dr, ...)."""
    if not path:
        return False
    p, r = path.replace("\\", "/").rstrip("/").lower(), str(root).replace("\\", "/").rstrip("/").lower()
    return p == r or p.startswith((r + "/", r + "-"))


def command_of_ours(args: str) -> bool:
    """Whether a command line runs one of EA Explorer's scripts (bash ./eax.sh ..., python eaxpy.py ..., uv run ...
    eaxpy.py, powershell -File eax.ps1), not merely names one (an editor with eax.sh open is left alone)."""
    words = [w.strip("\"'") for w in args.split()]
    if not words:
        return False
    first = _base(words[0]).removesuffix(".exe")
    if _base(words[0]) in OURS:
        return True
    return (first in RUNNERS or first.startswith("python")) and any(_base(w) in OURS for w in words[1:12])


def _base(word: str) -> str:
    """A path's last part, in lower case, with either slash."""
    return word.replace("\\", "/").rsplit("/", 1)[-1].lower()


def ancestors(rows: list[dict], me: int) -> set[int]:
    """This process and every process that started it (never ended: this command, its launcher, the shell)."""
    parent = {r["pid"]: r["ppid"] for r in rows}
    seen, pid = set(), me
    while pid and pid not in seen:
        seen.add(pid)
        pid = parent.get(pid, 0)
    return seen


def pick(rows: list[dict], root: Path, me: int) -> list[dict]:
    """The processes to end: EA Explorer commands of this folder (their line names it, or they run in it) and every
    process they started; never this command or what started it."""
    spared = ancestors(rows, me)
    ours = {r["pid"] for r in rows if r["pid"] not in spared and command_of_ours(r["args"])
            and (belongs(r["cwd"], root) or any(belongs(a.strip("\"'"), root) for a in r["args"].split()))}
    children: dict[int, list[int]] = {}
    for r in rows:
        children.setdefault(r["ppid"], []).append(r["pid"])
    todo = list(ours)
    while todo:
        for c in children.get(todo.pop(), []):
            if c not in ours and c not in spared:
                ours.add(c)
                todo.append(c)
    return [r for r in rows if r["pid"] in ours]


def containers(root: Path) -> list[tuple[str, str, str]]:
    """This installation's containers, running or not: (id, name, the folder Compose ran from)."""
    fmt = '{{.ID}}\t{{.Names}}\t{{.Label "com.docker.compose.project.working_dir"}}'
    r = subprocess.run(["docker", "ps", "-a", "--format", fmt], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", check=False)
    if r.returncode != 0:
        raise Failure(f"Docker did not answer (docker ps): {(r.stderr or r.stdout).strip()[:300]}")
    rows = [tuple((line.split("\t") + ["", ""])[:3]) for line in r.stdout.splitlines() if line.strip()]
    return [row for row in rows if belongs(row[2], root)]


def end(found: list[dict], wait: int = WAIT, alive=None, sleep=time.sleep) -> list[int]:
    """Asks each process to end, then ends those still there after `wait` seconds; returns any left."""
    alive = alive or process_alive_any
    pids = [r["pid"] for r in found]
    if os.name == "nt":
        for pid in pids:
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, check=False)
        sleep(2)
        return [p for p in pids if alive(p)]
    for pid in pids:
        with contextlib.suppress(OSError):
            os.kill(pid, signal.SIGTERM)
    for _ in range(wait):
        if not any(alive(p) for p in pids):
            return []
        sleep(1)
    for pid in pids:
        if alive(pid):
            with contextlib.suppress(OSError):
                os.kill(pid, signal.SIGKILL)
    sleep(1)
    return [p for p in pids if alive(p)]


def process_alive_any(pid: int) -> bool:
    """Whether a process is still there (any process, not only EA Explorer's)."""
    if os.name == "nt":
        from .stack import process_alive
        return process_alive(pid)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:
        return True
    try:
        state = Path(f"/proc/{pid}/stat").read_text().split(")")[-1].split()[0]
        return state != "Z"                  # a zombie has ended; only its parent's bookkeeping is left
    except (OSError, IndexError):
        return True


def run(options: list[str], root: Path = ROOT, me: int | None = None) -> int:
    """eax kill [--yes]: what will be stopped, asked unless --yes, then stopped."""
    unknown = [o for o in options if o not in ("--yes", "-y")]
    if unknown:
        raise Failure(f"Unknown option {unknown[0]}. Usage: eax kill [--yes]")
    me = os.getpid() if me is None else me
    found = pick(processes(), root, me)
    boxes = containers(root)
    if not found and not boxes:
        say("Nothing of EA Explorer is running here: no command, no container.")
        _mark_gone()
        return 0
    say("eax kill stops, from this folder:", "yellow")
    for r in found:
        say(f"  process {r['pid']}: {r['args'][:150]}")
    for _id, name, _wd in boxes:
        say(f"  container {name}")
    say("Kept: the databases and documents (the Docker volumes), the work folder, the images.")
    if "--yes" not in options and "-y" not in options and input("Type yes to stop them: ").strip() != "yes":
        say("Nothing stopped.")
        return 1
    left = end(found) if found else []
    if boxes:
        r = subprocess.run(["docker", "rm", "-f", *[b[0] for b in boxes]], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", check=False)
        if r.returncode != 0:
            say(f"  Docker could not remove every container: {(r.stderr or r.stdout).strip()[:300]}", "red")
    _mark_gone()
    still = containers(root)
    if left or still:
        say(f"Not everything stopped: {len(left)} process(es) ({', '.join(map(str, left))}), {len(still)} container(s). "
            "Run eax kill again, or end them by hand.", "red")
        return 1
    launcher = r".\eax" if os.name == "nt" else "./eax.sh"
    say(f"Stopped: {len(found)} process(es) and {len(boxes)} container(s). Next: {launcher} clean-restart (or up to "
        "carry on).", "green")
    return 0


def _mark_gone() -> None:
    """The full test's mark, as its process has gone (D1357 reads it)."""
    with contextlib.suppress(OSError):
        (WORK / "tests" / "full-test-running").unlink(missing_ok=True)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(run(sys.argv[1:]))
