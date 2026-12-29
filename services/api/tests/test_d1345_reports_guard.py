"""D1345: a dashboard watched while it opens, and Reports' busy answers waited out.

The full test of 28 to 29 Dec 2026 stalled twice for 15 minutes on one dashboard (DR-02 as the Super Admin with the runner
at 3,663 MB; the Application architect dashboard) until the run's stall watch closed Chromium, and the Data steward
dashboard failed with HTTP 503 (the maintenance page) and a chart's code that did not load, the laptop paging. Now a guard
closes Chromium at once above its memory or time, the dashboard opens once more in a new Chromium, and a busy answer
(502, 503, 504) is asked again after a wait.
"""

import inspect
import time

from eax.testing import reports_check as R


class _S:
    def __init__(self, results, waited_ms=0):
        self.results, self.calls, self.waited_ms = list(results), 0, waited_ms

    def open(self, d):
        self.calls += 1
        r = self.results.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


class _NoGuard:
    def __init__(self, s, log):
        self.why = ""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_guard_looks_at_memory_and_time():
    clock = [100.0]
    g = R.DashboardGuard(_S([]), print, mb=3000, seconds=600, used=lambda: 2000, close=lambda: 0, clock=lambda: clock[0])
    assert g.look(100.0) == ""
    clock[0] = 800.0
    assert "past the 600 s allowed" in g.look(100.0)
    g.used = lambda: 3663
    clock[0] = 110.0
    assert g.look(100.0) == "the runner held 3663 MB, past the 3000 MB allowed"


def test_guard_does_not_count_the_maintenance_wait():
    g = R.DashboardGuard(_S([], waited_ms=500_000), print, mb=0, seconds=600, used=lambda: None, close=lambda: 0,
                         clock=lambda: 900.0)
    assert g.look(100.0) == ""                       # 800 s open, 500 s of them waiting for the maintenance page


def test_guard_switched_off():
    g = R.DashboardGuard(_S([]), print, mb=0, seconds=0, used=lambda: 99999, close=lambda: 0, clock=lambda: 1e9)
    assert g.look(0.0) == ""


def test_guard_closes_chromium_in_its_thread():
    closed, said = [], []
    g = R.DashboardGuard(_S([]), said.append, mb=100, seconds=0, used=lambda: 200, close=lambda: closed.append(1) or 1,
                         every=0.01)
    with g:
        time.sleep(0.2)
    assert closed == [1] and g.why.startswith("the runner held 200 MB")
    assert said and said[0].startswith("reports: Chromium closed while a dashboard opened")


def test_guard_quiet_while_all_is_well():
    closed = []
    with R.DashboardGuard(_S([]), print, mb=3000, seconds=600, used=lambda: 900, close=lambda: closed.append(1),
                          every=0.01) as g:
        time.sleep(0.05)
    assert closed == [] and g.why == ""


def test_busy_answers():
    assert R.busy([(200, "{}"), (503, "<!doctype html>")])
    assert R.busy([(504, "")]) and R.busy([(502, "")])
    assert not R.busy([(200, "{}"), (500, "oops"), (0, "the page crashed")])


def test_a_busy_dashboard_is_opened_again_after_a_wait():
    s = _S([(10, [(503, "maintenance")]), (20, [(200, "{}")])])
    waits = []
    ms, answers = R.open_dashboard(s, {"slug": "x"}, print, guard=_NoGuard, wait=waits.append)
    assert (ms, answers) == (20, [(200, "{}")]) and s.calls == 2 and waits == [R.MAINT_EVERY_MS]


def test_a_dashboard_still_busy_gives_up_after_its_tries():
    s = _S([(1, [(503, "m")])] * (R.BUSY_TRIES + 1))
    ms, answers = R.open_dashboard(s, {"slug": "x"}, print, guard=_NoGuard, wait=lambda ms: None)
    assert answers == [(503, "m")] and s.calls == R.BUSY_TRIES + 1


def test_why_the_guard_fired_is_kept_when_the_browser_goes():
    class Fired(_NoGuard):
        def __init__(self, s, log):
            self.why = "the runner held 3663 MB, past the 3000 MB allowed"
    fired = []
    s = _S([RuntimeError("Target page, context or browser has been closed")])
    try:
        R.open_dashboard(s, {"slug": "x"}, print, guard=Fired, fired=fired)
    except RuntimeError as exc:
        assert R.browser_gone(str(exc))
    assert fired == ["the runner held 3663 MB, past the 3000 MB allowed"]


def test_the_suite_tries_a_dashboard_twice_in_a_new_chromium():
    src = inspect.getsource(R.run)
    i = src.index("for attempt in (1, 2):")
    part = src[i:i + 1800]
    assert "open_dashboard(s, d, log, fired=fired)" in part
    assert part.index("browser = restart_chromium(pw, browser, sessions, launch, log)") < part.index("if attempt == 1:")
    assert "once more, in a new Chromium" in part and "twice, and was closed" in part
    assert "opened at the second try" in src
