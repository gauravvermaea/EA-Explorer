"""D1248 (the full test of 19 Dec 2026, 09:52: "FAIL 19.0.1 one release at a time to main ... 19.0.1 installed by the
basic install (silent), its smoke test passed: READY, but the smoke test failed: its report is in
...\\EA-Enterpise-upgrade-test\\work\\tests"): the next install emptied that folder, so the report could not be read.
When a step of an upgrade path fails, the installation's own reports (work/tests, work/updates, logs) are copied into
the upgrade test's report folder (there-<path>) before the folder is emptied, and report.md lists them.

What can be abused here: the copy could carry secrets out of the test installation. It never copies a .env file (the
settings and passwords), only the three report folders, and at most KEEP_MB; tested below.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def _load():
    sys.path.insert(0, str(REPO))
    spec = importlib.util.find_spec("eaxcli.upgrade_test")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


U = _load()


class _T:
    def __init__(self, folder: Path, rdir: Path):
        self.folder, self.dir, self.results = folder, rdir, []


def _install(tmp: Path) -> Path:
    f = tmp / "there"
    (f / "work" / "tests" / "20261219T0900Z").mkdir(parents=True)
    (f / "work" / "tests" / "20261219T0900Z" / "report.md").write_text("smoke: 3 failed", encoding="utf-8")
    (f / "work" / "eaexplorer.env").write_text("EAX_FIRST_ADMIN_PASSWORD=secret", encoding="utf-8")
    (f / "work" / "tests" / "leak.env").write_text("X=secret", encoding="utf-8")
    (f / "logs").mkdir()
    (f / "logs" / "eax-up.log").write_text("up", encoding="utf-8")
    return f


def test_the_reports_are_kept_and_never_the_settings(tmp_path):
    f = _install(tmp_path)
    t = _T(f, tmp_path / "report")
    where = U.keep_reports(t, "19.0.1 one release at a time to main (19.5.0, 8e57618e)")
    assert where is not None and where.parent == t.dir and where.name.startswith("there-19.0.1-one-release")
    assert (where / "work" / "tests" / "20261219T0900Z" / "report.md").read_text(encoding="utf-8") == "smoke: 3 failed"
    assert (where / "logs" / "eax-up.log").is_file()
    assert not list(where.rglob("*.env")), "a settings file was copied"
    assert "secret" not in "".join(p.read_text(encoding="utf-8") for p in where.rglob("*") if p.is_file())


def test_nothing_to_keep_says_so(tmp_path):
    f = tmp_path / "there"
    f.mkdir()
    assert U.keep_reports(_T(f, tmp_path / "r"), "x") is None
    assert U.keep_reports(_T(tmp_path / "gone", tmp_path / "r"), "x") is None


def test_the_budget_is_kept(tmp_path, monkeypatch):
    f = _install(tmp_path)
    (f / "logs" / "big.log").write_bytes(b"x" * 3 * 1024 * 1024)
    monkeypatch.setattr(U, "KEEP_MB", 1)
    where = U.keep_reports(_T(f, tmp_path / "r"), "x")
    assert not (where / "logs" / "big.log").exists() and (where / "logs" / "eax-up.log").exists()


def test_clear_keeps_them_only_after_a_failure(tmp_path, monkeypatch):
    f = _install(tmp_path)
    t = _T(f, tmp_path / "r")
    t.sh = lambda *a, **k: (0, "")
    monkeypatch.setattr(U, "say", lambda *a, **k: None)
    t.results = [{"name": "a", "ok": True}]
    U.clear(t, {}, 0, "passed path")
    assert not list(t.dir.glob("there-*")) if t.dir.exists() else True
    t.results += [{"name": "b", "ok": "warn"}, {"name": "c", "ok": None}]
    U.clear(t, {}, 0, "warned path")
    assert not t.dir.exists() or not list(t.dir.glob("there-*"))          # a warning or a skip is no failure
    t.results.append({"name": "d", "ok": False})
    U.clear(t, {}, 3, "failed path")
    assert (t.dir / "there-failed-path" / "work" / "tests").is_dir()


def test_every_path_passes_its_start_and_the_report_lists_them():
    src = (REPO / "eaxcli/upgrade_test.py").read_text(encoding="utf-8")
    assert src.count("start = len(t.results)") == 4            # proved() and the three paths
    assert src.count("clear(t, env, start, tag)") == 2 and 'clear(t, env, start, f"{frm} to {to}")' in src
    assert "## The installations' own reports, kept where a step failed" in src


# ---------------------------------------------------------------- D1249: a failed smoke test does not stop the path
def test_an_install_whose_own_smoke_test_failed_goes_on_as_a_warning(tmp_path, monkeypatch):
    """Owner, 19 Dec 2026, 10:10: "if upgrade tests fail due to smoke test failing the next upgrade should still be
    done, the 19.01 path that failed should have continued"."""
    f = _install(tmp_path)
    t = _T(f, tmp_path / "r")
    t.sh = lambda *a, **k: (1, "READY, but the smoke test failed: its report is in x\\work\\tests")
    t.rec = lambda name, ok, detail="": t.results.append({"name": name, "ok": ok, "detail": detail}) or ok is True
    monkeypatch.setattr(U, "runner_for", lambda *a: True)
    assert U.install(t, "19.0.1", {}, "p") is True
    assert t.results[-1]["ok"] == U.WARN and "its reports: there-p-19.0.1-install" in t.results[-1]["detail"]
    assert (t.dir / "there-p-19.0.1-install" / "work" / "tests").is_dir()
    t.sh = lambda *a, **k: (1, "the install stopped: Docker is not running")
    assert U.install(t, "19.0.1", {}, "p") is False and t.results[-1]["ok"] is False      # not a smoke test: stops


