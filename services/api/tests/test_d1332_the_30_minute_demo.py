"""D1332: the 30-minute demo on the websites (owner, 28 Dec 2026, 17:38: "The 30 min demo is uploaded to here -
https://youtu.be/N18JiQhTgUY I think that is the one we first need for building and changing the website. Please make
changes on all the websites"): first in Start here on the Videos page, first on the home page, on the features page
and the tutorials' first page, and a row in the GitHub page's links. Kept in the builder like the Lab's video, so a
videos.json made again from the owner's workbook never drops it."""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ID = "N18JiQhTgUY"


def _bw():
    spec = importlib.util.spec_from_file_location("build_website_demo_video", REPO / "tools/build_website.py")
    bw = importlib.util.module_from_spec(spec)
    sys.modules["build_website_demo_video"] = bw
    spec.loader.exec_module(bw)
    return bw


def test_the_demo_is_kept_in_the_builder():
    bw = _bw()
    assert bw.DEMO_VIDEO["id"] == ID and bw.DEMO_VIDEO["url"].endswith("watch?v=" + ID)
    assert bw._published()[bw.DEMO_VIDEO_KEY]["id"] == ID


def test_it_plays_on_the_home_features_and_tutorials_pages():
    bw = _bw()
    places = json.loads((REPO / "docs/site/video-places.json").read_text(encoding="utf-8"))["pages"]
    # after the two-minute film and The Story, Northwind (owner, 28 Dec 2026, 18:35: "The demo was supposed to be after northwind")
    assert places["index.html"] == ["01-introduction", "the-story", bw.DEMO_VIDEO_KEY, "the-lab"]
    assert places["features.html"][0] == bw.DEMO_VIDEO_KEY
    assert places["tutorials/index.html"] == [bw.DEMO_VIDEO_KEY]
    for out in ("index.html", "features.html", "tutorials/index.html"):
        got = bw._video_html(bw.Page(out, "x", "", out))
        assert f'data-video="{ID}"' in got and "<iframe" not in got, out


def test_it_is_after_northwind_in_start_here_on_the_videos_page():
    bw = _bw()
    start = bw._video_html(bw.Page("videos.html", "Videos", "", "videos.html"), []).split('id="overview"')[0]
    story, film = 'data-video="y3nf3lEmX08"', 'data-video="LA_mnN-Repo"'
    assert start.index(film) < start.index(story) < start.index(f'data-video="{ID}"')
    # three in one line (owner, 28 Dec 2026, 18:37: "Same for vidoes tab too"); the Lab's video in Overview
    assert start.count('class="video-player"') == 3 and 'class="video-grid three"' in start and "lZHBs1GXwKI" not in start


def test_the_github_page_links_it():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    links = readme.split("## Important links", 1)[1].split("\n## ", 1)[0]
    assert f"[youtu.be/{ID}](https://youtu.be/{ID})" in links and "30-minute demo" in links
