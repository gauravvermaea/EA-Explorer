"""eax publish-results <folder>: a full test run on another computer (a test server), published from this one
(D1363; owner, 30 Dec 2026, 15:36: "when the test is run on the server, I want to copy the results on this laptop and
then publish it to website").

The server runs the full test with EAX_FULL_PUBLISH=0 (it has no GitHub sign-in, and pushes nothing). Here, the folder
named is where its results can be read: the server's EA Explorer folder as this computer reaches it (a mapped drive, Z:\\EA-Explorer),
its work\\tests folder, one run's full-<time> folder, or a folder they were copied into (scp). From there each run's
summary (full-<time>/summary.json), with its summary page and failure list, is copied into this folder's work/tests (for
reading; never in git), and the run's public copy made into releases/tests as the full test makes it (D1301: figures and
step names, never a log, a file name or a host). Then the newest run is published as the full test publishes its own
(D1325): eax site build, the test report and the website committed apart, pushed. --no-push copies and records only.

What can be abused: what goes to a public website. Only the public copy is published, made by the same code as a run of
this computer's own; the folder named is only read; nothing is run from it.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .core import ROOT, WORK, Failure, say

COPIED = ("summary.json", "index.html", "failures.md", "failures.json", "journeys.md")   # read here; small


def runs_in(source: Path) -> list[Path]:
    """The full test runs in a folder: itself (one run), its full-<time> folders, or those of its work/tests."""
    from .published_tests import RUN
    source = Path(source)
    if RUN.match(source.name) and (source / "summary.json").is_file():
        return [source]
    for tests in (source, source / "tests", source / "work" / "tests"):
        if tests.is_dir():
            found = sorted((p for p in tests.iterdir() if p.is_dir() and RUN.match(p.name)
                            and (p / "summary.json").is_file()), key=lambda p: p.name)
            if found:
                return found
    return []


def copy_run(run: Path, tests: Path) -> Path:
    """A run's summary, summary page and failures copied into this computer's work/tests/<the run's name>."""
    to = tests / run.name
    to.mkdir(parents=True, exist_ok=True)
    for name in COPIED:
        if (run / name).is_file():
            shutil.copyfile(run / name, to / name)
    return to


def main(rest: list[str], root: Path = ROOT, work: Path = WORK, publish=None) -> int:
    """eax publish-results <folder> [--no-push] (--from before the folder is taken too)."""
    from . import published_tests
    args = list(rest)
    push = "--no-push" not in args
    args = [a for a in args if a not in ("--no-push", "--from")]
    if len(args) != 1 or args[0].startswith("--"):
        raise Failure(r"Usage: eax publish-results <folder> [--no-push]   (e.g. eax publish-results Z:\EA-Explorer)")
    source = Path(args[0])
    if not source.is_dir():
        raise Failure(f"No folder {source}: is the server's drive connected? (or copy its work/tests here and name that)")
    found = runs_in(source)
    if not found:
        raise Failure(f"No full test run in {source} (a folder full-<time> with summary.json, in work/tests): has the "
                      "full test finished there?")
    tests, reports = work / "tests", root / "releases" / "tests"
    kept = None
    for run in found:
        copy_run(run, tests)
        summary = json.loads((run / "summary.json").read_text(encoding="utf-8"))
        kept = published_tests.record(summary, reports) or kept
        say(f"  {run.name}: copied to work/tests" + (f", recorded as {kept.relative_to(root).as_posix()}" if kept else
                                                       " (no release number: not for the website)"))
    newest = json.loads((found[-1] / "summary.json").read_text(encoding="utf-8"))
    if not push:
        say("Copied and recorded; nothing published (--no-push). eax site build shows them; commit releases/tests and "
            "the website to publish.")
        return 0
    public = published_tests.public(newest)
    if kept is None or not public:
        say("Nothing to publish: the newest run here has no release number.", "yellow")
        return 0
    from . import publish_run
    ok, what = (publish or publish_run.publish)(newest, reports / f"{public['run']}.json")
    say(f"  {'ok    ' if ok else 'FAILED'} publish the results: {what}", "green" if ok else "red")
    return 0 if ok else 1
