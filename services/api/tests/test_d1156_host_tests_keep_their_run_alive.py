"""D1156 (Release 18; owner, 11 Dec 2026, 13:22: "Detailed: backup ... seems to have been stoped as a part of our run"): the
backup cases and the backup and restore test run on the machine and record a self-test run, but nothing beat in their
folder, so the Test runs screen closed the run as stopped after five minutes while it was still running. Both now keep
the run's heartbeat (.alive, as the test runner does) until they end."""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import backup_restore as BR  # noqa: E402


def test_the_heartbeat_is_written_and_stops(tmp_path):
    folder = tmp_path / "backup-cases-x"
    stop = BR.keep_alive(folder)
    for _ in range(50):
        if (folder / ".alive").is_file():
            break
        time.sleep(0.02)
    stop.set()
    assert abs(int((folder / ".alive").read_text(encoding="utf-8")) - time.time()) < 5


def test_it_matches_what_the_screen_reads():
    from eax.testing import alive
    assert BR.BEAT_FILE == alive.BEAT_FILE and BR.BEAT_EVERY < alive.STALE


def test_both_tests_beat_for_as_long_as_they_run():
    for name in ("backup_restore", "backup_cases"):
        src = (ROOT / "eaxcli" / f"{name}.py").read_text(encoding="utf-8")
        main = src[src.index("def main("):]
        assert "keep_alive(folder)" in main and "alive.set()" in main and "finally:" in main, name
