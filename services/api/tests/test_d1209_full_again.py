"""D1209 (owner, 16 Dec 2026, 09:36: "As this testing takes almost half a day we need to have a mechanism to clean restart
and only test what failed in command line or something", "or what is new"): eax test full --failed runs again only the
steps that failed in the last full test (the self-test as eax test failed); --new only what is new since it (the dev
check and the journeys that were not there); clean-restart-full-test passes either on."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import full_again as A  # noqa: E402
from eaxcli import main as M  # noqa: E402

SRC = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")


def _full(tests: Path, name: str, steps: list[tuple[str, bool]]) -> Path:
    folder = tests / name
    folder.mkdir(parents=True)
    (folder / "summary.json").write_text(json.dumps({"folder": name, "steps": [
        {"title": t, "passed": p, "why": "" if p else "ended with 1"} for t, p in steps]}), encoding="utf-8")
    return folder


def test_the_last_full_test_and_what_failed_in_it(tmp_path):
    assert A.last_full(tmp_path) is None
    _full(tmp_path, "full-20261215T221532Z", [("dev check", True), ("self-test", False)])
    _full(tmp_path, "full-20261216T190000Z", [("dev check", True), ("self-test", True), ("DR drill", False)])
    (tmp_path / "full-20261217T000000Z").mkdir()                      # a folder with no summary yet: not taken
    last = A.last_full(tmp_path)
    assert last["folder"] == "full-20261216T190000Z" and last["_folder"].name == "full-20261216T190000Z"
    assert A.failed_steps(last) == {"DR drill"}
    assert A.not_again("SonarQube scan", last) == ("SonarQube scan", True,
                                                   "passed in full-20261216T190000Z: not run again (--failed)")


def test_with_failed_a_step_that_passed_is_not_run(tmp_path, capsys):
    last = A.last_full(tmp_path) or {"folder": "full-x", "_folder": tmp_path, "steps": []}
    ran = []
    try:
        M.AGAIN["redo"], M.AGAIN["before"] = {"DR drill"}, last
        skipped = M.full_step("SonarQube scan", lambda: ran.append("sonar"))
        again = M.full_step("DR drill", lambda: ran.append("dr") or 0)
    finally:
        M.AGAIN["redo"], M.AGAIN["before"] = None, None
    assert ran == ["dr"] and skipped[1] is True and "not run again" in skipped[2] and again == ("DR drill", True, "")
    assert "passed last time, not run again" in capsys.readouterr().out
    assert M.full_step("dev check", lambda: 0) == ("dev check", True, "")        # a full test as before


def test_new_is_what_was_not_there(tmp_path):
    keys = A.journey_keys(REPO)
    assert "commits" in keys and "phase documents" in keys and len(keys) == len(set(keys))
    folder = _full(tmp_path, "full-20261216T190000Z", [("self-test", True)])
    last = A.last_full(tmp_path)
    with pytest.raises(ValueError, match="kept no list of its journeys"):
        A.new_journeys(last, REPO)
    (folder / A.SNAPSHOT).write_text(json.dumps([k for k in keys if k not in ("commits", "data out")]), encoding="utf-8")
    assert A.new_journeys(last, REPO) == ["commits", "data out"]
    assert A.self_test_args(["commits", "data out"]) == ["--journey", "commits", "--journey", "data out"]
    A.keep_journeys(folder, REPO)
    assert A.new_journeys(last, REPO) == []


def test_main_wires_it_in():
    body = SRC.split('last = "full" in rest and "--ci" not in rest', 1)[1].split("elif command ==", 1)[0]
    assert 'again = "--failed" if "--failed" in rest else "--new" if "--new" in rest else ""' in body
    assert "rest = [a for a in rest if a not in full_again.FLAGS]" in body
    assert 'part = last and (narrowed(rest) or again == "--new")' in body          # --new: no backups, DR or upgrades
    assert 'self_args = ["failed", "--version", version()]' in body                # the self-test's failed checks only
    assert 'AGAIN["redo"], AGAIN["before"] = redo, before' in body
    assert "full_again.keep_journeys(folder, ROOT)" in SRC                       # every full test keeps its journeys
    # clean-restart-full-test passes every -- option on to test full, these two with them
    assert 'step = ["test", "full", *[a for a in rest if a.startswith("--") and a not in ("--certificate", "--password")]]' in SRC


def test_the_help_and_the_screen_say_it():
    help_text = (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "$ {eax} test full --failed" in help_text and "$ {eax} test full --new" in help_text
    assert "$ {eax} clean-restart-full-test --failed" in help_text and "[--failed|--new]" in help_text
    assert '"--failed/--new"' in (REPO / "eaxcli" / "commands.py").read_text(encoding="utf-8")
