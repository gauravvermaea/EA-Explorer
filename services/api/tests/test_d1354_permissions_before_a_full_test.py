"""D1354: before a full test starts on Linux, every writer's permissions are checked, and the test stops when any is
missing (owner, 30 Dec 2026, 07:59: "add a test that would check all the permission it needs to start, if permissions
are not there then fail")."""

from __future__ import annotations

import os
from pathlib import Path
from types import SimpleNamespace

import pytest
from eaxcli import permissions_check as P

ROOT = Path(__file__).resolve().parents[3]
ME, MY_GROUP = 1000, 1000


def S(uid, gid, mode, folder=True):
    return SimpleNamespace(st_uid=uid, st_gid=gid, st_mode=(0o040000 if folder else 0o100000) | mode)


# ---------------------------------------------------------------- who may do what
@pytest.mark.parametrize(("st", "uid", "gid", "want", "ok"), [
    (S(1000, 1000, 0o755), 1000, 1000, 7, True),          # the owner
    (S(1000, 1000, 0o755), 10001, 10001, 3, False),       # the API in the host user's folder: the server's 29 Dec
    (S(1000, 1000, 0o777), 10001, 10001, 3, True),        # made writable by the setup step (D1353)
    (S(10001, 10001, 0o755), 10001, 10001, 3, True),      # the API's own
    (S(0, 0, 0o700), 1000, 1000, 7, False),               # root's folder (ops made config-history)
    (S(0, 0, 0o600, False), 1000, 1000, 4, False),        # root's private copy of the config file
    (S(1000, 1000, 0o600, False), 1000, 1000, 6, True),
    (S(0, 1000, 0o770), 1000, 1000, 7, True),             # by the group
    (S(0, 0, 0o700), 0, 0, 7, True),                      # root may do anything
])
def test_may(st, uid, gid, want, ok):
    assert P.may(st, uid, gid, want) is ok


def test_a_folder_of_this_computer_or_a_docker_volume(tmp_path):
    assert P.folder("./work/backups", tmp_path) == tmp_path / "work" / "backups"
    assert P.folder("/srv/eax/backups", tmp_path) == Path("/srv/eax/backups")
    assert P.folder("eax-imports", tmp_path) is None and P.folder("", tmp_path) is None


# ---------------------------------------------------------------- the whole check, on a made-up tree
def tree(owners: dict[str, tuple[int, int, int]], files: dict[str, tuple[int, int, int]] | None = None):
    """stat and walk over a made-up installation: folders and files by path, each (uid, gid, mode)."""
    files = files or {}

    def stat(p):
        k = Path(p).as_posix()
        if k in owners:
            return S(*owners[k])
        if k in files:
            return S(*files[k], folder=False)
        raise FileNotFoundError(k)

    def walk(top):
        t = Path(top).as_posix()
        for d in sorted(k for k in owners if k == t or k.startswith(t + "/")):
            subs = [Path(k).name for k in owners if Path(k).parent.as_posix() == d]
            fs = [Path(k).name for k in files if Path(k).parent.as_posix() == d]
            yield d, subs, fs
    return {"stat": stat, "walk": walk}


R = Path("/i")
FINE = {"/i/work": (ME, MY_GROUP, 0o755), "/i/work/tests": (ME, MY_GROUP, 0o755), "/i/work/logs": (ME, MY_GROUP, 0o755),
        "/i/work/config-history": (ME, MY_GROUP, 0o755), "/i/logs": (ME, MY_GROUP, 0o755), "/i/docs": (ME, MY_GROUP, 0o755),
        "/i/work/backups": (10001, MY_GROUP, 0o2770), "/i/work/backups/application": (10001, MY_GROUP, 0o2770),
        "/i/work/backups/infrastructure": (0, 0, 0o755)}            # ops' (root's): the API never writes there
FILES = {"/i/work/eaexplorer.env": (ME, MY_GROUP, 0o600), "/i/docs/estate.md": (ME, MY_GROUP, 0o644),
         "/i/work/config-history/eaexplorer.env.1.secrets": (ME, MY_GROUP, 0o600)}


def setting(k, d):
    return d


def test_all_well_is_no_problem():
    assert P.problems(R, setting, ME, MY_GROUP, **tree(FINE, FILES)) == []


