"""A note for the next Claude, checked in (owner, 8 Dec 2026, 15:13: "put it in a seperate folder not work. because work
can be deleted", "Why shouldnt we check it in?"; D1125): claude/continuity.md is in the repository, CLAUDE.md points to
it first, and it carries the rules a new session must keep."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
NOTE = REPO / "claude" / "continuity.md"


def test_the_note_is_there_and_claude_md_points_to_it_first():
    assert NOTE.is_file()
    claude = (REPO / "CLAUDE.md").read_text(encoding="utf-8")
    assert "(claude/continuity.md)" in claude
    assert claude.index("claude/continuity.md") < claude.index("(AGENTS.md)")


def test_contributing_points_to_the_note():
    """Others can continue the work too (owner, 8 Dec 2026, 15:15: "then others can continue with myu work")."""
    assert "(claude/continuity.md)" in (REPO / "CONTRIBUTING.md").read_text(encoding="utf-8")


def test_the_note_carries_the_rules_and_the_release_steps():
    text = " ".join(NOTE.read_text(encoding="utf-8").split())
    for words in ("Write code only", "one question at a time", "Never see or handle the Docker Hub token",
                  "TOGAF template files", "Publish images", "EA-Explorer-Lite.exe", "deploy_repo.py", "D1125"):
        assert words in text, words


def test_the_note_is_not_kept_in_an_ignored_folder():
    ignored = (REPO / ".gitignore").read_text(encoding="utf-8").split()
    assert "claude/" not in ignored and "/claude/" not in ignored
