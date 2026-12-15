"""D1200 (owner, 15 Dec 2026, 11:35: "manual tests on site"): the website has a page of the manual tests, made from
manual-tests/cases.py with the workbook and kept in step with it, with every area and step and the platform pages'
sections."""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("manual_tests_site", REPO / "tools" / "manual_tests.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def test_the_site_page_is_in_step_with_the_cases():
    page = (REPO / "docs" / "site" / "platform" / "manual-tests.md").read_text(encoding="utf-8").replace("\r", "")
    assert page == M.site_md(M.cases()), "run python tools/manual_tests.py"


def test_it_lists_every_area_and_step_and_has_its_sections():
    c = M.cases()
    page = M.site_md(c)
    for area, (_about, steps) in c.items():
        num = area.split(" ", 1)[0]
        assert f"### {area}" in page and f"**{num}-{len(steps):02d}**" in page, area
    for head in ("## A worked example", "## If something goes wrong", "## Read next"):
        assert head in page
    assert "### 12 Workflows" in page and "### 07 Upgrade" in page and "eax test lifecycle" in page
