"""The full test starts EA Explorer once after the tests that stop it, and runs the DR drill and the backup cases once
(D1234; owner, 18 Dec 2026, 19:07: "Fix 1 and 2")."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eaxcli import main as M  # noqa: E402
from eaxcli import release_test as RT  # noqa: E402


class _T:
    def __init__(self):
        self.ran, self.results = [], []

    def sh(self, what, cmd, **_kw):
        self.ran.append(" ".join(cmd))
        return 0, "ready"

    def rec(self, name, ok, detail=""):
        self.results.append((name, ok, detail))
        return ok is True


def test_left_stopped_inside_the_full_test(monkeypatch):
    t = _T()
    monkeypatch.setenv(RT.KEEP_STOPPED, "1")
    RT.start_again(t, "5 this installation started again", ["eax"])
    assert t.ran == [] and t.results[0][1] is None and "left stopped" in t.results[0][0]


def test_started_again_on_its_own(monkeypatch):
    t = _T()
    monkeypatch.delenv(RT.KEEP_STOPPED, raising=False)
    RT.start_again(t, "5 this installation started again", ["eax"])
    assert t.ran == ["eax up --wait-all"] and t.results == [("5 this installation started again", True, "ready")]


def test_every_test_that_stops_it_uses_it():
    for name, label in (("release_test", "5"), ("releasepack_test", "6"), ("lifecycle_test", "L10")):
        text = (REPO / "eaxcli" / f"{name}.py").read_text(encoding="utf-8")
        assert f'start_again(t, "{label} this installation started again", launcher())' in text, name
    up = (REPO / "eaxcli" / "upgrade_test.py").read_text(encoding="utf-8")
    assert up.count('start_again(t, "7 this installation started again", launcher())') == 3
    for name in ("release_test", "releasepack_test", "lifecycle_test", "upgrade_test"):
        text = (REPO / "eaxcli" / f"{name}.py").read_text(encoding="utf-8")
        assert '"this installation started again", [*launcher(), "up"' not in text, name
    assert M.KEEP_STOPPED == RT.KEEP_STOPPED


def test_started_once_after_the_last(monkeypatch):
    monkeypatch.setattr(M, "say", lambda *a, **k: None)
    ran = []
    ticks = iter([10.0, 70.0])
    title, ok, why = M.start_once(run=lambda a: ran.append(a) or 0, clock=lambda: next(ticks))
    assert (title, ok, why) == ("EA Explorer started again", True, "") and ran == [["up", "--wait-all"]]
    assert M.STEP_TIMES["EA Explorer started again"] == (10.0, 70.0)
    ticks = iter([1.0, 2.0])
    assert M.start_once(run=lambda a: 3, clock=lambda: next(ticks))[1:] == (False, "eax up --wait-all ended with 3")


def test_the_full_test_keeps_it_stopped_between_them():
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    body = main.split('last = "full" in rest and "--ci" not in rest', 1)[1].split("elif command ==", 1)[0]
    keep = body.index("os.environ[KEEP_STOPPED] = \"1\"")
    assert keep < body.index('full_step("release test"') < body.index('full_step("lifecycle test"')
    assert body.index('full_step("lifecycle test"') < body.index("os.environ.pop(KEEP_STOPPED, None)") \
        < body.index("steps.append(start_once())") < body.index("full_summary(steps, began)")


def test_the_dr_drill_and_the_backup_cases_run_once():
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'in_lifecycle = not no_lifecycle and not part and (AGAIN["redo"] is None or "lifecycle test" in AGAIN["redo"])' in main
    assert "backup and restore cases: in the lifecycle test (L7), not twice" in main
    assert "DR drill: in the lifecycle test (L8), not twice" in main
    # without the lifecycle test (--no-lifecycle) they run on this installation as before
    assert 'steps.append(full_step("DR drill", dr_drill))' in main
    assert 'steps.append(full_step("backup and restore cases", lambda: backup_cases.main([])))' in main
    life = (REPO / "eaxcli" / "lifecycle_test.py").read_text(encoding="utf-8")
    assert "def l7_cases" in life and "def l8_drill" in life
