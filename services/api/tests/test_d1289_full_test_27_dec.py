"""D1289: the full test of 27 Dec 2026 (owner, 06:22: "8 tests have failed please check"). (1) A drop-down step picks the
option named exactly before one that begins with it: "model copies" chose "<copy> metamodel", so the name typed was not
its name. (2) The story's EA team answer points to a link ("Answer it" waits for a document, a link or a view). (3) The
demos keep as a note what a screen shows because of the run's own sign-in (Machine access, managed only by a person
signed in) or GitHub's limit. (4) The reports ask a dashboard again after Superset's own "threads can only be started
once". All test changes. What can be abused here: nothing: a test's choices, steps and notes."""

from __future__ import annotations

from eax.testing import demos_check as DC
from eax.testing import reports_check as R
from eax.testing import story as S


def test_the_exact_option_first():
    from pathlib import Path
    src = (Path(__file__).resolve().parents[1] / "eax" / "testing" / "ui_flows.py").read_text(encoding="utf-8")
    assert "pick = option_named(opts, s[\"option\"])" in src          # D1307: the choice by its name, before its kind


def test_the_story_answer_points_to_a_link():
    part = next(p for p in S.PARTS if p["title"] == "Northwind sets up its EA capability")
    sc = next(s for s in part["scenes"] if s["caption"].startswith("The type of team is answered"))
    steps = sc["steps"]
    link = next(i for i, s in enumerate(steps) if s.get("click") == "+ a link")
    answer = next(i for i, s in enumerate(steps) if s.get("click") == "Answer it")
    assert link < answer and any(s.get("fill") == "Link 1" for s in steps[link:answer])


def test_the_demos_note_what_the_runs_sign_in_cannot():
    assert DC.expected("red message: Credentials are managed by a person signed in, not with a credential. (EAX-API-403)")
    assert DC.expected("red message: GitHub refused: its limit on calls without a sign-in is reached until 00:42 UTC.")
    assert not DC.expected("red message: Something went wrong")


def test_superset_asked_again():
    assert R._superset_hiccup(500, '{"errors": [{"message": "threads can only be started once"}]}')
    assert not R._superset_hiccup(500, '{"errors": [{"message": "column x does not exist"}]}')
    assert not R._superset_hiccup(200, "threads can only be started once")
