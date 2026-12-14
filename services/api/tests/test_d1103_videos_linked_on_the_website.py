"""The videos linked back from the website and the application's documentation (Release 17, D1103; owner, 5 Dec 2026:
"Our how do I pages need to link to the YT videos"): docs/site/videos.json, written by videos/publish-videos.ps1, gives
each How do I page its "Watch the video on YouTube" and the Videos page its playlists; nothing shows before it has them."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("build_website_d1103", REPO / "tools/build_website.py")
W = importlib.util.module_from_spec(spec)
sys.modules["build_website_d1103"] = W
spec.loader.exec_module(W)


def _links(tmp_path, monkeypatch, data: dict) -> None:
    f = tmp_path / "videos.json"
    f.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(W, "VIDEOS", f)


def test_a_how_do_i_page_links_its_video(tmp_path, monkeypatch):
    _links(tmp_path, monkeypatch, {"videos": {"tag-a-model": "https://youtu.be/V1"}})
    page = W.Page("how-do-i/tag-a-model.html", "Tag a model", "Body", "how-do-i/index.html")
    got = W._video_html(page)
    assert 'href="https://youtu.be/V1"' in got and "Watch the video on YouTube" in got and 'rel="noopener"' in got


def test_a_page_without_its_video_shows_nothing(tmp_path, monkeypatch):
    _links(tmp_path, monkeypatch, {"videos": {}})
    assert W._video_html(W.Page("how-do-i/tag-a-model.html", "Tag a model", "Body", "how-do-i/index.html")) == ""
    assert W._video_html(W.Page("how-do-i/index.html", "How do I", "", "how-do-i/index.html")) == ""


def test_the_videos_page_lists_the_playlists(tmp_path, monkeypatch):
    _links(tmp_path, monkeypatch, {"videos": {}, "playlists": {
        "EA Explorer: Projects": "https://www.youtube.com/playlist?list=PL1", "Not a link": "javascript:alert(1)"}})
    got = W._video_html(W.Page("videos.html", "Videos", "", "videos.html"))
    assert "EA Explorer: Projects" in got and "list=PL1" in got and "javascript" not in got


def test_the_links_file_keeps_its_shape():
    data = json.loads((REPO / "docs/site/videos.json").read_text(encoding="utf-8"))
    assert isinstance(data.get("videos"), dict)
    assert all(v.startswith("https://") for v in data["videos"].values())


def test_the_videos_page_points_to_the_channel_and_its_sections():
    """Owner, 7 Dec 2026, 12:35: "Can you design the website page to point to this?"; 12:36: "I want this to be final as
    is and point to the channels" (D1112): the Videos page names the channel's sections and links the channel, with no
    "coming soon" anywhere."""
    page = (REPO / "docs/site/videos.md").read_text(encoding="utf-8")
    assert page.count("https://www.youtube.com/@ea-explorer-os") >= 2 and W.YOUTUBE == "https://www.youtube.com/@ea-explorer-os"
    for section in ("The Story", "Overview", "Explorer at work", "Guides", "How do I"):
        assert f"| {section} |" in page, section
    assert "coming soon" not in page.lower()
    assert "Coming soon" not in (REPO / "tools/build_website.py").read_text(encoding="utf-8").split("def _question", 1)[1].split("def _faq_html")[0]


def test_without_youtube_every_video_is_a_file_to_download(tmp_path, monkeypatch):
    # owner, 14 Dec 2026, 17:27: "in the website videos put if you cant access youtube all videos are in this link"
    _links(tmp_path, monkeypatch, {"videos": {"tag-a-model": "https://youtu.be/V1"}})
    assert W.VIDEO_FILES == "https://github.com/gauravvermaea/EA-Explorer-Videos"
    got = W._video_html(W.Page("videos.html", "Videos", "", "videos.html"), [])
    assert "Can't reach YouTube?" in got and f'href="{W.VIDEO_FILES}"' in got
    page = W._video_html(W.Page("how-do-i/tag-a-model.html", "Tag a model", "Body", "how-do-i/index.html"))
    assert f'href="{W.VIDEO_FILES}/tree/main/videos/how-do-i/tag-a-model"' in page and "Download the video" in page
