"""Every link of the EA Explorer website and the deploy page, checked (D1173; owner, 13 Dec 2026, 12:00: "write a script to
test every website link works in eax so that we can test published links").

    eax site links                        the published website and deploy page (GitHub Pages)
    eax site links --local                the website as built here (services/web/public/site), before it is pushed
    eax site links --no-outside           only the site's own pages, pictures and files, not the other sites they link
    python tools/site_links.py [the same options]

It starts at the website's home page and the deploy page, follows every link to a page of the same site (only those;
the other sites are checked, never crawled), and checks:
  - each page, picture, script, style and download of the site answers (200), and each #name it links to is on that page;
  - each link to another site answers (GitHub, YouTube, the tutorials' files on GitHub...): a 4xx or 5xx is a broken link;
    a site that refuses robots (403 or 429) is a warning, not a failure.
Python's own library only. The report goes to work/tests/site-links-<time>.md, with every broken link, the pages it is
on and what it answered; eax ends with 1 when any link is broken.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import html.parser
import posixpath
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://gauravvermaea.github.io/EA-Explorer/"
DEPLOY = "https://gauravvermaea.github.io/EA-Explorer-Deploy/"
LOCAL = ROOT / "services" / "web" / "public" / "site"
AGENT = "EA Explorer link check (eax site links)"
SKIP = ("mailto:", "javascript:", "tel:", "data:")
# answers that say "not a robot's" rather than "not there": warned about, never a failure
SOFT = {401, 403, 405, 429, 999}
# addresses that only work signed in, or after a person's choice: checked that they answer, any status below 500 is fine
LENIENT = ("https://codespaces.new/", "https://github.com/codespaces")


class _Links(html.parser.HTMLParser):
    """The links (href, src) and the ids of one HTML page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag, attrs):
        """Each tag of the page: the ids and anchors it names kept, and the links it holds."""
        a = dict(attrs)
        for k in ("id", "name"):
            if a.get(k) and (k == "id" or tag == "a"):
                self.ids.add(a[k])
        for k in ("href", "src"):
            v = (a.get(k) or "").strip()
            if v and not (tag == "link" and (a.get("rel") or "") in ("canonical", "alternate")) and \
                    not (tag == "meta"):
                self.links.append(v)


def parse(text: str) -> tuple[list[str], set[str]]:
    """The links and ids of a page (pure)."""
    p = _Links()
    p.feed(text)
    return p.links, p.ids


def _fetch(url: str, timeout: float = 30, want_body: bool = True) -> tuple[int, str, str]:
    """(status, final address, text) of an address: a GET, following redirects; status 0 when it cannot be reached."""
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            ctype = r.headers.get("Content-Type", "")
            body = r.read(4_000_000).decode("utf-8", "replace") if want_body and "html" in ctype else ""
            return r.status, r.geturl(), body
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception as e:  # noqa: BLE001 - a name that does not resolve, a timeout, a refused connection
        return 0, url, str(e)[:200]


def _local(base: Path):
    """A reader for the built folder: 'https://site/x.html' -> (200 or 404, text)."""
    def read(url: str, timeout: float = 30, want_body: bool = True) -> tuple[int, str, str]:
        rel = urllib.parse.unquote(urllib.parse.urlsplit(url).path)[len(urllib.parse.urlsplit(SITE).path):]
        f = base / (rel or "index.html")
        if f.is_dir():
            f = f / "index.html"
        if not f.is_file():
            return 404, url, ""
        return 200, url, f.read_text(encoding="utf-8", errors="replace") if want_body and f.suffix == ".html" else ""
    return read


def own(url: str, starts: list[str]) -> bool:
    """Whether an address is a page of the sites being checked (crawled), not another site (only checked)."""
    return any(url.startswith(s) for s in starts)


