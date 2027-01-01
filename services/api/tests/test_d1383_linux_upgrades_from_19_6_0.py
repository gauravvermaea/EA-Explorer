"""D1383: on Linux the upgrade and lifecycle tests start from 19.6.0 (owner, 1 Jan 2027, 08:51: "Go for Option A").

The releases before 19.6.0 save their backup's copy of the config file so that only their own containers can read it, so
their own DR check before an upgrade is refused on Linux ("Permission denied: .../config/eaexplorer.env", the server's full
tests of 31 Dec 2026 and 1 Jan 2027). Their code is released and cannot change: on Linux the tests start from 19.6.0, and
the older routes are tested on Windows.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from eaxcli import lifecycle_test as L  # noqa: E402
from eaxcli import upgrade_test as UT  # noqa: E402


def rel(*versions):
    return [{"version": v} for v in versions]


PUBLISHED = rel("19.0.0", "19.0.1", "19.5.0")


def test_the_floor_is_linux_only():
    assert UT.linux_floor(True) == "19.6.0" == UT.LINUX_FROM
    assert UT.linux_floor(False) == ""


def test_cannot_start_below_the_linux_floor():
    assert "cannot upgrade itself on Linux" in UT.cannot_start("19.5.0", "19.6.0")
    assert UT.cannot_start("19.6.0", "19.6.0") == "" and UT.cannot_start("19.6.1-rc.1", "19.6.0") == ""
    assert UT.cannot_start("19.5.0", "") == ""                          # Windows: as before
    assert UT.cannot_start("14.5.0", "19.6.0").startswith("14.5.0 is older than")   # the update floor says it first


def test_starts_on_linux_and_elsewhere():
    assert UT.starts_for(PUBLISHED, "19.6.0", 2) == ["19.5.0", "19.0.1"]
    assert UT.starts_for(PUBLISHED, "19.6.0", 2, "19.6.0") == []
    assert UT.starts_for(PUBLISHED + rel("19.6.0"), "19.7.0", 2, "19.6.0") == ["19.6.0"]
    assert L.newest_release(PUBLISHED, "19.6.0", "19.6.0") == "" and L.newest_release(PUBLISHED, "19.6.0") == "19.5.0"


def _quiet(monkeypatch, tmp_path, mod):
    monkeypatch.setattr(mod, "WORK", tmp_path)
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "version", lambda: "19.6.0")
    monkeypatch.setattr(UT.R, "use_local", lambda root: None)


def test_the_upgrade_test_is_skipped_on_linux_with_the_reason(monkeypatch, tmp_path):
    _quiet(monkeypatch, tmp_path, UT)
    monkeypatch.setattr(UT, "upgrade_folder", lambda root=None: tmp_path / "x-upgrade-test")
    monkeypatch.setattr(UT, "code_label", lambda: "main (19.6.0, abc)")
    ran = []
    monkeypatch.setattr(UT, "run_all_to_code", lambda t, starts, published, *a: ran.append(starts))
    assert UT.main([], published=PUBLISHED, linux=True) == 0 and ran == []
    report = next((tmp_path / "tests").glob("upgrade-test-*/report.md")).read_text(encoding="utf-8")
    assert "SKIPPED" in report and "from 19.6.0" in report and "D1383" in report
    assert UT.main([], published=PUBLISHED, linux=False) in (0, 1) and ran == [["19.5.0", "19.0.1"]]


def test_the_upgrade_test_refuses_an_old_from_on_linux(monkeypatch, tmp_path):
    _quiet(monkeypatch, tmp_path, UT)
    monkeypatch.setattr(UT, "upgrade_folder", lambda root=None: tmp_path / "x-upgrade-test")
    monkeypatch.setattr(UT, "run_all_to_code", lambda *a: None)
    assert UT.main(["--from", "19.5.0"], published=PUBLISHED, linux=True) == 1


def test_the_lifecycle_test_is_skipped_on_linux_with_the_reason(monkeypatch, tmp_path):
    _quiet(monkeypatch, tmp_path, L)
    monkeypatch.setattr(L, "lifecycle_folder", lambda *a: tmp_path / "x-lifecycle")
    ran = []
    monkeypatch.setattr(L, "run", lambda t, n: ran.append(n))
    assert L.main([], published=PUBLISHED, linux=True) == 0 and ran == []
    report = next((tmp_path / "tests").glob("lifecycle-*/report.md")).read_text(encoding="utf-8")
    assert "SKIPPED" in report and "D1383" in report

