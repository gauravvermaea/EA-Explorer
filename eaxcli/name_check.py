"""The full test's name check: EA Explorer reached at its real name from this computer (D1315; owner, 27 Dec 2026, 21:22:
"next test onwards we will check DNS ... I will map this in hosts file"; 21:26, chosen: eaexplorer.home.arpa and all four
checks). The self-test's browsers reach EA Explorer inside Docker and never use this computer's DNS or hosts file, so a
name that does not resolve, or a certificate that does not cover it, passed unseen. A step of the full test, before the
self-test:

  resolves      the name, reports.<name> and docs.<name> each resolve, through this computer's own resolver (its hosts
                file first), to an address of this computer (127.0.0.1, ::1 or one of its own)
  certificate   HTTPS at each of the three answers with a certificate that covers it, trusted (the installation's own
                authority, eax trust, or the organisation's)
  sign-in       Keycloak's own address for the realm (its issuer) is at the same name, so signing in comes back to it
                and not to localhost

The fourth check the owner chose, the browser journeys opening https://<name>, holds already: they open EAX_HOSTNAME
(ui_journeys.base_url). At localhost there is no name to check: said, and the step passes.
What can be abused: nothing; it reads this computer's resolver and the installation's own public addresses.
"""

from __future__ import annotations

import ipaddress
import json
import socket
import ssl
import urllib.parse
import urllib.request
from collections.abc import Callable

from .core import Failure, say, setting

TIMEOUT = 15


def names(host: str) -> list[str]:
    """The three names people open (pure)."""
    return [host, f"reports.{host}", f"docs.{host}"]


def hosts_line(host: str, address: str = "127.0.0.1") -> str:
    """The hosts file line that maps the three names to this computer (pure)."""
    return f"{address} {' '.join(names(host))}"


def is_local(address: str, mine: set[str]) -> bool:
    """Whether an address is this computer's: a loopback address, or one of its own (pure)."""
    try:
        ip = ipaddress.ip_address(address.split("%")[0])
    except ValueError:
        return False
    return ip.is_loopback or str(ip) in mine


def own_addresses() -> set[str]:
    """This computer's own addresses, as its resolver gives them for its own name."""
    out: set[str] = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None):
            out.add(str(info[4][0]).split("%")[0])
    except OSError:
        pass
    return out


def resolve(name: str) -> list[str]:
    """The addresses this computer's resolver gives for a name (its hosts file first); [] when it gives none."""
    try:
        return sorted({str(i[4][0]) for i in socket.getaddrinfo(name, None)})
    except OSError:
        return []


def check_resolves(host: str, lookup: Callable[[str], list[str]] = resolve, mine: set[str] | None = None) -> list[str]:
    """What is wrong with how the three names resolve ([] when each points at this computer)."""
    mine = own_addresses() if mine is None else mine
    wrong = []
    for n in names(host):
        got = lookup(n)
        if not got:
            wrong.append(f"{n} does not resolve on this computer")
        elif not any(is_local(a, mine) for a in got):
            wrong.append(f"{n} resolves to {', '.join(got)}, not to this computer")
    if wrong:
        wrong.append(f"in the hosts file (C:\\Windows\\System32\\drivers\\etc\\hosts, as administrator; then ipconfig /flushdns): "
                     f"{hosts_line(host)}")
    return wrong


def covers(name: str, sans: list[str]) -> bool:
    """Whether a certificate's names cover a name, a wildcard covering one label (pure)."""
    n = name.lower()
    for s in (x.lower() for x in sans):
        if s == n or (s.startswith("*.") and "." in n and n.split(".", 1)[1] == s[2:]):
            return True
    return False


def context(cafile: str | None = None) -> ssl.SSLContext:
    """Checks certificates as a browser would: this computer's trusted ones, and the installation's own authority."""
    ctx = ssl.create_default_context()
    if cafile:
        try:
            ctx.load_verify_locations(cafile)
        except (OSError, ssl.SSLError):
            pass
    return ctx


