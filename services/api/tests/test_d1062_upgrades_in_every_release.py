"""The rest of Release 22 is no release of its own (D1062). Owner, 2 Dec 2026, 12:11: "I dont see any place for R 22
until we build new features. It will be a set of things we will have to do in every release please record this
decision". The upgrade stories not built in 14.9.0 leave the order to the end of development and are done in every
release that builds new features; what 14.9.0 accepted stays as it is."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DOCS = REPO / "docs"

MOVED = ["R22.2", "R22.3", "R22.4", "R22.6", "R22.7", "R22.8", "R22.9", "R22.11",
         "R22.13", "R22.14", "R22.15", "R22.16", "R22.17"]
ACCEPTED = ["R22.1", "R22.5", "R22.12", "R22.18", "R22.19"]


def _read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def _status(rows: dict[str, str], rid: str) -> str:
    return rows[rid].rstrip().rstrip("|").rsplit("|", 1)[-1].strip()


def _rows() -> dict[str, str]:
    rows = {}
    for line in _read("build-phases.md").splitlines():
        m = re.match(r"^\| (R22(?:\.\d+)?|Order) \|", line)
        if m:
            rows[m.group(1)] = line
    return rows


def test_the_decision_is_recorded_with_the_owners_words():
    dec = _read("decisions.md")
    row = next(line for line in dec.splitlines() if line.startswith("| D1062 |"))
    assert "I dont see any place for R 22 until we build new features" in row
    assert "every release that builds new features" in row
    assert dec.count("| D1062 |") == 1


def test_every_story_not_built_in_14_9_is_moved_to_every_release():
    rows = _rows()
    for rid in MOVED:
        status = _status(rows, rid)
        assert status.startswith("moved (D1062)"), (rid, status)
        assert "every release that builds new features" in status, rid


def test_no_story_still_waits_for_a_release_22():
    rows = _rows()
    for rid, line in rows.items():
        assert "carries on in Release 22" not in line, rid
        if rid.startswith("R22.") and rid not in ACCEPTED and rid != "R22.10":
            assert not _status(rows, rid).startswith("planned"), rid


def test_what_14_9_accepted_is_left_as_it_was():
    rows = _rows()
    for rid in ACCEPTED:
        status = _status(rows, rid)
        assert status.startswith("accepted 29 Nov 2026 in 14.9.0"), (rid, status)
        assert "D1062" not in status, rid


def test_the_exit_rule_is_kept_by_every_release():
    assert "every release that builds new features (D1062)" in _status(_rows(), "R22.10")


def test_the_order_names_no_release_22_to_come():
    order = _rows()["Order"]
    assert "D1062" in order
    assert "Release 15" in order
    next_part = _read("handover.md").split("## Next", 1)[1].split("##", 1)[0]
    assert "D1062" in next_part                                   # Release 15 closed since (D1069): the books are next
    assert "the rest of Release 22, upgrades" not in next_part


def test_the_todo_no_longer_has_release_22_to_place():
    todo = _read("todo.md")
    assert "Still to place: the rest of Release 22" not in todo
    assert "D1062" in todo
