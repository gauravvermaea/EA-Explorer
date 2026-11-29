"""The site mirror simulator, and the automated site mirror test (owner, 29 Nov 2026, 11:51: "a test utility for acting as
source and sink. The utility is a command line one and sends test data or accepts it runs on a separate port like 8080
and can help run all the use cases"; 11:52: "can site mirror be tested in an automated case too. If so write it").

It speaks the site pairing protocol (eax/pairing.py, D749) from the other end, so one installation can be tested
without a second one:

    eax sync-sim sink [--port 8080] [--wait] [--refuse] [--gap-at N] [--damage-at N] [--stop-after N] [--folder DIR]
        plays Site 2, the receiving site: prints a pairing key and its certificate's fingerprint to give this site's
        Site pairings › Pair with a site (address https://host.docker.internal:<port>, Trust: the fingerprint); takes
        the batches this site sends, checks each (format, order, every item's SHA-256) and keeps them in DIR
        (work/sync-sim/received); the options make it wait for acceptance, refuse, answer a gap, report a batch
        damaged or stop the pairing, so each of Site 1's paths can be seen. Ctrl+C ends it.
    eax sync-sim source --key KEY [--url https://localhost] [--replay DIR] [--case all|<case>]
        plays Site 1, the sending site, to this installation: make the key on Site pairings › Make a key; it introduces
        itself, waits until you accept, then sends the cases: a batch, the same again, a gap, a damaged one, one that
        is not a batch, one from a newer EA Explorer, a wrong key; --replay sends the batches a sink kept (real
        models) too. Cases: hello, early, batch, duplicate, gap, damaged, not-a-batch, newer, wrong-key, replay, stopped.
    eax test site-mirror [--port 8080]
        the automated test: both of the above against this installation, no person needed, nothing committed. Its
        report: work/tests/site-mirror-<time>/report.md. Runs in eax test full after the upgrade test (--no-mirror
        leaves it out).

The installation's own side runs in its api container (python -m eax.testing.site_mirror): the certificate the
simulator uses, the address the containers reach this computer at, and the pairings it makes and removes.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import secrets
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
import zipfile
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMAT = "eax-sync/1"
WORK = ROOT / "work" / "sync-sim"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def new_key() -> tuple[str, str]:
    """A pairing key in EA Explorer's own form (eaxp_<the pairing's id>_<random>) and the pairing's id."""
    g = str(uuid.uuid4())
    return f"eaxp_{g.replace('-', '')}_{secrets.token_urlsafe(30)}", g


def check_batch(data: bytes) -> tuple[bool, dict]:
    """A batch file read as Site 2 reads it: its batch.json, and every item there with the SHA-256 it says."""
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        head = json.loads(z.read("batch.json"))
    except (KeyError, ValueError, zipfile.BadZipFile) as exc:
        return False, {"why": f"not a batch: {exc}"}
    if head.get("format") != FORMAT:
        return False, {"why": f"format {head.get('format')!r}"}
    items, bad = [], []
    for it in head.get("items") or []:
        try:
            got = z.read(it["file"])
        except KeyError:
            bad.append(f"{it.get('file')}: missing")
            continue
        if sha(got) != it.get("sha256"):
            bad.append(f"{it['file']}: SHA-256 differs")
        if it["file"].endswith(".zip"):
            try:
                zipfile.ZipFile(io.BytesIO(got)).testzip()
            except zipfile.BadZipFile:
                bad.append(f"{it['file']}: not a zip")
        items.append({"kind": it.get("kind"), "name": it.get("name"), "size": len(got)})
    return not bad, {"version": head.get("version"), "kind": head.get("kind"), "items": items, "bad": bad,
                     "site": (head.get("site") or {}).get("name")}


