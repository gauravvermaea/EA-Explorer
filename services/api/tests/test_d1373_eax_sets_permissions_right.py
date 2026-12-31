"""D1373: eax setup-groups, once, at a terminal, sets every folder and file right as root (sudo asks for the password
there), then checks; the commands that start EA Explorer only check and never run sudo, so they run in the background
(owner, 31 Dec 2026, 09:03 and 09:05: "If we ask password to be entered when running each clean retsrat it will not
work because no one will be there to add the password")."""

from __future__ import annotations

import stat
from pathlib import Path

from eaxcli import permissions_check as P

REPO = Path(__file__).resolve().parents[3]
ME, MINE = 1000, 1000


class St:
    def __init__(self, uid, gid, mode, kind=stat.S_IFDIR):
        self.st_uid, self.st_gid, self.st_mode = uid, gid, kind | mode


def tree(dirs, files):
    def st(p):
        k = Path(p).as_posix()
        if k in dirs:
            return St(*dirs[k])
        if k in files:
            return St(*files[k], kind=stat.S_IFREG)
        raise FileNotFoundError(k)

    def walk(top):
        top = Path(top).as_posix()
        for d in sorted(k for k in dirs if k == top or k.startswith(top + "/")):
            yield (d, [Path(k).name for k in dirs if Path(k).parent.as_posix() == d],
                   [Path(k).name for k in files if Path(k).parent.as_posix() == d])
    return {"stat": st, "walk": walk}


ROOT = Path("/i")
FINE = {"/i/work": (ME, MINE, 0o755), "/i/work/dms": (ME, MINE, 0o755)}


def test_every_finding_comes_with_its_fix_as_a_command_never_a_shell_line():
    dirs = dict(FINE, **{"/i/work/dms": (0, 0, 0o755), "/i/work/backups": (ME, MINE, 0o777)})
    files = {"/i/work/dms/workers.env": (0, 0, 0o644)}
    cmds = []
    found = P.problems(ROOT, lambda k, d: d, ME, MINE, fixes=cmds, **tree(dirs, files))
    assert len(found) == 3
    assert ["chown", "-R", "1000:1000", "/i/work/dms"] in cmds
    assert ["chown", "1000:1000", "/i/work/dms/workers.env"] in cmds
    # an open folder the API reached only as "others": shared with it and the group, never only closed (09:48)
    assert ["chown", "-R", "10001:1000", "/i/work/backups"] in cmds
    assert ["chmod", "-R", "u=rwX,g=rwXs,o=", "/i/work/backups"] in cmds
    assert ["chmod", "-R", "o=", "/i/work/backups"] not in cmds
    assert all(isinstance(c, list) and c[0] in ("chown", "chmod") for c in cmds)


def test_fix_runs_each_once_as_root_then_checks_again():
    state = {"/i/work/dms": (0, 0, 0o755)}
    ran = []

    def root(cmd, interactive):
        ran.append((cmd, interactive))
        state["/i/work/dms"] = (ME, MINE, 0o755)                            # as chown would
        return True
    said = []
    left = P.fix_all(ROOT, lambda k, d: d, said.append, ("mine",), interactive=True, ids=(ME, MINE), run_root=root,
                     stat=lambda p: tree(dict(FINE, **state), {})["stat"](p),
                     walk=lambda p: tree(dict(FINE, **state), {})["walk"](p))
    assert left == [] and ran == [(["chown", "-R", "1000:1000", "/i/work/dms"], True)]
    assert any("set right: sudo chown -R 1000:1000 /i/work/dms" in s for s in said)
    assert any(s.startswith("Permissions (D1354): ok") for s in said)


def test_in_a_run_left_alone_sudo_never_asks_and_it_says_what_to_run():
    said = []
    left = P.fix_all(ROOT, lambda k, d: d, said.append, ("mine",), interactive=False, ids=(ME, MINE),
                     run_root=lambda cmd, interactive: False, **tree(dict(FINE, **{"/i/work/dms": (0, 0, 0o755)}), {}))
    assert left and any("nobody is here to type it" in s for s in said)


def test_as_root_asks_on_a_terminal_only_and_passes_arguments_not_a_line():
    seen = []

    class R:
        returncode = 0
    P.as_root(["chown", "1000:1000", "/i/a b; rm -rf /"], True, run=lambda c, check: seen.append(c) or R())
    P.as_root(["chmod", "-R", "o=", "/i/x"], False, run=lambda c, check: seen.append(c) or R())
    assert seen[0] == ["sudo", "--", "chown", "1000:1000", "/i/a b; rm -rf /"]
    assert seen[1] == ["sudo", "-n", "--", "chmod", "-R", "o=", "/i/x"]


