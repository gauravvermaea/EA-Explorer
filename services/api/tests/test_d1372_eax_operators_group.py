"""D1372, D1373: the operators' group (eax-operators). ./eax.sh setup-groups, once, at a terminal, makes it and puts this
user in it (sudo, its password asked there); the commands that start EA Explorer never ask anything: they stop until it
has been done (unless sudo asks no password), run again with the group at once for a new member (sg), and share the
backups, imports and exports with it; the end of init and up says who is in it and how to add someone (owner, 31 Dec
2026, 08:54 and 09:03: "If this has not been done it will stop this way clean restart can run in background")."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
SH = (REPO / "eax.sh").read_text(encoding="utf-8")
CODE = SH.split("# ------------------------------------------------------------------ the operators' group (D1372)")[1]
CODE = CODE.split("\noperators_others() {")[0]          # the group's code, run by itself


def run(cmd: str, group: bool, member: bool, active: bool, sudo_ok: bool, sg: bool = False,
        extra: str = "") -> tuple[str, str, int]:
    """The code with getent, id, sudo and uname stood in for; (EAX_HOST_GID after it, what it said, its exit code)."""
    tmp = Path(tempfile.mkdtemp())
    if group:
        (tmp / "group").write_text("")
    if member:
        (tmp / "member").write_text("")
    (tmp / "py").write_text('#!/bin/sh\necho "PY: $* GID=$EAX_HOST_GID"\n')
    (tmp / "py").chmod(0o755)
    fake = f"""
