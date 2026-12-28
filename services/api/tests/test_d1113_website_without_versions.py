"""The website without a release in its addresses (owner, 7 Dec 2026, 12:42: "can the websites remove version number on
them in the URL? Is that needed, It keeps changing links"; 12:43: "version number in the website is enough"; 12:44: "not
in URL"; D1113): one copy at services/web/public/site, every address the same from one release to the next, the release
named in each page's footer, and an address from before (…/16.5.0/…) opening the same page."""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("build_website_d1113", REPO / "tools/build_website.py")
W = importlib.util.module_from_spec(spec)
sys.modules["build_website_d1113"] = W
spec.loader.exec_module(W)


def _html(out: str) -> str:
    pages = W.collect()
    page = next(p for p in pages if p.out == out)
    return W.render(page, pages, {})


def test_the_site_is_one_folder_with_no_release_in_it():
    assert W.OUT == W.SITE
    src = (REPO / "tools/build_website.py").read_text(encoding="utf-8")
    assert "shutil.rmtree(SITE)" in src and "front_page(" not in src and "point_old_copies(" not in src


def test_a_pages_address_carries_no_release():
    page = _html("how-do-i/back-up-now.html")
    assert f'<link rel="canonical" href="{W.SITE_URL}how-do-i/back-up-now.html">' in page
    assert f'content="{W.SITE_URL}how-do-i/back-up-now.html"' in page
    assert f'data-version="{W.version()}">Version {W.version()}</span>' in page          # the release, on the page
    assert '<body data-root="../">' in page                     # site.js opens #to= pages from the home page only


def test_the_home_page_still_opens_a_page_named_after_its_hash():
    home = _html("index.html")
    assert '<body data-root="">' in home and f'href="{W.SITE_URL}index.html"' in home
    js = (REPO / "docs/site/assets/site.js").read_text(encoding="utf-8")
    assert "window.location.replace(to[1])" in js and '"..") < 0' in js and '"//") < 0' in js   # a page of the site only
    assert not re.search(r"<script(?![^>]*\bsrc=)(?![^>]*application/ld\+json)", home)   # no script in the page (the CSP); structured data is data, never run (D1334)


def test_the_sitemap_has_no_release():
    rows = W.sitemap(W.collect())
    assert f"<loc>{W.SITE_URL}how-do-i/back-up-now.html</loc>" in rows
    assert not re.search(r"EA-Explorer/\d+\.\d+\.\d+/", rows)


def test_an_address_from_before_opens_the_same_page():
    moved = W.moved_page()
    assert r"(?:\d+\.\d+\.\d+(?:-rc\.\d+)?|dev)\/(.*)$" in moved and "m[1] + (m[2] || \"index.html\")" in moved
    assert '<meta name="robots" content="noindex">' in moved and W.SITE_URL in moved


def test_the_application_reads_the_guides_without_a_release_folder():
    docs = (REPO / "services/web/src/Documentation.jsx").read_text(encoding="utf-8")
    assert "fetch(`/site/manuals/manuals.json`" in docs and "encodeURIComponent(version)}/" not in docs
    mcp = (REPO / "services/api/eax/mcp_docs.py").read_text(encoding="utf-8")
    assert "f\"/site/manuals/{g['pdf']}\"" in mcp and "/site/{D.__version__}" not in mcp