def test_the_servers_29_dec_findings_are_each_found():
    bad = dict(FINE, **{"/i/work/backups": (ME, MY_GROUP, 0o755), "/i/work/backups/application": (ME, MY_GROUP, 0o755),
                        "/i/work/config-history": (0, 0, 0o755)})
    files = dict(FILES, **{"/i/docs/estate.md": (10001, 10001, 0o644),
                           "/i/work/config-history/eaexplorer.env.2.x.y": (0, 0, 0o600)})
    got = P.problems(R, setting, ME, MY_GROUP, **tree(bad, files))
    text = "\n".join(got)
    assert "EAX_BACKUP_DIR (/i/work/backups): the API (uid 10001) may not write in 2 folder(s)" in text
    assert f"sudo chown -R 10001:{MY_GROUP} /i/work/backups" in text                 # the API's and yours (D1371)
    assert "work/config-history/: " in text and "may not write in it (it is uid 0's)" in text
    assert "docs/estate.md: " in text and "sudo chown 1000:1000 /i/docs/estate.md" in text
    assert "may not read 1 file(s), e.g. eaexplorer.env.2.x.y" in text
    assert len(got) == 4


def test_a_docker_volume_is_not_looked_at_and_a_folder_setting_is():
    seen = []
    t = tree(dict(FINE, **{"/srv/imp": (ME, MY_GROUP, 0o755)}), FILES)
    stat = t["stat"]
    t["stat"] = lambda p: seen.append(Path(p).as_posix()) or stat(p)
    vol = P.problems(R, lambda k, d: "eax-imports" if k == "EAX_IMPORT_DIR" else d, ME, MY_GROUP, **t)
    assert vol == [] and "/srv/imp" not in seen
    got = P.problems(R, lambda k, d: "/srv/imp" if k == "EAX_IMPORT_DIR" else d, ME, MY_GROUP, **t)
    assert len(got) == 1 and got[0].startswith("EAX_IMPORT_DIR (/srv/imp): the API")


# ---------------------------------------------------------------- where it runs, and that it stops the test
def test_only_on_linux():
    said = []
    assert P.check(R, setting, said.append, platform="win32") == [] and said == []
    assert P.check(R, setting, said.append, platform="darwin") == []


def test_it_says_ok_or_lists_each(tmp_path):
    said = []
    assert P.check(R, setting, said.append, platform="linux", ids=(ME, MY_GROUP), **tree(FINE, FILES)) == []
    assert said[0].startswith("Permissions (D1354): ok")
    said.clear()
    bad = dict(FINE, **{"/i/logs": (0, 0, 0o755)})
    found = P.check(R, setting, said.append, platform="linux", ids=(ME, MY_GROUP), **tree(bad, FILES))
    assert len(found) == 1 and said[0] == "Permissions (D1354): 1 place(s) EA Explorer could not write in:"
    assert said[1].startswith("  FAIL logs/:")


def test_a_real_folder_here(tmp_path):
    (tmp_path / "work" / "backups" / "application").mkdir(parents=True)
    os.chmod(tmp_path / "work" / "backups", 0o755)
    got = P.problems(tmp_path, setting, 1000, 1000)
    if os.getuid() == 0:                  # the folders are root's here: this user (1000) may not write them
        assert any("the API (uid 10001)" in g for g in got) and any(g.startswith("work/:") for g in got)


def test_the_full_test_stops_before_anything_runs():
    src = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    i, j = src.index("docker_abilities()                     # first of all"), src.index("folder_permissions()     ")
    assert 0 < j - i < 200
    body = src[src.index("def folder_permissions()"):src.index("def room_once(")]
    assert "raise Failure(" in body and "Nothing was changed." in body
    assert "chmod" not in body.replace("D1353", "") and "subprocess" not in body           # it changes nothing


def test_it_checks_where_the_api_writes():
    api = (ROOT / "services" / "api" / "eax" / "backups.py").read_text(encoding="utf-8")
    assert 'root() / "application"' in api and 'root() / "restores"' in api
    assert 'bk.root() / "sync"' in (ROOT / "services" / "api" / "eax" / "pairing.py").read_text(encoding="utf-8")
    assert P.API_BACKUP_PARTS == ("application", "restores", "sync")
    assert "useradd --system --uid 10001 --gid 10001" in (ROOT / "services" / "api" / "Dockerfile").read_text(encoding="utf-8")
