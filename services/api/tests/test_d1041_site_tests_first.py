"""D1041 (owner, 1 Dec 2026, 13:31: "the tests on the site are done first including mirroring and stuff and we do the
backup restore, deployment new site etc later"): eax test full runs what tests the site as it runs first (the dev check,
the self-test, SonarQube, the site mirror, every safe eax command), then what stops, copies or installs it (the backup
and restore test and cases, the DR drill, the release and upgrade tests)."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ORDER = ['full_step("dev check"', 'stack.interactive([*ops, "test"]', 'full_step("SonarQube scan"',
         'full_step("site mirror test"', 'full_step("every safe eax command"', 'full_step("OCR test"', 'full_step("backup and restore test"',
         'full_step("backup and restore cases"', 'full_step("DR drill"', 'full_step("release test"',
         'full_step("upgrade test"', "full_summary(steps, began)"]


def _body() -> str:
    src = (REPO / "eaxcli/main.py").read_text(encoding="utf-8")
    return src.split('last = "full" in rest and "--ci" not in rest', 1)[1].split("elif command ==", 1)[0]


def test_the_site_is_tested_before_anything_stops_copies_or_installs_it():
    body = _body()
    at = [body.index(w) for w in ORDER]
    assert at == sorted(at), [w for w, _ in sorted(zip(ORDER, at, strict=True), key=lambda x: x[1])]


def test_each_step_is_there_once_with_its_option():
    body = _body()
    for w in ORDER[2:-1]:
        assert body.count(w) == 1, w
    for flag in ("no_sonar", "no_mirror", "no_commands", "no_ocr", "no_dr", "no_release", "no_upgrade"):
        assert f"if not {flag} and not part:" in body, flag


def test_the_help_says_the_new_order():
    help_ = (REPO / "eaxcli/help.txt").read_text(encoding="utf-8")
    assert "then the SonarQube scan (eax test sonar; --no-sonar leaves it out), the site mirror, every" in help_
    assert "After it, eax test full runs every safe eax command" not in help_
    assert "In eax test full after the upgrade test" not in help_
