"""D1018: the manual tests name no folder of the owner's laptop (owner, 30 Nov 2026: "in manual tests in some places you
have hard coded my laptop location, can you fix it"). Steps say "your EA Explorer folder" or use $PWD instead."""
import re
from pathlib import Path

CASES = Path(__file__).resolve().parents[3] / "manual-tests" / "cases.py"


def test_no_users_folder_in_the_manual_tests():
    text = CASES.read_text(encoding="utf-8")
    assert not re.search(r"Users\\{1,2}\w+\\{1,2}Github", text, re.I), "a laptop's own folder in manual-tests/cases.py"
    assert "gaura\\" not in text.lower()


def test_the_drill_runs_from_the_installation_folder():
    text = CASES.read_text(encoding="utf-8")
    assert "eax-drill.ps1 -Install $PWD" in text
