"""D1045 (owner, 1 Dec 2026, 14:28: "in the summary table put time start time, end time and total time"): each step of
the full test keeps its start and end; the summary's table shows a step's start, end and time, and the whole run's in
its Total row; on the page and on the Summary screen."""
from __future__ import annotations

import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import fullreport as F  # noqa: E402


def test_took_in_words():
    assert F.took(46.2) == "46 min" and F.took(222.8) == "3 h 43 min" and F.took(None) == "-" and F.took(0) == "0 min"


def test_each_step_and_the_run_have_their_times(tmp_path):
    t = tmp_path / "tests"
    t.mkdir()
    began = time.time() - 4 * 3600
    times = {"dev check": (began, began + 30 * 60), "DR drill": (began + 60 * 60, began + 106 * 60)}
    s = F.gather(t, began, [("dev check", True, ""), ("DR drill", True, ""), ("release test", False, "x")],
                 now=began + 4 * 3600, times=times)
    by = {x["title"]: x for x in s["steps"]}
    assert by["dev check"]["minutes"] == 30.0 and by["DR drill"]["minutes"] == 46.0 and "start" not in by["release test"]
    assert by["dev check"]["start"] == time.strftime("%d %b %H:%M", time.localtime(began))
    assert s["minutes"] == 240.0 and s["began_local"] and s["ended_local"]
    rows, total = F.step_rows(s["steps"], s["began_local"], s["ended_local"], s["minutes"])
    dr = next(r for r in rows if r[0] == "DR drill")
    assert dr[4:] == [by["DR drill"]["start"], by["DR drill"]["end"], "46 min"]
    assert next(r for r in rows if r[0] == "release test")[4:] == ["", "", ""]
    assert total[0] == "Total" and total[4:] == [s["began_local"], s["ended_local"], "4 h 0 min"]
    page = F.page(s)
    assert "<th>Start</th><th>End</th><th>Time</th>" in page and "<td><b>4 h 0 min</b></td>" in page


def test_the_full_test_keeps_each_steps_times():
    main = (REPO / "eaxcli/main.py").read_text(encoding="utf-8")
    body = main[main.index("def full_step("):main.index("def drill_folders(")]
    assert "t0 = time.time()" in body and "STEP_TIMES[title] = (t0, time.time())" in body and "finally:" in body
    assert 'STEP_TIMES["self-test"] = (t_self, time.time())' in main
    assert "times=STEP_TIMES" in main


def test_the_screen_shows_the_times():
    jsx = (REPO / "services/web/src/FullSummary.jsx").read_text(encoding="utf-8")
    assert "<th>Start</th><th>End</th><th>Time</th>" in jsx.replace("\r\n", "").replace("\n    ", "")
    assert "export const took = (m) =>" in jsx and "x.start" in jsx and "s.began_local || at(s.started_at)" in jsx
