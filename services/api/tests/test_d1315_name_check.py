"""D1315: the full test checks EA Explorer at its real name from this computer (eaexplorer.home.arpa).

The owner, 27 Dec 2026, 21:22: "next test onwards we will check DNS. I will call the application
eaexplorer.localdomain.com. I will map this in hosts file"; 21:26, chosen: eaexplorer.home.arpa (localdomain.com is a
public domain someone else owns) and all four checks: the names resolve, the certificate fits, signing in stays on the
name, the browser tests use it. The self-test's browsers reach EA Explorer inside Docker, never through this computer's
DNS or hosts file; now a step of the full test checks the name from this computer.
What can be abused: nothing; it reads this computer's resolver and the installation's own public addresses.
"""
from __future__ import annotations

import inspect
import io
import json
import ssl
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import core  # noqa: E402
from eaxcli import name_check as N  # noqa: E402

HOST = "eaexplorer.home.arpa"


def test_the_names_and_the_hosts_line():
    assert N.names(HOST) == [HOST, f"reports.{HOST}", f"docs.{HOST}"]
    assert N.hosts_line(HOST) == f"127.0.0.1 {HOST} reports.{HOST} docs.{HOST}"


def test_the_chosen_name_is_a_valid_name():
    from eaxcli import hostname
    assert hostname.valid("EAexplorer.home.arpa") == HOST


def test_local_addresses():
    assert N.is_local("127.0.0.1", set()) and N.is_local("::1", set()) and N.is_local("127.0.1.1", set())
    assert N.is_local("192.168.1.20", {"192.168.1.20"}) and N.is_local("fe80::1%12", {"fe80::1"})
    assert not N.is_local("203.0.113.9", {"192.168.1.20"}) and not N.is_local("not an address", set())


def test_all_three_on_this_computer():
    assert N.check_resolves(HOST, lambda n: ["127.0.0.1"], set()) == []


def test_one_missing_and_one_elsewhere_say_which_and_the_hosts_line():
    got = N.check_resolves(HOST, lambda n: {"reports." + HOST: [], "docs." + HOST: ["203.0.113.9"]}.get(n, ["127.0.0.1"]), set())
    assert got[0] == f"reports.{HOST} does not resolve on this computer"
    assert got[1] == f"docs.{HOST} resolves to 203.0.113.9, not to this computer"
    assert N.hosts_line(HOST) in got[2] and "ipconfig /flushdns" in got[2]


def test_what_a_certificate_covers():
    assert N.covers(HOST, [HOST, "localhost"]) and N.covers(f"reports.{HOST}", [f"*.{HOST}"])
    assert not N.covers(f"a.reports.{HOST}", [f"*.{HOST}"]) and not N.covers(HOST, ["localhost"])
    assert N.covers("DOCS." + HOST.upper(), [f"docs.{HOST}"])


def test_certificate_findings():
    ctx = ssl.create_default_context()

    def fetch(name, port, ctx_):
        if name.startswith("docs."):
            err = ssl.SSLCertVerificationError("bad")
            err.verify_message = "unable to get local issuer certificate"
            raise err
        if name.startswith("reports."):
            return ["localhost"]
        return [HOST]

    got = N.check_certificate(HOST, 443, ctx, fetch)
    assert got[0] == f"https://reports.{HOST}: the certificate is for localhost, not reports.{HOST}"
    assert f"https://docs.{HOST}: the certificate is not accepted (unable to get local issuer certificate)" in got[1]
    assert "eax trust" in got[1]
    assert N.check_certificate(HOST, 443, ctx, lambda n, p, c: [n]) == []


def test_sign_in_at_the_name_or_not():
    ctx = ssl.create_default_context()
    assert N.check_sign_in(HOST, 443, "eaexplorer", ctx, lambda *a: f"https://{HOST}/auth/realms/eaexplorer") == []
    got = N.check_sign_in(HOST, 443, "eaexplorer", ctx, lambda *a: "https://localhost/auth/realms/eaexplorer")
    assert got and "signing in goes to localhost" in got[0] and "eax restart" in got[0]

    def down(*a):
        raise OSError("connection refused")
    assert "Keycloak could not be read" in N.check_sign_in(HOST, 443, "eaexplorer", ctx, down)[0]


