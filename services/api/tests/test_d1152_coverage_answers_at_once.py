"""D1152 (Release 18; the full test of 10 Dec 2026: "GET /api/v1/admin/coverage: every test role: super-admin: no answer;
it-admin: no answer"): combining every worker's coverage takes longer than the minute a call is given, and each API
worker kept its own copy. The endpoint now answers at once: the last report any worker made, kept in the shared
coverage folder for two minutes; when it is older, or there is none, one is made in the background, one at a time
across the workers. ?fresh=true (the self-test's own reading at its end) still makes it and waits for it."""

from __future__ import annotations

import os
import time

from eax import coverage_probe as cp


def _on(monkeypatch, tmp_path, made):
    monkeypatch.setenv("EAX_COVERAGE", "on")
    monkeypatch.setenv("EAX_COVERAGE_DIR", str(tmp_path))

    def build():
        made.append(1)
        return {"on": True, "percent": 50.0, "files": []}
    monkeypatch.setattr(cp, "_build", build)


def test_the_first_ask_answers_at_once_and_makes_it_in_the_background(monkeypatch, tmp_path):
    made, later = [], []
    _on(monkeypatch, tmp_path, made)
    out = cp.report(background=later.append)
    assert out["making"] is True and out["percent"] is None and made == []    # nothing made while the caller waits
    assert len(later) == 1
    assert cp.report(background=later.append)["making"] is True and len(later) == 1   # one at a time: not started twice
    later[0]()                                                                 # the background run
    assert made == [1] and not (tmp_path / "report.making").exists()
    again = cp.report(background=later.append)
    assert again["percent"] == 50.0 and "made_seconds_ago" in again and len(later) == 1


def test_another_worker_answers_from_the_shared_report(monkeypatch, tmp_path):
    made, later = [], []
    _on(monkeypatch, tmp_path, made)
    cp._keep({"on": True, "percent": 61.0})
    monkeypatch.setattr(cp, "_report", {"at": 0.0, "out": None})              # a worker that never made one
    assert cp.report(background=later.append)["percent"] == 61.0 and later == [] and made == []


def test_an_old_report_is_answered_while_a_new_one_is_made(monkeypatch, tmp_path):
    made, later = [], []
    _on(monkeypatch, tmp_path, made)
    cp._keep({"on": True, "percent": 40.0})
    old = time.time() - cp.REPORT_SECONDS - 5
    f = tmp_path / "report.json"
    f.write_text(f.read_text().replace('"made_at": ', '"made_at": ' + str(old) + ', "x": '), encoding="utf-8")
    out = cp.report(background=later.append)
    assert out["percent"] == 40.0 and out["being_made"] is True and len(later) == 1


def test_a_marker_left_by_a_stopped_worker_is_taken_over(monkeypatch, tmp_path):
    made, later = [], []
    _on(monkeypatch, tmp_path, made)
    m = tmp_path / "report.making"
    m.write_text("")
    os.utime(m, (time.time() - cp.MAKING_STALE - 5,) * 2)
    cp.report(background=later.append)
    assert len(later) == 1


def test_fresh_makes_it_now(monkeypatch, tmp_path):
    made = []
    _on(monkeypatch, tmp_path, made)
    assert cp.report(fresh=True)["percent"] == 50.0 and made == [1] and (tmp_path / "report.json").is_file()


def test_off_says_so(monkeypatch):
    monkeypatch.setenv("EAX_COVERAGE", "off")
    assert cp.report()["on"] is False
