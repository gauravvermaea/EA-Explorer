"""Every guide has its own version number, and only the newest is kept (R15.1; owner, 21 Nov 2026, 14:41: "As each and
every guide changes please put version number on it and remove old ones"; D830).

A printed guide (docs/manuals/manuals.json) and a website Guide page (docs/site/guides) each have a version (1, 2, 3 ...),
the date it last changed and the EA Explorer version it was changed for, kept in docs/manuals/versions.json with a
fingerprint of its content. When a guide is made again, its content is fingerprinted: changed, its version goes up by
one and the date is today's; unchanged, nothing changes (and its PDF is not printed again).

A printed guide's file carries its version, documents/EA-Explorer-09-architects-v3.pdf, and printing it removes every
older file of that guide, so each guide is there once. The rule applies from the first time a guide is built again:
a guide not yet in versions.json starts at version 1.

Each guide printed is pushed to git on its own, after the owner has looked at it (owner, 2 Dec 2026, 12:13: "when we push
things to git especially the pdf's I want to do them one at a time"; D1064): git_commands() writes those commands.

Python's own library only: used by tools/build_manuals.py, tools/build_website.py, eax site and the dev check's tests.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = ROOT / "docs" / "manuals" / "versions.json"
DOCUMENTS = ROOT / "documents"
PRINTED = ROOT / "work" / "manuals" / "printed.json"   # what the last eax site pdfs printed, for its git commands

MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def today() -> str:
    """Today as the guides write a date: 2 Dec 2026."""
    d = datetime.date.today()
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def load(path: Path | None = None) -> dict:
    """docs/manuals/versions.json: {"guides": {id: entry}, "site-guides": {name: entry}}; empty when not made yet."""
    p = path or VERSIONS
    data = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    return {"guides": dict(data.get("guides") or {}), "site-guides": dict(data.get("site-guides") or {})}


def save(data: dict, path: Path | None = None) -> None:
    """Written sorted, with a newline at the end, so the file only changes where a guide did."""
    p = path or VERSIONS
    p.parent.mkdir(parents=True, exist_ok=True)
    out = {"guides": dict(sorted(data["guides"].items())), "site-guides": dict(sorted(data["site-guides"].items()))}
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def digest(*parts) -> str:
    """The fingerprint of what is given: text, bytes, or lists of them."""
    h = hashlib.sha256()

    def feed(x):
        if isinstance(x, (list, tuple)):
            for y in x:
                feed(y)
        elif isinstance(x, bytes):
            h.update(len(x).to_bytes(8, "big") + x)
        else:
            b = str(x).replace("\r\n", "\n").encode("utf-8")
            h.update(len(b).to_bytes(8, "big") + b)
    feed(list(parts))
    return h.hexdigest()


def guide_fingerprints(guide) -> tuple[str, dict[str, str]]:
    """A printed guide's fingerprint and each chapter's (by its title): its title, reader and purpose, and every section's
    title, summary, words and pictures. Never the version or the date, so printing it again changes neither."""
    chapters = {}
    for ch in guide.chapters:
        chapters[ch["title"]] = digest(ch["title"], [[s["title"], s.get("summary", ""), s.get("kind", ""), s["md"],
                                                      [p.read_bytes() for p in s.get("shots", [])],
                                                      s.get("missing", [])] for s in ch["sections"]])
    spec = guide.spec
    whole = digest(spec["title"], spec["audience"], spec["purpose"], list(chapters.items()))
    return whole, chapters


def next_entry(old: dict | None, fingerprint: str, chapters: dict[str, str], ea_version: str,
               date: str | None = None) -> tuple[dict, bool]:
    """The entry after this build, and whether the guide changed: unchanged, the entry as it was; changed (or new), the
    version one up, today's date, this EA Explorer version and the chapters that changed (every one for a new guide)."""
    if old and old.get("fingerprint") == fingerprint:
        return dict(old), False
    before = (old or {}).get("chapters") or {}
    changed = [t for t, f in chapters.items() if before.get(t) != f] if old else list(chapters)
    return {"version": int((old or {}).get("version", 0)) + 1, "date": date or today(), "for": ea_version,
            "fingerprint": fingerprint, "chapters": dict(chapters), "changed": changed}, True


