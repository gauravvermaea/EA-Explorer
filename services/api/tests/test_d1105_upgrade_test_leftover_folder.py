"""The upgrade test empties an earlier test's folder fully, read-only files too (owner, 6 Dec 2026, 07:28: "Please fix
the leftover folder fix"; D1105): the full test of 5 Dec 2026 failed at step 2 because a plain delete had left the
deploy repository's .git (git's read-only objects on Windows) and its marker gone, so the clone was refused."""
from __future__ import annotations

import os
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from eaxcli import upgrade_test as UT  # noqa: E402


def _git_like(folder: Path) -> Path:
    obj = folder / ".git" / "objects" / "ab"
    obj.mkdir(parents=True)
    f = obj / "cdef"
    f.write_bytes(b"x")
    os.chmod(f, stat.S_IREAD)                      # as git leaves its objects
    return f


def test_a_folder_with_read_only_files_is_removed(tmp_path):
    f = tmp_path / "EA-Enterpise-upgrade-test"
    _git_like(f)
    (f / UT.MARK).write_text("mine", encoding="utf-8")
    assert UT.remove_tree(f) is True and not f.exists()
    assert UT.remove_tree(f) is True                # nothing there: nothing to do, no error


def test_a_folder_holding_only_an_earlier_tests_git_is_its_own(tmp_path):
    f = tmp_path / "EA-Enterpise-upgrade-test"
    _git_like(f)
    assert UT.leftover(f) is True
    (f / "notes.txt").write_text("someone's", encoding="utf-8")
    assert UT.leftover(f) is False                  # someone else's: still refused


def test_a_folder_that_will_not_go_is_said_not_cloned_over(tmp_path, monkeypatch):
    f = tmp_path / "EA-Enterpise-upgrade-test"
    f.mkdir()
    (f / UT.MARK).write_text("mine", encoding="utf-8")
    monkeypatch.setattr(UT.shutil, "rmtree", lambda *a, **k: None)      # a file held open
    assert UT.remove_tree(f) is False

    class T:
        folder, results, commands = f, [], []

        def rec(self, name, ok, detail=""):
            self.results.append((name, ok, detail))
            return ok

        def sh(self, what, cmd, **kw):
            self.commands.append((what, cmd))
            return 0, ""
    t = T()
    monkeypatch.setattr(UT, "launcher", lambda: ["eax"])
    UT.run(t, "16.0.0", "16.5.0")
    assert ("2 the earlier test's folder removed", False) in [(n, ok) for n, ok, _ in t.results]
    assert not any(c[1][:2] == ["git", "clone"] for c in t.commands)
