"""Managed service and hosting shown where people see it first (owner, 15 Dec 2026, 14:20: "can it be a bit more in face
so people can see it quickly. Also post these on deploy page website, main website and deploy github. Have a tab Manged
installation or managed services as first one in deploy website"; D1202)."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LINKEDIN = "https://www.linkedin.com/in/gaurav-verma-2b8b141b/"
CONTACT = "Contact for Managed Service and Hosting options"


def _text(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8").replace("\r", "")


def test_the_deploy_page_has_managed_services_as_its_first_tile():
    page = _text("deploy/repo/index.html")
    tiles = page[page.index("const TILES = ["):page.index("];", page.index("const TILES = ["))]
    first = re.search(r'\{ id: "(\w+)", title: "([^"]+)"', tiles)
    assert first.group(1) == "managed" and first.group(2) == "Managed installation and services"
    assert 'web: true' in tiles.splitlines()[1] and 'tabs: ["managed"]' in tiles.splitlines()[1]
    assert '{ group: "Services", id: "managed",' in page and "page: () => renderManaged()" in page
    body = page[page.index("function renderManaged()"):page.index("function renderBooks()")]
    assert "${MANAGED}" in body and CONTACT in body and 'target="_blank" rel="noopener"' in body
    assert f'const MANAGED = "{LINKEDIN}";' in page


def test_ea_explorers_own_setup_page_leaves_it_out():
    page = _text("deploy/repo/index.html")
    assert "${TILES.filter((t) => !(IN_APP && t.web)).map(" in page
    assert page.count("const IN_APP = false; /*IN_APP*/") == 1          # made true in EA Explorer's own copy (D1030)


def test_the_deploy_repositorys_readme_has_it_on_top():
    readme = _text("deploy/repo/README.md")
    first = readme.split("\n\n", 1)[0]
    assert first.startswith("> **Managed installation and services:**") and f"[{CONTACT}]({LINKEDIN})" in first
    assert "# EA Explorer: deploy it" in readme


def test_the_website_has_it_in_every_top_bar_and_on_the_front_page():
    src = _text("tools/build_website.py")
    assert f'MANAGED = "{LINKEDIN}"' in src
    assert '<a class="launch-managed" href="{MANAGED}" target="_blank" rel="noopener">Managed service and hosting</a>' in src
    assert "{_deploy_button()}{_managed_button()}</div>" in src
    assert "a.launch-managed {" in _text("docs/site/assets/site.css")
    home = _text("docs/site/index.md")
    assert home.index("## Managed service and hosting") < home.index("## Install it")
    assert f"**[{CONTACT}]({LINKEDIN})**" in home


def test_the_github_home_page_shows_it_under_the_banner():
    readme = _text("README.md")
    top = [ln for ln in readme.split("# EA Explorer\n", 1)[0].splitlines() if ln.strip()]
    assert "github-banner.png" in top[0] and LINKEDIN in top[1] and CONTACT in top[1]