def test_the_start_commands_only_check_and_never_run_sudo():
    sh = (REPO / "eax.sh").read_text(encoding="utf-8")
    assert "permissions --mine --fix" not in sh and "permissions --api --fix" not in sh
    assert sh.count("./eaxpy.sh permissions --mine ||") == 2 and sh.count("./eax.sh setup-groups sets it right") >= 3
    assert 'if [ "$CMD" = setup-groups ]; then setup_groups; exit $?; fi' in sh
    assert 'operators_make "sudo -n"' in sh and "operators_make sudo ||" in sh     # asks only in setup-groups
    assert "|setup-groups|" in sh and '"setup-groups"' in (REPO / "eax.ps1").read_text(encoding="utf-8")
    assert P.main(["--fix", "--x"]) == 2


def test_setup_groups_fixes_with_the_groups_id_asking_for_the_password():
    seen = {}

    def fix(root, setting, say, parts, interactive, ids):
        seen.update(parts=parts, interactive=interactive, ids=ids)
        return []
    said = []
    rc = P.setup_groups([], root=ROOT, setting=lambda k, d: d, say=said.append, platform="linux", fix=fix,
                        environ={"EAX_HOST_GID": "2001", "EAX_SETUP_GROUPS_SHELL": "1"})
    assert rc == 0 and seen["interactive"] is True and seen["ids"][1] == 2001 and seen["parts"] == P.PARTS
    assert any("now run without asking anything" in s for s in said)


def test_setup_groups_says_what_is_left_and_fails():
    rc = P.setup_groups([], root=ROOT, setting=lambda k, d: d, say=lambda s: None, platform="linux",
                        fix=lambda *a, **k: ["x"], environ={"EAX_SETUP_GROUPS_SHELL": "1"})
    assert rc == 1


def test_setup_groups_has_nothing_to_do_on_windows_and_takes_no_options():
    said = []
    assert P.setup_groups([], say=said.append, platform="win32") == 0 and "Nothing to set up" in said[0]
    assert P.setup_groups(["--x"], say=lambda s: None, platform="linux") == 2


def test_it_is_a_command_of_the_machine_itself_and_documented():
    from eaxcli import command_tests, commands
    assert "setup-groups" in commands.HOST and "setup-groups" in commands.HOST_WHY
    assert "setup-groups" in command_tests.NOT_RUN
    assert "### setup-groups" in (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert 'command == "setup-groups"' in (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")


def test_the_servers_open_backups_end_the_apis_and_the_groups():
    """The server, 31 Dec 2026, 09:48: work/backups was 777 and the user's; o= alone shut the API out."""
    state = {"/i/work/backups": (ME, 1001, 0o777)}

    def root(cmd, interactive):
        st_ = state["/i/work/backups"]
        if cmd[0] == "chown":
            u, g = cmd[-2].split(":")
            state["/i/work/backups"] = (int(u), int(g), st_[2])
        elif cmd[-2] == "o=":
            state["/i/work/backups"] = (st_[0], st_[1], st_[2] & 0o770)
        else:
            state["/i/work/backups"] = (st_[0], st_[1], 0o2770)
        return True

    def fs():
        return tree(dict(FINE, **state), {})
    left = P.fix_all(ROOT, lambda k, d: d, lambda s: None, ("api",), interactive=True, ids=(ME, 1001), run_root=root,
                     stat=lambda p: fs()["stat"](p), walk=lambda p: fs()["walk"](p))
    assert left == [] and state["/i/work/backups"] == (10001, 1001, 0o2770)


def test_eaxpy_and_the_setup_guide_hand_setup_groups_to_eax_sh_which_makes_the_group():     # D1375
    ran = []
    rc = P.setup_groups([], root=ROOT, setting=lambda k, d: d, say=lambda s: None, platform="linux",
                        fix=lambda *a, **k: ran.append("fixed") or [], environ={},
                        run_shell=lambda cmd: ran.append(cmd) or 0)
    assert rc == 0 and ran[0][1:] == [str(ROOT / "eax.sh"), "setup-groups"] and "fixed" not in ran
    sh = (REPO / "eax.sh").read_text(encoding="utf-8")
    assert sh.count("EAX_SETUP_GROUPS_SHELL=1 EAX_HOST_GID=") == 2


def test_inside_eaxs_container_there_is_nothing_to_set_up():                                 # D1375
    said = []
    assert P.setup_groups([], say=said.append, platform="linux", environ={"EAX_HOST_USER": "gaurav"}) == 0
    assert "inside eax's container" in said[0]


def test_the_server_guide_has_the_step_before_the_start():
    from eaxcli import setup as S
    titles = [t for t, *_ in S.BY_ID["server"]["steps"]]
    assert titles.index("The operators' group") < titles.index("Start")
    assert dict((t, c) for t, _s, c, _k in S.BY_ID["server"]["steps"])["The operators' group"] == "setup-groups"