# ---------------------------------------------------------------- the sink: Site 2
class Sink:
    """Site 2 in a thread: the hello, the status and the batches, with faults to show each of Site 1's paths."""

    def __init__(self, port: int, crt: Path, key: Path, folder: Path, accept: bool = True, refuse: bool = False):
        self.port, self.crt, self.key_file, self.folder = port, crt, key, folder
        self.key, self.pairing = new_key()
        self.status = "key"
        self.accept, self.refuse = accept, refuse
        self.last_seq = 0
        self.received: list[dict] = []           # every batch taken: seq, items, ok
        self.answers: list[tuple[int, int, str]] = []   # (seq asked, http status, our status) of every batch call
        self.gap_at = self.damage_at = self.stop_after = 0
        self.lock = threading.Lock()
        self.server: ThreadingHTTPServer | None = None
        self.sender: dict = {}

    # what the test changes while it runs
    def forget(self) -> None:
        with self.lock:
            self.last_seq = 0

    def start(self) -> None:
        sink = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):   # quiet
                return

            def _send(self, code: int, obj: dict) -> None:
                body = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _key_ok(self) -> bool:
                h = self.headers.get("Authorization", "")
                if not h.startswith("Pairing ") or not secrets.compare_digest(h[8:].strip(), sink.key):
                    self._send(401, {"message": "This pairing key is not known here."})
                    return False
                if sink.status in ("refused", "stopped"):
                    self._send(403, {"message": f"The pairing is {sink.status} on this site."})
                    return False
                return True

            def do_GET(self):
                if self.path != "/api/v1/sync/status":
                    return self._send(404, {"message": "not here"})
                if not self._key_ok():
                    return None
                with sink.lock:
                    return self._send(200, {"status": sink.status, "last_seq": sink.last_seq, "expect": sink.last_seq + 1,
                                            "batches": [{"seq": b["seq"], "status": "received", "error": ""} for b in sink.received[-50:]],
                                            "site": "eax sync simulator", "version": "sim"})

            def do_POST(self):
                n = int(self.headers.get("Content-Length") or 0)
                data = self.rfile.read(n) if n else b""
                if self.path == "/api/v1/sync/hello":
                    h = self.headers.get("Authorization", "")
                    if not h.startswith("Pairing ") or not secrets.compare_digest(h[8:].strip(), sink.key):
                        return self._send(401, {"message": "This pairing key is not known here."})
                    try:
                        sink.sender = json.loads(data or b"{}").get("sender") or {}
                    except ValueError:
                        return self._send(400, {"message": "not JSON"})
                    sink.status = "refused" if sink.refuse else ("accepted" if sink.accept else "waiting")
                    return self._send(200, {"pairing": sink.pairing, "status": sink.status, "site": "eax sync simulator"})
                if self.path != "/api/v1/sync/batch":
                    return self._send(404, {"message": "not here"})
                if not self._key_ok():
                    return None
                seq = int(self.headers.get("X-Eax-Seq") or 0)
                with sink.lock:
                    if sink.status != "accepted":
                        sink.answers.append((seq, 403, sink.status))
                        return self._send(403, {"message": f"The pairing is {sink.status}."})
                    if sink.gap_at and seq == sink.gap_at:
                        sink.gap_at = 0
                        sink.answers.append((seq, 409, "gap"))
                        return self._send(409, {"status": "gap", "seq": seq, "expect": sink.last_seq + 1,
                                                "message": f"Batch {sink.last_seq + 1} is expected first."})
                    if sink.damage_at and seq == sink.damage_at:
                        sink.damage_at = 0
                        sink.answers.append((seq, 400, "damaged"))
                        return self._send(400, {"status": "damaged", "seq": seq, "expect": sink.last_seq + 1,
                                                "message": "The batch arrived damaged: send it again."})
                    if sha(data) != (self.headers.get("X-Eax-Sha256") or "").lower():
                        sink.answers.append((seq, 400, "damaged"))
                        return self._send(400, {"status": "damaged", "seq": seq, "expect": sink.last_seq + 1,
                                                "message": "The SHA-256 does not match."})
                    if seq <= sink.last_seq:
                        sink.answers.append((seq, 200, "duplicate"))
                        return self._send(200, {"status": "duplicate", "seq": seq, "expect": sink.last_seq + 1})
                    if seq != sink.last_seq + 1:
                        sink.answers.append((seq, 409, "gap"))
                        return self._send(409, {"status": "gap", "seq": seq, "expect": sink.last_seq + 1,
                                                "message": f"Batch {sink.last_seq + 1} is expected first."})
                    ok, info = check_batch(data)
                    sink.folder.mkdir(parents=True, exist_ok=True)
                    (sink.folder / f"{seq:08d}.zip").write_bytes(data)
                    sink.last_seq = seq
                    sink.received.append({"seq": seq, "ok": ok, **info})
                    sink.answers.append((seq, 200, "received"))
                    if sink.stop_after and len(sink.received) >= sink.stop_after:
                        sink.status = "stopped"
                    return self._send(200, {"status": "received", "seq": seq, "expect": seq + 1, "commit": "by itself"})

        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(self.crt, self.key_file)
        self.server = ThreadingHTTPServer(("0.0.0.0", self.port), H)   # noqa: S104 - the containers reach it through the host
        self.server.socket = ctx.wrap_socket(self.server.socket, server_side=True)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self) -> None:
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None


