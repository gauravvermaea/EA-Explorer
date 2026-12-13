"""D1173: eax site links checks every link of the published website and deploy page (owner, 13 Dec 2026, 12:00: "write
a script to test every website link works in eax so that we can test published links")."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("site_links_d1173", REPO / "tools/site_links.py")
L = importlib.util.module_from_spec(spec)
sys.modules["site_links_d1173"] = L
spec.loader.exec_module(L)

S = L.SITE
PAGES = {
    S: (200, '<h1 id="top">Home</h1><a href="a.html#steps">A</a> <a href="b.html">B</a> <img src="shots/x.png"> <a href="https://out.example/ok">o</a>'
             '<a href="https://out.example/gone">g</a> <a href="https://robots.example/">r</a> <a href="mailto:x@y">m</a>'
             '<a href="#top">top</a> <link rel="canonical" href="https://elsewhere.example/">'),
    S + "a.html": (200, '<h2 id="steps">Steps</h2><a href="index.html">home</a><a href="c.pdf">PDF</a>'),
    S + "b.html": (200, '<a href="a.html#nowhere">to a name not there</a>'),
    S + "shots/x.png": (200, ""),
    S + "c.pdf": (404, ""),
    "https://out.example/ok": (200, ""),
    "https://out.example/gone": (404, ""),
    "https://robots.example/": (429, ""),
}


def _fetch(url, timeout=30, want_body=True):
    st, text = PAGES.get(url, (404, ""))
    return st, url, text


def test_links_and_ids_are_read_from_a_page():
    links, ids = L.parse('<a id="x" href="a.html">a</a><img src="p.png"><link rel="canonical" href="c"><meta content="z">')
    assert links == ["a.html", "p.png"] and ids == {"x"}


def test_it_crawls_its_own_pages_and_only_checks_the_others():
    r = L.check([S], fetch=_fetch, workers=2, say=lambda *a: None)
    broken = {u: st for u, st, _p in r["broken"]}
    assert broken == {S + "c.pdf": 404, "https://out.example/gone": 404}           # a missing download, a dead link
    assert [u for u, _st, _p in r["warned"]] == ["https://robots.example/"]          # refuses robots: a warning
    assert r["missing_ids"] == [(S + "a.html#nowhere", S + "b.html")]               # #steps is there, #nowhere is not
    assert r["pages"] == 3 and "https://elsewhere.example/" not in str(r)             # canonical and mailto skipped; #top is there
    on = dict((u, p) for u, _st, p in r["broken"])
    assert on[S + "c.pdf"] == [S + "a.html"]                                           # the pages a broken link is on


def test_no_outside_checks_the_site_only():
    r = L.check([S], outside=False, fetch=_fetch, workers=2, say=lambda *a: None)
    assert [u for u, _st, _p in r["broken"]] == [S + "c.pdf"] and not r["warned"]


def test_a_start_page_that_does_not_answer_is_broken():
    r = L.check([S + "missing/"], fetch=_fetch, workers=1, say=lambda *a: None)
    assert r["broken"][0][0] == S + "missing/" and r["broken"][0][2] == ["(a start page)"]


def test_the_report_and_eax_site_links(tmp_path):
    r = L.check([S], fetch=_fetch, workers=2, say=lambda *a: None)
    text = L.report(r, "the test site")
    assert "**2 broken**" in text and "| https://out.example/gone | 404 |" in text and "## Warnings" in text
    cli = (REPO / "eaxcli/site_cli.py").read_text(encoding="utf-8")
    assert 'if what == "links":' in cli and "site_links.py" in cli and "site build|check|shots|pdfs|links" in cli
    assert L.SITE == "https://gauravvermaea.github.io/EA-Explorer/" and L.DEPLOY.endswith("/EA-Explorer-Deploy/")


def test_a_codespaces_link_may_ask_for_sign_in():
    """The Lab's Launch link (D1171) answers only to a signed-in person: any answer below 500 is fine there."""
    pages = {S: (200, f'<a href="{L.LENIENT[0]}x">lab</a>'), L.LENIENT[0] + "x": (401, "")}
    r = L.check([S], fetch=lambda u, t=30, w=True: (*pages.get(u, (404, ""))[:1], u, pages.get(u, (0, ""))[1]),
                workers=1, say=lambda *a: None)
    assert not r["broken"] and not r["warned"]
