"""D1291: the reports suite starts Chromium itself again every 10 dashboards (owner, 27 Dec 2026, 06:41: "I had assumed you
are restarting chromium, if you are not please do it every 10 reports"). Every person's sign-in is carried to the new
Chromium; the runner's memory before and after goes in the log. What can be abused here: nothing new: the same people's
cookies, in memory, carried to their own new sessions."""

from __future__ import annotations

from eax.testing import reports_check as R


class Ctx:
    def __init__(self, browser, state):
        self.browser, self.state, self.closed = browser, state, False

    def new_page(self):
        class Page:
            def on(self, *a):
                pass

            def goto(self, *a, **k):
                return None

            def close(self):
                pass
        return Page()

    def storage_state(self):
        return {"cookies": [{"name": "session", "value": self.browser.name}], "origins": []}

    def close(self):
        self.closed = True


class Browser:
    def __init__(self, name):
        self.name, self.closed = name, False

    def new_context(self, storage_state=None, **_k):
        return Ctx(self, storage_state)

    def close(self):
        self.closed = True


def test_every_five_by_default(monkeypatch):     # was ten (D1309)
    monkeypatch.delenv("EAX_TEST_REPORTS_RESTART_EVERY", raising=False)
    assert R.restart_every() == 5
    monkeypatch.setenv("EAX_TEST_REPORTS_RESTART_EVERY", "0")
    assert R.restart_every() == 0


def test_chromium_started_again_and_everyone_still_signed_in(monkeypatch):
    old = Browser("old")
    a = R.Session(old, "super-admin", "u", "p", "https://r")
    b = R.Session(old, "report-viewer", "u2", "p2", "https://r")
    signed = []
    monkeypatch.setattr(R.Session, "sign_in", lambda self: signed.append(self.who))
    logs, launched = [], []

    def launch(pw):
        launched.append(1)
        return Browser("new")

    new = R.restart_chromium(None, old, {"super-admin": a, "report-viewer": b}, launch, logs.append)
    assert old.closed and new.name == "new" and launched == [1]
    assert a.browser is new and a.ctx.state["cookies"][0]["value"] == "old"     # carried over: still signed in
    assert b.ctx.browser is new and signed == []
    assert logs and logs[0].startswith("reports: Chromium started again")


def test_the_suite_restarts_in_its_loop():
    import inspect
    src = inspect.getsource(R.run)
    assert "if restart_due(opened, every, browser_memory.used_mb(), limit):" in src     # D1309
    assert "browser = restart_chromium(pw, browser, sessions, launch, log)" in src
