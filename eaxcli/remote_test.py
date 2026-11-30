"""`eax test smoke --url URL` and `eax test full --url URL`: an installation checked from here over its address (Release
14.10, R14.10.5, D995; owner, 29 Nov 2026: "We will run smoke test or full test or something from a laptop with command
line pointing to a url").

Without --url, eax test smoke and eax test full are what they always were (owner, 29 Nov 2026, 09:28: "--url if none is
provided should work like today"): this module is only reached with --url.

What is checked, from this computer, as a person's browser would reach it (nothing is changed, nothing signed in):
  smoke  the certificate (trusted, days left), the API answering (/api/health), the screens, the sign-in (Keycloak's
         realm and its issuer at this address), the library and the drawn views
  full   the smoke checks, then http sent to https, the security headers (HSTS, nosniff, frames, the screens' CSP),
         draw.io, Reports (reports.<host>) and Documents (docs.<host>), the version, each answer's time, and Jenkins
         (jenkins.<host>) when asked for with --jenkins

The self-test itself (sign-ins, every API, the database, the jobs) needs the installation's database, which is never
reachable from outside: in the cloud it runs as a job there (./eax-cloud test, which runs these checks first); on a
server, run eax test smoke or eax test full on the server.

    eax test smoke --url https://eaexplorer.example.com [--realm eaexplorer] [--expect-version 14.10.0] [--insecure]
    eax test full  --url https://eaexplorer.example.com [--jenkins] [--folder DIR]

The report: work/tests/url-<time>/report.md (or --folder). Exit code 1 when a check failed (warnings do not fail).
"""

from __future__ import annotations

import argparse
import json
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SLOW = 5.0                      # seconds: an answer slower than this is a warning


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """A urllib handler that does not follow redirects, so each one can be checked as it is."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):   # noqa: D102 - see each redirect as it is
        """Refuses to follow the redirect: the caller sees the 3xx answer itself."""
        return None


def fetch(url: str, *, insecure: bool = False, follow: bool = True, timeout: float = 20) -> tuple[int, dict, bytes, float]:
    """status, headers (lower-case names), body, seconds. A refused or failed connection: status 0."""
    ctx = ssl.create_default_context()
    if insecure:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    handlers = [urllib.request.HTTPSHandler(context=ctx)] + ([] if follow else [NoRedirect()])
    opener = urllib.request.build_opener(*handlers)
    req = urllib.request.Request(url, headers={"User-Agent": "eax-test-url"})
    started = time.perf_counter()
    try:
        with opener.open(req, timeout=timeout) as r:
            body = r.read(2_000_000)
            return r.status, {k.lower(): v for k, v in r.headers.items()}, body, time.perf_counter() - started
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, e.read(200_000) if e.fp else b"", \
            time.perf_counter() - started
    except (urllib.error.URLError, OSError, ssl.SSLError) as e:
        return 0, {"error": str(getattr(e, "reason", e))}, b"", time.perf_counter() - started


def cert_days(host: str, port: int = 443) -> tuple[int | None, str]:
    """Days the certificate has left, and who it is for; None when it is not trusted (the reason instead)."""
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((host, port), timeout=15) as s, ctx.wrap_socket(s, server_hostname=host) as t:
            c = t.getpeercert()
        ends = datetime.strptime(c["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=UTC)
        names = ", ".join(v for k, v in c.get("subjectAltName", []) if k == "DNS")
        return (ends - datetime.now(UTC)).days, names
    except (OSError, ssl.SSLError, ValueError, KeyError) as e:
        return None, str(e)


class Checks:
    """The checks of a remote test: each one's name, outcome and detail, in order."""
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []      # (result, check, detail)

    def add(self, ok: bool | None, name: str, detail: str = "") -> None:
        """Records one check: passed (True), failed (False) or a warning (None), with its detail."""
        result = "pass" if ok else "warning" if ok is None else "FAIL"
        self.rows.append((result, name, detail))
        print(f"  {result:<8} {name}{': ' + detail if detail else ''}", flush=True)

    @property
    def failed(self) -> int:
        """How many checks failed."""
        return sum(1 for r in self.rows if r[0] == "FAIL")

    @property
    def warnings(self) -> int:
        """How many checks ended as a warning."""
        return sum(1 for r in self.rows if r[0] == "warning")


