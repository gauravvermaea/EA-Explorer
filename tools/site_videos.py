"""The website's videos, from the owner's workbook (D1169; owner, 13 Dec 2026, 10:44: "With what has been published you
can start updating the website. We will update it everyday ... You can link videos in its own embeded player so that
people do not have to goto youtube"; 10:46: "put all the related videos with the books"; "Have the story video on home
page and 2 minute exporer on home page too"; 10:47: "we have videos for roels etc, features etc Can we embed them in the
right pages"; "the How do I's will have specfici videos as we publish them").

The workbook, videos/EA Explorer YouTube videos.xlsx (the owner's, in the ignored videos/ folder), has a sheet for each
kind of video and a URL for each one published. Read with Python's own library (a workbook is a zip of XML files):

  Guide                one or more printed guides per video (its "Guide(s)" column: 01-overview, ...)
  How DO I             the How do I page's name is the video's file name (accept-a-delivery.mp4)
  EA Explorer at work  the short stories (01-introduction.mp4 ...) and The Story (Northwind), with no file name
  Overview Videos      a title and its address, no header

docs/site/videos.json is written from it on every `eax site build` (and committed, so a build without the workbook, on
GitHub or in a test, makes the same site). The pages are static HTML with the addresses written in; the videos stay
on YouTube and are embedded (owner, 13 Dec 2026, 10:58). docs/site/video-places.json says which page shows which video, beyond the
How do I pages and the printed guides, which find their own. A video plays in the page (youtube-nocookie.com, only
once its play button is pressed, so nothing is fetched from YouTube before that); every player also links to YouTube.
"""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WORKBOOK = ROOT / "videos" / "EA Explorer YouTube videos.xlsx"
VIDEOS = ROOT / "docs" / "site" / "videos.json"
PLACES = ROOT / "docs" / "site" / "video-places.json"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "p": "http://schemas.openxmlformats.org/package/2006/relationships"}
# guides that are one book in parts: each part shows every video of the set (owner, 13 Dec 2026, 10:46: "put all the
# related videos with the books. This can have both the videos in all 4 places")
SERIES = ("architects-bible",)
STORY = "The Story"
ID = re.compile(r"(?:[?&]v=|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})(?![A-Za-z0-9_-])")


def youtube_id(url: str) -> str:
    """The video's id in any of YouTube's addresses (watch?v=, youtu.be/, embed/), or "" when there is none."""
    m = ID.search(url or "")
    return m.group(1) if m else ""


def _col(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_workbook(path: Path) -> dict[str, list[list[str]]]:
    """Every sheet's rows as text, by the sheet's name: the cells' values as Excel shows them (numbers as written)."""
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        shared = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).findall("p:Relationship", NS)}
        out: dict[str, list[list[str]]] = {}
        for sh in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS).findall("m:sheet", NS):
            target = rels[sh.get(f"{{{NS['r']}}}id")].lstrip("/")
            target = target if target.startswith("xl/") else f"xl/{target}"
            rows = []
            for row in ET.fromstring(z.read(target)).iter(f"{{{NS['m']}}}row"):
                cells: dict[int, str] = {}
                for c in row.findall("m:c", NS):
                    kind, v = c.get("t"), c.find("m:v", NS)
                    if kind == "s" and v is not None:
                        text = shared[int(v.text)]
                    elif kind == "inlineStr":
                        text = "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))
                    else:
                        text = v.text if v is not None and v.text is not None else ""
                    cells[_col(c.get("r"))] = text.strip()
                rows.append([cells.get(i, "") for i in range(max(cells) + 1)] if cells else [])
            out[sh.get("name")] = rows
        return out


def _after_header(rows: list[list[str]], first: str) -> tuple[dict[str, int], list[list[str]]]:
    """The sheet's columns by their header (the row whose first cell is `first`), and the rows under it."""
    for i, r in enumerate(rows):
        if r and r[0] == first:
            return {h.strip().lower(): n for n, h in enumerate(r) if h.strip()}, rows[i + 1:]
    return {}, []


def _get(row: list[str], cols: dict[str, int], name: str) -> str:
    n = cols.get(name)
    return row[n].strip() if n is not None and n < len(row) else ""


def _title(t: str) -> str:
    """The title without the channel's own ending (" | EA Explorer", " | EA Explorer guide")."""
    # read without a regular expression: the one it had could backtrack on a long title (SonarQube python:S8786, the full
    # test of 15 Dec 2026)
    s = t.rstrip()
    for tail in ("EA Explorer guide", "EA Explorer"):
        if s.endswith(tail) and s[:-len(tail)].rstrip().endswith("|"):
            return s[:-len(tail)].rstrip()[:-1].strip()
    return t.strip()


