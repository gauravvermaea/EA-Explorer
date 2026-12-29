"""D1346: a pull that meets a network gone for a while is tried again, not failed at once.

The full test of 29 Dec 2026, the upgrade test, 09:39: "FAIL 19.0.1 straight to 19.6.0 the test runner of 19.0.1 there
(pulled when missing): ... ghcr.io ... TLS handshake timeout"; the owner, 09:40: "Looks like my net went down". The pull
is tried again after 30, 60, 120, 240 and 450 seconds (about 15 minutes) when docker says the network did not answer;
anything else (a tag that is not there) fails at once.
What can be abused: nothing; a wait between tries.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import upgrade_test as U  # noqa: E402


class _T:
    def __init__(self, answers):
        self.answers, self.calls = list(answers), []

    def sh(self, what, cmd, seconds=0):
        self.calls.append(cmd[:2])
        return self.answers.pop(0)


TLS = "Error response from daemon: failed to resolve reference: Head \"https://ghcr.io/v2/x\": net/http: TLS handshake timeout"


def test_network_trouble_is_known():
    assert U.network_hiccup(TLS)
    assert U.network_hiccup("dial tcp: lookup ghcr.io: no such host") and U.network_hiccup("read: connection reset by peer")
    assert not U.network_hiccup("manifest unknown") and not U.network_hiccup("no space left on device")


def test_the_pull_waits_out_the_network_then_names_the_image(monkeypatch):
    waits = []
    monkeypatch.setattr(U, "SLEEP", waits.append)
    t = _T([(1, "no such image"), (1, TLS), (1, TLS), (0, "pulled"), (0, "")])
    assert U.pull_runner(t, "19.0.1") == (0, "")
    assert waits == [30, 60] and [c for c in t.calls] == [["docker", "image"], ["docker", "pull"], ["docker", "pull"],
                                                          ["docker", "pull"], ["docker", "tag"]]


def test_a_real_refusal_fails_at_once(monkeypatch):
    waits = []
    monkeypatch.setattr(U, "SLEEP", waits.append)
    t = _T([(1, "no such image"), (1, "manifest unknown")])
    assert U.pull_runner(t, "19.0.1") == (1, "manifest unknown") and waits == []


def test_a_network_gone_for_good_fails_after_every_wait(monkeypatch):
    waits = []
    monkeypatch.setattr(U, "SLEEP", waits.append)
    t = _T([(1, "no such image")] + [(1, TLS)] * (len(U.PULL_WAITS) + 1))
    assert U.pull_runner(t, "19.0.1")[0] == 1 and waits == list(U.PULL_WAITS) and sum(U.PULL_WAITS) >= 600
