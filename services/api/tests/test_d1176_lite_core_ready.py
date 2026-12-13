"""D1176: `eax up` on EA Explorer Lite (and the Lab) no longer waits 15 minutes for a Keycloak it does not have (the
Lab, 13 Dec 2026, 18:28: "seems to be stuck here ... eaexplorer-api-1: healthy"). A full installation still waits
for the API and Keycloak both."""
from __future__ import annotations

from eaxcli import stack

API = ["eaexplorer-api-1", "running", "healthy"]
API2 = ["eaexplorer-api-2", "running", "healthy"]
KC = ["eaexplorer-keycloak-1", "running", "healthy"]


def test_lite_is_ready_when_every_api_copy_is_healthy():
    assert stack.core_ready([API], lite=True)
    assert stack.core_ready([API, API2], lite=True)
    assert not stack.core_ready([API, ["eaexplorer-api-2", "running", "starting"]], lite=True)
    assert not stack.core_ready([["eaexplorer-api-1", "running", "starting"]], lite=True)
    assert not stack.core_ready([], lite=True)


def test_a_full_installation_still_waits_for_keycloak_too():
    assert stack.core_ready([API, KC], lite=False)
    assert not stack.core_ready([API], lite=False)                                   # Keycloak not there yet
    assert not stack.core_ready([API, ["eaexplorer-keycloak-1", "running", "starting"]], lite=False)
    assert not stack.core_ready([["eaexplorer-api-1", "running", "starting"], KC], lite=False)


def test_wait_core_asks_which_deployment_this_is(monkeypatch):
    rows = ["eaexplorer-api-1|running|healthy"]
    monkeypatch.setattr(stack, "compose_out", lambda args: rows)
    monkeypatch.setattr(stack, "say", lambda *a, **k: None)
    monkeypatch.setattr(stack.time, "sleep", lambda s: None)
    monkeypatch.setattr(stack, "setting", lambda k, d="": "lite" if k == "EAX_DEPLOYMENT" else d)
    assert stack.wait_core(1) is True                                                 # at once, not after the minutes
    clock = iter(range(0, 10_000, 30))
    monkeypatch.setattr(stack.time, "time", lambda: next(clock))
    monkeypatch.setattr(stack, "setting", lambda k, d="": "laptop" if k == "EAX_DEPLOYMENT" else d)
    assert stack.wait_core(1) is False                                                # a laptop: Keycloak never came
