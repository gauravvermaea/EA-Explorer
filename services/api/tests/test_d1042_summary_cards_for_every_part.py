"""D1042 (owner, 1 Dec 2026, 14:05: yes to a card each): the full test's summary page and the Summary screen have a card
for the backup cases, the site mirror, every safe eax command, the release test and the upgrade test: passed, failed,
warnings and skipped, the failures and warnings by name, a link to the report; a skipped part says why."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import fullreport as F  # noqa: E402


def _write(tests: Path, name: str, report: dict | None = None, md: str | None = None) -> Path:
    f = tests / name
    f.mkdir(parents=True)
    if report is not None:
        (f / "report.json").write_text(json.dumps(report), encoding="utf-8")
    if md is not None:
        (f / "report.md").write_text(md, encoding="utf-8")
    return f


def _tests(tmp_path) -> Path:
    t = tmp_path / "tests"
    _write(t, "backup-cases-20261201T043617Z", {"passed": False, "results": [
        {"name": "C0 made", "ok": True}, {"name": "C1 backup", "ok": False}, {"name": "C11 the scheduled backup started", "ok": "warn"},
        {"name": "C13 skipped", "ok": None}]})
    _write(t, "site-mirror-20261201-131422", md="# eax test site-mirror\n\n93 checks, 1 failed.\n\n| Result | Check | Detail |\n"
           "|---|---|---|\n| pass | paired | x |\n| pass | sent | y |\n| FAIL | taken over | z |\n")
    _write(t, "commands-20261201T140000Z", {"counts": {}, "commands": [
        {"command": "eax status", "outcome": "passed", "why": ""}, {"command": "eax diag", "outcome": "warning", "why": "it did not end in time"}]})
    _write(t, "release-20261201T073131Z", {"passed": True, "warnings": 1, "results": [
        {"name": "1 built", "ok": True}, {"name": "4 the basic install", "ok": "warn"}, {"name": "4 logins", "ok": None}]})
    _write(t, "upgrade-test-20261201T111421Z", {"passed": True, "skipped": "14.10.0 has no published candidate yet", "results": [
        {"name": "1 which upgrade", "ok": None}]})
    return t


STEPS = [("backup and restore cases", False, "ended with 1"), ("site mirror test", False, "ended with 1"),
         ("every safe eax command", True, ""), ("release test", True, ""), ("upgrade test", True, "")]


def test_each_later_part_has_its_figures_in_the_summary(tmp_path):
    s = F.gather(_tests(tmp_path), time.time() - 3600, STEPS)
    by = {m["kind"]: m for m in s["more"]}
    assert set(by) == {"cases", "mirror", "commands", "release", "upgrade"}
    assert by["cases"]["counts"] == {"passed": 1, "failed": 1, "warning": 1, "skipped": 1}
    assert by["cases"]["failures"] == ["C1 backup"] and by["cases"]["warnings"] == ["C11 the scheduled backup started"]
    assert by["mirror"]["counts"]["passed"] == 2 and by["mirror"]["failures"] == ["taken over"] and by["mirror"]["passed"] is False
    assert by["commands"]["counts"]["warning"] == 1 and by["commands"]["passed"] is True
    assert by["release"]["warnings"] == ["4 the basic install"] and by["release"]["passed"] is True
    assert by["upgrade"]["skipped"].startswith("14.10.0 has no published candidate")
    assert all(m["folder"] in s["details"] for m in s["more"])
    assert {x["kind"] for x in s["steps"]} >= {"cases", "mirror", "commands", "release", "upgrade"}


def test_the_page_has_a_card_each_with_its_warnings_and_link(tmp_path):
    s = F.gather(_tests(tmp_path), time.time() - 3600, STEPS)
    page = F.page(s)
    for title in ("Backup and restore cases", "Site mirror", "Every safe eax command", "Release test", "Upgrade test"):
        assert f"<h2>{title} " in page, title
    assert "passed, with warnings" in page and "C11 the scheduled backup started" in page
    assert "../site-mirror-20261201-131422/report.md" in page and "<li>taken over</li>" in page
    assert '<span class="pill none">skipped</span>' in page and "no published candidate" in page


def test_a_part_that_wrote_nothing_still_shows_why(tmp_path):
    t = tmp_path / "tests"
    t.mkdir()
    s = F.gather(t, time.time() - 3600, [("release test", False, "RuntimeError: Docker is not running")])
    assert s["more"] == []
    assert "Docker is not running" in F.page(s)


def test_an_old_folder_is_not_taken(tmp_path):
    t = _tests(tmp_path)
    s = F.gather(t, time.time() + 3600, STEPS)       # every folder older than the test's start
    assert s["more"] == []


def test_the_screen_shows_the_same_cards():
    jsx = (REPO / "services/web/src/FullSummary.jsx").read_text(encoding="utf-8")
    assert "(s.more || []).map((m) =>" in jsx and "m.failures" in jsx and "m.warnings" in jsx and "m.skipped" in jsx
