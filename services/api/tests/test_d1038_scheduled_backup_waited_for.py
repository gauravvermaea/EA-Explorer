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


# ---------------------------------------------------------------- D1058: a scheduled eax app-backup is seen as started
def test_a_scheduled_command_whose_backup_is_listed_only_when_written_is_waited_for():
    # backup cases of 1 Dec 2026, 21:08: the command started at 18:50, its backup was listed only at 19:05 and came
    # after the clean-up ("backups left: runs"); the scheduler's record says it started, so it is waited for
    c = Fake([(15 * 60, "ok")])
    found, began = B._wait_run(c, "t", lambda: True)
    assert found == {"name": "r1", "status": "ok"} and began and c.t >= 15 * 60


def test_without_the_record_the_same_command_is_given_up_after_five_minutes():
    c = Fake([(15 * 60, "ok")])
    assert B._wait_run(c, "t", lambda: False) == (None, False) and c.t < 15 * 60


def test_a_record_that_cannot_be_read_counts_as_not_started():
    def broken():
        raise OSError("no file")
    c = Fake([])
    assert B._wait_run(c, "t", broken) == (None, False)


def _schedules(tmp_path, monkeypatch, items):
    import json
    monkeypatch.delenv("EAX_PERSIST_DIR", raising=False)
    (tmp_path / "persist").mkdir()
    (tmp_path / "persist" / "schedules.json").write_text(json.dumps({"version": 1, "schedules": items}), encoding="utf-8")


def test_schedule_started_reads_the_schedulers_record(tmp_path, monkeypatch):
    _schedules(tmp_path, monkeypatch, [{"id": "a1", "name": "brc-x-schedule", "last": {"run": "r9", "state": "started"}},
                                       {"id": "b2", "name": "other", "last": {}}])
    assert B.schedule_started("brc-x-schedule", tmp_path) is True
    assert B.schedule_started("other", tmp_path) is False
    assert B.schedule_started("missing", tmp_path) is False


def test_the_c12_wait_uses_the_schedulers_record():
    src = (ROOT / "eaxcli/backup_cases.py").read_text(encoding="utf-8")
    assert '_wait_run(c, f"{prefix}-cmd", lambda: schedule_started(sname))' in src
    assert src.index("lambda: schedule_started(sname)") < src.index('c.run(["schedule", "remove", sname])')
