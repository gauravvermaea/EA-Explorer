"""D1372: each run of ./eax.sh puts this user in the operators' group (eax-operators), with sudo only when it asks for
no password, and shares the backups, imports and exports with that group once this session has it; the end of init
and up says who is in it and how to add someone (owner, 31 Dec 2026, 08:54)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
SH = (REPO / "eax.sh").read_text(encoding="utf-8")
CODE = SH.split("# ------------------------------------------------------------------ the operators' group (D1372)")[1]
CODE = CODE.split("\noperators_others() {")[0]          # the group's code, run by itself


def run(cmd: str, group: str, member: bool, active: bool, sudo_ok: bool, tmp: Path | None = None) -> tuple[str, str]:
    """The code with getent, id, sudo and uname stood in for; (EAX_HOST_GID after it, what it said)."""
    fake = f"""
uname() {{ echo Linux; }}
warn() {{ echo "SAID: $*"; }}
getent() {{ [ -n "{group}" ] && echo "eax-operators:x:2001:{'gaurav' if member else ''}"; [ -n "{group}" ]; }}
id() {{ case "$1" in -u) echo 1000 ;; -un) echo gaurav ;; -nG) echo gaurav ;; -G) echo "1000 {'2001' if active else ''}" ;; -g) echo 1000 ;; esac; }}
sudo() {{ echo "SUDO: $*" >> "$SUDO_LOG"; {'true' if sudo_ok else 'false'}; }}
CMD={cmd}
EAX_HOST_GID=1000
"""
    import tempfile
    log = Path(tempfile.mkdtemp()) / "sudo.log"
    log.write_text("")
    out = subprocess.run(["bash", "-c", fake + CODE + '\necho "GID=$EAX_HOST_GID"'], capture_output=True, text=True,
                         check=True, env={"PATH": "/usr/bin:/bin", "SUDO_LOG": str(log)}).stdout
    out += log.read_text()
    gid = [ln for ln in out.splitlines() if ln.startswith("GID=")][-1][4:]
    return gid, out


pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")


def test_a_member_whose_session_has_it_shares_with_the_group():
    gid, out = run("up", "yes", member=True, active=True, sudo_ok=False)
    assert gid == "2001" and "SUDO" not in out and "SAID" not in out


def test_no_group_yet_is_made_and_joined_when_sudo_asks_nothing():
    gid, out = run("up", "", member=False, active=False, sudo_ok=True)
    assert "SUDO: -n groupadd eax-operators" in out


def test_sudo_that_would_ask_is_never_waited_for_and_says_what_to_run():
    gid, out = run("up", "yes", member=False, active=False, sudo_ok=False)
    assert "SUDO: -n usermod -aG eax-operators gaurav" in out
    assert "SAID: gaurav is not in eax-operators" in out and "sudo usermod -aG eax-operators gaurav" in out
    assert gid == "1000"                                                 # the user's own group until then


def test_a_new_member_keeps_their_own_group_until_they_log_in_again():
    gid, out = run("up", "yes", member=True, active=False, sudo_ok=True)
    assert gid == "1000" and "newgrp eax-operators" in out


def test_other_commands_say_nothing():
    gid, out = run("status", "yes", member=False, active=False, sudo_ok=False)
    assert "SAID" not in out and gid == "1000"


def test_init_and_up_say_who_may_operate_and_how_to_add_someone():
    assert "operators_others      # who else may operate it, and how to add them (D1372)" in SH
    assert '[ "$rc" -eq 0 ] && operators_others' in SH
    assert "sudo usermod -aG $EAX_OPERATORS_GROUP <their user>" in SH
    assert "sudo -n groupadd" in SH and "sudo -n usermod" in SH and "sudo groupadd" not in CODE.replace(
        "sudo groupadd $g && sudo usermod", "")


def test_python_eax_gives_the_same_group():
    core = (REPO / "eaxcli" / "core.py").read_text(encoding="utf-8")
    assert 'grp.getgrnam(os.environ.get("EAX_OPERATORS_GROUP") or "eax-operators").gr_gid' in core
    assert 'os.environ.setdefault("EAX_HOST_GID", host_gid())' in core


def test_the_server_guide_and_the_operations_page_say_so():
    guide = (REPO / "docs" / "guides" / "server.md").read_text(encoding="utf-8")
    assert "### 6. Who may reach the backups" in guide and "sudo usermod -aG eax-operators <their user>" in guide
    ops = (REPO / "docs" / "operations.md").read_text(encoding="utf-8")
    assert "### Who may reach the backups (D1371, D1372)" in ops
