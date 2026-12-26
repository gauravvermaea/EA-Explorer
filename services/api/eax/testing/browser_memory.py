"""How much memory the test runner's container holds, so Chromium is started afresh before it grows too big (D1278;
owner, 26 Dec 2026, 08:37: "The max ram usage is around 12.6 GB, can we reduce it by 2 GB", "kill process if they
have been taking lot of chromium memory"). The full test of 25 to 26 Dec 2026: the testrunner peaked at 6.3 GB of the
installation's 12.0 GB, Chromium's pages and caches kept between its restarts every 25 journeys.

high(): True when the container (its cgroup: Chromium, its renderers and the runner together) holds more than
EAX_TEST_BROWSER_MB (default 2,500 MB); the page sweep, the pop-up sweep and the journeys then start Chromium afresh at
their next page or journey, as they do every BROWSER_EVERY. Read from the cgroup files only: nothing is run.
"""

from __future__ import annotations

import os
from pathlib import Path

LIMIT_MB = 2500
FILES = (Path("/sys/fs/cgroup/memory.current"),                    # cgroup v2 (Docker Desktop, current Linux)
         Path("/sys/fs/cgroup/memory/memory.usage_in_bytes"))      # cgroup v1


def limit_mb() -> int:
    """EAX_TEST_BROWSER_MB, or LIMIT_MB; 0: never by memory."""
    try:
        return max(0, int(os.environ.get("EAX_TEST_BROWSER_MB") or LIMIT_MB))
    except ValueError:
        return LIMIT_MB


def used_mb(files=FILES) -> float | None:
    """The container's memory in MB, without the page cache it can give back (cgroup v2's inactive_file); None when it
    cannot be read (not in a container)."""
    for f in files:
        try:
            used = int(f.read_text().strip())
        except (OSError, ValueError):
            continue
        stat = f.with_name("memory.stat")
        try:
            for line in stat.read_text().splitlines():
                k, _, v = line.partition(" ")
                if k in ("inactive_file", "total_inactive_file"):
                    used -= int(v)
                    break
        except (OSError, ValueError):
            pass
        return max(0, used) / (1024 * 1024)
    return None


_LAST: list[float] = [0.0]
QUIET_S = 60     # after a restart for memory, none again for this long (the runner's own memory does not go with it)


def high(files=FILES, now=None) -> bool:
    """True when the container holds more than the limit, at most once a minute (so a runner that stays big does not
    start Chromium afresh at every page)."""
    import time
    t = time.time() if now is None else now
    lim = limit_mb()
    if not lim or t - _LAST[0] < QUIET_S:
        return False
    used = used_mb(files)
    if used is None or used <= lim:
        return False
    _LAST[0] = t
    return True
