"""Release 19.6.1, the stabilisation release (owner, 28 Dec 2026, 21:14, D1338; accepted 1 Jan 2027, 16:21: "ok lets
accept this release"; D1392): the version, its database script (the newest, recording the version only, so
tools/release.py freeze takes it), the notes and the front pages.

What can be abused here: nothing new is run; the version only moves on, and an installation upgrades to it one
release at a time from 19.6.0 (D982)."""
from __future__ import annotations

import re
from pathlib import Path

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def test_the_version_is_19_6_1_or_later():
    m = re.search(r'^version\s*=\s*"(\d+)\.(\d+)\.(\d+)"', _read(API / "version.toml"), re.MULTILINE)
    assert m and tuple(int(x) for x in m.groups()) >= (19, 6, 1)


def test_its_database_script_follows_dr04_and_records_the_version_only():
    py = _read(API / "migrations" / "versions" / "0161_release_19_6_1.py")
    assert 'revision = "0161_release_19_6_1"' in py and 'down_revision = "0160_r19_9_dr04_counted_once"' in py
    sql = _read(API / "migrations" / "sql" / "0161_release_19_6_1.sql")
    assert "('19.6.1', '0161_release_19_6_1'," in sql and "ON CONFLICT (version) DO NOTHING" in sql
    body = "\n".join(ln for ln in sql.splitlines() if not ln.startswith("--"))
    assert re.findall(r"\b(CREATE|ALTER|DROP|DELETE|UPDATE)\b", body, re.I) == []


def test_the_notes_name_what_is_new_and_how_to_update():
    notes = " ".join(_read(REPO / "releases" / "19.6.1.md").split())
    assert notes.startswith("# EA Explorer 19.6.1")
    for words in ("the stabilisation release", "upgrades from 19.6.0", "setup-groups", "eax kill",
                  "eax publish-results", "On Linux, from a release before 19.6.0", "EA Explorer Lite",
                  "D1271 to D1394", "OCR off stays off"):
        assert words in notes, words


def test_the_front_pages_name_it():
    assert "**Latest release: [19.6.1](releases/19.6.1.md)**" in _read(REPO / "README.md")
    rel = _read(REPO / "releases" / "README.md")
    assert "| 19.6 | [19.6.1](19.6.1.md) |" in rel and "Now: version 19.6.1 (Release 19.6)" in " ".join(rel.split())
    assert rel.index("[19.6.0](19.6.0.md)") < rel.index("[19.6.1](19.6.1.md)")
    assert _read(REPO / "docs" / "capabilities.md").splitlines()[0].endswith("(version 19.6.1)")
