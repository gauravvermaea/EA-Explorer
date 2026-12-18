"""The date and time on every line a test run shows (D1225; owner, 18 Dec 2026, 06:28: "when we run tests and see logs on
screen can we have a time stamp before them? Date and time to seconds?")."""

from __future__ import annotations

import inspect
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import core, dev_cli  # noqa: E402

NOW = datetime(2026, 12, 18, 6, 28, 5)


def test_a_line_gets_the_date_and_time_to_the_second():
    assert core.stamped("  PASSED  ui       journey: x", NOW) == "2026-12-18 06:28:05    PASSED  ui       journey: x"


def test_the_runner_s_own_time_gives_way_to_this_machine_s():
    assert core.stamped("22:34:58 reports: the report queries  [4703 so far]", NOW) == \
        "2026-12-18 06:28:05  reports: the report queries  [4703 so far]"


def test_an_empty_line_stays_empty():
    assert core.stamped("", NOW) == "" and core.stamped("   ", NOW) == "   "


def test_every_program_line_on_screen_is_stamped_and_the_log_keeps_it_as_it_came():
    src = inspect.getsource(core.run_logged)
    assert "print(stamped(line), flush=True)" in src and "log_only(line)" in src


def test_the_dev_check_lines_are_stamped_too():
    assert "say(stamped(line.rstrip(" in inspect.getsource(dev_cli._run)