def timed(c: Checks, name: str, secs: float) -> None:
    """Records how long a step took, as a warning when it took longer than it should."""
    if secs > SLOW:
        c.add(None, f"{name}: answer time", f"{secs:.1f} s (over {SLOW:.0f} s)")


def smoke(c: Checks, base: str, host: str, a) -> dict:
    """The quick checks of a remote installation: it answers, its certificate, sign-in and the main pages; what it found."""
    found: dict = {}
    if not a.insecure:
        days, who = cert_days(host)
        if days is None:
            c.add(False, "certificate trusted", who)
        else:
            c.add(days >= 14 if days >= 0 else False, "certificate trusted", f"{days} days left, for {who}")
    s, h, b, t = fetch(base + "/api/health", insecure=a.insecure)
    c.add(s == 200 and b'"ok"' in b, "the API answers (/api/health)", f"{s} {h.get('error', '')}".strip())
    timed(c, "the API", t)
    s, h, b, t = fetch(base + "/", insecure=a.insecure)
    c.add(s == 200 and b"<html" in b.lower(), "the screens (/)", str(s) if s else h.get("error", ""))
    timed(c, "the screens", t)
    s, h, b, t = fetch(f"{base}/auth/realms/{a.realm}/.well-known/openid-configuration", insecure=a.insecure)
    issuer = ""
    try:
        issuer = json.loads(b or b"{}").get("issuer", "")
    except ValueError:
        pass
    c.add(s == 200 and issuer.startswith(f"https://{host}"), f"sign-in (Keycloak's realm {a.realm})",
          f"{s}, issuer {issuer or 'none'}")
    for name, path in (("the library", "/api/library/v1/health"), ("the drawn views", "/api/views/v1/health")):
        s, h, b, t = fetch(base + path, insecure=a.insecure)
        try:
            j = json.loads(b or b"{}")
        except ValueError:
            j = {}
        if j.get("version"):
            found["version"] = j["version"]
        # an optional part switched off answers 404 or 502: a warning, not a failure
        c.add(True if s == 200 else None if s in (404, 502, 503) else False, f"{name} ({path})", str(s))
    return found


def full(c: Checks, base: str, host: str, a, found: dict) -> None:
    """The longer checks of a remote installation, after the quick ones: the API, the reports and the services."""
    s, h, b, t = fetch(f"http://{host}/", follow=False)
    loc = h.get("location", "")
    c.add(s in (301, 302, 307, 308) and loc.startswith("https://"), "http sent to https", f"{s} {loc}".strip())
    s, h, b, t = fetch(base + "/", insecure=a.insecure)
    c.add("max-age" in h.get("strict-transport-security", ""), "HSTS (Strict-Transport-Security)",
          h.get("strict-transport-security", "missing"))
    c.add(h.get("x-content-type-options", "").lower() == "nosniff", "X-Content-Type-Options nosniff",
          h.get("x-content-type-options", "missing"))
    c.add(h.get("x-frame-options", "").upper() == "SAMEORIGIN", "X-Frame-Options SAMEORIGIN", h.get("x-frame-options", "missing"))
    csp = h.get("content-security-policy", "") or h.get("content-security-policy-report-only", "")
    c.add(bool(csp), "the screens' Content-Security-Policy", "present" if csp else "missing")
    c.add("server" not in h or "/" not in h.get("server", ""), "the server's version not shown", h.get("server", "none"))
    s, h, b, t = fetch(base + "/drawio/", insecure=a.insecure)
    c.add(True if s == 200 else None if s in (404, 502, 503) else False, "draw.io (/drawio/)", str(s))
    timed(c, "draw.io", t)
    for name, url in (("Reports (Superset)", f"https://reports.{host}/health"), ("Documents (Mayan)", f"https://docs.{host}/")):
        s, h, b, t = fetch(url, insecure=a.insecure)
        c.add(True if s in (200, 302) else None if s in (0, 404, 502, 503) else False, name,
              str(s) if s else h.get("error", ""))
        timed(c, name, t)
    if a.jenkins:
        s, h, b, t = fetch(f"https://jenkins.{host}/login", insecure=a.insecure)
        c.add(s == 200, "Jenkins (jenkins.<host>/login)", str(s) if s else h.get("error", ""))
    have = found.get("version", "")
    if a.expect_version:
        c.add(have == a.expect_version, "the version", f"{have or 'not known'} (expected {a.expect_version})")
    elif have:
        c.add(True, "the version", have)
    s, h, b, t = fetch(base + "/api/v1/does-not-exist-eax-check", insecure=a.insecure)
    c.add(s in (401, 403, 404), "an unknown address refused", str(s))


