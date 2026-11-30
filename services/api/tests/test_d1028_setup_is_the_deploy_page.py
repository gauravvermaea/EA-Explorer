"""D1028 (owner, 30 Nov 2026, 21:16: "can the tools -> Setup be in line with our deployment page and viceversa. The two
need to be in sync ... Overall both need to be identical and show full aspects. Both should link to guides where
applicable"): one deploy page, made by tools/deploy_repo.py for the deploy repository and for EA Explorer itself
(System admin > Tools > Setup), with the setup guides in it and the guides linked from each kind of work."""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _tool():
    spec = importlib.util.spec_from_file_location("deploy_repo_d1028", ROOT / "tools/deploy_repo.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---------------------------------------------------------------- one page, two places
def test_eax_explorers_copy_of_the_deploy_page_is_the_deploy_repositorys_page():
    """services/web/public/deploy/ is exactly what tools/deploy_repo.py --web makes now (eax dev check makes it first)."""
    dr = _tool()
    for rel, data in dr.web_copy().items():
        assert (ROOT / rel).read_bytes() == data, f"{rel} is out of date: python tools/deploy_repo.py --web"


def test_the_page_in_eax_explorer_runs_its_script_from_a_file():
    """The screens' Content-Security-Policy runs scripts only from files (script-src 'self'): no inline script."""
    html = (ROOT / "services/web/public/deploy/index.html").read_text(encoding="utf-8")
    assert '<script src="deploy.js"></script>' in html and "<script>" not in html
    assert " onclick=" not in html and " onchange=" not in html
    js = (ROOT / "services/web/public/deploy/deploy.js").read_text(encoding="utf-8")
    assert js.startswith('"use strict";') and "render();" in js
    assert not re.search(r"\{\{[A-Z_]+\}\}", js)                       # every placeholder filled (Docker's {{.Names}} stay)


def test_both_pages_hold_the_same_guides_as_eax_setup():
    from eaxcli import setup as S
    dr = _tool()
    got = json.loads(dr.setup_guides_json())
    assert [g["id"] for g in got] == [g["id"] for g in S.GUIDES]
    assert all(g["doc"] == f"guides/setup/{g['id']}.md" for g in got)
    page = dr.fill_page((ROOT / "deploy/repo/index.html").read_text(encoding="utf-8"), "9.9.9", dr.setup_guides_json())
    assert "/*{{SETUP_GUIDES}}*/" not in page and '"id":"forgotten"' in page and "{{VERSION}}" not in page
    js = (ROOT / "services/web/public/deploy/deploy.js").read_text(encoding="utf-8")
    assert '"id":"forgotten"' in js and '"id":"certificates"' in js


def test_the_guides_json_cannot_end_the_script_early():
    dr = _tool()
    assert "</" not in dr.setup_guides_json()


def test_the_deploy_repository_gets_the_written_setup_guides():
    dr = _tool()
    files = dr.setup_guide_files()
    for p in (ROOT / "docs/guides").glob("*.md"):
        assert files[f"guides/setup/{p.name}"] == p.read_bytes()


def test_a_page_without_its_script_is_refused(tmp_path, monkeypatch):
    dr = _tool()
    (tmp_path / "deploy/repo/downloads").mkdir(parents=True)
    (tmp_path / "deploy/repo/index.html").write_text("<html><body>no script</body></html>", encoding="utf-8")
    monkeypatch.setattr(dr, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="no <script> block"):
        dr.web_copy("1.0.0", "[]")


def test_the_basic_install_is_there_for_the_page_in_eax_explorer():
    """From inside EA Explorer GitHub cannot be reached (connect-src 'self'): the page falls back to downloads/ beside it."""
    dr = _tool()
    files = dr.web_copy()
    cmd = files["services/web/public/deploy/downloads/ea-explorer-basic.cmd"]
    assert b"\r\n" in cmd and b"\n" not in cmd.replace(b"\r\n", b"")      # cmd.exe needs Windows line ends
    assert not re.search(rb"\{\{[A-Z_]+\}\}", files["services/web/public/deploy/downloads/ea-explorer-basic.sh"])


def test_the_tool_says_what_it_needs(capsys):
    dr = _tool()
    assert dr.main([]) == 2 and "--web" in capsys.readouterr().out
    assert dr.main(["--web", "--check"]) == 0 and "would change" in capsys.readouterr().out


# ---------------------------------------------------------------- the Setup tab shows it
def test_the_setup_tab_shows_the_deploy_page():
    tab = (ROOT / "services/web/src/SetupGuides.jsx").read_text(encoding="utf-8")
    assert 'export const DEPLOY_PAGE = "/deploy/index.html";' in tab and "<iframe" in tab
    assert "gauravvermaea.github.io/EA-Explorer-Deploy" in tab
    assert 'can("system.operate")' in tab                       # IT Admins and Super Admins, as before
    nginx = (ROOT / "services/web/nginx/default.conf.template").read_text(encoding="utf-8")
    assert "location /deploy/ {" in nginx and "try_files $uri $uri/index.html =404;" in nginx
    css = (ROOT / "services/web/src/styles.css").read_text(encoding="utf-8")
    assert ".setup-deploy-frame {" in css


def test_eax_dev_check_makes_the_page_first():
    from eaxcli import dev_cli
    assert ("deploy page", ["py", "tools/deploy_repo.py", "--web"], dev_cli.ROOT) in dev_cli.makers("py", local_yaml=False)


def test_links_open_outside_the_frame_and_the_guides_are_linked_from_each_kind_of_work():
    page = (ROOT / "deploy/repo/index.html").read_text(encoding="utf-8")
    assert "const EMBEDDED =" in page and 'window.open(a.href, "_blank", "noopener")' in page
    assert 'id: "guides", guides: [' in page and "function guidesLine(id)" in page
    for tile in ("basic", "advanced", "backup", "dr", "upgrade", "cloud", "commands", "jenkins", "test"):
        assert f'{{ id: "{tile}", guides: [' in page, tile
    readme = (ROOT / "deploy/repo/README.md").read_text(encoding="utf-8")
    assert "guides/setup/" in readme and "System admin > Tools > Setup" in readme


def test_the_written_guides_point_at_the_page():
    from eaxcli import setup as S
    assert "System Admin > Tools > Setup > Setup guides > A laptop" in S.markdown("laptop")


def test_the_page_runs_in_a_browser_stand_in():
    """services/web/tests/deploy_page.test.mjs: every tile and every guide draws, values fill the commands."""
    node = shutil.which("node")
    if not node:
        pytest.skip("no node here")
    out = subprocess.run([node, str(ROOT / "services/web/tests/deploy_page.test.mjs")], capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stdout[-3000:] + out.stderr[-2000:]
