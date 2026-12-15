"""eax test full --detach and eax test status (D1200; owner, 15 Dec 2026, 11:35: "please write ... detach").

The full test takes hours and, run as `eax test full`, needs its window open until it ends. With --detach it is started
on its own, with nothing asked and no browser, its window's output written to work/tests/full-detached-<time>.log; the
command returns at once and the window can be closed (the computer must stay on and awake). What was started is kept
in work/tests/full-detached.json (the process, its log, its options, when).

  eax test full [options] --detach    started in the background; says where its log is
  eax test status                     whether it still runs, since when, its log's last lines; once it has ended, the
                                      full test's summary (work/tests/full-<time>/) as eax test full writes it

Standard library only."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from .core import ROOT, WORK, say

STATE = "full-detached.json"
TAIL = 25


def full_command(rest: list[str], root: Path = ROOT, windows: bool | None = None) -> list[str]:
    """The eax test full a person would type, without --detach (pure): eax.ps1 on Windows, eax.sh elsewhere."""
    windows = os.name == "nt" if windows is None else windows
    args = ["test", "full", *[a for a in rest if a not in ("full", "--detach")]]
    if windows:
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(root / "eax.ps1"), *args]
    return ["bash", str(root / "eax.sh"), *args]


def start(rest: list[str], work: Path = WORK, popen=subprocess.Popen, now=None) -> int:
    """The full test started on its own; 1 when one started this way still runs."""
    tests = work / "tests"
    tests.mkdir(parents=True, exist_ok=True)
    old = read(work)
    if old and running(old.get("pid", 0)):
        say(f"A full test started with --detach still runs (process {old['pid']}, since {old.get('started', '?')}): "
            "eax test status shows it. Nothing started.", "yellow")
        return 1
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%dT%H%M%SZ")
    log = tests / f"full-detached-{stamp}.log"
    cmd = full_command(rest)
    env = {**os.environ, "EAX_NONINTERACTIVE": "1", "EAX_NO_BROWSER": "1"}
    flags = {}
    if os.name == "nt":
        flags["creationflags"] = (getattr(subprocess, "DETACHED_PROCESS", 0x8) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x200)
                                  | getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000))
    else:
        flags["start_new_session"] = True
    with open(log, "ab") as out:
        proc = popen(cmd, cwd=str(ROOT), env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, **flags)
    state = {"pid": proc.pid, "log": str(log), "command": " ".join(cmd[cmd.index("test"):]),
             "started": (now or datetime.now(UTC)).isoformat(timespec="seconds")}
    (tests / STATE).write_text(json.dumps(state, indent=1), encoding="utf-8")
    say(f"The full test runs on its own (process {proc.pid}): you can close this window; keep the computer on and awake.",
        "green")
    say(f"Its output: {log}")
    say("How far it has got: eax test status")
    return 0


def read(work: Path = WORK) -> dict:
    """What --detach started last, {} when nothing."""
    try:
        return json.loads((work / "tests" / STATE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def running(pid: int, run=subprocess.run) -> bool:
    """Whether the process still runs. On Windows asked of tasklist (os.kill there would end it)."""
    if not pid:
        return False
    if os.name == "nt":
        try:
            out = run(["tasklist", "/FI", f"PID eq {int(pid)}", "/NH"], capture_output=True, text=True, timeout=30).stdout
        except (OSError, subprocess.SubprocessError):
            return False
        return str(int(pid)) in (out or "")
    try:
        os.kill(int(pid), 0)
    except OSError:
        return False
    return True


def tail(path: Path, n: int = TAIL) -> list[str]:
    """The log's last lines (pure but for reading)."""
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]
    except OSError:
        return []


def newest_summary(work: Path = WORK, since: str = "") -> Path | None:
    """The newest full test's folder (work/tests/full-<time>) made since the detached run started, if any."""
    found = sorted((p for p in (work / "tests").glob("full-2*") if p.is_dir()), key=lambda p: p.name)
    if since:
        stamp = since.replace("-", "").replace(":", "")[:15]
        found = [p for p in found if p.name[len("full-"):] >= stamp]
    return found[-1] if found else None


def status(work: Path = WORK, alive=running) -> int:
    """eax test status: 0 while it runs or once it ended; 1 when nothing was started with --detach."""
    st = read(work)
    if not st:
        say("No full test was started with --detach here. Start one: eax test full --detach", "yellow")
        return 1
    on = alive(st.get("pid", 0))
    say(f"{st.get('command', 'test full')}: {'RUNNING' if on else 'ENDED'} (process {st.get('pid')}, started "
        f"{st.get('started', '?')})", "cyan" if on else "green")
    for line in tail(Path(st.get("log", ""))):
        print("  " + line)
    if not on:
        summary = newest_summary(work, st.get("started", ""))
        say(f"Its summary: {summary}" if summary else f"No summary folder was written: read the whole log, {st.get('log')}.")
    return 0


if __name__ == "__main__":
    sys.exit(status())
