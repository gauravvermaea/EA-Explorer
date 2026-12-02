"""R15.3 (D1065; owner, 2 Dec 2026, 12:28 and 12:29: "are we covering all reports?", "report needs to have how it will be
interpreted"): every report's page says how to read it, written for that report, and names its dashboard's real charts
and columns."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "services/api"))

from eax import report_defs, report_reading  # noqa: E402


def _builder():
    spec = importlib.util.spec_from_file_location("build_report_pages", REPO / "tools/build_report_pages.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_every_report_says_how_to_read_it():
    views = {v["code"]: v for v in report_defs.VIEWS}
    missing = []
    for r in report_defs.REPORTS:
        rd = report_reading.reading(r, views.get(r.get("view_code")), ["X-01 something"])
        for part in ("good", "watch", "act", "needs", "cannot"):
            if not rd.get(part, "").strip():
                missing.append(f"{r['code']}: {part}")
    assert not missing, missing


def test_the_standard_reports_have_their_own_words():
    own = [r["code"] for r in report_defs.REPORTS if r.get("family") not in ("View", "Audience", "TOGAF matrix")]
    assert all(c in report_reading.R for c in own), [c for c in own if c not in report_reading.R]
    texts = [report_reading.R[c]["good"] for c in own]
    assert len(set(texts)) == len(texts), "two reports share the same words"


def test_a_view_and_a_matrix_are_read_with_their_own_types():
    vp = next(r for r in report_defs.REPORTS if r.get("family") == "View")
    v = next(x for x in report_defs.VIEWS if x["code"] == vp["view_code"])
    rd = report_reading.reading(vp, v)
    assert v["heat_attribute"] in rd["needs"]
    tm = next(r for r in report_defs.REPORTS if r.get("family") == "TOGAF matrix" and r.get("a_types"))
    assert "{a}" not in report_reading.reading(tm)["watch"]


def test_every_page_has_the_sections_and_the_dashboard():
    pages = _builder().pages()
    assert len(pages) == len(report_defs.REPORTS)
    for name, text in pages.items():
        for head in ("## How to read it", "**What good looks like:**", "## What to do about it", "## What it needs",
                     "## What it cannot tell you"):
            assert head in text, (name, head)
    assert "**On its dashboard:**" in pages["report-sr-01.md"] and "| annual cost | what it costs a year |" in pages["report-sr-01.md"]


def test_the_pages_in_the_repository_are_the_ones_made():
    assert _builder().main(["--check"]) == 0, "run: python tools/build_report_pages.py"
