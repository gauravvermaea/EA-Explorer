"""Test installations left running by a test that did not finish (D1258).

The release, release pack, upgrade and lifecycle tests each run EA Explorer from a folder of their own beside this one
(<this folder>-release-test, -pack-test, -upgrade-test and its -back, -upgrade-dr and -upgrade-temp copies, -lifecycle
and its copies), each on the same ports as this installation. Each stops its own at the end; a run that dies on the way
leaves it running. The full test of 20 Dec 2026 died in the upgrade test's DR check, and the next clean restart could
not start EA Explorer: "Bind for 127.0.0.1:80 failed: port is already allocated".

Before a full test starts EA Explorer, the containers started from those folders are removed. Which ones is decided
by the folder Docker Compose recorded for them (com.docker.compose.project.working_dir), never by a name alone: a DR
drill's copy is called eaexplorer-dr too, and an installation that is not a test's (EA-Enterpise-drill-dr, another
folder) is never touched. Their volumes stay: each test empties its own when it starts again.

What can be abused here: nothing new. It removes only containers, only those started from the test folders beside this
one, and it runs only before a full test, as the owner starts it.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ("upgrade-test", "release-test", "pack-test", "lifecycle")     # the folders the tests make beside this one
FORMAT = '{{.ID}}|{{.Names}}|{{.Label "com.docker.compose.project"}}|{{.Label "com.docker.compose.project.working_dir"}}'


def is_test_folder(root: Path, folder: str) -> bool:
    """Whether a container's folder is one a test made beside this installation (<this folder>-upgrade-test and the
    like, their copies too); letter case aside, as on Windows."""
    if not folder:
        return False
    f = Path(folder.replace("\\", "/"))
    if str(f.parent).lower().replace("\\", "/").rstrip("/") != str(root.parent).lower().replace("\\", "/").rstrip("/"):
        return False
    name = f.name.lower()
    return any(name == f"{root.name}-{t}".lower() or name.startswith(f"{root.name}-{t}-".lower()) for t in TESTS)


def find(root: Path = ROOT, run=subprocess.run) -> list[dict]:
    """The containers, running or stopped, started from the tests' folders."""
    try:
        p = run(["docker", "ps", "-a", "--format", FORMAT], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return []
    if p.returncode != 0:
        return []
    out = []
    for line in p.stdout.splitlines():
        parts = line.strip().split("|")
        if len(parts) == 4 and is_test_folder(root, parts[3]):
            out.append({"id": parts[0], "name": parts[1], "project": parts[2], "folder": parts[3]})
    return out


def remove(root: Path = ROOT, run=subprocess.run, say=print) -> list[str]:
    """Removes them; their names. Never stops what follows: a container that will not go is said and left."""
    found = find(root, run)
    if not found:
        return []
    projects = sorted({c["project"] or "?" for c in found})
    say(f"Test installations left running by a test that did not finish ({', '.join(projects)}): removing "
        f"{len(found)} container(s) so EA Explorer can have its ports (their data volumes stay).")
    gone = []
    for c in found:
        try:
            p = run(["docker", "rm", "-f", c["id"]], capture_output=True, text=True, timeout=120)
            ok = p.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            ok = False
        if ok:
            gone.append(c["name"])
        else:
            say(f"  {c['name']} ({c['folder']}) could not be removed: remove it with docker rm -f {c['name']}")
    return gone
