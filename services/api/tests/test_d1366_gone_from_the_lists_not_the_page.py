"""D1366: the discovery journey checks a removed source and a deleted project are gone from the lists (the tables), not
from the whole page: the page's status line names them ("Source <name> removed."). The server's full test, 30 Dec 2026:
step 21 (expect_not ...source super-admin): "still shows · it shows in: p: Source ... removed.". A test bug (D1199)."""

from __future__ import annotations

from pathlib import Path

from eax.testing import ui_flows as U

SCREEN = Path(__file__).resolve().parents[2] / "web" / "src" / "DiscoveryProjects.jsx"


def _journey() -> dict:
    return next(j for j in U.JOURNEYS if j["name"].startswith("enterprise discovery: a discovery project set up"))


def test_gone_is_looked_for_in_the_tables():
    gone = [s for s in _journey()["steps"] if "expect_not" in s]
    assert len(gone) == 2 and all(s.get("within") == "table" for s in gone)


def test_the_lists_are_tables_and_the_status_line_is_not():
    text = SCREEN.read_text(encoding="utf-8")
    assert text.count('<table className="grid-table') >= 2              # the projects, and a project's sources
    assert '{msg && <p className="status ok">{msg}</p>}' in text         # where "Source ... removed." shows
