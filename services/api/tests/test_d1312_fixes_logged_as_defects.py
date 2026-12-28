"""D1312: the fixes of 27 Dec 2026 are logged in GitHub as defects (bugs), not features.

The owner, 27 Dec 2026, 19:32: "ensure these are logged into github as defects". D1307, D1308, D1310 and D1311 and
their todo items fixed things that were wrong (a test choosing the wrong model, a report that could not be drawn and a
test that passed it, answers the browser let go of, a red banner for a part switched off). Their titles now begin
"Fix:", which the GitHub log reads as a bug for a decision (BUG) and, new here, for a todo item too (FIX).
What can be abused: nothing; how an issue is labelled.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools"))

import github_log as G  # noqa: E402


def test_fix_at_the_start_is_a_defect():
    assert G.FIX.match("Fix: no red banner") and G.FIX.match("fixed: x") and G.FIX.match("Fix : x")
    assert not G.FIX.match("A fix for x") and not G.FIX.match("Fixture for x")


def test_the_four_decisions_are_bugs():
    kinds = {e.key: e.kind for e in G.decisions(REPO)}
    assert all(kinds[k] == "bug" for k in ("D1307", "D1308", "D1310", "D1311")), kinds
    assert kinds["D1306"] == "feature"                    # new tests, not a defect


def test_their_todo_items_are_bugs():
    items = {e.title: e for e in G.todo(REPO)}
    fixes = [t for t in items if t.startswith("Fix:")]
    for start in ('Fix: the "model copies" journey', "Fix: reports: a chart that cannot be drawn",
                  "Fix: reports: an answer the browser could not keep", "Fix: no red banner for ClamAV switched off"):
        (title,) = [t for t in fixes if t.startswith(start)]
        assert items[title].kind == "bug" and items[title].done, title


def test_an_ordinary_done_item_is_still_a_feature(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "todo.md").write_text("# To do\n\n## Things\n\n- [x] **A new screen** (owner, 27 Dec 2026): done.\n"
                                               "- [x] **Fix: the screen's save** (owner, 27 Dec 2026): done.\n",
                                               encoding="utf-8")
    got = {e.title: e.kind for e in G.todo(tmp_path, rels=[])}
    assert got == {"A new screen": "feature", "Fix: the screen's save": "bug"}
