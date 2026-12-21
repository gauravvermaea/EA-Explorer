"""D1259: the upgrade test says plainly which upgrade it is testing (owner, 21 Dec 2026, 08:25: "When the upgrade tests
run, I am not clearn in logs what is going on. Can you clearly say 19.0.0 ===> 19.0.1 test, 19.0.0 ===> 19.0.5 with steps
19.0.1 => 19.0.2 and so on. Same for 18x line").

Before the first path: every path numbered. At each path: a banner with its number, from ===> to and its steps. At each
release up: "step n of m: a ===> b". At the end: each path's result by the same number.

What can be abused here: nothing; these are lines the test prints about itself.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import upgrade_test as UT  # noqa: E402


class _T:
    def __init__(self):
        self.results, self.upgrades = [], []


def _said(monkeypatch):
    lines = []
    monkeypatch.setattr(UT, "say", lambda s="", *a: lines.append(s))
    return lines


def test_a_path_reads_as_from_to_and_its_steps():
    assert UT.arrow(["19.0.1", "19.5.0"]) == "19.0.1 ===> 19.5.0"
    assert UT.arrow(["18.0.1", "19.0.0", "19.0.1", "19.5.0"]) == \
        "18.0.1 ===> 19.5.0   steps: 18.0.1 => 19.0.0 => 19.0.1 => 19.5.0"


def test_the_plan_banners_steps_and_results(monkeypatch):
    lines = _said(monkeypatch)
    t = _T()
    paths = [("19.0.1", "one release up", ["19.0.1", "19.5.0"]),
             ("19.0.0", "straight to the latest", ["19.0.0", "19.0.1", "19.5.0"]),
             ("19.0.0", "one release at a time", ["19.0.0", "19.0.1", "19.5.0"])]
    UT.plan(t, paths)
    assert "The upgrade paths this run tests (3):" in lines
    assert "  2. 19.0.0 ===> 19.5.0   steps: 19.0.0 => 19.0.1 => 19.5.0   (straight to the latest)" in lines

    def path(*_a):
        UT.hop(t, "19.0.0", "19.0.1")
        UT.hop(t, "19.0.1", "19.5.0")
        t.results.append({"name": "x", "ok": True})

    UT.proved(t, "19.0.1", "one release up", paths[0][2], lambda *_a: (UT.hop(t, "19.0.1", "19.5.0"),
                                                                              t.results.append({"name": "y", "ok": True})))
    UT.proved(t, "19.0.0", "straight to the latest", paths[1][2], path)
    assert "  UPGRADE PATH 1 of 3: 19.0.1 ===> 19.5.0   (one release up)" in lines
    assert "  ---- step 1 of 1: 19.0.1 ===> 19.5.0 ----" in lines
    assert "  UPGRADE PATH 2 of 3: 19.0.0 ===> 19.5.0   steps: 19.0.0 => 19.0.1 => 19.5.0   (straight to the latest)" in lines
    assert "  ---- step 1 of 2: 19.0.0 ===> 19.0.1 ----" in lines and "  ---- step 2 of 2: 19.0.1 ===> 19.5.0 ----" in lines
    lines.clear()
    UT.say_upgrades(t, "19.5.0")
    assert any(s.startswith("  1. passed") and "19.0.1 ===> 19.5.0   (one release up)" in s for s in lines)
    assert any(s.startswith("  2. passed") and "19.0.0 ===> 19.5.0   steps:" in s for s in lines)


def test_a_step_not_on_the_path_still_says_from_and_to(monkeypatch):
    lines = _said(monkeypatch)
    t = _T()
    t.route = ["19.0.0", "19.5.0"]
    UT.hop(t, "18.0.1", "19.0.0")
    assert lines == ["  ---- 18.0.1 ===> 19.0.0 ----"]


def test_every_upgrade_goes_through_the_step_heading():
    src = (REPO / "eaxcli/upgrade_test.py").read_text(encoding="utf-8")
    i = src.index("def step_up(")
    assert src.index("hop(t, cur, nxt)", i) < src.index("pull_runner(t, nxt)", i)
    assert "plan(t, [(frm, how, route) for frm, how, route, _fn, _a in todo])" in src
    assert src.count("plan(t, [(frm, how, route)") == 2                   # before a release and before publishing
