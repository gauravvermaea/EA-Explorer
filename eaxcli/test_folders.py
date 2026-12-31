"""The host tests clean up after themselves (D1370; owner, 31 Dec 2026, 08:36: "when we are done can we delete the folder for
lifecycle, pack test, release test and upgrade tests. Can these tests start cleaning up after them including dr test").

The release, upgrade, release pack and lifecycle tests each install EA Explorer in a folder beside this one, and some make
DR copies beside that (<folder>-upgrade-test-upgrade-dr, <folder>-lifecycle-dr, <folder>-lifecycle-back, ...). They
removed their containers and volumes at the end but kept the folders "for reading", emptied by the next run: several GB
each, and on the server of 30 Dec 2026 the next tests stopped at "only 19 GB free". Now, when a test ends (passed or
not), its folders go too, after their logs are copied into the test's own report folder (work/tests/<test>-<time>/
left/<folder>/), so a failure can still be read.

Never a folder that is not a test's: the test's own folder only with its mark file in it (.eax-release-test, ...), and
the DR folders only by the names the test gave them, beside it. A file a container's user owns (Linux: the API's 10001,
the database's 70) and the host's user cannot delete is removed by a short container as root, from the database image
this installation already has. EAX_TEST_KEEP_FOLDERS=1 keeps them all, as before.
"""

from __future__ import annotations

import contextlib
import os
import shutil
import subprocess
from collections.abc import Callable, Iterable
from pathlib import Path

from .core import say as _say
from .core import setting

KEEP = "EAX_TEST_KEEP_FOLDERS"
LOG_DIRS = ("logs", "work/logs", "work/tests")      # inside a test's installation: what is kept to read
LOG_FILE_MB = 5                                      # each file at most
LOG_TOTAL_MB = 50                                    # all of a folder's at most
LOG_SUFFIXES = (".log", ".md", ".json", ".txt", ".out")


def keep_logs(folder: Path, into: Path) -> int:
    """The logs and reports of a test's installation copied into its report folder (at most LOG_FILE_MB each,
    LOG_TOTAL_MB in all); how many files."""
    n, total = 0, 0
    for rel in LOG_DIRS:
        base = folder / rel
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            try:
                if not p.is_file() or p.suffix.lower() not in LOG_SUFFIXES:
                    continue
                size = p.stat().st_size
                if size > LOG_FILE_MB * 2**20 or total + size > LOG_TOTAL_MB * 2**20:
                    continue
                to = into / p.relative_to(folder)
                to.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, to)
                n, total = n + 1, total + size
            except OSError:
                continue
    return n


def as_root(folder: Path, run=subprocess.run) -> bool:
    """What is left of a folder removed by a short container as root (Linux: files the containers' users made); whether
    it is gone. The database image is already here (every installation has it)."""
    image = setting("EAX_IMAGE_POSTGRES", "postgres:17-alpine")
    parent = folder.resolve().parent
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        run(["docker", "run", "--rm", "--entrypoint", "rm", "-v", f"{parent}:/p", image, "-rf", f"/p/{folder.name}"],
            capture_output=True, text=True, timeout=600, check=False)
    return not folder.exists()


def remove(folder: Path, remove_tree: Callable[[Path], bool], root_rm=as_root) -> bool:
    """The folder removed: as this user first, then (on Linux) what is left as root; whether it is gone."""
    if not folder.exists():
        return True
    if remove_tree(folder):
        return True
    return os.name != "nt" and root_rm(folder)


def tidy(own: Path, mark: str, report_dir: Path, dr: Iterable[Path] = (), say=_say,
         remove_tree: Callable[[Path], bool] | None = None, root_rm=as_root) -> str:
    """A test's folders removed when it ends (its own, with its mark in it, and the DR folders it made), their logs kept
    in report_dir/left/<folder>/ first; what was done, said and returned."""
    if os.environ.get(KEEP, "").strip().lower() in ("1", "yes", "on", "true"):
        how = f"the test's folders kept ({KEEP}={os.environ[KEEP]})"
        say(f"  {how}")
        return how
    if remove_tree is None:
        from .upgrade_test import remove_tree
    gone, left, kept = [], [], 0
    for folder, needs_mark in [(own, True), *[(d, False) for d in dr]]:
        if not folder.exists():
            continue
        if needs_mark and not (folder / mark).exists():
            left.append(f"{folder.name} (not this test's: no {mark} in it)")
            continue
        kept += keep_logs(folder, report_dir / "left" / folder.name)
        (gone if remove(folder, remove_tree, root_rm) else left).append(folder.name)
    how = (f"the test's folders removed: {', '.join(gone)}" if gone else "no test folder to remove") + \
          (f" ({kept} log file(s) kept in {report_dir.name}/left)" if kept else "") + \
          (f"; NOT removed: {', '.join(left)}" if left else "")
    say(f"  {how}")
    return how
