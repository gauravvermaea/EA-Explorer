"""The books of Release 15 (D1070): the project types guide, scenario planning and Monte Carlo, discovery, and the
Architect's Bible in four parts are printed guides 27 to 33; the Bible's screens are in its chapters (each chapter's
How do I pages, with their pictures), not in an appendix (owner, 2 Dec 2026, 15:39: "screens can be part of
documentation", "not appendix")."""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
BOOKS = {
    "27-project-types": "project-types-guide.md",
    "28-scenario-planning-and-monte-carlo": "scenario-planning-and-monte-carlo-with-your-ai.md",
    "29-discovery": "discovery-with-your-ai.md",
    "30-architects-bible-1-project": "architects-bible-1-in-a-project.md",
    "31-architects-bible-2-model": "architects-bible-2-in-a-model.md",
    "32-architects-bible-3-library-and-ai": "architects-bible-3-library-and-ai.md",
    "33-architects-bible-4-worked-examples": "architects-bible-4-worked-examples.md",
}


def guides():
    """The printed guides by id."""
    return {g["id"]: g for g in json.loads((REPO / "docs/manuals/manuals.json").read_text(encoding="utf-8"))["manuals"]}


def headings(name):
    """The ## headings of a book's source."""
    text = (REPO / "docs/manuals/new" / name).read_text(encoding="utf-8")
    return [h.strip() for h in re.findall(r"(?m)^## (.+)$", text)]


def test_every_book_is_a_printed_guide_made_from_its_own_source():
    """Each book is in the list, and every chapter is a ## section of its own file."""
    g = guides()
    for gid, name in BOOKS.items():
        assert gid in g, gid
        heads = headings(name)
        for ch in g[gid]["chapters"]:
            first = ch["sources"][0]
            assert first.startswith(f"new:docs/manuals/new/{name}#"), first
            assert first.split("#", 1)[1] in heads, first


def test_the_bibles_screens_are_in_its_chapters():
    """Every part of the Bible carries How do I pages (screens with pictures) inside its chapters, and each exists."""
    g = guides()
    pages = {p.stem for p in (REPO / "docs/site/how-do-i").glob("*.md")}
    for gid in ("30-architects-bible-1-project", "31-architects-bible-2-model", "32-architects-bible-3-library-and-ai",
                "33-architects-bible-4-worked-examples"):
        shown = [n for ch in g[gid]["chapters"] for s in ch["sources"] if s.startswith("howdoi:pages=")
                 for n in s.split("=", 1)[1].split(",")]
        assert len(shown) >= 10, gid
        assert not [n for n in shown if n not in pages], gid


def test_no_screen_appendix():
    """No book has an appendix of screens: the owner asked for them in the chapters."""
    for name in BOOKS.values():
        assert not [h for h in headings(name) if h.lower().startswith("appendix")], name


def test_a_page_that_does_not_exist_is_not_a_screen():
    """A How do I name that is not a page is not counted as one (the check above would fail on it)."""
    pages = {p.stem for p in (REPO / "docs/site/how-do-i").glob("*.md")}
    assert "make-a-cup-of-tea" not in pages and "commit-your-changes" in pages
