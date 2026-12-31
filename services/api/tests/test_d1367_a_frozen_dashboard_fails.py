"""D1367: a dashboard whose page stops answering while its charts are drawn fails (the server's full test, 30 Dec 2026:
DR-02's matrix as the Super Admin froze the browser 15 minutes after its charts answered, the stall watch closed it, and
the check passed: drawn() took the closed browser for "a page that cannot be read" and the time counted only the
answers)."""

from __future__ import annotations

from eax.testing import reports_check as R


class Page:
    def __init__(self, evaluate):
        self._evaluate = evaluate

    def wait_for_timeout(self, ms):
        pass

    def evaluate(self, js):
        return self._evaluate()


def session(evaluate):
    s = R.Session.__new__(R.Session)
    s.page = Page(evaluate)
    return s


def test_a_browser_closed_while_drawing_is_a_failure():
    def closed():
        raise RuntimeError("Page.evaluate: Target page, context or browser has been closed")
    said = session(closed).drawn()
    assert len(said) == 1 and said[0].startswith("the page stopped answering while its charts were drawn")
    assert "has been closed" in said[0]
    outcome, detail = R.verdict(4000, said, 12)
    assert outcome == "failed" and "stopped answering" in detail


def test_a_page_that_cannot_be_read_otherwise_is_not_a_failure():
    def odd():
        raise RuntimeError("Execution context was destroyed, most likely because of a navigation")
    assert session(odd).drawn() == []


def test_drawing_slower_than_the_limit_fails(monkeypatch):
    clock = iter([1000.0, 1000.0 + R.FAIL_MS / 1000 + 1])
    monkeypatch.setattr(R.time, "time", lambda: next(clock))
    said = session(lambda: []).drawn()
    assert said and said[0].startswith("the page stopped answering while its charts were drawn (")


def test_a_dashboard_drawn_in_time_says_only_its_errors():
    assert session(lambda: []).drawn() == []
