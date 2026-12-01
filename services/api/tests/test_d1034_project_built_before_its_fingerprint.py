"""D1034 (the full test of 1 Dec 2026, backup and restore cases, C8: "documents: 28 before, 175 after"): the project's
fingerprint was taken while its repository was still being built; the project restored from its backup was built to the
end. The test now waits for the project's repository to be built before it starts, and says so when it never is."""
import contextlib
import inspect

from eax import projects as pj
from eax.testing import backup_cases as bc


def _states(monkeypatch, states):
    seq = list(states)

    class PC:
        def execute(self, sql, params):
            st = seq.pop(0) if len(seq) > 1 else seq[0]
            return type("R", (), {"first": lambda self: (st,) if st is not None else None})()

    @contextlib.contextmanager
    def connections(write=True):
        yield PC()
    monkeypatch.setattr(pj, "connections", connections)


def test_it_waits_until_the_repository_is_built(monkeypatch):
    _states(monkeypatch, ["building", "building", "ready"])
    slept = []
    assert bc.wait_built("p", sleep=slept.append, every=10) == ("ready", 20)
    assert slept == [10, 10]


def test_it_gives_up_and_says_how_it_was(monkeypatch):
    _states(monkeypatch, ["building"])
    assert bc.wait_built("p", seconds=30, sleep=lambda s: None, every=10) == ("building", 30)


def test_a_project_that_is_not_there_is_not_waited_for(monkeypatch):
    _states(monkeypatch, [None])
    assert bc.wait_built("p", sleep=lambda s: 1 / 0) == ("", 0)


def test_the_start_waits_before_the_fingerprints_are_taken():
    src = inspect.getsource(bc.start)
    assert src.index("wait_built(proj)") < src.index("_keep_for_the_test()")
    assert "the project's repository built (its documents all made)" in src