def peer_names(name: str, port: int, ctx: ssl.SSLContext) -> list[str]:
    """The DNS names of the certificate HTTPS at a name answers with; ssl.SSLCertVerificationError when it is not
    trusted or does not cover the name."""
    with socket.create_connection((name, port), timeout=TIMEOUT) as raw, ctx.wrap_socket(raw, server_hostname=name) as tls:
        cert = tls.getpeercert() or {}
    return [v for k, v in cert.get("subjectAltName", ()) if k == "DNS"]


def check_certificate(host: str, port: int, ctx: ssl.SSLContext,
                      fetch: Callable[[str, int, ssl.SSLContext], list[str]] = peer_names) -> list[str]:
    """What is wrong with the certificate at each of the three names ([] when each is trusted and covers its name)."""
    wrong = []
    for n in names(host):
        try:
            sans = fetch(n, port, ctx)
        except ssl.SSLCertVerificationError as exc:
            wrong.append(f"https://{n}: the certificate is not accepted ({exc.verify_message or exc}): after a new name, "
                         "eax restart makes one for it, then eax trust")
            continue
        except OSError as exc:
            wrong.append(f"https://{n}: no answer ({exc})")
            continue
        if not covers(n, sans):
            wrong.append(f"https://{n}: the certificate is for {', '.join(sans) or 'no name'}, not {n}")
    return wrong


def issuer(host: str, port: int, realm: str, ctx: ssl.SSLContext, opener: Callable | None = None) -> str:
    """Keycloak's issuer for the realm, read at the name."""
    url = f"https://{host}{'' if port == 443 else f':{port}'}/auth/realms/{realm}/.well-known/openid-configuration"
    open_ = opener or (lambda u: urllib.request.urlopen(u, timeout=TIMEOUT, context=ctx))  # noqa: S310 - https only
    with open_(url) as r:
        return str(json.loads(r.read().decode("utf-8")).get("issuer") or "")


def check_sign_in(host: str, port: int, realm: str, ctx: ssl.SSLContext, read: Callable[..., str] = issuer) -> list[str]:
    """What is wrong with where signing in goes ([] when Keycloak's issuer is at the same name)."""
    try:
        got = read(host, port, realm, ctx)
    except Exception as exc:  # noqa: BLE001 - said as the finding
        return [f"Keycloak could not be read at https://{host}/auth ({str(exc)[:200]})"]
    at = (urllib.parse.urlsplit(got).hostname or "").lower()
    if at != host.lower():
        return [f"signing in goes to {at or 'nowhere'} ({got}), not {host}: KC_HOSTNAME follows EAX_HOSTNAME after eax restart"]
    return []


def run(host: str | None = None, port: int | None = None, realm: str | None = None, ctx: ssl.SSLContext | None = None,
        resolves: Callable[[str], list[str]] | None = None, certificate: Callable[[str], list[str]] | None = None,
        sign_in: Callable[[str], list[str]] | None = None) -> int:
    """The step: each check said; Failure with what is wrong; 0 when all hold (or at localhost, with nothing to check)."""
    host = (host or setting("EAX_HOSTNAME", "localhost")).strip().lower()
    port = port or int(setting("EAX_HTTPS_PORT", "443") or 443)
    realm = realm or setting("EAX_KEYCLOAK_REALM", "eaexplorer")
    if host == "localhost":
        say("EA Explorer is at localhost: no name to check (eax hostname set <name>, then eax restart, to use one).")
        return 0
    if ctx is None:
        try:
            from .info import ca_path
            ca = str(ca_path())
        except Exception:  # noqa: BLE001 - no file of its own: this computer's trusted certificates only
            ca = None
        ctx = context(ca)
    wrong: list[str] = []
    for title, found in (("resolves", (resolves or check_resolves)(host)),
                         ("certificate", (certificate or (lambda h: check_certificate(h, port, ctx)))(host)),
                         ("sign-in", (sign_in or (lambda h: check_sign_in(h, port, realm, ctx)))(host))):
        say(f"  {title}: " + ("as it should be" if not found else "; ".join(found)))
        wrong += found
    if wrong:
        raise Failure(f"EA Explorer at {host}: " + "; ".join(wrong))
    say(f"EA Explorer answers at https://{host}, reports.{host} and docs.{host} from this computer, signing in at the same name.")
    return 0
