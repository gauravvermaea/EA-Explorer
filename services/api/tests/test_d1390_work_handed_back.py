"""D1390: what a container running as root left in work/ and logs/ given back to the installation's owner, so the
next full test starts without sudo (the server, 1 Jan 2027: "work/db owned by root" stopped the start; owner, 14:40:
"also in next test ensure the root issue is gone on work folder")."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "ops"))

import handback  # noqa: E402


def _tree(tmp_path):
    work, logs = tmp_path / "work", tmp_path / "logs"
    for d in ("db", "dms", "proxy", "backups/application", "data/tls", "logs"):
        (work / d).mkdir(parents=True)
    (logs / "containers" / "api").mkdir(parents=True)
    for f in ("eaexplorer.env", "db/memory.env", "quiet.json", "backups/application/a.zip", "data/tls/x.pem"):
        (work / f).write_text("x", encoding="utf-8")
    (logs / "containers" / "api" / "2027-01-01.log").write_text("x", encoding="utf-8")
    return work, logs


def _rooted(root_names):
    """An lstat that says the named entries are root's."""
    def lstat(p):
        st = os.lstat(p)
        return SimpleNamespace(st_uid=0 if os.path.basename(p) in root_names else 1000, st_gid=st.st_gid)
    return lstat


def test_roots_files_are_given_to_the_config_files_owner(tmp_path, monkeypatch):
    work, logs = _tree(tmp_path)
    monkeypatch.setattr(handback, "owner", lambda config=None: (1000, 1000))
    lstat = _rooted({"db", "memory.env", "quiet.json", "a.zip", "x.pem", "2027-01-01.log", "application"})
    changed = []
    n = handback.sweep((work, logs), work / "eaexplorer.env", chown=lambda p, u, g: changed.append((Path(p), u, g)),
                       lstat=lstat)
    got = {p.relative_to(tmp_path).as_posix() for p, _u, _g in changed}
    assert got == {"work/db", "work/db/memory.env", "work/quiet.json", "logs/containers/api/2027-01-01.log"}
    assert n == 4 and all((u, g) == (1000, 1000) for _p, u, g in changed)


def test_nothing_is_done_when_the_config_file_is_roots_or_missing(tmp_path):
    assert handback.owner(tmp_path / "missing.env") is None
    calls = []
    assert handback.sweep((tmp_path,), tmp_path / "missing.env", chown=lambda *a: calls.append(a)) == 0 and calls == []


def test_the_helper_starts_it_and_its_image_carries_it():
    ops = (ROOT / "services" / "ops" / "ops.py").read_text(encoding="utf-8")
    assert "import handback" in ops and "handback.start()" in ops
    assert "COPY handback.py /app/handback.py" in (ROOT / "services" / "ops" / "Dockerfile").read_text(encoding="utf-8")


def test_a_clean_command_hands_work_back_before_it_checks_the_permissions():
    sh = (ROOT / "eax.sh").read_text(encoding="utf-8")
    block = sh[sh.index("  clean-run|clean-debug|clean-restart|clean-restart-full-test)"):]
    back, check = block.index("-exec chown -h $(id -u):$(id -g)"), block.index('"$BASH" ./eaxpy.sh permissions --mine')
    assert back < check and "sudo find" not in block and "sudo chown" not in block
    assert "! -path '/w/backups'" in block and 'uname -s)" = Linux' in block


# ---------------------------------------------------------------- the Command centre's and the schedules' runs
def _cmdrun():
    import importlib
    sys.path.insert(0, str(ROOT))
    return importlib.import_module("eaxcli.cmdrun")


def test_a_command_run_as_root_hands_back_what_it_made(tmp_path, monkeypatch):
    # the full test of 1 Jan 2027: work/images made by the monthly images check (run as root), then
    # eax images check --no-tell: Permission denied: work/images/check-20270101T130213Z.json
    R = _cmdrun()
    work, logs = _tree(tmp_path)
    (work / "images").mkdir()
    (work / "images" / "check-1.json").write_text("{}", encoding="utf-8")
    real = os.stat

    def stat(p, *a, **k):
        st = real(p, *a, **k)
        return SimpleNamespace(st_uid=1000, st_gid=1000) if str(p).endswith("eaexplorer.env") else st
    monkeypatch.setattr(R.os, "stat", stat)
    changed = []
    n = R.hand_back(tmp_path, chown=lambda p, u, g: changed.append((Path(p).relative_to(tmp_path).as_posix(), u, g)),
                    lstat=_rooted({"images", "check-1.json", "a.zip", "x.pem", "2027-01-01.log"}), euid=lambda: 0)
    got = {p for p, _u, _g in changed}
    assert {"work/images", "work/images/check-1.json", "logs/containers/api/2027-01-01.log"} <= got
    assert not any(p.startswith(("work/backups", "work/data")) for p in got)
    assert n >= 3 and all((u, g) == (1000, 1000) for _p, u, g in changed)


def test_a_command_run_not_as_root_changes_nothing(tmp_path):
    R = _cmdrun()
    calls = []
    assert R.hand_back(tmp_path, chown=lambda *a: calls.append(a), euid=lambda: 1000) == 0 and calls == []


def test_every_run_hands_back_however_it_ends():
    import inspect
    src = inspect.getsource(_cmdrun().run)
    assert "finally:" in src and "hand_back(root)" in src
