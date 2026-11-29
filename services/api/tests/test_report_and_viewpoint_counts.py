"""The number of reports and viewpoints the documents give is the number EA Explorer has (owner, 29 Nov 2026, 10:22:
"somewhere we have written 30 standard reports, we do many more and so is with viewpoints can you fix this"). They are
counted from eax/report_defs.py, the one list the seed loads: every report and dashboard (REPORTS) and every built-in
viewpoint (VIEWS). A new report or viewpoint fails eax dev check until the pages below say the new number."""
from __future__ import annotations

import importlib.util
import re
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("report_defs", REPO / "services" / "api" / "eax" / "report_defs.py")
RD = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(RD)

PAGES = ["README.md", "docs/capabilities.md", "docs/site/index.md", "docs/site/how-do-i/open-a-standard-report.md",
         "docs/site/how-do-i/open-a-standard-view.md", "docs/site/concepts/views-and-reports.md", "docs/site/roles/user.md",
         "docs/site/integrate/build-reports-on-odata.md", "docs/site/guides/open-a-report-or-view.md"]
REPORTS = re.compile(r"\b(\d+) ready-made reports\b")
VIEWPOINTS = re.compile(r"\b(\d+) (?:standard )?viewpoints\b")
OLD = re.compile(r"\b(?:30|thirty) standard reports\b|\b49 (?:standard )?views\b", re.I)


def test_the_pages_give_the_real_numbers():
    reports, views = len(RD.REPORTS), len(RD.VIEWS)
    for rel in PAGES:
        text = (REPO / rel).read_text(encoding="utf-8")
        assert not OLD.search(text), f"{rel}: an old count ({OLD.search(text).group(0)})"
        for n in REPORTS.findall(text):
            assert int(n) == reports, f"{rel} says {n} ready-made reports; EA Explorer has {reports}"
        for n in VIEWPOINTS.findall(text):
            assert int(n) == views, f"{rel} says {n} viewpoints; EA Explorer has {views}"


def test_the_capabilities_breakdown_adds_up():
    families = Counter(r.get("family") or r.get("group") for r in RD.REPORTS)
    text = (REPO / "docs" / "capabilities.md").read_text(encoding="utf-8")
    m = re.search(r"\((\d+) standard reports, (\d+) viewpoint reports, (\d+) TOGAF catalogues and matrices, (\d+) dependency, "
                  r"gap, data quality and KPI reports, and (\d+) for particular audiences\)", text)
    assert m, "docs/capabilities.md: the breakdown of the reports is missing"
    standard, view, togaf, other, audience = map(int, m.groups())
    assert standard == families["Standard"] and view == families["View"] and audience == families["Audience"]
    assert togaf == families["TOGAF catalogue"] + families["TOGAF matrix"]
    assert other == families["Dependency"] + families["Gap analysis"] + families["Data quality"] + families["KPI trends"]
    assert standard + view + togaf + other + audience == len(RD.REPORTS)
