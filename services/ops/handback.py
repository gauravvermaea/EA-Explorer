"""What the operations helper (root) leaves in work/ and logs/ handed back to the installation's owner (D1390).

On Linux a file belongs to the user that made it, and this helper runs as root: what it writes in work/ (the logs of
scaling, maintenance.json, quiet.json, the proxy's allow lists, a folder it had to make) and in logs/ (every
container's log of the day) was root's. The host's user then could not clean or write them: the server's full test
of 1 Jan 2027 would not start ("work/db owned by root"), and only sudo set it right.

Every minute, anything in work/ or logs/ owned by root is given the owner of the config file (work/eaexplorer.env), as
owned_like does for the files it writes on purpose (D1353). Left alone: work/backups (the backup container's and the
API's, set by the setup step, D1371) and work/data (the containers' own data folders); a symbolic link is never
followed. Nothing is done where the config file is itself root's (Docker Desktop on Windows, or an installation run
as root), so it changes nothing there.
"""

from __future__ import annotations

import contextlib
import os
import threading
import time
from pathlib import Path

WORK = Path(os.environ.get("EAX_WORK_MOUNT", "/eax-work"))
LOGS = Path(os.environ.get("EAX_LOGS_MOUNT", "/eax-logs"))
CONFIG = WORK / "eaexplorer.env"
SKIP = ("backups", "data")          # folders of work/ that are not the host user's to hold
EVERY = 60                          # seconds between sweeps


def owner(config: Path = CONFIG) -> tuple[int, int] | None:
    """The config file's owner and group, or None when it is missing or root's (nothing to hand back to)."""
    try:
        st = os.stat(config)
    except OSError:
        return None
    return None if st.st_uid == 0 else (st.st_uid, st.st_gid)


def sweep(roots: tuple[Path, ...] | None = None, config: Path | None = None, chown=os.lchown, lstat=os.lstat) -> int:
    """Everything under roots (work/ first, then logs/) owned by root given the config file's owner; how many were
    changed."""
    roots, config = roots or (WORK, LOGS), config or CONFIG
    to = owner(config)
    if not to:
        return 0
    n = 0
    for root in roots:
        if not root.is_dir():
            continue
        for here, dirs, files in os.walk(root, followlinks=False):
            if Path(here) == roots[0]:
                dirs[:] = [d for d in dirs if d not in SKIP]
            for name in [*dirs, *files]:
                p = os.path.join(here, name)
                try:
                    st = lstat(p)
                except OSError:
                    continue
                if st.st_uid == 0:
                    with contextlib.suppress(OSError):
                        chown(p, *to)
                        n += 1
        with contextlib.suppress(OSError):
            if lstat(str(root)).st_uid == 0:
                chown(str(root), *to)
                n += 1
    return n


def loop() -> None:
    """The sweep every minute, for as long as the helper runs; a failed sweep never stops it."""
    while True:
        with contextlib.suppress(Exception):
            sweep()
        time.sleep(EVERY)


def start() -> None:
    """The sweep started beside the helper's other loops."""
    threading.Thread(target=loop, daemon=True).start()