def report(folder: Path, base: str, level: str, c: Checks, began: datetime) -> Path:
    """Writes the remote test's report (Markdown and JSON) in the folder; the report's path."""
    folder.mkdir(parents=True, exist_ok=True)
    lines = [f"# eax test {level} --url {base}", "",
             f"{began:%Y-%m-%d %H:%M:%S}, {len(c.rows)} checks: {c.failed} failed, {c.warnings} warnings.", "",
             "| Result | Check | Detail |", "|---|---|---|"]
    lines += [f"| {r} | {n} | {d.replace('|', '/')} |" for r, n, d in c.rows]
    lines += ["", "These are checks from outside, over the address. The self-test (sign-ins, every API, the database, the "
              "jobs) runs where the database is: on the server (eax test smoke|full), or in the cloud (./eax-cloud test)."]
    f = folder / "report.md"
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return f


def cloud_hint(host: str) -> str:
    """When this folder deployed the installation to a cloud (./eax-cloud deploy): how to run the self-test there."""
    for f in sorted((ROOT / "work" / "cloud").glob("*/settings.json")):
        try:
            if json.loads(f.read_text(encoding="utf-8")).get("domain") == host:
                return f"./eax-cloud test --cloud {f.parent.name} --{'full' if 'full' in sys.argv else 'smoke'}"
        except (OSError, ValueError):
            continue
    return ""


def main(argv: list[str]) -> int:
    """eax test --url: tests an installation somewhere else from this machine; its exit code."""
    ap = argparse.ArgumentParser(prog="eax test smoke|full --url", description=__doc__.split("\n\n")[0])
    ap.add_argument("level", choices=["smoke", "full"])
    ap.add_argument("--url", required=True, help="the installation's address (https://eaexplorer.example.com)")
    ap.add_argument("--realm", default="eaexplorer", help="its Keycloak realm (EAX_KEYCLOAK_REALM; default eaexplorer)")
    ap.add_argument("--expect-version", default="", help="full: the release it must be")
    ap.add_argument("--jenkins", action="store_true", help="full: Jenkins at jenkins.<host> too")
    ap.add_argument("--insecure", action="store_true", help="a certificate this computer does not trust (a test server)")
    ap.add_argument("--folder", default="", help="where the report goes (default work/tests/url-<time>)")
    ap.add_argument("--no-cloud-hint", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args([x for x in argv if x != "test"])
    u = urlsplit(a.url if "://" in a.url else "https://" + a.url)
    if u.scheme != "https" or not u.hostname:
        print("--url is the https address people open, for example https://eaexplorer.example.com")
        return 2
    host = u.hostname + (f":{u.port}" if u.port and u.port != 443 else "")
    base = f"https://{host}"
    began = datetime.now()
    print(f"eax test {a.level} --url {base}: checks from this computer over the address (nothing changed)")
    c = Checks()
    found = smoke(c, base, u.hostname, a)
    if a.level == "full":
        full(c, base, u.hostname, a, found)
    folder = Path(a.folder) if a.folder else ROOT / "work" / "tests" / f"url-{began:%Y%m%d-%H%M%S}"
    f = report(folder, base, a.level, c, began)
    print(f"{'Passed' if not c.failed else 'FAILED'}: {len(c.rows)} checks, {c.failed} failed, {c.warnings} warnings. "
          f"The report: {f}")
    hint = "" if a.no_cloud_hint else cloud_hint(u.hostname)
    if hint:
        print(f"The self-test inside the cloud, where the database is: {hint}")
    return 1 if c.failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
