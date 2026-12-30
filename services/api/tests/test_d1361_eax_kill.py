"""D1361: eax kill stops everything of this installation at once (owner, 30 Dec 2026, 13:31: "can u add a new eax kill
which kills everything all docker containers of ours and stops everything we can then do a clean restart"): every
eax command running from this folder and what it started, and every container of this folder and of the copies its
tests make; never itself, nor what started it; the volumes, the work folder and the images kept."""

from __future__ import annotations

from pathlib import Path

import pytest
from eaxcli import kill as K

REPO = Path(__file__).resolve().parents[3]
ROOT = Path("/home/gaurav/EA-Explorer")


@pytest.fixture(autouse=True)
def own_work(monkeypatch, tmp_path):
    """Every test with a work folder of its own: eax kill clears the full test's mark, and the dev check runs these
    tests on the real folder (the server, 30 Dec 2026: the running full test's mark was deleted; D1362)."""
    monkeypatch.setattr(K, "WORK", tmp_path)


def row(pid, ppid, args, cwd=""):
    return {"pid": pid, "ppid": ppid, "args": args, "cwd": cwd}


# the server's own processes of 30 Dec 2026, with a shell, this command, an editor and another folder's run beside them
ROWS = [
    row(1, 0, "/sbin/init"),
    row(100, 1, "-bash", "/home/gaurav"),
    row(640859, 100, "bash ./eax.sh clean-restart-full-test", str(ROOT)),
    row(644062, 640859, f"{ROOT}/work/tools/uv run --no-project --quiet --python 3.12 {ROOT}/eaxpy.py before-full-up",
        str(ROOT)),
    row(644069, 644062, f"{ROOT}/work/tools/python/cpython-3.12.12-linux-x86_64-gnu/bin/python3.12 {ROOT}/eaxpy.py "
        "before-full-up", str(ROOT)),
    row(644100, 644069, "docker compose --profile test run --rm testrunner", str(ROOT)),
    row(294708, 1, f"{ROOT}/work/tools/python/cpython-3.12.12-linux-x86_64-gnu/bin/python3.12 {ROOT}/eaxpy.py test full",
        str(ROOT)),
    row(700, 1, f"vim {ROOT}/eax.sh", str(ROOT)),                                   # an editor: left alone
    row(800, 1, "bash ./eax.sh up", "/home/gaurav/other-app"),                     # another folder's: left alone
    row(900, 100, "bash ./eax.sh kill --yes", str(ROOT)),                         # this command and its launcher
    row(901, 900, f"bash {ROOT}/eaxpy.sh kill --yes", str(ROOT)),
    row(902, 901, f"python3.12 {ROOT}/eaxpy.py kill --yes", str(ROOT)),
]


def test_it_picks_every_run_and_what_it_started_but_never_itself():
    got = {r["pid"] for r in K.pick(ROWS, ROOT, me=902)}
    assert got == {640859, 644062, 644069, 644100, 294708}
    assert not got & {1, 100, 700, 800, 900, 901, 902}


def test_a_line_that_runs_our_script_not_one_that_names_it():
    assert K.command_of_ours("bash ./eax.sh clean-restart-full-test")
    assert K.command_of_ours("./eax.sh up") and K.command_of_ours(r'"C:\Windows\powershell.exe" -File C:\x\eax.ps1 up')
    assert K.command_of_ours(f"{ROOT}/work/tools/uv run --no-project --quiet --python 3.12 {ROOT}/eaxpy.py test full")
    assert not K.command_of_ours(f"vim {ROOT}/eax.sh") and not K.command_of_ours("code eax.ps1")
    assert not K.command_of_ours("")


def test_this_folder_its_inside_and_the_copies_beside_it():
    assert K.belongs(str(ROOT), ROOT) and K.belongs(f"{ROOT}/work/tests/upgrade-test-1/there", ROOT)
    assert K.belongs(f"{ROOT}-release-test", ROOT) and K.belongs(r"C:\Users\g\Github\EA-Enterpise-lifecycle",
                                                                  Path(r"C:\Users\g\Github\EA-Enterpise"))
    assert not K.belongs("/home/gaurav/EA-Explorer2", ROOT) and not K.belongs("/home/gaurav/other", ROOT)
    assert not K.belongs("", ROOT)


def test_it_asks_and_stops_nothing_without_yes(monkeypatch):
    monkeypatch.setattr(K, "processes", lambda: ROWS)
    monkeypatch.setattr(K, "containers", lambda root: [("c1", "eaexplorer-api-1", str(ROOT))])
    monkeypatch.setattr("builtins.input", lambda _q: "no")
    ended = []
    monkeypatch.setattr(K, "end", lambda found: ended.append(found) or [])
    assert K.run([], root=ROOT, me=902) == 1 and ended == []


def test_with_yes_it_ends_the_runs_and_removes_the_containers(monkeypatch, tmp_path):
    mark = tmp_path / "tests" / "full-test-running"
    mark.parent.mkdir()
    mark.write_text("1 294708\n")
    boxes = [[("c1", "eaexplorer-api-1", str(ROOT)), ("c2", "eaexplorer-testrunner-run-1", str(ROOT))], []]
    monkeypatch.setattr(K, "processes", lambda: ROWS)
    monkeypatch.setattr(K, "containers", lambda root: boxes.pop(0))
    ended, docker = [], []
    monkeypatch.setattr(K, "end", lambda found: ended.extend(r["pid"] for r in found) or [])
    monkeypatch.setattr(K.subprocess, "run", lambda cmd, **k: docker.append(cmd) or
                        type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})())
    assert K.run(["--yes"], root=ROOT, me=902) == 0
    assert set(ended) == {640859, 644062, 644069, 644100, 294708}
    assert docker == [["docker", "rm", "-f", "c1", "c2"]] and not mark.exists()


def test_nothing_running_says_so(monkeypatch, tmp_path):
    monkeypatch.setattr(K, "processes", lambda: ROWS[:2])
    monkeypatch.setattr(K, "containers", lambda root: [])
    assert K.run(["--yes"], root=ROOT, me=902) == 0


def test_no_test_reaches_the_real_work_folder(tmp_path):
    assert tmp_path in K.WORK.parents or K.WORK == tmp_path


def test_an_unknown_option_is_refused():
    with pytest.raises(K.Failure):
        K.run(["--all"], root=ROOT, me=1)


def test_end_asks_first_then_ends(monkeypatch):
    if K.os.name == "nt":
        pytest.skip("POSIX signals")
    sent, alive = [], {5: True}
    monkeypatch.setattr(K.os, "kill", lambda pid, sig: sent.append((pid, sig)))
    left = K.end([row(5, 1, "x")], wait=2, alive=lambda p: alive[p], sleep=lambda s: None)
    assert sent == [(5, K.signal.SIGTERM), (5, K.signal.SIGKILL)] and left == [5]
    sent.clear()
    alive[5] = False
    assert K.end([row(5, 1, "x")], wait=2, alive=lambda p: alive[p], sleep=lambda s: None) == []
    assert sent == [(5, K.signal.SIGTERM)]


def test_every_form_of_eax_has_it():
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'if command == "kill":' in main and "_kill.run(rest)" in main
    assert "|access|kill|hostname|" in (REPO / "eax.sh").read_text(encoding="utf-8")
    assert '"access", "kill", "hostname"' in (REPO / "eax.ps1").read_text(encoding="utf-8")
    assert "### kill [--yes]" in (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    from eaxcli import command_tests as C
    assert "kill" in C.NOT_RUN                                                    # never run by eax test commands
