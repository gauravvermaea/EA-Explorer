"""D1309: Chromium started again more often in the reports suite: every 5 dashboards, and whenever the runner holds more
than 1.5 GB.

The owner, 27 Dec 2026, 19:22: "reports take a lot of memory ensure that browser is restarted". The full test of 27 Dec
held the test runner at up to 2.8 GB in the reports suite with Chromium started again every 10 dashboards (2,414 MB
before one restart, 823 MB after).
What can be abused: nothing; test code only. The settings come from the runner's own environment.
"""
from __future__ import annotations

import inspect

from eax.testing import reports_check as R


def test_the_defaults(monkeypatch):
    monkeypatch.delenv("EAX_TEST_REPORTS_RESTART_EVERY", raising=False)
    monkeypatch.delenv("EAX_TEST_REPORTS_RESTART_MB", raising=False)
    assert R.restart_every() == 5 and R.restart_mb() == 1500


def test_the_settings(monkeypatch):
    monkeypatch.setenv("EAX_TEST_REPORTS_RESTART_MB", "1200")
    assert R.restart_mb() == 1200
    monkeypatch.setenv("EAX_TEST_REPORTS_RESTART_MB", "0")
    assert R.restart_mb() == 0
    monkeypatch.setenv("EAX_TEST_REPORTS_RESTART_MB", "lots")
    assert R.restart_mb() == 1500
    monkeypatch.setenv("EAX_TEST_REPORTS_RESTART_MB", "-5")
    assert R.restart_mb() == 0


def test_never_before_the_first_dashboard():
    assert not R.restart_due(0, 5, 9999, 1500)


def test_every_five():
    assert [n for n in range(1, 16) if R.restart_due(n, 5, 500, 1500)] == [5, 10, 15]


def test_above_the_limit_at_once():
    assert R.restart_due(3, 5, 1501, 1500)
    assert not R.restart_due(3, 5, 1500, 1500)


def test_memory_not_known_or_switched_off_goes_by_count():
    assert not R.restart_due(3, 5, None, 1500)
    assert not R.restart_due(3, 5, 9999, 0)
    assert R.restart_due(5, 5, None, 0)


def test_count_switched_off_still_by_memory():
    assert not R.restart_due(5, 0, 500, 1500)
    assert R.restart_due(5, 0, 2000, 1500)


def test_the_suite_asks_before_each_dashboard():
    src = inspect.getsource(R.run)
    assert "opened, every, limit = 0, restart_every(), restart_mb()" in src
    assert "if restart_due(opened, every, browser_memory.used_mb(), limit):" in src
    i = src.index("if restart_due(")
    assert src.index("browser = restart_chromium(pw, browser, sessions, launch, log)", i) < src.index("open_dashboard(s, d, log, fired=fired)", i)
