"""Before a full test starts: may everything that writes, write where it must? (D1354; owner, 30 Dec 2026, 07:59: "add a
test that would check all the permission it needs to start, if permissions are not there then fail").

On Linux a folder belongs to the user that made it, and the containers' users are not this one (D1353): the server's
full test of 29 Dec 2026 ran six hours to find that the API could not write a backup, the dev check could not write the
estate diagrams and eax secrets could not write its copy of the config file. This asks first, from each writer's side:

  * the API (uid 10001): every folder of the backups folder, and of the import and export folders when they are
    folders of this computer (not Docker volumes), it may write in;
  * this user: the folders and files the tests and eax write (work/, its tests, logs and config-history, logs/, docs/
    with the estate diagrams), and the copies of the config file it reads back.

Any that fails stops the test before anything runs, each with the command that sets it right (nothing is changed
here). Nothing is asked on Windows or macOS, where Docker Desktop maps the owners. Nothing here needs Docker.
"""

from __future__ import annotations

import os
import stat as st_
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

API_UID = API_GID = 10001         # services/api/Dockerfile: useradd --uid 10001 --gid 10001 eax

API_BACKUP_PARTS = ("application", "restores", "sync")   # what the API writes in the backups folder
# this user's: the folders it writes in, and the files it writes (relative to the installation's folder)
MINE_DIRS = ("work", "work/tests", "work/logs", "work/config-history", "logs", "docs", "docs/estate",
             "work/dms", "work/db")
# work/dms/workers.env and work/db/memory.env: eax up writes them, and the ops helper (root) when they are changed on the
# screens (D1369: the server's full test, 30 Dec 2026: the second made the first fail at the end of the run)
MINE_FILES = ("work/eaexplorer.env", "work/config.env", "docs/estate.md", "docs/estate/logical.drawio",
              "docs/estate/physical.drawio", "work/dms/workers.env", "work/db/memory.env")
READ_BACK = ("work/config-history",)  # every file in it: eax secrets and the site mirror read the newest copy


def may(st, uid: int, gid: int, want: int) -> bool:
    """Whether the user uid (group gid) has every right in want (an octal triplet: 4 read, 2 write, 1 into a folder) on
    a file whose stat is st (pure). Root may do anything."""
    if uid == 0:
        return True
    mode = st.st_mode
    if st.st_uid == uid:
        have = (mode >> 6) & 7
    elif st.st_gid == gid:
        have = (mode >> 3) & 7
    else:
        have = mode & 7
    return have & want == want


def folder(value: str, root: Path) -> Path | None:
    """The folder of this computer a setting names (./work/backups, /srv/eax/backups), or None for a Docker volume
    (eax-imports) (pure)."""
    v = (value or "").strip()
    if not v or not ("/" in v or v.startswith(".")):
        return None
    p = Path(v)
    return p if p.is_absolute() else root / p


def _who(uid: int) -> str:
    return "this user" if uid == getattr(os, "getuid", lambda: -1)() else f"uid {uid}"


PARTS = ("api", "mine")              # whose: the API's folders, this user's folders and files