def _video(title: str, url: str) -> dict | None:
    vid = youtube_id(url)
    return {"title": title, "url": f"https://www.youtube.com/watch?v={vid}", "id": vid} if vid else None


def from_workbook(sheets: dict[str, list[list[str]]]) -> dict:
    """What has been published, from the workbook: How do I videos by page, guide videos by guide, every video by its
    name (a file name without .mp4, or an Overview video's title) and the Videos page's sections in order."""
    named: dict[str, dict] = {}
    sections: list[dict] = []
    howdoi: dict[str, str] = {}
    guides: dict[str, list[dict]] = {}
    story: list[str] = []
    work: list[str] = []
    for name, rows in sheets.items():
        low = name.strip().lower()
        if low.startswith("how do i"):
            cols, body = _after_header(rows, "#")
            for r in body:
                f, v = _get(r, cols, "file name"), _video(_title(_get(r, cols, "title")), _get(r, cols, "url"))
                if f and v:
                    page = Path(f).stem
                    howdoi[page] = v["url"]
                    named[page] = v
        elif low == "guide":
            cols, body = _after_header(rows, "#")
            for r in body:
                v = _video(_title(_get(r, cols, "title")), _get(r, cols, "url"))
                if not v:
                    continue
                named[Path(_get(r, cols, "file name")).stem or v["id"]] = v
                for gid in (g.strip() for g in _get(r, cols, "guide(s)").split(",") if g.strip()):
                    guides.setdefault(gid, []).append(v)
        elif "at work" in low:
            cols, body = _after_header(rows, "#")
            for r in body:
                f = _get(r, cols, "file name")
                v = _video(_title(_get(r, cols, "title")), _get(r, cols, "url"))
                if not v:
                    continue
                key = Path(f).stem if f else "the-story"
                named[key] = v
                (work if f else story).append(key)
        elif low.startswith("overview"):
            keys = []
            for r in rows:
                cells = [c for c in r if c]
                url = next((c for c in cells if youtube_id(c)), "")
                title = next((c for c in cells if c != url), "")
                v = _video(_title(title), url) if url and title else None
                if v:
                    named[v["title"]] = v
                    keys.append(v["title"])
            if keys:
                sections.append({"title": "Overview", "about": "EA Explorer in a few minutes: what it is and what it does",
                                 "videos": keys})
    # one book in parts: every part shows the videos of them all
    for s in SERIES:
        parts = sorted(g for g in guides if s in g)
        allv = [v for g in parts for v in guides[g]]
        uniq = list({v["id"]: v for v in allv}.values())
        for g in parts:
            guides[g] = uniq
    out_sections = []
    if story:
        out_sections.append({"title": STORY, "about": "Northwind Insurance modernises claims: an architecture vision "
                             "from the first sign-in to the board's approval", "videos": story})
    out_sections += sections
    if work:
        out_sections.append({"title": "EA Explorer at work", "about": "Short stories of people at work in EA Explorer, "
                             "one for each role", "videos": work})
    return {"videos": dict(sorted(howdoi.items())), "guides": dict(sorted(guides.items())), "named": named,
            "sections": out_sections}


def refresh(path: Path = WORKBOOK, out: Path = VIDEOS) -> str:
    """docs/site/videos.json made again from the workbook when it is there; what happened, in a line ("" when nothing
    changed). The playlists and the note it had are kept. A workbook that cannot be read (Excel has it locked for a
    moment, or a sheet changed shape) leaves the file as it was and says so."""
    if not path.is_file():
        return ""
    try:
        got = from_workbook(read_workbook(path))
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, ET.ParseError) as exc:
        return f"the videos were not read from {path.name} ({exc}): the website keeps the ones it had"
    try:
        old = json.loads(out.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    new = {"about": ("The published videos, made from videos/EA Explorer YouTube videos.xlsx by eax site build "
                     "(tools/site_videos.py, D1169); do not edit by hand."),
           "playlists": old.get("playlists") or {}, **got}
    text = json.dumps(new, indent=1, ensure_ascii=False) + "\n"
    if out.is_file() and out.read_text(encoding="utf-8") == text:
        return ""
    out.write_text(text, encoding="utf-8", newline="\n")
    n = len(got["named"])
    shown = out.relative_to(ROOT).as_posix() if out.is_relative_to(ROOT) else str(out)
    return f"{n} published video(s) read from {path.name} into {shown}"


def load(out: Path = VIDEOS) -> dict:
    """docs/site/videos.json as it is ({} when it is missing or cannot be read)."""
    try:
        data = json.loads(out.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def places(path: Path = PLACES) -> dict[str, list[str]]:
    """Which page shows which videos: {the page's address in the site: [video names]} (docs/site/video-places.json)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: [v for v in vs if isinstance(v, str)] for k, vs in (data.get("pages") or {}).items() if isinstance(vs, list)}