T={tmp}
uname() {{ echo Linux; }}
warn() {{ echo "SAID: $*"; }}
err() {{ echo "ERR: $*"; }}
getent() {{ [ -e $T/group ] || return 2; [ -e $T/member ] && echo "eax-operators:x:2001:gaurav" || echo "eax-operators:x:2001:"; }}
id() {{ case "$1" in -u) echo 1000 ;; -un) echo gaurav ;; -nG) echo gaurav ;; -G) echo "1000 {'2001' if active else ''}" ;; -g) echo 1000 ;; esac; }}
sudo() {{ echo "SUDO: $*" >> $T/sudo.log; {'true' if sudo_ok else 'return 1'}; case "$*" in *groupadd*) : > $T/group ;; *usermod*) : > $T/member ;; esac; }}
CMD={cmd}
BASH=$T/py
EAX_HOST_GID=1000
EAX_ARGS=({cmd} --wait-all)
{extra}
"""
    (tmp / "sudo.log").write_text("")
    path = "/usr/bin:/bin"
    if sg:                                                               # a stand-in sg: says how it was called
        (tmp / "sg").write_text('#!/bin/sh\necho "SG: $1 -c $3"\n')
        (tmp / "sg").chmod(0o755)
        path = f"{tmp}:{path}"
    env = {"PATH": path}
    if not sg:
        env["EAX_OPERATORS_SG"] = "1"                                    # no sg run again in the other tests
    done = subprocess.run(["bash", "-c", fake + CODE + '\necho "GID=$EAX_HOST_GID"'], capture_output=True, text=True,
                          check=False, env=env)
    out = done.stdout + (tmp / "sudo.log").read_text()
    gids = [ln for ln in out.splitlines() if ln.startswith("GID=")]
    return (gids[-1][4:] if gids else ""), out, done.returncode


pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")


def test_a_member_whose_session_has_it_shares_with_the_group():
    gid, out, rc = run("up", True, member=True, active=True, sudo_ok=False)
    assert rc == 0 and gid == "2001" and "SUDO" not in out and "SAID" not in out and "ERR" not in out


def test_not_set_up_a_start_stops_at_once_and_never_waits_for_a_password():
    for cmd in ("up", "clean-restart-full-test", "restart", "init"):
        gid, out, rc = run(cmd, False, member=False, active=False, sudo_ok=False)
        assert rc == 1 and "ERR: " + cmd + " did not start" in out and "./eax.sh setup-groups" in out
        assert "SUDO: -n groupadd eax-operators" in out                     # only sudo that asks nothing
        assert "SUDO: groupadd" not in out and "GID=" not in out


def test_not_a_member_yet_stops_too():
    gid, out, rc = run("up", True, member=False, active=False, sudo_ok=False)
    assert rc == 1 and "setup-groups" in out and "SUDO: -n usermod -aG eax-operators gaurav" in out


def test_where_sudo_asks_nothing_a_start_does_it_itself():                  # a Codespace
    gid, out, rc = run("up", False, member=False, active=False, sudo_ok=True)
    assert rc == 0 and "SUDO: -n groupadd eax-operators" in out and "SUDO: -n usermod -aG eax-operators gaurav" in out


def test_a_new_member_keeps_their_own_group_when_there_is_no_sg():
    gid, out, rc = run("up", True, member=True, active=False, sudo_ok=False)
    assert rc == 0 and gid == "1000" and "newgrp eax-operators" in out


def test_a_new_member_runs_the_same_command_again_with_the_group_at_once():
    gid, out, rc = run("up", True, member=True, active=False, sudo_ok=False, sg=True)
    assert "SG: eax-operators -c" in out and "up --wait-all" in out              # no log-out needed (D1373)


def test_other_commands_check_nothing():
    gid, out, rc = run("status", False, member=False, active=False, sudo_ok=False)
    assert rc == 0 and "SAID" not in out and "ERR" not in out and "SUDO" not in out and gid == "1000"


def test_inside_eaxs_own_container_checks_nothing():          # the deploy repository's ./eax (D1375)
    gid, out, rc = run("init", False, member=False, active=False, sudo_ok=False, extra="EAX_HOST_USER=gaurav")
    assert rc == 0 and "ERR" not in out and "SUDO" not in out


def test_turned_off_checks_nothing():
    gid, out, rc = run("up", False, member=False, active=False, sudo_ok=False, extra="EAX_OPERATORS_GROUP=off")
    assert rc == 0 and "ERR" not in out and "SUDO" not in out


def test_setup_groups_asks_for_the_password_makes_the_group_and_sets_the_folders_right():
    gid, out, rc = run("setup-groups", False, member=False, active=False, sudo_ok=True, sg=True)
    assert rc == 0 and "SUDO: groupadd eax-operators" in out and "SUDO: usermod -aG eax-operators gaurav" in out
    assert "SUDO: -n" not in out                                          # its own sudo: the password asked here
    assert "SG: eax-operators -c" in out and "eaxpy.sh setup-groups" in out   # the folders, with the group active


def test_setup_groups_with_the_group_already_active_runs_the_fix_directly():
    gid, out, rc = run("setup-groups", True, member=True, active=True, sudo_ok=True)
    assert rc == 0 and "PY: ./eaxpy.sh setup-groups GID=2001" in out and "SUDO" not in out


def test_setup_groups_says_so_when_sudo_fails():
    gid, out, rc = run("setup-groups", False, member=False, active=False, sudo_ok=False)
    assert rc == 1 and "ERR: The group eax-operators could not be made" in out


def test_init_and_up_say_who_may_operate_and_how_to_add_someone():
    assert "operators_others      # who else may operate it, and how to add them (D1372)" in SH
    assert '[ "$rc" -eq 0 ] && operators_others' in SH
    assert "sudo usermod -aG $EAX_OPERATORS_GROUP <their user>" in SH


def test_python_eax_gives_the_same_group():
    core = (REPO / "eaxcli" / "core.py").read_text(encoding="utf-8")
    assert 'grp.getgrnam(os.environ.get("EAX_OPERATORS_GROUP") or "eax-operators").gr_gid' in core
    assert 'os.environ.setdefault("EAX_HOST_GID", host_gid())' in core


def test_the_server_guide_and_the_operations_page_say_so():
    guide = (REPO / "docs" / "guides" / "server.md").read_text(encoding="utf-8")
    assert "### 4. The operators' group" in guide and "sudo usermod -aG eax-operators <their user>" in guide
    ops = (REPO / "docs" / "operations.md").read_text(encoding="utf-8")
    assert "### Who may reach the backups (D1371, D1372, D1373)" in ops and "./eax.sh setup-groups" in ops
    assert "./eax.sh setup-groups" in guide and "sudo groupadd eax-operators" not in guide
