"""D1344: Google Analytics on the public websites, only after the visitor agrees (owner, 28 Dec 2026, 21:46: "can we add
google analytics to all three sites?"; a consent banner chosen; G-ZEM69LY9F3 for the marketing website, 21:50:
G-DDR9HP8KTK for the documentation website; 21:55: G-D50VV8X7JV for the deploy website).

What can be abused: a visitor tracked without agreeing (nothing is loaded and no cookie set before Accept; Decline is
kept); tracking inside EA Explorer or on an intranet, where the same documentation is served (the file does nothing
unless the page is on github.io, and the deploy page's own copy inside EA Explorer has no tag at all); an inline script
the front door's Content-Security-Policy would refuse (the file is loaded, never inlined)."""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
JS = REPO / "docs" / "site" / "assets" / "analytics.js"


def _deploy():
    spec = importlib.util.spec_from_file_location("deploy_repo_d1344", REPO / "tools" / "deploy_repo.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(REPO / "tools"))
    sys.modules["deploy_repo_d1344"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_one_file_for_the_documentation_and_the_deploy_page():
    assert (REPO / "deploy" / "repo" / "analytics.js").read_bytes() == JS.read_bytes()


def test_each_site_has_its_own_measurement_id_and_only_on_github_io():
    js = JS.read_text(encoding="utf-8")
    assert '["/EA-Explorer-Web/", "G-ZEM69LY9F3"]' in js and '["/EA-Explorer/", "G-DDR9HP8KTK"]' in js
    assert '["/EA-Explorer-Deploy/", "G-D50VV8X7JV"]' in js
    assert js.index("/EA-Explorer-Deploy/") < js.index('["/EA-Explorer/"')
    assert js.index("/EA-Explorer-Web/") < js.index('["/EA-Explorer/"')          # the longer address is matched first
    assert r"github\.io$/.test(host)) return;" in js and "if (!ID) return;" in js


def test_nothing_is_loaded_before_accept_and_decline_is_kept():
    js = JS.read_text(encoding="utf-8")
    start = js[js.index("function start()"):]
    assert 'if (v === "yes") load();' in start and 'else if (v !== "no") banner();' in start
    assert 'yes.onclick = function () { set("yes"); box.remove(); load(); };' in js
    assert 'no.onclick = function () { set("no"); box.remove(); };' in js
    assert js.count("googletagmanager.com") == 1 and js.index("googletagmanager.com") > js.index("function load()")


def test_the_documentation_loads_it_from_a_file_on_every_page():
    src = (REPO / "tools" / "build_website.py").read_text(encoding="utf-8")
    assert "<script src=\"{asset('analytics.js')}\" defer></script>" in src
    assert src.count('("site.css", "site.js", "theme.js", "analytics.js")') == 2


def test_the_deploy_page_loads_it_and_its_copy_inside_ea_explorer_does_not():
    page = (REPO / "deploy" / "repo" / "index.html").read_text(encoding="utf-8")
    assert page.count('<script src="analytics.js" defer></script>') == 1
    d = _deploy()
    html = d.web_copy(guides_json="[]")[f"{d.WEB_DEPLOY}/index.html"].decode("utf-8")
    assert "analytics" not in html and re.search(r"</head>", html)