# ---------------------------------------------------------------- the source: Site 1
class Source:
    """Site 1 talking to a real EA Explorer (Site 2) with a key made there."""

    def __init__(self, url: str, key: str, insecure: bool = True):
        self.url, self.key = url.rstrip("/"), key
        self.ctx = ssl.create_default_context()
        if insecure:                               # a laptop's own certificate
            self.ctx.check_hostname = False
            self.ctx.verify_mode = ssl.CERT_NONE

    def call(self, method: str, path: str, body: bytes | None = None, headers: dict | None = None,
             key: str | None = None) -> tuple[int, dict]:
        h = {"Authorization": f"Pairing {key or self.key}", **(headers or {})}
        req = urllib.request.Request(self.url + path, data=body, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=60, context=self.ctx) as r:  # noqa: S310 - https, the site named
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read() or b"{}")
            except ValueError:
                return e.code, {}
        except (urllib.error.URLError, OSError) as e:
            return 0, {"message": str(getattr(e, "reason", e))}

    def hello(self) -> tuple[int, dict]:
        body = json.dumps({"sender": {"name": "eax sync simulator", "url": "https://sync-sim.invalid",
                                      "pairing": str(uuid.uuid4()), "purpose": "TEST", "version": "sim"},
                           "kind": "content"}).encode()
        return self.call("POST", "/api/v1/sync/hello", body, {"Content-Type": "application/json"})

    def status(self) -> tuple[int, dict]:
        return self.call("GET", "/api/v1/sync/status")

    def batch(self, seq: int, data: bytes, digest: str | None = None, key: str | None = None) -> tuple[int, dict]:
        return self.call("POST", "/api/v1/sync/batch", data, {"Content-Type": "application/zip", "X-Eax-Seq": str(seq),
                                                              "X-Eax-Sha256": digest if digest is not None else sha(data)}, key)


