"""D1278: Chromium started afresh when the test runner holds too much memory (owner, 26 Dec 2026, 08:37: "The max ram
usage is around 12.6 GB, can we reduce it by 2 GB"; the testrunner peaked at 6.3 GB), as well as every 15 journeys or
pages (25 before).

What can be abused here: a runner that stays big restarting Chromium at every page (at most once a minute); a setting
that is not a number (the default kept); a machine with no cgroup files (never by memory).
"""

from __future__ import annotations

from pathlib import Path

from eax.testing import browser_memory as B
from eax.testing import ui_journeys as J

EAX = Path(__file__).resolve().parents[1] / "eax" / "testing"


def _cg(tmp_path, used_mb: int, inactive_mb: int = 0) -> tuple[Path]:
    f = tmp_path / "memory.current"
    f.write_text(str(used_mb * 1024 * 1024))
    (tmp_path / "memory.stat").write_text(f"anon 1\ninactive_file {inactive_mb * 1024 * 1024}\nfile 2\n")
    return (f,)


def test_the_containers_memory_without_its_page_cache(tmp_path):
    assert B.used_mb(_cg(tmp_path, 3000, 1000)) == 2000
    assert B.used_mb((tmp_path / "none",)) is None


def test_high_once_a_minute_at_most(tmp_path, monkeypatch):
    monkeypatch.delenv("EAX_TEST_BROWSER_MB", raising=False)
    B._LAST[0] = 0.0
    big = _cg(tmp_path, 4000)
    assert B.high(big, now=1000.0) is True
    assert B.high(big, now=1030.0) is False             # quiet for a minute after a restart for memory
    assert B.high(big, now=1061.0) is True
    B._LAST[0] = 0.0
    assert B.high(_cg(tmp_path, 2000), now=5000.0) is False
    assert B.high((tmp_path / "none",), now=9000.0) is False


def test_the_limit_is_a_setting(monkeypatch):
    monkeypatch.setenv("EAX_TEST_BROWSER_MB", "1800")
    assert B.limit_mb() == 1800
    monkeypatch.setenv("EAX_TEST_BROWSER_MB", "lots")
    assert B.limit_mb() == B.LIMIT_MB
    monkeypatch.setenv("EAX_TEST_BROWSER_MB", "0")
    assert B.limit_mb() == 0


def test_every_sweep_and_the_journeys_ask_it():
    assert J.BROWSER_EVERY == 15
    for name in ("ui_pages.py", "ui_popups.py", "ui_journeys.py"):
        assert "browser_memory.high()" in (EAX / name).read_text(encoding="utf-8"), name
