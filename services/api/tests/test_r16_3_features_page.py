"""R16.3 (D863): every feature of EA Explorer on one page of the website, made from docs/capabilities.md, the one list
of what EA Explorer does, so the two never drift apart."""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("build_website", REPO / "tools/build_website.py")
W = importlib.util.module_from_spec(spec)
sys.modules["build_website"] = W
spec.loader.exec_module(W)


def test_the_features_page_lists_every_area():
    page = W.features_page()
    caps = (REPO / "docs/capabilities.md").read_text(encoding="utf-8")
    areas = re.findall(r"^## (.+)$", caps[caps.index("## The main screens"):], re.M)
    assert len(areas) >= 10
    for a in areas:
        assert f"## {a}" in page.body_md, a
    assert "## New in Release" not in page.body_md          # the release history stays in the release notes


def test_it_links_nothing_outside_the_site_and_carries_no_builders_notes():
    md = W.features_page().body_md
    assert not re.findall(r"\]\((?!https?://)[^)]*\.md\)", md)
    assert not re.search(r"\(D\d{3,4}\)", md)


def test_it_is_in_the_top_bar():
    assert ("features.html", "Features") in W.SECTIONS
    assert any(p.out == "features.html" for p in W.collect())