def page_entry(old: dict | None, text: str, ea_version: str, date: str | None = None) -> tuple[dict, bool]:
    """A website Guide page's entry: its version goes up when its words change."""
    fp = digest(text)
    if old and old.get("fingerprint") == fp:
        return dict(old), False
    return {"version": int((old or {}).get("version", 0)) + 1, "date": date or today(), "for": ea_version,
            "fingerprint": fp}, True


def stamp(entry: dict) -> str:
    """What a cover, a footer and a page say: Version 3, 21 Nov 2026, for EA Explorer 8.0.0."""
    return f"Version {entry['version']}, {entry['date']}, for EA Explorer {entry['for']}"


def file_name(gid: str, version: int) -> str:
    """The PDF's file name for one version of a guide, for example EA-Explorer-09-architects-v3.pdf."""
    return f"EA-Explorer-{gid}-v{version}.pdf"


def files_of(folder: Path, gid: str) -> list[Path]:
    """Every PDF of one guide in a folder: its versions, and the file from before versions (EA-Explorer-<id>.pdf)."""
    if not folder.is_dir():
        return []
    pat = re.compile(rf"EA-Explorer-{re.escape(gid)}(?:-v\d+)?\.pdf")
    return sorted(p for p in folder.iterdir() if pat.fullmatch(p.name))


def remove_older(folder: Path, gid: str, keep: str) -> list[str]:
    """Every file of the guide but `keep` deleted; returns their names."""
    gone = []
    for p in files_of(folder, gid):
        if p.name != keep:
            p.unlink()
            gone.append(p.name)
    return gone


def current_file(gid: str, data: dict | None = None, folder: Path | None = None) -> str:
    """The guide's PDF as it is now: the file of its recorded version, else the one from before versions, else ""."""
    d = data if data is not None else load()
    f = folder or DOCUMENTS
    e = d["guides"].get(gid)
    if e and (f / file_name(gid, e["version"])).is_file():
        return file_name(gid, e["version"])
    old = f / f"EA-Explorer-{gid}.pdf"
    return old.name if old.is_file() else ""


def two_versions(folder: Path | None = None) -> dict[str, list[str]]:
    """Guides with more than one file in documents/: there must be one (R15.1)."""
    f = folder or DOCUMENTS
    seen: dict[str, list[str]] = {}
    if f.is_dir():
        for p in f.glob("EA-Explorer-*.pdf"):
            m = re.fullmatch(r"EA-Explorer-(\d\d-[a-z0-9-]+?)(?:-v\d+)?\.pdf", p.name)
            if m:
                seen.setdefault(m.group(1), []).append(p.name)
    return {g: sorted(n) for g, n in seen.items() if len(n) > 1}


def git_commands(printed: list[dict], site_version: str) -> list[str]:
    """The owner's git commands after eax site pdfs (D1064): each guide printed, added, committed and pushed on its own
    (its new file and the old one's removal, in documents/ and in the website's copy), then the rest in one commit."""
    out = []
    for g in printed:
        gid = g["id"]
        out += [f'git add -A -- "documents/EA-Explorer-{gid}*.pdf" '
                f'"services/web/public/site/manuals/EA-Explorer-{gid}*.pdf"',   # one copy, no version folder (D1113)
                f'git commit -m "R16.2: guide {gid.split("-")[0]}, {g["title"]}, version {g["version"]}"',
                "git push origin main"]
    if printed:
        out += ["git add -A", 'git commit -m "R16.2: the guides\' versions, their list and the website"',
                "git push origin main"]
    return out