def test_an_upgrade_that_went_in_goes_on_when_its_smoke_test_failed(tmp_path, monkeypatch):
    f = _install(tmp_path)
    t = _T(f, tmp_path / "r")
    t.rec = lambda name, ok, detail="": t.results.append({"name": name, "ok": ok, "detail": detail}) or ok is True
    assert U.went_up(t, "a -> b", 0, "fine", "19.0.1") is True and t.results[-1]["ok"] is True
    monkeypatch.setattr(U, "installed_there", lambda folder: "19.0.1")
    assert U.went_up(t, "19.0.0 -> 19.0.1", 1, "the smoke test after failed", "19.0.1") is True
    assert t.results[-1]["ok"] == U.WARN and (t.dir / "there-19.0.0-19.0.1" / "logs").is_dir()
    monkeypatch.setattr(U, "installed_there", lambda folder: "19.0.0")             # the upgrade never went in
    assert U.went_up(t, "19.0.0 -> 19.0.1 again", 1, "refused", "19.0.1") is False and t.results[-1]["ok"] is False


def test_every_step_up_goes_through_went_up_and_the_last_smoke_test_does_not_stop_the_checks():
    src = (REPO / "eaxcli/upgrade_test.py").read_text(encoding="utf-8")
    assert src.count("went_up(t, ") == 5 and "t.rec(f\"{tag}: on the way" not in src
    body = src[src.index("def to_code("):src.index("def leftover(")]
    assert body.rstrip().endswith("return True          # upgraded and started: the checks after still run when only the smoke test failed (D1249)")
    rep = src[src.index("def write_report("):src.index("def main(")]
    assert "warning" in rep and '"warnings": sum(' in src


# ---------------------------------------------------------------- D1250: no volume left for the next install
def test_every_volume_of_the_test_project_goes_and_no_other(tmp_path):
    """The full test of 19 Dec 2026: down -v left eaexplorer-upgrade-test_eax-docs ("not created by Docker Compose"), so
    the next release found Documents' old files with an empty database and Mayan never made its administrator."""
    t = _T(tmp_path / "f", tmp_path / "r")
    calls = []

    def sh(what, cmd, **k):
        calls.append(cmd)
        if cmd[:3] == ["docker", "volume", "ls"]:
            return 0, ("eaexplorer-upgrade-test_eax-docs\neaexplorer-upgrade-test_eax-superset-home\n"
                       "eaexplorer_eax-docs\neaexplorer-upgrade-test-back_eax-db\nmy-eaexplorer-upgrade-test_x\n")
        return 0, ""
    t.sh = sh
    gone = U.drop_volumes(t, U.PROJECT)
    assert gone == ["eaexplorer-upgrade-test_eax-docs", "eaexplorer-upgrade-test_eax-superset-home"]   # never this installation's
    assert calls[-1] == ["docker", "volume", "rm", "-f", *gone]
    calls.clear()
    t.sh = lambda what, cmd, **k: calls.append(cmd) or (0, "eaexplorer_eax-docs\n")
    assert U.drop_volumes(t, U.PROJECT) == [] and len(calls) == 1                  # nothing of ours: nothing removed
    t.sh = lambda what, cmd, **k: (1, "docker not running")
    assert U.drop_volumes(t, U.PROJECT) == []


def test_each_down_of_the_test_projects_is_followed_by_drop_volumes():
    src = (REPO / "eaxcli/upgrade_test.py").read_text(encoding="utf-8")
    downs = [m.start() for m in re.finditer(r'"down", "-v", "--remove-orphans"\]', src)]
    assert len(downs) == 2                    # the copy back from a DR pack is no longer the upgrade test's (D1260)
    for i in downs:
        assert "drop_volumes(t, " in src[i:i + 300], src[i - 200:i + 300]


def test_the_release_pack_and_lifecycle_tests_drop_their_volumes_too():
    for f, _projects in (("eaxcli/releasepack_test.py", ("PROJECT",)), ("eaxcli/lifecycle_test.py", ("PROJECT", "BACK"))):
        src = (REPO / f).read_text(encoding="utf-8")
        downs = [m.start() for m in re.finditer(r'"down", "-v",\s*"--remove-orphans"\]', src)]
        assert len(downs) == 2 if f.endswith("releasepack_test.py") else 3, f
        for i in downs:
            assert "drop_volumes(t, " in src[i:i + 300], (f, src[i - 200:i + 300])