def check(starts: list[str], outside: bool = True, fetch=_fetch, workers: int = 12, say=print) -> dict:
    """Crawls the sites from their start pages; returns {pages, checked, broken: [(link, status, [pages])],
    warned: [...], missing_ids: [(link, page)]}."""
    seen_pages: set[str] = set()
    todo = list(starts)
    found: dict[str, set[str]] = {}            # every address linked -> the pages it is on
    ids: dict[str, set[str]] = {}               # a page -> its ids
    anchors: list[tuple[str, str, str]] = []    # (page, link, #name) of the site's own pages
    statuses: dict[str, int] = {}
    while todo:
        batch = [u for u in dict.fromkeys(todo) if u not in seen_pages]
        todo = []
        seen_pages.update(batch)
        with cf.ThreadPoolExecutor(max_workers=workers) as ex:
            for url, (status, final, text) in zip(batch, ex.map(fetch, batch), strict=True):
                statuses[url] = status
                if status != 200 or not text:
                    continue
                links, page_ids = parse(text)
                ids[url] = page_ids
                if url.endswith("/"):
                    ids[url + "index.html"] = page_ids
                for raw in links:
                    if raw.startswith(SKIP) or raw == "#":
                        continue
                    absu = urllib.parse.urljoin(final, raw)
                    base, _, frag = absu.partition("#")
                    if not base.startswith(("http://", "https://")):
                        continue
                    if own(base, starts) and base.endswith("/index.html"):   # a folder's page, read once
                        base = base[: -len("index.html")]
                    found.setdefault(base, set()).add(url)
                    if frag and own(base, starts):
                        anchors.append((url, base, frag))
                    if own(base, starts) and base not in seen_pages and _page_like(base):
                        todo.append(base)
        say(f"  {len(seen_pages)} page(s) read, {len(found)} address(es) linked so far")
    rest = [u for u in found if u not in statuses and (outside or own(u, starts))]
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        for url, (status, _final, _t) in zip(rest, ex.map(lambda u: fetch(u, 30, False), rest), strict=True):
            statuses[url] = status
    broken, warned = [], []
    for url, pages in sorted(found.items()):
        if url not in statuses:
            continue
        st = statuses[url]
        if st == 200 or (200 <= st < 400):
            continue
        if url.startswith(LENIENT) and 0 < st < 500:
            continue
        (warned if (st in SOFT and not own(url, starts)) else broken).append((url, st, sorted(pages)))
    missing_ids = [(f"{base}#{frag}", page) for page, base, frag in anchors
                   if base in ids and frag not in ids[base] and urllib.parse.unquote(frag) not in ids[base]]
    for start in starts:
        if statuses.get(start) != 200:
            broken.insert(0, (start, statuses.get(start, 0), ["(a start page)"]))
    return {"pages": len(seen_pages), "checked": len(statuses), "broken": broken, "warned": warned,
            "missing_ids": sorted(set(missing_ids))}


def _page_like(url: str) -> bool:
    """A page to read for its links (an HTML page or a folder), not a picture, a PDF or a download."""
    path = urllib.parse.urlsplit(url).path
    ext = posixpath.splitext(path)[1].lower()
    return ext in ("", ".html", ".htm")


def report(r: dict, where: str) -> str:
    """The report as Markdown (pure)."""
    out = [f"# Website links: {where}", "",
           f"{datetime.now(UTC).strftime('%Y-%m-%d %H:%M')} UTC. {r['pages']} page(s) read, {r['checked']} address(es) "
           f"checked: **{len(r['broken'])} broken**, {len(r['missing_ids'])} link(s) to a #name not on its page, "
           f"{len(r['warned'])} warning(s).", ""]
    if r["broken"]:
        out += ["## Broken", "", "| Link | Answered | On |", "|---|---|---|"]
        out += [f"| {u} | {st or 'no answer'} | {', '.join(p[:3])}{' …' if len(p) > 3 else ''} |" for u, st, p in r["broken"]]
        out.append("")
    if r["missing_ids"]:
        out += ["## A #name not on its page", "", "| Link | On |", "|---|---|"]
        out += [f"| {u} | {p} |" for u, p in r["missing_ids"]]
        out.append("")
    if r["warned"]:
        out += ["## Warnings (the other site refuses robots: open these by hand)", "", "| Link | Answered |", "|---|---|"]
        out += [f"| {u} | {st} |" for u, st, _p in r["warned"]]
        out.append("")
    return "\n".join(out) + "\n"


def main(argv: list[str], say=print) -> int:
    """eax site links [--local] [--no-outside] [--out <file>]: every link checked, a report written; 1 when one fails."""
    ap = argparse.ArgumentParser(prog="eax site links", description="Check every link of the website and the deploy page.")
    ap.add_argument("--local", action="store_true", help="the website as built here, not the published one")
    ap.add_argument("--no-outside", action="store_true", help="only the site's own pages and files")
    ap.add_argument("--out", default="", help="the report's file (default work/tests/site-links-<time>.md)")
    a = ap.parse_args(argv)
    if a.local:
        if not (LOCAL / "index.html").is_file():
            say("No website built here yet: eax site build first.")
            return 1
        starts, where = [SITE], f"the website as built here ({LOCAL.relative_to(ROOT)})"
        reader = _local(LOCAL)

        def fetch(url, timeout=30, want_body=True):
            return reader(url, timeout, want_body) if own(url, [SITE]) else _fetch(url, timeout, want_body)
    else:
        starts, where, fetch = [SITE, DEPLOY], "the published website and deploy page", _fetch
    say(f"Checking every link of {where}" + (" (the site's own only)" if a.no_outside else ", other sites too") + "...")
    t0 = time.time()
    r = check(starts, outside=not a.no_outside, fetch=fetch, say=say)
    text = report(r, where)
    out = Path(a.out) if a.out else ROOT / "work" / "tests" / f"site-links-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    say(f"{r['pages']} page(s), {r['checked']} address(es) in {time.time() - t0:.0f} s: {len(r['broken'])} broken, "
        f"{len(r['missing_ids'])} #name(s) missing, {len(r['warned'])} warning(s).")
    for u, st, pages in r["broken"][:25]:
        say(f"  BROKEN {st or 'no answer'}  {u}   (on {pages[0]}{' and more' if len(pages) > 1 else ''})")
    if len(r["broken"]) > 25:
        say(f"  ... and {len(r['broken']) - 25} more")
    say(f"Report: {out}")
    return 1 if r["broken"] or r["missing_ids"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
