"""D1314: one dashboard that runs away no longer stalls the reports suite and ends its browser checks.

The full test of 27 Dec 2026 (owner, 21:16: "yes please look into it"): right after DR-02, the reports suite stalled for
15 minutes with the test runner at 5.46 GB; the stall watch closed the browsers (D942), and every check still to come in
the browser ended with "every report opens: BrowserContext.new_page: Target page, context or browser has been closed".
One page had grown without end, the memory check between dashboards (D1309) could not stop it, and the run's log did not
name the dashboard. Now (1) each page's JavaScript is held to 1.5 GB, so such a page crashes and fails alone; (2) the step
names each dashboard as it opens; (3) a browser closed under a dashboard fails that dashboard, named, and Chromium starts
again for the next.
What can be abused: nothing; test code only, its settings from the runner's own environment.
"""
from __future__ import annotations

import inspect

from eax.testing import reports_check as R


def test_the_heap_switch(monkeypatch):
    monkeypatch.delenv("EAX_TEST_REPORTS_JS_HEAP_MB", raising=False)
    assert R.heap_args() == ["--js-flags=--max-old-space-size=1536"]
    monkeypatch.setenv("EAX_TEST_REPORTS_JS_HEAP_MB", "1024")
    assert R.heap_args() == ["--js-flags=--max-old-space-size=1024"]
    monkeypatch.setenv("EAX_TEST_REPORTS_JS_HEAP_MB", "0")
    assert R.heap_args() == []
    monkeypatch.setenv("EAX_TEST_REPORTS_JS_HEAP_MB", "lots")
    assert R.heap_args() == ["--js-flags=--max-old-space-size=1536"]


def test_chromium_is_started_with_it():
    src = inspect.getsource(R.run)
    assert '"--disable-dev-shm-usage", *heap_args()])' in src


def test_a_browser_gone_is_known():
    for said in ("BrowserContext.new_page: Target page, context or browser has been closed", "Target closed",
                 "Browser closed.", "Connection closed while reading from the driver", "Page crashed"):
        assert R.browser_gone(said), said
    for said in ("Timeout 30000ms exceeded", "no button", "", None):
        assert not R.browser_gone(said), said


def test_each_dashboard_named_as_it_opens():
    src = inspect.getsource(R.run)
    i = src.index('log(f"reports: opening {title} as {who}")')
    assert i < src.index("ms, answers = open_dashboard(s, d, log, fired=fired)", i)   # watched as it opens (D1345)


def test_a_browser_closed_under_a_dashboard_fails_it_and_the_suite_goes_on():
    src = inspect.getsource(R.run)
    i = src.index("except Exception as exc:  # noqa: BLE001 - only a browser that went away")
    part = src[i:i + 900]
    assert "if not browser_gone(str(exc)):" in part and "raise" in part
    assert 'rec(f"{title} as {who}", "failed",' in part
    assert "browser = restart_chromium(pw, browser, sessions, launch, log)" in part and "continue" in part


class _Ctx:
    def __init__(self, gone=False):
        self.gone = gone

    def storage_state(self):
        if self.gone:
            raise RuntimeError("Target page, context or browser has been closed")
        return {"cookies": []}

    def close(self):
        if self.gone:
            raise RuntimeError("Target page, context or browser has been closed")


def test_restart_after_the_browsers_were_closed_signs_everyone_in_again(monkeypatch):
    # the stall watch closed everything: nothing to keep, so each person signs in again in the new Chromium
    s = R.Session.__new__(R.Session)
    s.who, s.ctx = "super-admin", _Ctx(gone=True)
    rebound = []
    monkeypatch.setattr(R.Session, "rebind", lambda self, browser, state: rebound.append((self.who, browser, state)))

    class Old:
        def close(self):
            raise RuntimeError("Browser closed.")

    new = R.restart_chromium(None, Old(), {"super-admin": s}, lambda pw: "new browser", lambda m: None)
    assert new == "new browser" and rebound == [("super-admin", "new browser", None)]
