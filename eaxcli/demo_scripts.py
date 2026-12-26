"""The demo scripts handed to the self-test's demos suite (D1286; owner, 26 Dec 2026, 17:12: "one more type of tests
called demo test which run all the demos"). The demos and the machinery that plays them live in the videos folder,
which git ignores (they are not part of EA Explorer); eax test copies them into work/tests/demo-scripts, which the test
runner reads as /results/demo-scripts (services/api/eax/testing/demos_check.py). Without a videos folder nothing is
copied and the suite says it was skipped. Only these Python files are copied, never the films, the voice or anything
the videos folder keeps of a sign-in. What can be abused here: nothing new: the runner reads the copy, read only."""

from __future__ import annotations

import shutil
from pathlib import Path

FILES = ("demos.py", "make_demos.py", "make_all.py", "pilot.py", "stories.py", "howdoi_more.py")
FOLDER = "demo-scripts"


def stage(root: Path, work: Path) -> int:
    """The demo scripts copied from root/videos to work/tests/demo-scripts (made afresh); how many were copied (0: none,
    the folder then removed so an old copy is never played)."""
    src, dest = root / "videos", work / "tests" / FOLDER
    have = [f for f in FILES if (src / f).is_file()]
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    if len(have) != len(FILES):
        return 0
    dest.mkdir(parents=True, exist_ok=True)
    for f in have:
        shutil.copy2(src / f, dest / f)
    return len(have)
