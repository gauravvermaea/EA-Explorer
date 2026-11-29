"""A pairing to https://localhost:<port> (owner, 29 Nov 2026, 17:32: "I put localhost:8080"): localhost means this
computer, which inside the api container is the container itself, so the address is reached through the computer
(host.docker.internal, else the default gateway); the pairing keeps the address as typed. An address typed without
https:// (localhost:8080) is made one. Any other address is left as it is."""
from __future__ import annotations

from eax import pairing as sp


def test_localhost_goes_to_this_computer(monkeypatch):
    monkeypatch.setattr(sp, "host_of_this_computer", lambda: "host.docker.internal")
    assert sp.reach("https://localhost:8080") == "https://host.docker.internal:8080"
    assert sp.reach("https://127.0.0.1:8443/api") == "https://host.docker.internal:8443/api"
    assert sp.reach("https://LOCALHOST") == "https://host.docker.internal"
    assert sp.reach("https://ea-dr.example.com:8443") == "https://ea-dr.example.com:8443"     # anything else as it is
    assert sp.reach("https://localhost.example.com") == "https://localhost.example.com"


def test_when_the_computer_cannot_be_found_the_address_stays(monkeypatch):
    monkeypatch.setattr(sp, "host_of_this_computer", lambda: "")
    assert sp.reach("https://localhost:8080") == "https://localhost:8080"


def test_an_address_typed_without_https_is_made_one():
    assert sp.normal_url("localhost:8080") == "https://localhost:8080"
    assert sp.normal_url(" https://ea-dr.example.com/ ") == "https://ea-dr.example.com"
    assert sp.normal_url("http://x") == "http://x"            # refused later: HTTPS only
    assert sp.normal_url("") == ""


def test_every_call_and_the_certificate_go_through_reach():
    import inspect
    assert "reach(p['peer_url'])" in inspect.getsource(sp.peer_call)
    assert "urlparse(reach(url))" in inspect.getsource(sp.certificate_of)
    assert "normal_url(" in inspect.getsource(sp.pair)
