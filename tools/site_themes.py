"""The application's themes for the websites (D1169; owner, 13 Dec 2026, 10:49: "give the site themes drowpdown like the
platform"; 11:02: "on all the sites both for core and deploy sites"): the same files the application ships
(services/api/eax/branding_themes), their colours and fonts as CSS on html[data-theme=<slug>], in the order and with the
names the application gives them (eax/branding.py BUILT_IN; a test keeps the two in step). Used by tools/build_website.py
(the website) and tools/deploy_repo.py (the deploy page). Python's own library only."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEMES_DIR = ROOT / "services" / "api" / "eax" / "branding_themes"
THEME_NAMES = {"standard": "Standard (light)", "dark": "Dark", "high-contrast": "High contrast", "corporate": "Corporate (muted)",
               **{t: t.capitalize() for t in ("blue", "red", "green", "teal", "purple", "orange", "rose", "indigo", "gold",
                                              "graphite", "navy", "sand")}}
STORE = "eax-site-theme"        # the browser's key: one choice for the website and the deploy page (the same origin)


def themes() -> list[tuple[str, str, str]]:
    """(slug, name, the :root block's declarations) for each theme there is, in the application's order."""
    out = []
    for slug, name in THEME_NAMES.items():
        f = THEMES_DIR / f"{slug}.css"
        m = re.search(r":root\s*\{([^}]*)\}", f.read_text(encoding="utf-8")) if f.is_file() else None
        if m:
            out.append((slug, name, " ".join(m.group(1).split())))
    return out


def _declared(body: str, prop: str) -> str:
    """A CSS property's value in a rule's body ("" when it has none), read without a regular expression (SonarQube
    python:S8786, the full test of 15 Dec 2026: ':\\s*([^;]+);' could backtrack)."""
    i = body.find(prop + ":")
    if i < 0:
        return ""
    j = body.find(";", i)
    return body[i + len(prop) + 1:j].strip() if j > 0 else ""


def themes_css(alias: dict[str, str] | None = None) -> str:
    """Each theme on html[data-theme=<slug>]; alias names a page's own variable for a theme's (the deploy page calls
    --quiet --muted). Nothing chosen: the page's own colours."""
    out = []
    for slug, _name, body in themes():
        dark = "color-scheme: dark" in body
        extra = ("--warn: #ffcf7a; --warn-soft: #3a2e14;" if dark else
                 "--warn: #8a4b00; --warn-soft: #fff4d6; color-scheme: light;")
        for theirs, ours in (alias or {}).items():
            got = _declared(body, theirs)
            if got:
                extra += f" {ours}: {got};"
        out.append(f'html[data-theme="{slug}"] {{ {body} {extra} }}')
        fam = _declared(body, "font-family")
        if fam:
            out.append(f'html[data-theme="{slug}"], html[data-theme="{slug}"] body {{ font-family: {fam}; }}')
    out.append('html[data-theme="high-contrast"] a { text-decoration: underline; }')
    out.append('html[data-theme="high-contrast"] :focus-visible { outline: 3px solid #ff8c00; outline-offset: 2px; }')
    return "\n".join(out) + "\n"


def themes_json() -> str:
    """[[slug, name], ...] for a page's picker."""
    return json.dumps([[s, n] for s, n, _b in themes()], ensure_ascii=False)