def problems(root: Path, setting: Callable[[str, str], str], uid: int, gid: int,
             stat: Callable = os.stat, walk: Callable = os.walk, parts: tuple[str, ...] = PARTS,
             fixes: list[list[str]] | None = None) -> list[str]:
    """Every place a writer may not write (or this user may not read back), each with what sets it right; parts: whose
    to look at ("api", "mine"). fixes, when given, gets each fix as a command (run as root by --fix, D1373)."""
    out: list[str] = []
    fix = fixes.append if fixes is not None else (lambda _cmd: None)

    def look(path: Path) -> os.stat_result | None:
        try:
            return stat(path)
        except FileNotFoundError:
            return None
        except OSError as exc:
            out.append(f"{path}: cannot be looked at ({exc.strerror or exc}): "
                       f"sudo chown -R {uid}:{gid} {path}")
            fix(["chown", "-R", f"{uid}:{gid}", str(path)])
            return None

    # the API's folders: every directory it writes in (in the backups folder: the folder itself, to make its own, and
    # application, restores and sync, eax/backups.py and pairing.py; infrastructure/ is ops', which runs as root)
    api = (("EAX_BACKUP_DIR", "./work/backups", API_BACKUP_PARTS), ("EAX_IMPORT_DIR", "", None),
           ("EAX_EXPORT_DIR", "", None))
    for key, default, inside in api if "api" in parts else ():
        top = folder(setting(key, default), root)
        if top is None or look(top) is None:
            continue
        bad, open_ = [], []
        s = look(top)
        if s is not None and not may(s, API_UID, API_GID, 3):
            bad.append(str(top))
        if s is not None and s.st_mode & 0o002:
            open_.append(str(top))
        for start in ([top / x for x in inside] if inside is not None else [top]):
            if look(start) is None:
                continue
            for d, subs, _files in walk(start):
                subs[:] = [x for x in subs if not os.path.islink(os.path.join(d, x))]
                s = look(Path(d))
                if s is not None and not may(s, API_UID, API_GID, 3) and d not in bad:
                    bad.append(d)
                if s is not None and s.st_mode & 0o002 and d not in open_:    # every user may write: D1353's 777
                    open_.append(d)
        if bad:
            out.append(f"{key} ({top}): the API (uid {API_UID}) may not write in {len(bad)} folder(s), e.g. {bad[0]}: "
                       f"./eax.sh up shares them with it (its setup step, D1371), or: sudo chown -R {API_UID}:{gid} {top} "
                       f"&& sudo chmod -R u=rwX,g=rwXs,o= {top}")
            fix(["chown", "-R", f"{API_UID}:{gid}", str(top)])
            fix(["chmod", "-R", "u=rwX,g=rwXs,o=", str(top)])
        if open_:
            out.append(f"{key} ({top}): {len(open_)} folder(s) every user of this computer may write in, e.g. {open_[0]} "
                       "(a backup could be read or replaced): ./eax.sh up shares them with the API and your group only "
                       f"(2770, D1371), or: sudo chown -R {API_UID}:{gid} {top} && sudo chmod -R u=rwX,g=rwXs,o= {top}")
            if not bad:     # shared with the API and the group, never only closed to others: o= alone shut the API
                # out of a folder it reached only as "others" (D1373; the server, 31 Dec 2026, 09:48). With bad, its fix
                # above does the same.
                fix(["chown", "-R", f"{API_UID}:{gid}", str(top)])
                fix(["chmod", "-R", "u=rwX,g=rwXs,o=", str(top)])
    if "mine" not in parts:
        return out
    # this user's folders and files
    for rel in MINE_DIRS:
        p = root / rel
        s = look(p)
        if s is not None and not may(s, uid, gid, 7):
            out.append(f"{rel}/: {_who(uid)} may not write in it (it is uid {s.st_uid}'s): "
                       f"sudo chown -R {uid}:{gid} {p}")
            fix(["chown", "-R", f"{uid}:{gid}", str(p)])
    for rel in MINE_FILES:
        p = root / rel
        s = look(p)
        if s is not None and not may(s, uid, gid, 6):
            out.append(f"{rel}: {_who(uid)} may not read and write it (it is uid {s.st_uid}'s): "
                       f"sudo chown {uid}:{gid} {p}")
            fix(["chown", f"{uid}:{gid}", str(p)])
    for rel in READ_BACK:
        p = root / rel
        if look(p) is None:
            continue
        unread = []
        for d, _subs, files in walk(p):
            for f in files:
                s = look(Path(d) / f)
                if s is not None and st_.S_ISREG(s.st_mode) and not may(s, uid, gid, 4):
                    unread.append(f)
        if unread:
            out.append(f"{rel}/: {_who(uid)} may not read {len(unread)} file(s), e.g. {unread[0]}: "
                       f"sudo chown -R {uid}:{gid} {p}")
            fix(["chown", "-R", f"{uid}:{gid}", str(p)])
    return out


def wanted(platform: str = sys.platform) -> bool:
    """Linux only: Docker Desktop (Windows, macOS) maps the owners (pure)."""
    return platform.startswith("linux")


OK_SAID = {"api": "the API may write its backups, imports and exports",
           "mine": "this user may write its folders and files"}


def check(root: Path, setting: Callable[[str, str], str], say: Callable[[str], None] = print,
          platform: str = sys.platform, ids: tuple[int, int] | None = None, parts: tuple[str, ...] = PARTS,
          **kw) -> list[str]:
    """The check at a full test's start, and at eax up's (D1355): its findings ([] when all is well, or not on Linux);
    the caller stops on any."""
    if not wanted(platform):
        return []
    uid, gid = ids or (os.getuid(), os.getgid())
    found = problems(Path(root), setting, uid, gid, parts=parts, **kw)
    if found:
        say(f"Permissions (D1354): {len(found)} place(s) EA Explorer could not write in:")
        for f in found:
            say(f"  FAIL {f}")
    else:
        say("Permissions (D1354): ok, " + " and ".join(OK_SAID[p] for p in parts) + ".")
    return found


USAGE = "Usage: eax permissions [--api | --mine] [--fix]   (Linux: who may write where; exit 1 when any may not)"


def as_root(cmd: list[str], interactive: bool, run=subprocess.run) -> bool:
    """One fix run as root with sudo (D1373): asking for the password only on a terminal (sudo -n otherwise: never a
    prompt in a run left alone, nohup); whether it worked. Each command is an argument list, never a shell line."""
    sudo = ["sudo"] if interactive else ["sudo", "-n"]
    try:
        return run([*sudo, "--", *cmd], check=False).returncode == 0
    except OSError:
        return False


