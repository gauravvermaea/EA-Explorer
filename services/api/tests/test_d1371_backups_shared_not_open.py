"""D1371: the folders the API writes in (backups, imports, exports) are the API's and the host user's group's, mode 2770,
not every user's (D1353 made them 777; SonarQube: "Make sure this permission is safe" at setup/__main__.py: anyone on the
computer could read a backup or put a tampered one there)."""

from __future__ import annotations

import os
import stat
from pathlib import Path

from eaxcli import permissions_check as P

from eax.setup import __main__ as S

REPO = Path(__file__).resolve().parents[3]


def test_the_group_is_the_shared_one_then_the_hosts_then_the_folders(tmp_path):
    assert S.shared_gid(tmp_path, {"EAX_SHARED_GID": "2001", "EAX_HOST_GID": "1000"}) == 2001
    assert S.shared_gid(tmp_path, {"EAX_HOST_GID": "1000"}) == 1000
    assert S.shared_gid(tmp_path, {"EAX_HOST_GID": "", "EAX_SHARED_GID": "x"}) == os.stat(tmp_path).st_gid


def test_every_folder_is_the_apis_and_the_groups_and_nobody_elses(tmp_path):
    (tmp_path / "backups" / "application").mkdir(parents=True)
    os.chmod(tmp_path / "backups", 0o777)                                  # D1353's
    owned = {}
    n = S.ensure_writable(tmp_path, environ={"EAX_HOST_GID": "1000"}, chown=lambda d, u, g: owned.__setitem__(d, (u, g)))
    assert n == 2
    for d in ("backups", "backups/application"):
        mode = stat.S_IMODE(os.stat(tmp_path / d).st_mode)
        assert mode == 0o2770 and not mode & 0o007, d                     # nothing for others; new files keep the group
        assert owned[str(tmp_path / d)] == (S.API_UID, 1000)


def test_an_owner_refused_still_takes_the_mode(tmp_path, capsys):
    (tmp_path / "exports").mkdir()

    def refuse(d, u, g):
        raise PermissionError("Operation not permitted")
    S.ensure_writable(tmp_path, environ={"EAX_HOST_GID": "1000"}, chown=refuse)
    assert stat.S_IMODE(os.stat(tmp_path / "exports").st_mode) == 0o2770
    assert "could not be given to 10001:1000" in capsys.readouterr().err


def _tree(dirs):
    class St:
        def __init__(self, uid, gid, mode):
            self.st_uid, self.st_gid, self.st_mode = uid, gid, stat.S_IFDIR | mode

    def st(p):
        k = Path(p).as_posix()
        if k in dirs:
            return St(*dirs[k])
        raise FileNotFoundError(k)

    def walk(top):
        top = Path(top).as_posix()
        for d in sorted(k for k in dirs if k == top or k.startswith(top + "/")):
            yield d, [Path(k).name for k in dirs if Path(k).parent.as_posix() == d], []
    return {"stat": st, "walk": walk}


def test_the_permissions_check_says_a_folder_every_user_may_write_in():
    dirs = {"/i/work/backups": (10001, 1000, 0o777), "/i/work/backups/application": (10001, 1000, 0o2770)}
    got = "\n".join(P.problems(Path("/i"), lambda k, d: d, 1000, 1000, parts=("api",), **_tree(dirs)))
    assert "1 folder(s) every user of this computer may write in, e.g. /i/work/backups" in got
    dirs["/i/work/backups"] = (10001, 1000, 0o2770)
    assert P.problems(Path("/i"), lambda k, d: d, 1000, 1000, parts=("api",), **_tree(dirs)) == []


def test_the_launchers_and_compose_give_the_host_users_group():
    assert 'export EAX_HOST_GID="${EAX_HOST_GID:-$(id -g)}"' in (REPO / "eax.sh").read_text(encoding="utf-8")
    assert 'os.environ.setdefault("EAX_HOST_GID", host_gid())' in (REPO / "eaxcli" / "core.py").read_text(
        encoding="utf-8")                                                  # eax-operators or this user's (D1372)
    assert "EAX_HOST_GID: ${EAX_HOST_GID:-}" in (REPO / "docker-compose.yml").read_text(encoding="utf-8")
    src = (REPO / "services" / "api" / "eax" / "setup" / "__main__.py").read_text(encoding="utf-8")
    fn = src.split("def ensure_writable(")[1].split("\ndef ")[0]
    assert "chmod(d, 0o777)" not in fn and "chmod(d, SHARED_MODE)" in fn                       # what SonarQube found (line 206)
