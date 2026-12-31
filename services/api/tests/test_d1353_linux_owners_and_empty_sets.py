"""D1353: what the server's full test of 29 Dec 2026 found on Linux, where Docker Desktop no longer maps the owners.

- the API (uid 10001) could not write in work/backups, the host user's: every model backup and model delete failed
  ("Permission denied: '/data/backups/application'");
- the dev check's test runner could not write docs/estate.md nor work/tests/unit-coverage.json in the repo;
- ops (root) copied the config file into work/config-history as root's, kept private: the host user could not read it;
- an empty folder was left out of a backup, so a restore left the files made in it later;
- two of the new journeys (D1345) looked for the wrong row and a model the list never offers."""

from __future__ import annotations

import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "ops"))


# ---------------------------------------------------------------- the API's folders writable
def test_every_directory_of_the_apis_folders_is_made_writable(tmp_path):
    # the API's and the host's group's, 2770, since D1371 (777 before: every user's)
    from eax.setup.__main__ import ensure_writable as _ensure
    owned = {}

    def ensure_writable(root):
        return _ensure(root, environ={"EAX_HOST_GID": "1000"}, chown=lambda d, u, g: owned.__setitem__(d, (u, g)))
    (tmp_path / "backups" / "application" / "m1").mkdir(parents=True)
    (tmp_path / "imports").mkdir()
    f = tmp_path / "backups" / "application" / "m1" / "a.zip"
    f.write_text("x", encoding="utf-8")
    os.chmod(f, 0o600)
    for d in (tmp_path / "backups", tmp_path / "backups" / "application", tmp_path / "backups" / "application" / "m1",
              tmp_path / "imports"):
        os.chmod(d, 0o755)
    assert ensure_writable(tmp_path) == 4
    for d in ("backups", "backups/application", "backups/application/m1", "imports"):
        assert stat.S_IMODE(os.stat(tmp_path / d).st_mode) == 0o2770, d
        assert owned[str(tmp_path / d)] == (10001, 1000), d
    assert stat.S_IMODE(os.stat(f).st_mode) == 0o600                       # files left as they are
    assert ensure_writable(tmp_path / "none") == 0


def test_the_setup_service_has_them_and_does_it():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    setup = compose[compose.index("\n  setup:\n"):compose.index("\n  proxy:\n")]
    for mount in ("${EAX_BACKUP_DIR:-./work/backups}:/eax-writable/backups",
                  "${EAX_IMPORT_DIR:-eax-imports}:/eax-writable/imports",
                  "${EAX_EXPORT_DIR:-eax-exports}:/eax-writable/exports"):
        assert mount in setup
    assert 'user: "0"' in setup
    main = (ROOT / "services" / "api" / "eax" / "setup" / "__main__.py").read_text(encoding="utf-8")
    assert 'ensure_writable(Path(env("EAX_WRITABLE_MOUNT", "/eax-writable")))' in main


# ---------------------------------------------------------------- the dev check's runner as the folder's user
def test_on_linux_the_runner_is_the_hosts_user():
    from eaxcli import dev_cli as D
    got = D.as_host_user(1000, 1000)
    assert got[:4] == ["-u", "1000:1000", "-e", "HOME=/tmp"]
    assert got[4] == "-e" and got[5].startswith("USER=") and got[6:8] == ["-e", got[5].replace("USER=", "LOGNAME=")]
    assert len(got[5]) > len("USER=")                                       # getpass.getuser() then has a name
    assert D.as_host_user(0, 0) == []                                       # root: as it was
    args = D.in_runner(["-m", "pytest"])
    assert args[:3] == ["--profile", "test", "run"] and "testrunner" in args
    if sys.platform.startswith("linux") and os.getuid():
        assert args[args.index("-u") + 1] == f"{os.getuid()}:{os.getgid()}"


def test_elsewhere_nothing_changes(monkeypatch):
    from eaxcli import dev_cli as D
    monkeypatch.setattr(D.sys, "platform", "win32")
    assert D.as_host_user() == [] and "-u" not in D.in_runner(["x"])


# ---------------------------------------------------------------- ops: the config file's copies the owner's
def test_a_copy_of_the_config_file_is_its_owners(monkeypatch, tmp_path):
    import ops
    cfg = tmp_path / "eaexplorer.env"
    cfg.write_text("A=1\n", encoding="utf-8")
    os.chmod(cfg, 0o600)
    monkeypatch.setattr(ops, "CONFIG", str(cfg))
    monkeypatch.setattr(ops, "HISTORY", str(tmp_path / "config-history"))
    owned = []
    monkeypatch.setattr(ops.os, "chown", lambda p, u, g: owned.append((Path(p).name, u, g)))
    name = ops.copy_config("self-test", "why")
    st = os.stat(cfg)
    assert owned == [("config-history", st.st_uid, st.st_gid), (name, st.st_uid, st.st_gid)]
    assert (tmp_path / "config-history" / name).read_text(encoding="utf-8") == "A=1\n"