def test_the_issuer_is_read_from_the_realms_address():
    asked = []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def opener(url):
        asked.append(url)
        return Resp(json.dumps({"issuer": f"https://{HOST}:8443/auth/realms/r"}).encode())

    assert N.issuer(HOST, 8443, "r", ssl.create_default_context(), opener) == f"https://{HOST}:8443/auth/realms/r"
    assert asked == [f"https://{HOST}:8443/auth/realms/r/.well-known/openid-configuration"]


def test_the_step_passes_and_fails(monkeypatch):
    said = []
    monkeypatch.setattr(N, "say", said.append)
    ok = dict(resolves=lambda h: [], certificate=lambda h: [], sign_in=lambda h: [])
    assert N.run(HOST, 443, "r", ssl.create_default_context(), **ok) == 0
    assert said[-1].startswith(f"EA Explorer answers at https://{HOST}")
    with pytest.raises(core.Failure) as exc:
        N.run(HOST, 443, "r", ssl.create_default_context(), **{**ok, "resolves": lambda h: [f"docs.{h} does not resolve"]})
    assert f"docs.{HOST} does not resolve" in str(exc.value)


def test_at_localhost_nothing_to_check(monkeypatch):
    said = []
    monkeypatch.setattr(N, "say", said.append)
    assert N.run("localhost") == 0 and "no name to check" in said[0]


def test_a_step_of_the_full_test_after_the_dev_check():
    src = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    i = src.index('steps.append(full_step("dev check"')
    j = src.index('steps.append(full_step("name check", name_check.run))')
    assert i < j < src.index("stack.wait_for_self_test(say)")
    assert "if last and not part:" in src[i:j]


def test_the_browser_journeys_open_the_name():
    from eax.testing import ui_journeys as U
    assert 'os.environ.get("EAX_HOSTNAME", "localhost")' in inspect.getsource(U.base_url)


def test_a_real_certificate_and_sign_in(tmp_path):
    # a small HTTPS server with EA Explorer's own certificate for the name, made as the setup service makes it at the
    # next start after eax hostname set (eax.setup.tls: its authority limited to the name): the check accepts it
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    from eax.setup import tls
    tls.ensure_certificate(tmp_path, HOST)

    class H(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            body = json.dumps({"issuer": f"https://{HOST}:{port}/auth/realms/eaexplorer"}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    port = srv.server_address[1]
    sctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    sctx.load_cert_chain(tmp_path / "tls.crt", tmp_path / "tls.key")
    srv.socket = sctx.wrap_socket(srv.socket, server_side=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        import socket as so
        real = so.create_connection
        # the name resolves to this computer, as the hosts file line would make it
        N.socket.create_connection = lambda addr, timeout=None: real(("127.0.0.1", addr[1]), timeout)
        ctx = N.context(str(tmp_path / "ca.crt"))
        assert N.check_certificate(HOST, port, ctx) == []

        def opener(url):
            req_ctx = ctx
            import http.client
            conn = http.client.HTTPSConnection(HOST, port, context=req_ctx, timeout=10)
            conn.sock = req_ctx.wrap_socket(real(("127.0.0.1", port), 10), server_hostname=HOST)
            conn.request("GET", url.split(str(port), 1)[1])
            return conn.getresponse()

        assert N.check_sign_in(HOST, port, "eaexplorer", ctx, lambda h, p, r, c: N.issuer(h, p, r, c, opener)) == []
        # not trusted without the authority
        bad = N.check_certificate(HOST, port, ssl.create_default_context())
        assert len(bad) == 3 and all("not accepted" in b for b in bad)
    finally:
        N.socket.create_connection = real
        srv.shutdown()
