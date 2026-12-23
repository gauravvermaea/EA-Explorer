"""Release 19.6.0 (owner, 22 Dec 2026, 18:36: "write the script for pushing next release"; asked, answered: the
version 19.6.0, tagged now, what the full test finds fixed in the next one; D1266): the version, its database script
(the newest, recording the version only, so tools/release.py freeze takes it), the notes and the front pages.

What can be abused here: nothing new is run; the version only moves on, and an installation upgrades to it one
release at a time from 19.5.0 (D982)."""
from __future__ import annotations

import re
from pathlib import Path

API = Path(__file__).resolve().parents[1]
REPO = API.parents[1]


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def test_the_version_is_19_6_0_or_later():
    m = re.search(r'^version\s*=\s*"(\d+)\.(\d+)\.(\d+)"', _read(API / "version.toml"), re.MULTILINE)
    assert m and tuple(int(x) for x in m.groups()) >= (19, 6, 0)


def test_its_database_script_follows_xml_exchange_and_records_the_version_only():
    py = _read(API / "migrations" / "versions" / "0155_release_19_6_0.py")
    assert 'revision = "0155_release_19_6_0"' in py and 'down_revision = "0154_r19_8_xml_exchange"' in py
    sql = _read(API / "migrations" / "sql" / "0155_release_19_6_0.sql")
    assert "('19.6.0', '0155_release_19_6_0'," in sql and "ON CONFLICT (version) DO NOTHING" in sql
    body = "\n".join(ln for ln in sql.splitlines() if not ln.startswith("--"))
    assert re.findall(r"\b(CREATE|ALTER|DROP|DELETE|UPDATE)\b", body, re.I) == []


def test_the_notes_name_what_is_new_and_how_to_update():
    notes = " ".join(_read(REPO / "releases" / "19.6.0.md").split())
    assert notes.startswith("# EA Explorer 19.6.0")
    for words in ("Architecture trade-offs", "Models in XML", "The security fixes", "upgrades from 19.5.0",
                  "lxml", "TOGAF and ArchiMate books", "D1248 to D1269"):
        assert words in notes, words


def test_the_front_pages_name_it():
    assert "**Latest release: [19.6.0](releases/19.6.0.md)**" in _read(REPO / "README.md")
    rel = _read(REPO / "releases" / "README.md")
    assert "| 19.6 | [19.6.0](19.6.0.md) |" in rel and "Now: version 19.6.0 (Release 19.6)" in " ".join(rel.split())
    assert rel.index("| 19.5 |") < rel.index("| 19.6 |")
    assert _read(REPO / "docs" / "capabilities.md").splitlines()[0].endswith("(version 19.6.0)")
