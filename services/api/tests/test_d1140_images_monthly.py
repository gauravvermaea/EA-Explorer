"""D1140 (owner, 9 Dec 2026: "remember we check latest release of all containers every month"; "make it monthly please"):
the images check (R9.12) runs on the first day of every month, no longer every third month. An installation still on the
old time is moved to monthly; a time an admin chose is kept."""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "services" / "ops"))


def _store(tmp_path, items):
    class Store:
        def path(self):
            return tmp_path / "s.json"

        def load(self):
            return self.items, ""

        def save(self, saved):
            self.items = saved
    (tmp_path / "s.json").write_text("[]")
    st = Store()
    st.items = items
    return st


def test_the_images_check_is_monthly():
    import commandcentre as CC
    s = next(x for x in CC.SYSTEM_SCHEDULES if x["id"] == "r9images")
    assert s["cron"] == "23 5 1 * *" and "every month" in s["name"] and s["enabled"]


def test_an_installation_on_the_old_time_moves_to_monthly(monkeypatch, tmp_path):
    import commandcentre as CC
    st = _store(tmp_path, [{"id": "r9images", "name": "Check for newer images every 3 months (R9.12)",
                            "cron": CC.IMAGES_QUARTERLY, "enabled": True, "system": True}])
    monkeypatch.setattr(CC, "S", st)
    CC.ensure_system_schedules()
    got = next(x for x in st.items if x["id"] == "r9images")
    assert got["cron"] == "23 5 1 * *" and "every month" in got["name"]


def test_a_time_an_admin_chose_is_kept(monkeypatch, tmp_path):
    import commandcentre as CC
    st = _store(tmp_path, [{"id": "r9images", "name": "mine", "cron": "0 7 15 * *", "enabled": True, "system": True}])
    monkeypatch.setattr(CC, "S", st)
    CC.ensure_system_schedules()
    got = next(x for x in st.items if x["id"] == "r9images")
    assert got["cron"] == "0 7 15 * *" and got["name"] == "mine"


def test_the_help_and_the_command_say_monthly():
    assert "first day of every month" in (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "first of every month (D1140)" in (REPO / "eaxcli" / "images.py").read_text(encoding="utf-8")