def test_a_chown_that_is_refused_changes_nothing(monkeypatch, tmp_path):
    import ops

    def no(*a):
        raise PermissionError("not root")
    monkeypatch.setattr(ops.os, "chown", no)
    ops.owned_like(str(tmp_path), str(tmp_path))                            # no error


# ---------------------------------------------------------------- an empty folder backed up, so a restore empties it
def _backup(tmp_path, imports_files: list[str]):
    sh = (ROOT / "services" / "backup" / "backup.sh").read_text(encoding="utf-8")
    start, end = sh.index("# the other file sets"), sh.index("( cd \"$TARGET\"")
    tarset = (ROOT / "services" / "backup" / "tarset.sh").read_text(encoding="utf-8")
    imports = tmp_path / "imports"
    imports.mkdir()
    for n in imports_files:
        (imports / n).write_text("x", encoding="utf-8")
    target = tmp_path / "b"
    (target / "files").mkdir(parents=True)
    script = (f"{tarset}\nTARGET={target}\nEAX_BACKUP_TLS={tmp_path}/none EAX_BACKUP_REPORTS={tmp_path}/none\n"
              f"EAX_BACKUP_IMPORTS={imports} EAX_BACKUP_EXPORTS={tmp_path}/none EAX_BACKUP_PERSIST={tmp_path}/none\n"
              + sh[start:end])
    out = subprocess.run(["sh", "-c", script], capture_output=True, text=True, check=False)
    assert out.returncode == 0, out.stderr
    return target / "files"


@pytest.mark.skipif(sys.platform.startswith("win"), reason="sh and tar")
def test_an_empty_folder_is_backed_up(tmp_path):
    files = _backup(tmp_path, [])
    assert (files / "imports.tar.gz").is_file()                            # before D1353: left out
    assert not (files / "tls.tar.gz").exists()                             # a folder this container has not: left out


@pytest.mark.skipif(sys.platform.startswith("win"), reason="sh and tar")
def test_a_folder_with_files_is_backed_up_as_before(tmp_path):
    files = _backup(tmp_path, ["a.txt"])
    listed = subprocess.run(["tar", "-tzf", str(files / "imports.tar.gz")], capture_output=True, text=True, check=True)
    assert "./a.txt" in listed.stdout


def test_documents_too():
    sh = (ROOT / "services" / "backup" / "backup.sh").read_text(encoding="utf-8")
    assert 'if [ -d "${EAX_BACKUP_DOCS:-/mayan}" ]; then' in sh and 'ls -A' not in sh


# ---------------------------------------------------------------- the two journeys, from the screens' code
def test_the_two_journeys_follow_the_screens():
    from eax.testing.ui_flows import NEW_FEATURE_JOURNEYS
    by = {j["name"].split(":")[0]: j for j in NEW_FEATURE_JOURNEYS}
    take = [s for s in by["Agile sprints"]["steps"] if s.get("click") == "Take out"][0]
    assert take["within"].startswith("tr:has(td:text-is(") and "row" not in take
    jsx = (ROOT / "services" / "web" / "src" / "Sprints.jsx").read_text(encoding="utf-8")
    assert "<td>{b.title}</td>" in jsx and 'onClick={() => remove(b)}>Take out</button>' in jsx
    steps = by["enterprise discovery"]["steps"]
    i = next(n for n, s in enumerate(steps) if s.get("click") == "＋ New model")
    assert [s.get("fill") or s.get("select") or s.get("click") for s in steps[i:i + 5]] == [
        "＋ New model", "Name", "Start from", "Create", "Target model"]
    assert steps[i + 4]["option"] == "self_test_{sid} discovery target {role}"
    assert not any(s.get("option") == "{model_name}" for s in steps)
    disc = (ROOT / "services" / "web" / "src" / "DiscoveryProjects.jsx").read_text(encoding="utf-8")
    assert "＋ New model</button>" in disc and "onCreated={(m) => { setMade(m); set(\"target_model\", m.id); }}" in disc
    marks = (ROOT / "services" / "web" / "src" / "ModelMarks.jsx").read_text(encoding="utf-8")
    assert "export const liveModels = (list) => withoutSelfTest(list)" in marks      # why the run's models are not there
