"""EA Explorer's own mark on the browser tab and in the top bar, of the application and of the website (owner, 6 Dec 2026:
"Add it to the icon in url and the web page"; 7 Dec 2026, 13:15: "Add now"; D1114). The organisation's logo and icon
(System admin > Branding, R5.7-B1) still take their place in the application."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("build_website_d1114", REPO / "tools/build_website.py")
W = importlib.util.module_from_spec(spec)
sys.modules["build_website_d1114"] = W
spec.loader.exec_module(W)

ICONS = ("favicon.svg", "favicon-32.png", "favicon.ico", "apple-touch-icon.png")
APP = REPO / "services/web/public"
SITE_ASSETS = REPO / "docs/site/assets"


def test_the_icons_are_in_the_application_and_the_website_the_same_files():
    assert W.ICONS == ICONS
    for name in ICONS:
        app, site = (APP / name).read_bytes(), (SITE_ASSETS / name).read_bytes()
        assert app == site, name                               # one mark, not two that drift apart
        assert 0 < len(app) < 200_000, name                    # small: no large file in git
    assert (APP / "favicon.svg").read_text(encoding="utf-8").lstrip().startswith("<svg")
    assert (APP / "favicon.ico").read_bytes()[:4] == b"\x00\x00\x01\x00"          # a real .ico
    assert (APP / "favicon-32.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_the_application_names_its_icons_in_index_html():
    page = (REPO / "services/web/index.html").read_text(encoding="utf-8")
    assert '<link rel="icon" href="/favicon.svg" type="image/svg+xml" />' in page
    assert 'href="/favicon-32.png"' in page and 'href="/favicon.ico"' in page and 'href="/apple-touch-icon.png"' in page


def test_the_top_bar_shows_the_mark_and_the_organisations_logo_replaces_it():
    src = (REPO / "services/web/src/branding.jsx").read_text(encoding="utf-8")
    assert 'export const OWN_MARK = "/favicon.svg";' in src
    assert '<img src={b.logo || OWN_MARK} alt="" className="brand-logo" />' in src
    # the organisation's icon goes on every icon link, so the browser never keeps EA Explorer's
    assert "document.querySelectorAll(\"link[rel~='icon']\")" in src and "for (const link of links) { link.href = url;" in src


def test_every_website_page_has_the_icon_and_the_mark_in_its_header():
    pages = W.collect()
    for out in ("index.html", "how-do-i/back-up-now.html"):
        page = next(p for p in pages if p.out == out)
        html = W.render(page, pages, {})
        rel = "" if "/" not in out else "../"
        assert f'<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">' in html
        assert f'<link rel="apple-touch-icon" href="{rel}assets/apple-touch-icon.png">' in html
        assert f'<a class="brand" href="{rel}index.html"><img src="{rel}assets/favicon.svg" alt="">EA Explorer</a>' in html
    assert f'<link rel="icon" href="{W.SITE_URL}assets/favicon.svg"' in W.moved_page()


def test_the_build_writes_the_icons():
    made: dict = {}
    W.build(write=False, made=made)
    for name in ICONS:
        assert made[f"assets/{name}"] == (SITE_ASSETS / name).read_bytes()
    css = (SITE_ASSETS / "site.css").read_text(encoding="utf-8")
    assert ".brand img { width: 28px; height: 28px;" in css
