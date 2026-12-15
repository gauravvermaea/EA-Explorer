"""The GitHub home page: a banner, badges and who it is for added on top, nothing taken away (owner, 15 Dec 2026, 13:56:
"please do not remove anything from existing github home page. It needs to stay as is. Whatever you want add on top
before the current content"; D1201)."""

from __future__ import annotations

import struct
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
README = (REPO / "README.md").read_text(encoding="utf-8")
BANNER = REPO / "docs" / "images" / "github-banner.png"


def test_the_banner_is_first_and_is_there():
    assert README.lstrip().startswith('<p align="center"><img src="docs/images/github-banner.png"')
    head = BANNER.read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", head[16:24]) == (1280, 640)        # GitHub's social preview size


def test_the_badges_and_who_it_is_for_come_before_the_old_page():
    top = README.split("# EA Explorer\n", 1)[0].replace("\r", "")
    for badge in ("Licence: AGPL-3.0", "Latest release", "Try it in the Lab", "Website"):
        assert f"[![{badge}]" in top, badge
    assert "**Who it is for:**" in top and "**Why:**" in top


def test_the_old_page_is_still_all_there():
    text = README.replace("\r", "")
    for kept in ("# EA Explorer\n\nA free, open-source enterprise architecture platform you run yourself",
                 "## Important links", "## What it does", "## Get it running", "### Important commands",
                 "## Contributing"):
        assert kept in text, kept
    assert text.index("**Who it is for:**") < text.index("# EA Explorer\n")


def test_managed_service_and_hosting_points_to_linkedin():
    # owner, 15 Dec 2026, 14:14: "say Contact for Managed Service and Hosting options on the page and redirect to my
    # linkedin page"
    top = README.split("# EA Explorer\n", 1)[0].replace("\r", "")
    # 14:20: "can it be a bit more in face": a LinkedIn button right under the banner (D1202)
    lines = [ln for ln in top.splitlines() if ln.strip()]
    assert lines[1].startswith('<p align="center"><a href="https://www.linkedin.com/in/gaurav-verma-2b8b141b/"><img ')
    assert ">Contact for Managed Service and Hosting options</a>" in lines[1]
