"""D1038 (the full test of 1 Dec 2026, backup cases C11: "the scheduled backup ran and finished: none within five
minutes"; a backup of everything took 16 minutes in C1): a scheduled backup has five minutes to start and then 45 to
finish, each said on its own."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import backup_cases as B  # noqa: E402


class Fake:
    """Cases with a clock that moves ten seconds each sleep, and the runs the helper lists at each time."""
    def __init__(self, timeline):
        self.t, self.timeline = 0.0, timeline

    def clock(self):
        return self.t

    def sleep(self, s):
        self.t += s

    def helper(self, cmd, state):
        runs = []
        for at, status in self.timeline:
            if self.t >= at:
                runs = [{"name": "r1", "status": status}]
        return {"runs": runs}


def test_a_long_backup_that_started_in_time_is_waited_for():
    found, began = B._wait_run(Fake([(60, "running"), (16 * 60, "ok")]), "t")
    assert found == {"name": "r1", "status": "ok"} and began


def test_one_that_never_starts_fails_after_five_minutes():
    c = Fake([])
    assert B._wait_run(c, "t") == (None, False) and B.SCHEDULE_WAIT <= c.t < B.SCHEDULE_WAIT + 20


def test_one_that_starts_and_never_ends_fails_after_its_finish_time():
    c = Fake([(30, "running")])
    found, began = B._wait_run(c, "t")
    assert found is None and began and c.t >= 30 + B.FINISH_WAIT


def test_a_partial_backup_counts_as_finished():
    assert B._wait_run(Fake([(0, "partial")]), "t")[0]["status"] == "partial"


def test_the_waits():
    assert B.SCHEDULE_WAIT == 300 and B.FINISH_WAIT >= 30 * 60
