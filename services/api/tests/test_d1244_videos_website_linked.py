"""D1244: the videos' own website (GitHub Pages of EA-Explorer-Videos) linked from the code repository's table of
places and from the main website (owner, 19 Dec 2026, 06:59: "videos have uploaded to git, please put the githubio
website also on code github table and core website").

What can be abused here: nothing; two links to a page of the owner's own, opened in a new tab without access to this
page (rel="noopener")."""

from __future__ import annotations

import importlib.util
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SITE = "https://gauravvermaea.github.io/EA-Explorer-Videos/"


def test_the_code_repositorys_table_lists_it():
    readme = (REPO / "README.md").read_text(encoding="utf-8").replace("\r", "")
    table = readme[readme.index("| What | Where |"):readme.index("\n\n", readme.index("| What | Where |"))]
    assert f"| The videos website: every video to watch in your browser, without YouTube | [gauravvermaea.github.io/EA-Explorer-Videos]({SITE}) |" in table
    assert table.index("The videos website") < table.index("The videos to download")
    assert f"on [the videos website]({SITE})" in readme


def _site():
    spec = importlib.util.spec_from_file_location("build_website", REPO / "tools" / "build_website.py")
    w = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w)
    return w


def test_the_main_website_links_it_on_the_videos_page_and_every_footer():
    src = (REPO / "tools" / "build_website.py").read_text(encoding="utf-8")
    assert f'VIDEO_SITE = "{SITE}"' in src
    videos = src[src.index("def _videos_page"):src.index("secs = {", src.index("def _videos_page"))]
    assert 'href="{VIDEO_SITE}" target="_blank" rel="noopener"' in videos and "Can\\'t reach YouTube?" in videos
    foot = src[src.index('<footer class="foot">'):src.index("</footer>")]
    assert '<a href="{VIDEO_SITE}" target="_blank" rel="noopener">Videos without YouTube ↗</a>' in foot
    assert foot.index("Videos on YouTube") < foot.index("Videos without YouTube")