def fix_all(root: Path, setting: Callable[[str, str], str], say: Callable[[str], None], parts: tuple[str, ...],
            interactive: bool | None = None, ids: tuple[int, int] | None = None, run_root=as_root, **kw) -> list[str]:
    """--fix (D1373; owner, 31 Dec 2026, 09:00: "Please do all the permission and other things in script"): what the
    check finds, set right as root, then checked again; the findings left ([] when all is well)."""
    uid, gid = ids or (os.getuid(), os.getgid())
    cmds: list[list[str]] = []
    if not problems(Path(root), setting, uid, gid, parts=parts, fixes=cmds, **kw):
        return check(root, setting, say, ids=(uid, gid), parts=parts, **kw)
    tty = sys.stdin.isatty() if interactive is None else interactive
    seen: list[list[str]] = []
    for _round in range(3):                 # a fix may show the next (an owner first, then its mode): looked at again
        for c in cmds:
            if c in seen:
                continue
            seen.append(c)
            ok = run_root(c, tty)
            say(f"Permissions (D1373): {'set right' if ok else 'NOT set right'}: sudo {' '.join(c)}")
            if not ok and not tty:
                say("  (sudo would ask for a password, and nobody is here to type it: run it yourself, then this again)")
        cmds = []
        if not problems(Path(root), setting, uid, gid, parts=parts, fixes=cmds, **kw) or all(c in seen for c in cmds):
            break
    return check(root, setting, say, ids=(uid, gid), parts=parts, **kw)


def main(rest: list[str], root: Path | None = None, setting: Callable | None = None, say: Callable = print,
         platform: str = sys.platform) -> int:
    """eax permissions [--api | --mine] (D1355; owner, 30 Dec 2026, 08:03: "can the eax up, clean restart etc that start
    the application also check they have right permissions, this should be part of eax command"): the check on its
    own, exit 1 when any place fails. eax.sh up runs --mine before it starts anything and --api once the setup step
    has made the API's folders writable; restart and clean-restart start through up."""
    do_fix = "--fix" in rest
    rest = [a for a in rest if a != "--fix"]
    bad = [a for a in rest if a not in ("--api", "--mine")]
    if bad or len(rest) > 1:
        say(USAGE)
        return 2
    parts = ("api",) if rest == ["--api"] else ("mine",) if rest == ["--mine"] else PARTS
    if root is None or setting is None:
        from .core import ROOT
        from .core import setting as _setting
        root, setting = root or ROOT, setting or _setting
    if not wanted(platform):
        say("Permissions (D1354): not checked here (Docker Desktop maps the owners on Windows and macOS).")
        return 0
    if do_fix:
        return 1 if fix_all(root, setting, say, parts) else 0
    return 1 if check(root, setting, say, platform=platform, parts=parts) else 0


def bash_path() -> str:
    """The bash to run eax.sh with."""
    import shutil
    return shutil.which("bash") or "/bin/bash"


def run_shell(cmd: list[str]) -> int:
    """eax.sh setup-groups run in this window, so its sudo can ask for the password here (D1375); its exit code."""
    return subprocess.run(cmd, check=False).returncode


def setup_groups(rest: list[str], root: Path | None = None, setting: Callable | None = None, say: Callable = print,
                 platform: str = sys.platform, fix=fix_all, environ=os.environ, run_shell=run_shell) -> int:
    """eax setup-groups (D1373; owner, 31 Dec 2026, 09:03: "have eax setup-groups as a command that we need to run and
    create groups before we do this. If this has not been done it will stop this way clean restart can run in
    background"). eax.sh makes the group and puts this user in it (sudo, at the terminal), then runs this with the
    group active: every folder and file set right as root (sudo asks for the password once, here), then checked. The
    commands that start EA Explorer never run sudo: they only check, and stop until this has been done."""
    if rest:
        say("Usage: eax setup-groups   (Linux, once, at a terminal: sudo asks for your password)")
        return 2
    if not wanted(platform):
        say("Nothing to set up here: Docker Desktop maps the owners on Windows and macOS (D1373).")
        return 0
    if environ.get("EAX_HOST_USER"):
        say("Nothing to set up here: inside eax's container the computer's groups are not seen; its folders stay "
            "your own group's (D1375).")
        return 0
    if not environ.get("EAX_SETUP_GROUPS_SHELL"):     # eaxpy or eax setup server: the group is made by eax.sh (D1375)
        from .core import ROOT as _root
        return run_shell([bash_path(), str(Path(root or _root) / "eax.sh"), "setup-groups"])
    if root is None or setting is None:
        from .core import ROOT
        from .core import setting as _setting
        root, setting = root or ROOT, setting or _setting
    gid = environ.get("EAX_HOST_GID", "")
    ids = (os.getuid(), int(gid) if gid.isdigit() else os.getgid())
    left = fix(root, setting, say, PARTS, interactive=True, ids=ids)
    if left:
        say("setup-groups (D1373): not everything could be set right (above).")
        return 1
    say("setup-groups (D1373): done. ./eax.sh up, restart and the clean restarts now run without asking anything "
        "(nohup too).")
    return 0
