"""D1165 (owner, 12 Dec 2026, 15:18: "I expelictly asked you to do this"): the setup guide "Host names, DNS and DR"
(D1163) was asked for as a PDF but put in no printed guide. It is now a chapter of the Install guide (03) and of Site
pairing for hot-standby DR (13). And a new setup guide can no longer be left out of the print unnoticed: each one is in
a printed guide, or named here as not printed yet."""

from __future__ import annotations

import json
from pathlib import Path

from eaxcli import setup as S

REPO = Path(__file__).resolve().parents[3]
MANUALS = json.loads((REPO / "docs/manuals/manuals.json").read_text(encoding="utf-8"))["manuals"]
NOT_PRINTED_YET = {"backups", "db-checks", "lite"}      # before D1165; each to be given a printed guide


def _books_with(page: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for m in MANUALS:
        for c in m["chapters"]:
            if any(s.split("#")[0] == f"page:{page}" for s in c["sources"]):
                out.setdefault(m["id"], []).append(c["title"])
    return out


def test_the_dns_guide_is_in_the_install_guide_and_the_site_pairing_guide():
    books = _books_with("docs/guides/dns.md")
    assert books.get("03-install") == ["Host names, DNS and DR"]
    assert books.get("13-site-pairing") == ["The DR site's name and DNS"]


def test_every_setup_guide_is_printed_or_named_as_not_yet():
    missing = [g["id"] for g in S.GUIDES if g["id"] not in NOT_PRINTED_YET and not _books_with(f"docs/guides/{g['id']}.md")]
    assert missing == [], f"setup guides in no printed guide (docs/manuals/manuals.json): {missing}"
