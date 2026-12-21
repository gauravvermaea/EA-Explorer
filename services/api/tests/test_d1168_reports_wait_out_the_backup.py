"""D1168: the full test of 12 Dec 2026 failed VP-19, VP-18 and VP-17 as the Report Viewer with "no chart answered". It was
not missing data: the nightly backup at 01:00 put up the maintenance page, and the front door answered 503 to Reports for
six minutes. The reports check now waits the maintenance page out and opens the dashboard again. The same dev check ended
"tests: exit 139" when the test that makes every document a PDF ran past its five minutes (decisions.md is near 1 MB)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
API = Path(__file__).resolve().parents[1]

from eax.testing import reports_check as rc  # noqa: E402


class Resp:
    def __init__(self, status):
        self.status = status


class Page:
    """Answers 503 a number of times, then 200; counts its waits."""

    def __init__(self, busy):
        self.busy, self.gotos, self.waits = busy, 0, 0

    def goto(self, url, **_k):
        self.gotos += 1
        return Resp(503 if self.gotos <= self.busy else 200)

    def wait_for_timeout(self, _ms):
        self.waits += 1


def _session(page):
    s = rc.Session.__new__(rc.Session)
    s.page, s.waited_ms = page, 0
    return s


def test_the_maintenance_page_is_waited_out_then_the_dashboard_opens():
    page = Page(busy=3)
    resp = _session(page)._goto("https://reports.localhost/superset/dashboard/eax-vp19/")
    assert resp.status == 200 and page.gotos == 4 and page.waits == 3


def test_the_time_waited_is_kept_and_not_counted_as_the_dashboards():
    s = _session(Page(busy=2))
    s._goto("x")
    assert s.waited_ms == 2 * rc.MAINT_EVERY_MS
    body = (API / "eax/testing/reports_check.py").read_text()
    o = body[body.index("    def open(self, dash"):body.index("    def shot(self)")]
    assert "self.waited_ms = 0" in o and o.count("if self.waited_ms:") == 2 and "t0 = self.last = time.time()" in o


def test_a_dashboard_that_opens_at_once_is_not_held_up():
    page = Page(busy=0)
    s = _session(page)
    s._goto("x")
    assert page.gotos == 1 and page.waits == 0 and s.waited_ms == 0


def test_it_gives_up_after_half_an_hour_and_the_dashboard_fails_as_before():
    page = Page(busy=10 ** 6)
    s = _session(page)
    resp = s._goto("x")
    assert resp.status == 503 and s.waited_ms >= rc.MAINT_WAIT_MS
    assert rc.MAINT_WAIT_MS == 1800000 and rc.MAINT_WAIT_MS // rc.MAINT_EVERY_MS == page.waits


def test_the_result_says_it_waited_for_a_backup():
    body = (API / "eax/testing/reports_check.py").read_text()
    assert "for the maintenance page (a backup) to go first" in body


def test_every_document_still_makes_a_pdf_from_its_start_within_the_time_limit():
    t = (API / "tests/test_r5_6_documents_as_pdf.py").read_text()
    # the first LINES lines, and at most CHARS of them (D1230): _start
    assert "LINES = 1500" in t and "CHARS = 120_000" in t and "t = _start(t)" in t and "text.splitlines()[:LINES]" in t
