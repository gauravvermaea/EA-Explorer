"""D1355: eax permissions, and eax up (so restart and clean-restart) checking who may write where before and after it
starts (owner, 30 Dec 2026, 08:03: "can the eax up, clean restart etc that start the application also check they have
right permissions, this should be part of eax command")."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from eaxcli import permissions_check as P

ROOT = Path(__file__).resolve().parents[3]


def S(uid, gid, mode):
    return SimpleNamespace(st_uid=uid, st_gid=gid, st_mode=0o040000 | mode)


def fake(owners):
    def stat(p):
        k = Path(p).as_posix()
        if k in owners:
            return S(*owners[k])
        raise FileNotFoundError(k)

    def walk(top):
        t = Path(top).as_posix()
        for d in sorted(k for k in owners if k == t or k.startswith(t + "/")):
            yield d, [Path(k).name for k in owners if Path(k).parent.as_posix() == d], []
    return {"stat": stat, "walk": walk}


BOTH_BAD = {"/i/work": (0, 0, 0o755), "/i/work/backups": (1000, 1000, 0o755)}


def setting(k, d):
    return d


def test_each_part_on_its_own():
    t = fake(BOTH_BAD)
    api = P.problems(Path("/i"), setting, 1000, 1000, parts=("api",), **t)
    mine = P.problems(Path("/i"), setting, 1000, 1000, parts=("mine",), **t)
    both = P.problems(Path("/i"), setting, 1000, 1000, **t)
    assert len(api) == 1 and api[0].startswith("EAX_BACKUP_DIR")
    assert len(mine) == 1 and mine[0].startswith("work/:")
    assert both == api + mine


def test_the_command(monkeypatch):
    said = []
    monkeypatch.setattr(P, "problems", lambda root, s, uid, gid, parts=P.PARTS, **k: [f"x {p}" for p in parts])
    run = lambda rest: P.main(rest, root=Path("/i"), setting=setting, say=said.append, platform="linux")  # noqa: E731
    assert run(["--api"]) == 1 and said[-1] == "  FAIL x api"
    assert run(["--mine"]) == 1 and said[-1] == "  FAIL x mine"
    assert run([]) == 1 and said[-2:] == ["  FAIL x api", "  FAIL x mine"]
    assert run(["--both"]) == 2 and run(["--api", "--mine"]) == 2 and said[-1] == P.USAGE
    monkeypatch.setattr(P, "problems", lambda *a, **k: [])
    assert run(["--mine"]) == 0 and said[-1] == "Permissions (D1354): ok, this user may write its folders and files."
    assert P.main([], root=Path("/i"), setting=setting, say=said.append, platform="win32") == 0
    assert "not checked here" in said[-1]


def test_eax_has_it_in_every_form():
    src = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'if command == "permissions":' in src and "return permissions_check.main(rest)" in src
    sh = (ROOT / "eax.sh").read_text(encoding="utf-8")
    assert "|images|diag|permissions)" in sh                         # forwarded to the Python CLI (last of the list,
    # which keeps "|allow|" and "folders", "allow" as test_r5_2 reads them)
    ps1 = (ROOT / "eax.ps1").read_text(encoding="utf-8")
    assert '"images", "diag", "permissions")' in ps1                  # Windows: it says nothing is checked there
    from eaxcli import command_tests as CT
    assert (["permissions"], [], 120, False) in CT.CASES              # every safe eax command runs it (it only reads)


def test_up_checks_before_it_starts_and_after_the_setup_step():
    sh = (ROOT / "eax.sh").read_text(encoding="utf-8")
    up = sh[sh.index("\n  up)\n"):sh.index("\n  start-later)")]
    mine, fill = up.index("eaxpy.sh permissions --mine"), up.index("eaxpy.sh secrets fill")
    start, api = up.index("if ! up_services"), up.index("eaxpy.sh permissions --api")
    assert mine < fill < start < api                                  # before anything; the API's after its setup step
    assert "exit 1; }" in up[mine:fill] and "exit 1" in up[api:]
    restart = sh[sh.index("\n  restart)\n"):]
    assert 'for step in "down" "up' in restart                        # restart (and clean-restart) start through up


def test_the_clean_commands_check_before_their_cleanup():
    sh = (ROOT / "eax.sh").read_text(encoding="utf-8")
    clean = sh[sh.index("  clean-run|clean-debug|clean-restart|clean-restart-full-test)"):]
    pull, chk = clean.index("export EAX_BUILD_PULL=1"), clean.index("eaxpy.sh permissions --mine")
    loop = clean.index('for step in "${steps[@]}"; do')
    assert pull < chk < loop and "nothing was touched" in clean[chk:loop]   # after the list of steps, before the first


def test_the_help_says_so():
    h = (ROOT / "eaxcli" / "help.txt").read_bytes().decode("utf-8")
    sec = h[h.index("### permissions [--api | --mine]"):h.index("### folders [show]")]
    assert "checked by up, restart and clean-restart, and before a full test" in sec and "$ {eax} permissions --mine" in sec
