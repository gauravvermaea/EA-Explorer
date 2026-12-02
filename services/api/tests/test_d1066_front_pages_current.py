"""The front pages kept current (owner, 2 Dec 2026, 12:36: "can you please also update homepage md file and other md
files"; D1066). docs/index.md lists every document in docs/ and links nothing that is gone; README.md says Release 15
is in progress and tagged once, at the end (12:37: "we will tag in the end"); AGENTS.md carries the rules of
D1062 to D1066."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DOCS = REPO / "docs"
INDEX = (DOCS / "index.md").read_text(encoding="utf-8")
README = (REPO / "README.md").read_text(encoding="utf-8")
AGENTS = (REPO / "AGENTS.md").read_text(encoding="utf-8")


def test_the_index_lists_every_document():
    missing = [p.name for p in sorted(DOCS.glob("*.md")) if p.name != "index.md" and f"]({p.name})" not in INDEX]
    assert not missing, f"docs/index.md does not list: {missing}"


def test_the_index_links_nothing_that_is_gone():
    links = set(re.findall(r"\]\(([^)#\s]+\.md)\)", INDEX))
    gone = sorted(link for link in links if not (DOCS / link).resolve().is_file())
    assert not gone, f"docs/index.md links to files that are not there: {gone}"


def _row(release: str) -> str:
    return next(ln for ln in README.splitlines() if ln.startswith(f"| {release} |"))


def test_the_readme_says_release_15_is_in_progress():
    assert "in progress: started 2 Dec 2026" in _row("15")
    assert "tagged once, at the end" in _row("15")
    assert "Now:\r\nRelease 15, started 2 Dec 2026" in README or "Now:\nRelease 15, started 2 Dec 2026" in README


def test_the_readme_no_longer_calls_the_merged_releases_planned():
    for release in ("16", "17", "18", "19", "23"):
        assert "in Release 15" in _row(release), release
    assert "D1062" in _row("22 (rest)")
    assert "after Release 15" in _row("24")


def test_agents_carries_the_new_rules():
    for words in ("D1062", "D1064", "D1065", "D1066", "Ended 2 Dec 2026: Release 15 started"):
        assert words in AGENTS, words


def test_no_tag_is_made_for_a_part_of_release_15():
    row = next(ln for ln in (DOCS / "decisions.md").read_text(encoding="utf-8").splitlines() if ln.startswith("| D1066 |"))
    assert "we will tag in the end" in row and "no version, tag or GitHub release is made for a part" in row
