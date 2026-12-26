"""D1287: the reports suite gives Chromium's memory back (owner, 26 Dec 2026, 18:38: "how is the max memory till now has it
been lower"). The full test of 26 Dec: the test runner grew from 0.9 GB to 5.8 GB in the 17 minutes of report dashboards
(the installation's peak 11.85 GB), its page renewed every 10 dashboards but never its browser context. When the
runner holds more than EAX_TEST_BROWSER_MB (D1278), the next dashboard opens in a fresh context, still signed in.
What can be abused here: nothing new: the same person's cookies, kept in memory, carried to their own new context."""

from __future__ import annotations

from eax.testing import reports_check as R


class Ctx:
    made: list = []

    def __init__(self, state=None):
        self.state, self.closed = state, False
        Ctx.made.append(self)

    def new_page(self):
        class Page:
            def on(self, *a):
                pass

            def close(self):
                pass
        return Page()

    def storage_state(self):
        return {"cookies": [{"name": "session", "value": "x"}], "origins": []}

    def close(self):
        self.closed = True


class Browser:
    def new_context(self, storage_state=None, **_k):
        return Ctx(storage_state)


def test_a_fresh_context_keeps_the_sign_in():
    Ctx.made = []
    s = R.Session(Browser(), "super-admin", "u", "p", "https://r")
    first = s.ctx
    s._fresh_context()
    assert first.closed and s.ctx is not first
    assert s.ctx.state["cookies"][0]["name"] == "session"          # still signed in


def test_used_when_the_runner_holds_too_much(monkeypatch):
    src = R.Session.open.__code__.co_names
    assert "browser_memory" in src and "_fresh_context" in src
    Ctx.made = []
    s = R.Session(Browser(), "super-admin", "u", "p", "https://r")
    monkeypatch.setattr(R.browser_memory, "high", lambda: True)
    calls = []
    monkeypatch.setattr(s, "_fresh_context", lambda: calls.append("ctx"))
    monkeypatch.setattr(s, "_fresh_page", lambda: calls.append("page"))
    s.gen = 1
    try:
        s.open({"id": 1, "url": "/x"})
    except Exception:  # noqa: BLE001 - the fake page cannot open anything: only the renewal is checked
        pass
    assert calls[:1] == ["ctx"]