def empty_batch(version: str = "0.0.1", note: str = "") -> bytes:
    """A batch with nothing in it (Site 2 takes it; committing it changes nothing)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("batch.json", json.dumps({"format": FORMAT, "version": version, "created": datetime.now().isoformat(),
                                             "site": {"name": "eax sync simulator"}, "seq": 0, "kind": "content",
                                             "by": "sync-sim", "items": [], "note": note}))
    return buf.getvalue()


# ---------------------------------------------------------------- the installation's own side (its api container)
HELPER = ROOT / "services" / "api" / "eax" / "testing" / "site_mirror.py"


def helper(*args: str) -> dict:
    """python -m eax.testing.site_mirror in the api container: its one line of JSON. An api image built before it has no
    such module: then this checkout's copy of the file is sent to the container on standard input instead."""
    import subprocess
    from .core import ROOT as HOME, compose_args

    def run(cmd: list[str], stdin: str | None = None) -> tuple[int, str, str]:
        r = subprocess.run(compose_args(cmd), cwd=HOME, input=stdin, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", check=False)
        return r.returncode, r.stdout, r.stderr

    code, out, err = run(["exec", "-T", "api", "python", "-m", "eax.testing.site_mirror", *args])
    if "No module named eax.testing.site_mirror" in err and HELPER.is_file():
        code, out, err = run(["exec", "-T", "-w", "/app", "api", "python", "-", *args], HELPER.read_text(encoding="utf-8"))
    lines = [ln for ln in out.splitlines() if ln.startswith("{")]
    if not lines:
        why = (err or out).strip()[-1500:] or "nothing printed"
        if "is not running" in why or "no such service" in why.lower():
            why += "\nIs EA Explorer running? .\\eax status"
        raise RuntimeError(f"site_mirror {args[0]}: no answer (exit {code}):\n{why}")
    return json.loads(lines[-1])


def certificate() -> tuple[Path, Path, str]:
    """The simulator's certificate, made by the installation (kept in work/sync-sim, readable by you only)."""
    c = helper("cert")
    WORK.mkdir(parents=True, exist_ok=True)
    crt, key = WORK / "sim.crt", WORK / "sim.key"
    crt.write_text(c["crt"], encoding="utf-8")
    key.write_text(c["key"], encoding="utf-8")
    try:
        key.chmod(0o600)
    except OSError:
        pass
    return crt, key, c["sha256"]


def site_url() -> str:
    from .core import setting
    port = setting("EAX_HTTPS_PORT", "443") or "443"
    return f"https://localhost{'' if port == '443' else ':' + port}"


# ---------------------------------------------------------------- the automated test
class Report:
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []

    def check(self, ok: bool, what: str, detail: str = "") -> bool:
        self.rows.append(("pass" if ok else "FAIL", what, detail))
        print(f"  {'pass' if ok else 'FAIL':<5} {what}{': ' + detail if detail and not ok else ''}", flush=True)
        return ok

    @property
    def failed(self) -> int:
        return sum(1 for r in self.rows if r[0] == "FAIL")


def run_test(port: int) -> int:
    began = datetime.now()
    folder = ROOT / "work" / "tests" / f"site-mirror-{began:%Y%m%d-%H%M%S}"
    folder.mkdir(parents=True, exist_ok=True)
    r = Report()
    name_out, name_in = f"sync-sim out {began:%H%M%S}", f"sync-sim in {began:%H%M%S}"
    print("eax test site-mirror: this installation pairs with the simulator both ways; nothing is committed.")
    crt, key, pin = certificate()
    reach = helper("host")
    r.check(bool(reach.get("host")), "the containers reach this computer", json.dumps(reach))
    sink = Sink(port, crt, key, folder / "received")
    try:
        sink.start()
        url = f"https://{reach.get('host')}:{port}"
        print(f"Part 1: this site sends to the simulator at {url}")
        p = helper("pair", name_out, url, sink.key, pin)
        r.check(p.get("status") == "accepted", "paired (the simulator accepted)", json.dumps(p)[:300])
        r.check(sink.sender.get("name") is not None and bool(sink.sender.get("version")), "the hello said who is sending",
                json.dumps(sink.sender))
        out = helper("send", name_out)
        r.check(len(sink.received) == 1 and sink.received[0]["ok"] and sink.received[0]["items"], "a batch with a model, every item's SHA-256 right",
                json.dumps(out)[:300])
        sink.forget()                              # the simulator lost what it had: it asks for batch 1 again
        out = helper("send", name_out)
        out2 = helper("resend", name_out)
        seqs = [b["seq"] for b in sink.received]
        r.check(seqs[-2:] == [1, 2] and any(a[2] == "gap" for a in sink.answers), "a gap: sent again from the batch expected, in order",
                f"received {seqs}, answers {sink.answers[-4:]}, {out} {out2}")
        sink.damage_at = sink.last_seq + 1
        helper("send", name_out)
        before = len(sink.received)
        helper("resend", name_out)
        r.check(len(sink.received) == before + 1, "a damaged batch is sent again", f"answers {sink.answers[-3:]}")
        sink.stop()
        out = helper("send", name_out)
        r.check(len(sink.received) == before + 1 and "did not answer" in json.dumps(out), "Site 2 down: the batch waits", json.dumps(out)[:300])
        sink.start()
        helper("resend", name_out)
        r.check(len(sink.received) == before + 2, "Site 2 back: the waiting batch goes", f"received {[b['seq'] for b in sink.received]}")
        seqs = [b["seq"] for b in sink.received]
        r.check(seqs == sorted(seqs) and len(set(seqs[2:])) == len(seqs[2:]), "every batch taken once, in order", f"{seqs}")
        c = helper("check", name_out)
        r.check(c.get("pairing", {}).get("status") == "accepted", "the pairing's state asked of Site 2", json.dumps(c.get("pairing", {}))[:300])
        sink.status = "stopped"
        helper("send", name_out)
        c = helper("check", name_out)
        r.check(c.get("pairing", {}).get("status") == "stopped", "Site 2 stopped the pairing: this site stops sending",
                json.dumps(c.get("pairing", {}))[:300])
        helper("remove", name_out)

        print("Part 2: the simulator sends to this site")
        k = helper("make-key", name_in)
        src = Source(site_url(), k.get("key", ""))
        code, ans = src.hello()
        r.check(code == 200 and ans.get("status") == "waiting", "the hello: waiting for this site's Super Admin", f"{code} {ans}")
        code, ans = src.batch(1, empty_batch())
        r.check(code == 403, "a batch before it is accepted is refused", f"{code} {ans}")
        helper("accept", name_in)
        code, ans = src.status()
        r.check(code == 200 and ans.get("status") == "accepted", "accepted: the status says so", f"{code} {ans}")
        code, ans = src.batch(1, empty_batch())
        r.check(code == 200 and ans.get("status") == "received", "batch 1 received", f"{code} {ans}")
        code, ans = src.batch(1, empty_batch())
        r.check(code == 200 and ans.get("status") == "duplicate", "batch 1 again: already had", f"{code} {ans}")
        code, ans = src.batch(3, empty_batch())
        r.check(code == 409 and ans.get("expect") == 2, "batch 3 before 2: a gap, 2 expected", f"{code} {ans}")
        code, ans = src.batch(2, empty_batch(), digest="0" * 64)
        r.check(code == 400 and ans.get("status") == "damaged", "a damaged batch", f"{code} {ans}")
        code, ans = src.batch(2, b"not a zip at all")
        r.check(code == 400, "something that is not a batch", f"{code} {ans}")
        code, ans = src.batch(2, empty_batch("99.0.0"))
        r.check(code == 409, "a batch from a newer EA Explorer", f"{code} {ans}")
        code, ans = src.batch(2, empty_batch(), key="eaxp_" + "0" * 32 + "_" + "x" * 30)
        r.check(code == 401, "a wrong key", f"{code} {ans}")
        kept = sorted((folder / "received").glob("*.zip"))
        if kept:
            code, ans = src.batch(2, kept[0].read_bytes())
            r.check(code == 200 and ans.get("status") == "received", "a real batch (a model, as Part 1 sent it) received", f"{code} {ans}")
        b = helper("batches", name_in)
        r.check(all(x["status"] == "waiting" for x in b.get("batches", [])) and len(b.get("batches", [])) >= 1,
                "they wait for this site's admin (commit by hand)", json.dumps(b)[:300])
        helper("discard", name_in)
        helper("stop", name_in)
        code, ans = src.batch(3, empty_batch())
        r.check(code == 403, "stopped on this site: refused", f"{code} {ans}")
        helper("remove", name_in)
    except Exception as exc:  # noqa: BLE001 - reported, the pairings cleaned up
        r.check(False, "the test ran to its end", f"{type(exc).__name__}: {exc}")
        for n in (name_out, name_in):
            try:
                helper("remove", n)
            except Exception:  # noqa: BLE001
                pass
    finally:
        sink.stop()
    lines = [f"# eax test site-mirror, {began:%Y-%m-%d %H:%M}", "",
             f"{len(r.rows)} checks, {r.failed} failed. Nothing was committed on this site.", "",
             "| Result | Check | Detail |", "|---|---|---|"] + \
            [f"| {a} | {b} | {c.replace('|', '/')[:300]} |" for a, b, c in r.rows]
    (folder / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{'Passed' if not r.failed else 'FAILED'}: {len(r.rows)} checks, {r.failed} failed. The report: {folder / 'report.md'}")
    return 1 if r.failed else 0


# ---------------------------------------------------------------- by hand
def run_sink(a) -> int:
    crt, key, pin = certificate()
    reach = helper("host")
    sink = Sink(a.port, crt, key, Path(a.folder) if a.folder else WORK / "received", accept=not a.wait, refuse=a.refuse)
    sink.gap_at, sink.damage_at, sink.stop_after = a.gap_at, a.damage_at, a.stop_after
    sink.start()
    print("The simulator plays Site 2. On this site: System Admin › Site pairings › Pair with a site:")
    print(f"  Address:  https://{reach.get('host') or 'host.docker.internal'}:{a.port}")
    print(f"  Key:      {sink.key}")
    print(f"  Trust:    {pin}")
    print(f"Batches are checked and kept in {sink.folder}. Ctrl+C ends it.")
    shown = 0
    try:
        while True:
            time.sleep(1)
            while shown < len(sink.answers):
                seq, code, what = sink.answers[shown]
                extra = next((b for b in sink.received if b["seq"] == seq), None) if what == "received" else None
                print(f"  batch {seq}: {what} ({code})" + (f", {len(extra['items'])} items, {'all right' if extra['ok'] else 'PROBLEMS: ' + '; '.join(extra['bad'])}" if extra else ""))
                shown += 1
    except KeyboardInterrupt:
        pass
    finally:
        sink.stop()
    return 0


def run_source(a) -> int:
    src = Source(a.url or site_url(), a.key)
    cases = ["hello", "early", "batch", "duplicate", "gap", "damaged", "not-a-batch", "newer", "wrong-key", "replay", "stopped"]
    want = cases if a.case == "all" else [a.case]
    r = Report()
    print(f"The simulator plays Site 1, sending to {src.url}.")
    seq = 0
    for c in want:
        if c == "hello":
            code, ans = src.hello()
            r.check(code == 200, "hello", f"{code} {ans}")
            if a.case == "all":
                print("Accept the pairing on Site pairings (it is waiting), then wait here...")
                for _ in range(120):
                    code, ans = src.status()
                    if ans.get("status") == "accepted":
                        break
                    if c == "hello" and "early" in want and _ == 0:
                        code2, ans2 = src.batch(1, empty_batch())
                        r.check(code2 == 403, "early: a batch before acceptance is refused", f"{code2} {ans2}")
                    time.sleep(5)
                code, ans = src.status()
                seq = int(ans.get("last_seq") or 0)
                r.check(ans.get("status") == "accepted", "accepted by the site's Super Admin", f"{code} {ans}")
        elif c == "batch":
            seq += 1
            code, ans = src.batch(seq, empty_batch())
            r.check(code == 200 and ans.get("status") == "received", f"batch {seq}", f"{code} {ans}")
        elif c == "duplicate":
            code, ans = src.batch(max(seq, 1), empty_batch())
            r.check(code == 200 and ans.get("status") == "duplicate", "the same batch again", f"{code} {ans}")
        elif c == "gap":
            code, ans = src.batch(seq + 2, empty_batch())
            r.check(code == 409, "a gap", f"{code} {ans}")
        elif c == "damaged":
            code, ans = src.batch(seq + 1, empty_batch(), digest="0" * 64)
            r.check(code == 400, "damaged", f"{code} {ans}")
        elif c == "not-a-batch":
            code, ans = src.batch(seq + 1, b"not a zip")
            r.check(code == 400, "not a batch", f"{code} {ans}")
        elif c == "newer":
            code, ans = src.batch(seq + 1, empty_batch("99.0.0"))
            r.check(code == 409, "from a newer EA Explorer", f"{code} {ans}")
        elif c == "wrong-key":
            code, ans = src.batch(seq + 1, empty_batch(), key="eaxp_" + "0" * 32 + "_" + "x" * 30)
            r.check(code == 401, "a wrong key", f"{code} {ans}")
        elif c == "replay" and a.replay:
            for f in sorted(Path(a.replay).glob("*.zip")):
                seq += 1
                code, ans = src.batch(seq, f.read_bytes())
                r.check(code == 200, f"replayed {f.name} as batch {seq}", f"{code} {ans}")
        elif c == "stopped" and a.case == "stopped":
            code, ans = src.batch(seq + 1, empty_batch())
            r.check(code == 403, "stopped or refused on the site", f"{code} {ans}")
    print(f"{len(r.rows)} checks, {r.failed} failed. The batches it sent wait on Site pairings: commit or discard them.")
    return 1 if r.failed else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["test"]:
        argv = argv[1:]
    if argv[:1] == ["site-mirror"]:
        ap = argparse.ArgumentParser(prog="eax test site-mirror")
        ap.add_argument("--port", type=int, default=8080)
        return run_test(ap.parse_args(argv[1:]).port)
    ap = argparse.ArgumentParser(prog="eax sync-sim", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("sink", help="play Site 2: take what this site sends")
    s.add_argument("--port", type=int, default=8080)
    s.add_argument("--wait", action="store_true", help="wait for acceptance (answer waiting) instead of accepting")
    s.add_argument("--refuse", action="store_true", help="refuse the pairing")
    s.add_argument("--gap-at", type=int, default=0, help="answer a gap when this batch arrives")
    s.add_argument("--damage-at", type=int, default=0, help="say this batch arrived damaged")
    s.add_argument("--stop-after", type=int, default=0, help="stop the pairing after this many batches")
    s.add_argument("--folder", default="", help="where the batches are kept (work/sync-sim/received)")
    o = sub.add_parser("source", help="play Site 1: send to this site")
    o.add_argument("--key", required=True, help="the key made on Site pairings › Make a key")
    o.add_argument("--url", default="", help="the site (default: this installation, https://localhost)")
    o.add_argument("--replay", default="", help="a folder of batches a sink kept, sent too")
    o.add_argument("--case", default="all", help="all, or one case: hello, batch, duplicate, gap, damaged, not-a-batch, newer, wrong-key, replay, stopped")
    a = ap.parse_args(argv)
    return run_sink(a) if a.mode == "sink" else run_source(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
