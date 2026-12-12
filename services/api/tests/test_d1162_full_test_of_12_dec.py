"""D1162: the full test of 12 Dec 2026.

- The release test's smoke test, "the menu bar: areas, wizards and Find: step 13 (click Wizards): no button or link":
  an item with a sub-menu opened on hover and toggled on click, so hovering then clicking (as a mouse does, and the
  browser test does) opened it and shut it again. A click now only opens it.
- SonarQube python:S8786 on eaxcli/images.py: the WWW-Authenticate challenge is read without a regular expression.
- The site mirror, "an incremental sync sends only what changed" and "nothing changed since: nothing sent": the test
  project's repository was still being built by the minute job (folders made, templates copied in), so the project kept
  changing by itself; the test now waits for it to be built first.
- The dev check, test_fix_cert_mode_documents: the Documents login moved to mayan._db_info in D1160."""

from __future__ import annotations

import time
from contextlib import contextmanager
from pathlib import Path

from eaxcli import images

ROOT = Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------- the menu
def test_a_sub_menu_is_opened_by_a_click_never_shut():
    src = (ROOT / "services" / "web" / "src" / "TopMenu.jsx").read_text(encoding="utf-8")
    assert "setOpen(!open)" not in src
    assert "if (it.href) follow(it, close); else setOpen(true);" in src
    assert "onMouseEnter={() => setOpen(true)}" in src                  # hover still opens it


# ---------------------------------------------------------------- the registry challenge
def test_the_challenge_is_read():
    h = 'Bearer realm="https://auth.docker.io/token",service="registry.docker.io",scope="repository:library/python:pull,push"'
    assert images._challenge(h) == {"realm": "https://auth.docker.io/token", "service": "registry.docker.io",
                                    "scope": "repository:library/python:pull,push"}


def test_a_strange_challenge_gives_what_it_can():
    assert images._challenge("") == {} and images._challenge("Basic") == {}
    assert images._challenge('Bearer realm="x",broken="') == {"realm": "x"}
    assert images._challenge('Bearer ="x"') == {}


def test_a_long_header_is_read_at_once():
    start = time.monotonic()
    assert images._challenge("a" * 200_000) == {} and images._challenge('a="' * 50_000) != {}
    assert time.monotonic() - start < 2


# ---------------------------------------------------------------- the site mirror's test project
class _Conn:
    def __init__(self, states):
        self.states = states

    def execute(self, *a, **k):
        state = self.states.pop(0) if len(self.states) > 1 else self.states[0]
        return type("R", (), {"first": lambda self_: (state, f"note {state}")})()


def _patch(monkeypatch, states):
    from eax import projects as pj
    conn = _Conn(states)

    @contextmanager
    def connections(write=True):
        yield conn
    monkeypatch.setattr(pj, "connections", connections)
    monkeypatch.setattr(time, "sleep", lambda s: None)


def test_the_test_project_is_waited_for_until_its_repository_is_built(monkeypatch):
    from eax.testing import site_mirror as sm
    _patch(monkeypatch, ["pending", "building", "building", "ready"])
    assert sm.repository_built("00000000-0000-0000-0000-000000000001") == ("ready", "note ready")


def test_a_repository_that_failed_is_not_waited_for(monkeypatch):
    from eax.testing import site_mirror as sm
    _patch(monkeypatch, ["failed"])
    assert sm.repository_built("00000000-0000-0000-0000-000000000001")[0] == "failed"


def test_the_wait_ends(monkeypatch):
    from eax.testing import site_mirror as sm
    _patch(monkeypatch, ["building"])
    assert sm.repository_built("00000000-0000-0000-0000-000000000001", wait=0)[0] == "building"
