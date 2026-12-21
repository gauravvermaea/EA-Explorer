"""D1257 (the upgrade test of 20 Dec 2026): two faults in the updater, both found in the full test's upgrade paths.

1. 19.0.0 -> 19.0.1 stopped at "no such service: clamav". The updater (this release's code) leaves switched-off services
   at zero with --scale (D1243), and ClamAV, off on a laptop, came only in 19.5: 19.0.1's compose files have no such
   service, and docker compose refuses the whole start. It now scales only the services the release in place has.
2. 19.0.1 -> 19.5.0 ended 2 minutes into the backup before it: one question to the operations helper went unanswered
   and the update gave up at once, saying "nothing changed" while the backup was still running. A missed answer while
   the helper works is now asked again for up to 3 minutes, and the message says the backup was begun.

What can be abused here: nothing new. The services listed come from the installation's own compose files; asking again
only repeats a read (GET) the updater already makes, never a backup or restore request.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import updater as U  # noqa: E402

SRC = (REPO / "eaxcli" / "updater.py").read_text(encoding="utf-8")


def test_only_the_services_the_release_in_place_has_are_scaled_to_zero():
    assert 'here = getattr(self.env, "compose_services", lambda: None)()' in SRC
    assert "off = [c for c in off if c in here]" in SRC
    # still before the one compose up that starts everything (D1243's line kept as it was)
    i, j = SRC.index("off = [c for c in off if c in here]"), SRC.index('"up", "-d", "--remove-orphans", *[a for c in off')
    assert i < j


def test_compose_services_reads_the_files_in_place(tmp_path, monkeypatch):
    env = U.Env(tmp_path)
    seen = {}

    class P:
        returncode, stdout = 0, "db\napi\nreports\n\n"

    def run(cmd, **kw):
        seen["cmd"], seen["cwd"] = cmd, kw.get("cwd")
        return P()

    monkeypatch.setattr(U.subprocess, "run", run)
    assert env.compose_services() == {"db", "api", "reports"}
    assert seen["cmd"][-2:] == ["config", "--services"] and seen["cwd"] == tmp_path

    P.returncode = 1
    assert env.compose_services() is None                      # unreadable: everything switched off is scaled as before

    def boom(cmd, **kw):
        raise OSError("docker not found")

    monkeypatch.setattr(U.subprocess, "run", boom)
    assert env.compose_services() is None


class _Env:
    """The helper: answers, or misses the given number of answers first."""

    def __init__(self, missed: int, refuse: bool = False):
        self.missed, self.refuse, self.calls, self.slept = missed, refuse, [], 0

    def ops(self, method, path, body=None, timeout=30):
        self.calls.append((method, path))
        if method == "GET" and self.missed:
            self.missed -= 1
            raise U.UpdateError("the operations helper is not reachable (docker compose exec ops)")
        if self.refuse:
            raise U.UpdateError("the operations helper refused /backups: busy")
        if path == "/backups/backup":
            return {"started": True}
        return {"state": {"busy": False, "result": {"status": "ok", "name": "b1"}}}

    def sleep(self, s):
        self.slept += s


def _updater(env):
    u = U.Updater.__new__(U.Updater)
    u.env, u.state = env, {"by": "test"}
    return u


def test_a_missed_answer_during_the_backup_is_asked_again():
    env = _Env(missed=3)
    assert _updater(env).backup("before update", "19.0.1") == "b1"
    assert env.calls.count(("GET", "/backups")) == 4 and env.calls.count(("POST", "/backups/backup")) == 1


def test_three_minutes_without_an_answer_still_ends_the_update():
    env = _Env(missed=1000)
    with pytest.raises(U.UpdateError, match="not reachable"):
        _updater(env).backup("before update", "19.0.1")
    assert env.calls.count(("GET", "/backups")) == 37 and env.slept >= 180


def test_a_refusal_is_not_asked_again():
    env = _Env(missed=0, refuse=True)
    with pytest.raises(U.UpdateError, match="refused"):
        _updater(env)._ask_ops("GET", "/backups")
    assert len(env.calls) == 1


def test_the_backup_request_itself_is_never_repeated():
    assert 'self.env.ops("POST", "/backups/backup"' in SRC
    assert '_ask_ops("POST"' not in SRC


def test_the_message_says_a_backup_was_begun():
    assert "Not started: the backup before it was begun and may still finish; nothing else changed" in SRC
    assert 'getattr(self, "backup_asked", False)' in SRC
    assert '_ask_ops("GET", f"/restores/{rid}?tail=20")' in SRC     # a roll back's restore waits the same way
