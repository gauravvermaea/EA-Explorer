"""D1370: the release, upgrade, release pack and lifecycle tests remove their folders, and the DR folders they made,
when they end, their logs kept in the test's report folder first (owner, 31 Dec 2026, 08:36: "Can these tests start
cleaning up after them including dr test")."""

from __future__ import annotations

from pathlib import Path

import pytest
from eaxcli import test_folders as TF

REPO = Path(__file__).resolve().parents[3]


@pytest.fixture
def made(tmp_path):
    """A test's folder (with its mark, a log, a big file) and two DR folders beside it, and its report folder."""
    own = tmp_path / "EA-Explorer-lifecycle"
    (own / "logs").mkdir(parents=True)
    (own / ".eax-lifecycle-test").write_text("made by eax test lifecycle\n")
    (own / "logs" / "eax-up.log").write_text("up ok\n")
    (own / "work" / "logs").mkdir(parents=True)
    (own / "work" / "logs" / "huge.log").write_bytes(b"x" * (TF.LOG_FILE_MB * 2**20 + 1))
    (own / "work" / "images.tar").write_bytes(b"x" * 10)                      # not a log: not kept
    dr = tmp_path / "EA-Explorer-lifecycle-dr"
    (dr / "work" / "tests" / "run").mkdir(parents=True)
    (dr / "work" / "tests" / "run" / "report.md").write_text("# smoke\n")
    rdir = tmp_path / "work" / "tests" / "lifecycle-20261231T080000Z"
    rdir.mkdir(parents=True)
    return own, dr, tmp_path / "EA-Explorer-lifecycle-back", rdir


def test_the_folders_go_and_their_logs_stay(made, monkeypatch):
    monkeypatch.delenv(TF.KEEP, raising=False)
    own, dr, missing, rdir = made
    said = TF.tidy(own, ".eax-lifecycle-test", rdir, dr=[dr, missing], say=lambda *a: None)
    assert not own.exists() and not dr.exists()
    assert (rdir / "left" / own.name / "logs" / "eax-up.log").read_text() == "up ok\n"
    assert (rdir / "left" / dr.name / "work" / "tests" / "run" / "report.md").is_file()
    assert not (rdir / "left" / own.name / "work" / "logs" / "huge.log").exists()          # too big to keep
    assert not (rdir / "left" / own.name / "work" / "images.tar").exists()
    assert "removed: EA-Explorer-lifecycle, EA-Explorer-lifecycle-dr" in said and "2 log file(s) kept" in said


def test_a_folder_without_its_mark_is_never_removed(made, monkeypatch):
    monkeypatch.delenv(TF.KEEP, raising=False)
    own, dr, _missing, rdir = made
    (own / ".eax-lifecycle-test").unlink()
    said = TF.tidy(own, ".eax-lifecycle-test", rdir, dr=[], say=lambda *a: None)
    assert own.exists() and "NOT removed: EA-Explorer-lifecycle (not this test's" in said


def test_keep_folders_keeps_them_all(made, monkeypatch):
    monkeypatch.setenv(TF.KEEP, "1")
    own, dr, _missing, rdir = made
    assert "kept" in TF.tidy(own, ".eax-lifecycle-test", rdir, dr=[dr], say=lambda *a: None)
    assert own.exists() and dr.exists()


def test_what_this_user_cannot_delete_goes_as_root_on_linux(made, monkeypatch):
    monkeypatch.delenv(TF.KEEP, raising=False)
    own, _dr, _missing, rdir = made
    rooted = []
    said = TF.tidy(own, ".eax-lifecycle-test", rdir, say=lambda *a: None, remove_tree=lambda f: False,
                   root_rm=lambda f: rooted.append(f.name) or True)
    if TF.os.name == "nt":
        assert rooted == [] and "NOT removed" in said
    else:
        assert rooted == ["EA-Explorer-lifecycle"] and "removed: EA-Explorer-lifecycle" in said


def test_as_root_removes_only_that_folder(tmp_path):
    ran = []
    folder = tmp_path / "EA-Explorer-upgrade-test"
    folder.mkdir()
    TF.as_root(folder, run=lambda cmd, **k: ran.append(cmd))
    cmd = ran[0]
    assert cmd[:5] == ["docker", "run", "--rm", "--entrypoint", "rm"]
    assert cmd[-2:] == ["-rf", "/p/EA-Explorer-upgrade-test"] and f"{tmp_path.resolve()}:/p" in cmd


def test_every_host_test_tidies_when_it_ends():
    for name, needs in (("release_test", "test_folders.tidy(t.folder, MARK, rdir)"),
                        ("releasepack_test", "test_folders.tidy(t.folder, MARK, rdir)"),
                        ("lifecycle_test", '("drpack", "dr", "dr-temp", "back")'),
                        ("upgrade_test", 'dr=[beside(f, "upgrade-dr"), beside(f, "upgrade-temp")]')):
        text = (REPO / "eaxcli" / f"{name}.py").read_text(encoding="utf-8")
        assert needs in text, name
    up = (REPO / "eaxcli" / "upgrade_test.py").read_text(encoding="utf-8")
    assert up.count("    tidy(t)\n") == 2                                  # both ways the upgrade test runs
