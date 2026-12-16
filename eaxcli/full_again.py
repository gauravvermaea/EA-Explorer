"""The full test again, only what is needed (D1209; owner, 16 Dec 2026, 09:36: "As this testing takes almost half a day we
need to have a mechanism to clean restart and only test what failed in command line or something", "or what is new").

  eax test full --failed    the last full test's summary read (work/tests/full-<time>/summary.json): only its steps that
                            failed run again (the self-test step as `eax test failed`, its failed checks only, in fresh
                            test data); each step that passed is listed as passed then, not run again
  eax test full --new       only what is new since the last full test: the dev check (every unit test, the new ones
                            with them) and the self-test's journeys that were not there then (each full test keeps the
                            list of its journeys in journeys.json beside its summary), nothing else
  eax clean-restart-full-test --failed | --new    the clean restart first, then the same

A release still needs one whole full test: these are for fixing and checking again in between, and their summary page
says which steps were not run."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

FLAGS = ("--failed", "--new")
SNAPSHOT = "journeys.json"


def last_full(tests: Path) -> dict | None:
    """The newest full test's summary (work/tests/full-<time>/summary.json) with its folder, or None."""
    best = None
    for f in sorted(tests.glob("full-*/summary.json")) if tests.is_dir() else []:
        try:
            s = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(s, dict) and isinstance(s.get("steps"), list):
            best = {**s, "_folder": f.parent}
    return best


def failed_steps(summary: dict) -> set[str]:
    """The titles of the steps that failed in that full test."""
    return {str(s.get("title")) for s in summary.get("steps") or [] if not s.get("passed")}


def not_again(title: str, summary: dict) -> tuple[str, bool, str]:
    """A step that passed in that full test, listed without being run (it counts as passed, and says so)."""
    return title, True, f"passed in {summary.get('folder') or summary['_folder'].name}: not run again (--failed)"


def journey_keys(root: Path) -> list[str]:
    """Every journey's --journey key, read from the self-test's own list (ui_flows.py has no imports beyond the standard
    library, so it is read here as it is, never copied)."""
    path = root / "services" / "api" / "eax" / "testing" / "ui_flows.py"
    spec = importlib.util.spec_from_file_location("eax_ui_flows_keys", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return sorted({mod.key(j) for j in mod.JOURNEYS})


def keep_journeys(folder: Path, root: Path) -> None:
    """The journeys this full test had, kept beside its summary: what --new compares with next time."""
    (folder / SNAPSHOT).write_text(json.dumps(journey_keys(root), indent=0), encoding="utf-8")


def new_journeys(summary: dict, root: Path) -> list[str]:
    """The journeys there now that were not in that full test. Refused when it kept no list (a full test before 19.6)."""
    kept = summary["_folder"] / SNAPSHOT
    if not kept.is_file():
        raise ValueError(f"The last full test ({summary['_folder'].name}) kept no list of its journeys (full tests from "
                         "Release 19.6 keep one): run a whole full test once, then --new works.")
    before = set(json.loads(kept.read_text(encoding="utf-8")))
    return [k for k in journey_keys(root) if k not in before]


def self_test_args(new: list[str]) -> list[str]:
    """The self-test's options for --new: each new journey by its key (only they run, the rest of the self-test not)."""
    out: list[str] = []
    for k in new:
        out += ["--journey", k]
    return out
