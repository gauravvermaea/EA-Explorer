"""D1014 (run 6, 30 Nov 2026, 03:30): the scheduled nightly backup started in the middle of the full test; run by the
operations helper, its `up -d db backup ops` made the database, the helper and setup again, from inside a container,
so their folders pointed at nothing: setup failed, the database stayed down, the self-test was killed (exit 137) and the
backup tests failed. Now the helpers are never made again when they run, and no scheduled command runs during a test."""
from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eaxcli import schedules as S  # noqa: E402
from eaxcli import stack  # noqa: E402


def test_the_backup_helpers_are_never_made_again_when_they_run(monkeypatch):
    calls = []
    monkeypatch.setattr(stack, "compose", lambda args, **k: calls.append(args))
    stack.backup_helpers()
    assert calls == [["up", "-d", "--no-recreate", "db", "backup", "ops"]]


def test_a_full_test_and_a_self_test_are_seen_running(monkeypatch, tmp_path):
    monkeypatch.setattr(stack, "WORK", tmp_path)
    assert stack.test_running() == ""
    stack.mark_full_test(True)
    assert stack.test_running() == "a full test"
    stack.mark_full_test(False)
    assert stack.test_running() == "" and not (tmp_path / "tests" / stack.FULL_MARK).exists()
    beat = tmp_path / "tests" / "20261129T223915Z" / ".alive"
    beat.parent.mkdir(parents=True)
    beat.write_text("1")
    assert stack.test_running() == "the self-test 20261129T223915Z"
    old = time.time() - 10 * 60
    os.utime(beat, (old, old))
    assert stack.test_running() == ""                       # a run that stopped long ago: not running
    stack.mark_full_test(True)
    day_old = time.time() - 25 * 3600
    os.utime(tmp_path / "tests" / stack.FULL_MARK, (day_old, day_old))
    assert stack.test_running() == ""                       # a mark a cut-off run left: not believed after a day


def test_the_nightly_backup_waits_while_a_test_runs(monkeypatch, capsys):
    from eaxcli import core, main
    monkeypatch.setattr(core, "assert_docker", lambda: None)
    monkeypatch.setattr(main, "assert_docker", lambda: None, raising=False)
    monkeypatch.setattr(stack, "test_running", lambda: "a full test")
    monkeypatch.setattr(stack, "backup_helpers", lambda: (_ for _ in ()).throw(AssertionError("no backup")))
    assert main.main(["backup", "nightly"]) == 0
    assert "a full test is running: tonight's scheduled backup is left out" in capsys.readouterr().out


def test_no_scheduled_command_runs_during_a_test(tmp_path):
    tz = S.zone(tmp_path)
    now = datetime(2026, 11, 30, 1, 31, tzinfo=tz)
    S.save([{"id": "a1", "name": "Nightly backup", "argv": ["backup", "nightly"], "cron": "30 1 * * *", "enabled": True,
             "checked": (now - timedelta(minutes=5)).isoformat()}], tmp_path)
    (tmp_path / "work" / "tests").mkdir(parents=True)
    (tmp_path / "work" / "tests" / S.FULL_MARK).write_text("1")
    started = []
    done = S.tick(lambda s: started.append(s) or "r1", lambda: False, tmp_path, now)
    assert started == [] and done == [{"id": "a1", "what": "skipped-test"}]
    last = S.find("a1", tmp_path)["last"]
    assert last["state"] == "skipped" and "a full test was running" in last["note"]
    (tmp_path / "work" / "tests" / S.FULL_MARK).unlink()
    later = now + timedelta(days=1)
    assert S.tick(lambda s: started.append(s) or "r2", lambda: False, tmp_path, later)[0]["what"] == "started"


def test_the_full_test_sets_its_mark_and_takes_it_away_however_it_ends():
    src = (ROOT / "eaxcli/main.py").read_text(encoding="utf-8")
    block = src.split('elif command == "test":')[1].split('elif command == "standby":')[0]
    assert "stack.mark_full_test(True)" in block and "atexit.register(stack.mark_full_test, False)" in block
    assert block.index("stack.mark_full_test(False)") < block.index("return full_summary(steps, began)")
