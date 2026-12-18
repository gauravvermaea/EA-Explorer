"""SonarQube's one finding in the full test of 17 Dec 2026 (D1226): report_queries.run returned the same value from two
places (python:S3516, a blocker); it now returns once."""

from __future__ import annotations

import inspect

from eax.testing import report_queries as rq


def test_run_returns_once():
    assert inspect.getsource(rq.run).count("return counts") == 1


def test_data_that_cannot_be_entered_is_one_failure_and_nothing_read():
    got = []

    def record(name, outcome, detail, ms, request=""):
        got.append((name, outcome))

    def broken(*a, **k):
        raise RuntimeError("no")
    rq_build = rq.build
    try:
        rq.build = broken
        out = rq.run("https://api", "t", "s", repo=None, record=record, log=lambda m: None)
    finally:
        rq.build = rq_build
    assert out == {"passed": 0, "failed": 1}
    assert got == [("reports: query: the fixed data entered and committed", "failed")]
