"""Release 16.5 accepted as 16.5.0 (owner, 5 Dec 2026, 14:50: "lets accept 16.5, please give me steps so that all the
releases are done and we also upload the new files and publish new images"; D1101): the version, its database script
after 16.0.0's, its notes and the front pages say so."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
API = REPO / "services" / "api"


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def test_the_version_is_16_5_0():
    assert re.search(r'^version\s*=\s*"16\.5\.0"', _read(API / "version.toml"), re.MULTILINE)


def test_its_database_script_follows_16_0_0():
    py = _read(API / "migrations" / "versions" / "0135_release_16_5_0.py")
    assert 'revision = "0135_release_16_5_0"' in py and 'down_revision = "0134_release_16_0_0"' in py
    sql = _read(API / "migrations" / "sql" / "0135_release_16_5_0.sql")
    assert "('16.5.0', '0135_release_16_5_0'," in sql and "ON CONFLICT (version) DO NOTHING" in sql


def test_the_notes_and_front_pages_name_it():
    notes = _read(REPO / "releases" / "16.5.0.md")
    assert notes.startswith("# EA Explorer 16.5.0") and "Accepted by the owner on" in notes and "D1096 to D1101" in notes
    assert "**Status: version 16.5.0, accepted 5 Dec 2026.**" in _read(REPO / "README.md")
    assert "[16.5.0](releases/16.5.0.md)" in _read(REPO / "README.md")
    assert _read(REPO / "docs" / "capabilities.md").startswith("# What EA Explorer does today (version 16.5.0)")
