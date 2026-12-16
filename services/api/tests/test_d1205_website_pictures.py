"""D1205: the marketing website's pictures show what each screen is for, not its menus and tabs (the owner, 16 Dec 2026,
08:57: "The website screenshots are still shwoing tabs for example the ADM project is still showing tabs and not showing
ADM wheel"). `eax site shots --website` takes them: the ADM picture on the project's Overview, where the ADM cycle is,
each scrolled to its content and cut to the main panel, JPEGs in docs/site/shots/website/."""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "services/api"))
sys.path.insert(0, str(REPO))

from eax.testing import site_shots as S  # noqa: E402

PROJECTS = (REPO / "services/web/src/Projects.jsx").read_text(encoding="utf-8")


def test_website_is_its_own_choice():
    assert S.args([])["website"] is False
    assert S.args(["--website"])["website"] is True
    assert S.args(["--website", "--only", "map-stakeholders"])["only"] == {"map-stakeholders"}


def test_the_adm_picture_is_the_overview_with_the_cycle():
    adm = next(r for r in S.website_rows() if r["page"] == "follow-the-adm-phases")
    assert adm["screen"] == "#/projects/{p}/home"
    assert adm["show"] == ".landing"
    # the Overview (home) draws the cycle in .landing, read in the web code
    assert '["home", "about", "overview"].includes(tab) && <Landing p={p} />' in PROJECTS
    assert '<div className="landing">' in PROJECTS and "<AdmWheel" in PROJECTS


def test_every_website_picture_is_a_jpeg_named_after_its_page():
    rows = S.website_rows()
    assert len(rows) == len({r["page"] for r in rows}) >= 10
    for r in rows:
        assert r["file"] == r["page"] + ".jpg"
        assert r["screen"].startswith("#/")
    assert "colour-a-view-as-a-heat-map" in {r["page"] for r in rows}


def test_the_picture_leaves_the_header_out_and_fits_the_window():
    w, h = S.WEBSITE_FRAME
    win_w, win_h = S.WEBSITE_SIZE
    assert w == win_w and h < win_h
    assert abs(w / h - 1100 / 593) < 0.01                # the website's frame
    assert win_h - h >= 205                              # a short screen's main panel starts below a 205px header
    assert "main" in S.FRAME_JS and "mainTop" in S.FRAME_JS


def test_it_still_changes_nothing():
    # framing only scrolls; the do: lines are the same checked verbs as the guides' pictures
    assert ".click" not in S.FRAME_JS and "button" not in S.CONTENT
    for r in S.website_rows():
        S.actions(r.get("do") or "")


def test_the_guides_pictures_are_unchanged():
    src = (REPO / "services/api/eax/testing/site_shots.py").read_text(encoding="utf-8")
    assert 'page.screenshot(path=str(folder / r["file"]), full_page=False)' in src
    assert 'folder = folder / "website"' in src


def test_the_help_says_how():
    help_text = (REPO / "eaxcli/help.txt").read_text(encoding="utf-8")
    assert "$ {eax} site shots --website" in help_text
    assert "docs/site/shots/website/" in help_text



def test_they_are_not_kept_in_this_repository():
    assert "docs/site/shots/website/" in (REPO / ".gitignore").read_text(encoding="utf-8")
