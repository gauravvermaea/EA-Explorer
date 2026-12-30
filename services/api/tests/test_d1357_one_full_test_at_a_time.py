"""D1357: one full test at a time on an installation, and the site mirror test's helper answer told from the api's logs.

The server, 30 Dec 2026: three full tests ran at once (06:33, 06:59, then a clean restart at 07:28); the clean restart
wiped the database under the other two, whose self-test and site mirror test then failed. A full test's mark now names
its process; test full and the clean commands refuse while that process runs. And the site mirror helper took the api's
"MCP server ready" log line for its answer on a fresh installation.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def stack(tmp_path, monkeypatch):
    from eaxcli import stack as S
    monkeypatch.setattr(S, "WORK", tmp_path)
    return S


def mark(tmp_path, text, age=0):
    m = tmp_path / "tests" / "full-test-running"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(text, encoding="utf-8")
    if age:
        t = time.time() - age
        os.utime(m, (t, t))
    return m


def test_the_mark_names_its_process(stack, tmp_path):
    stack.mark_full_test(True)
    words = (tmp_path / "tests" / "full-test-running").read_text(encoding="utf-8").split()
    assert len(words) == 2 and int(words[1]) == os.getpid()
    stack.mark_full_test(False)
    assert not (tmp_path / "tests" / "full-test-running").exists()


def test_a_running_full_test_is_found(stack, tmp_path):
    mark(tmp_path, f"{time.time()} 4242\n")
    assert stack.full_test_alive(alive=lambda pid: pid == 4242, me=1) == 4242


def test_none_when_ended_old_unnamed_or_this_one(stack, tmp_path):
    assert stack.full_test_alive(alive=lambda pid: True, me=1) == 0                 # no mark
    mark(tmp_path, f"{time.time()} 4242\n")
    assert stack.full_test_alive(alive=lambda pid: False, me=1) == 0                # its process has ended
    assert stack.full_test_alive(alive=lambda pid: True, me=4242) == 0              # this process's own mark
    mark(tmp_path, f"{time.time()}\n")
    assert stack.full_test_alive(alive=lambda pid: True, me=1) == 0                 # written before D1357
    mark(tmp_path, f"{time.time()} 4242\n", age=25 * 3600)
    assert stack.full_test_alive(alive=lambda pid: True, me=1) == 0                 # older than a day


def test_another_full_test_refuses_with_how_to_stop_it(stack, tmp_path, monkeypatch):
    from eaxcli.core import Failure
    mark(tmp_path, f"{time.time()} 4242\n")
    with pytest.raises(Failure) as e:
        stack.another_full_test("clean-restart-full-test", alive=lambda pid: True)
    words = str(e.value)
    assert "clean-restart-full-test did not start" in words and "4242" in words and "Nothing was touched" in words
    assert ("Stop-Process -Id 4242" if os.name == "nt" else "kill 4242") in words
    stack.another_full_test("x", alive=lambda pid: False)                          # ended: nothing said


def test_no_such_process_is_not_alive(stack):
    assert stack.process_alive(0) is False and stack.process_alive(-1) is False
    assert stack.process_alive(4_000_000) is False                                  # above any process id in use


def test_the_scheduler_still_reads_the_new_mark(tmp_path):
    from eaxcli import schedules as SC
    m = tmp_path / "work" / "tests" / SC.FULL_MARK
    m.parent.mkdir(parents=True)
    m.write_text(f"{time.time()} 4242\n", encoding="utf-8")
    assert SC.test_running(root=tmp_path) == "a full test"


def test_test_full_checks_first_and_the_launchers_before_the_clean_commands():
    main = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'NO_FULL_TEST = "no-full-test"' in main and "if command == NO_FULL_TEST:" in main
    assert main.index('stack.another_full_test("The full test")') < main.index("folder_permissions()                   #")
    sh = (ROOT / "eax.sh").read_text(encoding="utf-8")
    assert sh.index('./eaxpy.sh no-full-test "$CMD"') < sh.index('./eaxpy.sh permissions --mine || { err "$CMD') < sh.index('for step in "${steps[@]}"')
    ps = (ROOT / "eax.ps1").read_text(encoding="utf-8")
    assert ps.index('"eaxpy.ps1") no-full-test $Command') < ps.index('"eaxpy.ps1") docker-abilities') < ps.index("foreach ($step in $steps)")


def test_no_full_test_command(stack, tmp_path, monkeypatch):
    from eaxcli import main as M
    monkeypatch.setattr(stack, "process_alive", lambda pid: True)
    mark(tmp_path, f"{time.time()} 4242\n")
    assert M.main(["no-full-test", "clean-restart"]) != 0
    (tmp_path / "tests" / "full-test-running").unlink()
    assert M.main(["no-full-test", "clean-restart"]) == 0


def test_the_api_log_lines_are_not_the_helper_answer():
    from eaxcli import sync_sim as SS
    log = '{"time": "2026-12-30T07:28:58.319+00:00", "level": "INFO", "logger": "eax.mcp", "message": "EA Explorer MCP server 19.6.0 ready at /mcp", "container": "api"}'
    assert SS.log_record(log) is True
    assert SS.log_record('{"model": "m1", "ok": true}') is False
    assert SS.log_record('{"error": "no", "message": "x"}') is False
    assert SS.log_record("{not json") is False
