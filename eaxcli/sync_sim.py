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
        the automated test: both of the above against this installation, no person needed, every path of the
        pairing, content sync and DR sync, chosen models and the entire site (DR is always the entire site). With a
        model and a project of its own: sending (each batch with its own time-ordered id, kept when it is sent again;
        Site 2 answering "duplicate" and this site moving on, D1294; a gap, a damaged batch, Site 2 down and back, an
        incremental sync of only what changed, nothing when nothing changed, stopped by Site 2, resumed, stopped here),
        refused at once and later, waiting then sending by itself (the minute job), a certificate not trusted, what
        pairing refuses, the organisation's content, content of the entire site (never the people), DR (the entire
        site and its people, never a password); receiving
        (every answer, committed in order only, discarded, the model made again from the batch, a later change over
        it, the same batch sent twice and three times: answered "already in the queue", recorded as one duplicate and
        never committed again, found by its id, by its SHA-256 and after Clear by its number, an id that the batch
        does not carry refused (D1294), stopped, removed, refused, committed by itself, an item that cannot be taken (the batch failed, the later
        one waiting behind it, tried again by itself, discarded and Site 1 told: D1147), a batch with every kind an entire-site sync holds; DR: read only once accepted, a DR batch committed by
        itself with the model and the people, a test person made with their role, nobody else changed, then taken
        over). So content sync and DR sync are each tested both ways. Everything it makes is deleted at its end.
        Keeping pairing keys needs EAX_REMOTE_SECRET_KEY: when the config file has none, one is made (never shown)
        and the api made again.
        Its report: work/tests/site-mirror-<time>/report.md. Runs in eax test full after SonarQube, before the backups
        (D1041; --no-mirror leaves it out).

The installation's own side runs in its api container (python -m eax.testing.site_mirror): the certificate the
simulator uses, the address the containers reach this computer at, and the pairings it makes and removes.
"""

from __future__ import annotations

import argparse
import contextlib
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
    """The SHA-256 of some bytes, as hex: how a batch is checked on both sides."""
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
        if it["file"].endswith("users.json"):   # DR: the people and their roles, never a password
            try:
                people = json.loads(got).get("users") or []
            except ValueError:
                people = None
                bad.append(f"{it['file']}: not JSON")
            if people is not None and any(k for u in people for k in u if "password" in k.lower() or "credential" in k.lower()
                                          or "secret" in k.lower()):
                bad.append(f"{it['file']}: holds a password or secret")
        if it["file"].endswith(".zip"):
            try:
                zipfile.ZipFile(io.BytesIO(got)).testzip()
            except zipfile.BadZipFile:
                bad.append(f"{it['file']}: not a zip")
        items.append({"kind": it.get("kind"), "id": it.get("id"), "name": it.get("name"), "size": len(got)})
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
    def reset(self, folder: Path, accept: bool = True, refuse: bool = False) -> None:
        """A new pairing with the same simulator: a new key, nothing received yet, its batches kept in folder."""
        with self.lock:
            self.key, self.pairing = new_key()
            self.status, self.accept, self.refuse, self.folder = "key", accept, refuse, folder
            self.last_seq, self.received, self.answers, self.sender = 0, [], [], {}
            self.gap_at = self.damage_at = self.stop_after = 0

    def forget(self) -> None:
        """Forgets every batch received so far, so the next test starts from nothing."""
        with self.lock:
            self.last_seq = 0

    def start(self) -> None:
        """Starts the simulated Site 2 listening on its port, in a thread of its own."""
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
                    if sink.refuse or sink.status in ("refused", "stopped"):   # as a real Site 2 whose admin refused it
                        sink.status = "refused" if sink.refuse else sink.status
                        return self._send(403, {"message": f"The pairing is {sink.status} by this site's Super Admin."})
                    sink.status = "accepted" if sink.accept else "waiting"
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
                        return self._send(200, {"status": "duplicate", "seq": seq, "expect": sink.last_seq + 1,
                                                "message": f"Already had: batch {seq} was taken before."})
                    if seq != sink.last_seq + 1:
                        sink.answers.append((seq, 409, "gap"))
                        return self._send(409, {"status": "gap", "seq": seq, "expect": sink.last_seq + 1,
                                                "message": f"Batch {sink.last_seq + 1} is expected first."})
                    ok, info = check_batch(data)
                    sink.folder.mkdir(parents=True, exist_ok=True)
                    (sink.folder / f"{seq:08d}.zip").write_bytes(data)
                    sink.last_seq = seq
                    sink.received.append({"seq": seq, "ok": ok, "batch": self.headers.get("X-Eax-Batch", ""), **info})
                    sink.answers.append((seq, 200, "received"))
                    if sink.stop_after and len(sink.received) >= sink.stop_after:
                        sink.status = "stopped"
                    return self._send(200, {"status": "received", "seq": seq, "expect": seq + 1, "commit": "by itself"})

        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(self.crt, self.key_file)
        self.server = QuietServer(("0.0.0.0", self.port), H)   # noqa: S104 - the containers reach it through the host
        self.server.socket = ctx.wrap_socket(self.server.socket, server_side=True)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self) -> None:
        """Stops the simulated Site 2 and frees its port."""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None


DROPPED = (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, ssl.SSLEOFError, TimeoutError)


class QuietServer(ThreadingHTTPServer):
    """The simulated Site 2's server, quiet when the other side simply closed its connection (D1391): Site 1 (the API)
    closes a kept-alive connection when a batch is done, and the standard server printed each as "Exception occurred
    during processing of request" with a traceback (45 in the full test of 1 Jan 2027, every check passed). Anything
    else is still printed as before."""

    def handle_error(self, request, client_address) -> None:
        """Nothing printed for a connection the other side closed; the standard traceback for anything else."""
        if isinstance(sys.exc_info()[1], DROPPED):
            return
        super().handle_error(request, client_address)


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
        """Calls the installation as the simulated Site 1 would, with the pairing key; the status and the answer."""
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

    def hello(self, kind: str = "content") -> tuple[int, dict]:
        """Says hello to the installation for a pairing of this kind (content or DR); its answer."""
        body = json.dumps({"sender": {"name": "eax sync simulator", "url": "https://sync-sim.invalid",
                                      "pairing": str(uuid.uuid4()), "purpose": "TEST", "version": "sim"},
                           "kind": kind}).encode()
        return self.call("POST", "/api/v1/sync/hello", body, {"Content-Type": "application/json"})

    def status(self) -> tuple[int, dict]:
        """Asks the installation where the pairing stands; its answer."""
        return self.call("GET", "/api/v1/sync/status")

    def batch(self, seq: int, data: bytes, digest: str | None = None, key: str | None = None,
              batch: str = "") -> tuple[int, dict]:
        """Sends one batch (its number, its bytes and their digest, and its id when given: D1294) to the installation;
        its answer."""
        h = {"Content-Type": "application/zip", "X-Eax-Seq": str(seq), "X-Eax-Sha256": digest if digest is not None else sha(data)}
        if batch:
            h["X-Eax-Batch"] = batch
        return self.call("POST", "/api/v1/sync/batch", data, h, key)


def batch_of(items: list[tuple[dict, bytes]], kind: str = "content", version: str = "0.0.1") -> bytes:
    """A batch in EA Explorer's own form (eax-sync/1) holding these items ({kind, id, name}, bytes), as Site 1 makes it."""
    names = {"model": "items/model-{id}.zip", "project": "items/project-{id}.zip", "organisation": "items/organisation.zip",
             "users": "items/users.json"}
    buf, listed = io.BytesIO(), []
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for item, data in items:
            name = names[item["kind"]].format(id=item["id"])
            z.writestr(name, data)
            listed.append({**{k: item[k] for k in ("kind", "id", "name")}, "file": name, "sha256": sha(data), "size": len(data)})
        z.writestr("batch.json", json.dumps({"format": FORMAT, "version": version, "created": datetime.now().isoformat(),
                                             "site": {"name": "eax sync simulator"}, "seq": 0, "kind": kind,
                                             "by": "sync-sim", "items": listed}))
    return buf.getvalue()


def item_from(batch: bytes, kind: str, ident: str) -> tuple[dict, bytes] | None:
    """One item of a batch Site 1 sent: ({kind, id, name}, its bytes)."""
    z = zipfile.ZipFile(io.BytesIO(batch))
    for it in json.loads(z.read("batch.json")).get("items") or []:
        if it.get("kind") == kind and it.get("id") == ident:
            return {"kind": kind, "id": ident, "name": it.get("name") or ident}, z.read(it["file"])
    return None


def empty_batch(version: str = "0.0.1", note: str = "", batch: str = "") -> bytes:
    """A batch with nothing in it (Site 2 takes it; committing it changes nothing); batch: the id its batch.json says."""
    buf = io.BytesIO()
    head = {"format": FORMAT, "version": version, "created": datetime.now().isoformat(), "site": {"name": "eax sync simulator"},
            "seq": 0, "kind": "content", "by": "sync-sim", "items": [], "note": note}
    if batch:
        head["batch"] = batch
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("batch.json", json.dumps(head))
    return buf.getvalue()


def id_of(batch: bytes) -> str:
    """The id a batch's batch.json says (D1294); '' for none."""
    try:
        return str(json.loads(zipfile.ZipFile(io.BytesIO(batch)).read("batch.json")).get("batch") or "")
    except (KeyError, ValueError, zipfile.BadZipFile):
        return ""


def time_ordered(ident: str) -> bool:
    """Whether an id is a UUID version 7 (its first 48 bits the time it was made: D1294)."""
    try:
        return uuid.UUID(ident).version == 7
    except ValueError:
        return False


# ---------------------------------------------------------------- the installation's own side (its api container)
HELPER = ROOT / "services" / "api" / "eax" / "testing" / "site_mirror.py"


def log_record(line: str) -> bool:
    """A line the api's own logging printed (D1357: "level", "logger", "message"), never the helper's answer: on a fresh
    installation the api had just started, and its "MCP server ready" line was taken for the answer."""
    try:
        d = json.loads(line)
    except ValueError:
        return False
    return isinstance(d, dict) and {"level", "logger", "message"} <= d.keys()


def helper(*args: str) -> dict:
    """eax.testing.site_mirror in the api container: its one line of JSON. This checkout's copy of the file is sent to
    the container on standard input, so a test changed since the image was built still finds every action it uses; the
    installed module when the checkout has no copy (the deploy repository)."""
    import subprocess

    from .core import ROOT as HOME
    from .core import compose_args

    def run(cmd: list[str], stdin: str | None = None) -> tuple[int, str, str]:
        r = subprocess.run(compose_args(cmd), cwd=HOME, input=stdin, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", check=False)
        return r.returncode, r.stdout, r.stderr

    if HELPER.is_file():    # this checkout's copy, so the test and its helper always match (the image's may be older)
        code, out, err = run(["exec", "-T", "-w", "/app", "api", "python", "-", *args], HELPER.read_text(encoding="utf-8"))
    else:
        code, out, err = run(["exec", "-T", "api", "python", "-m", "eax.testing.site_mirror", *args])
    lines = [ln for ln in out.splitlines() if ln.startswith("{") and not log_record(ln)]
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
    """This installation's address, as the simulator reaches it (its hostname and port from the config)."""
    from .core import setting
    port = setting("EAX_HTTPS_PORT", "443") or "443"
    return f"https://localhost{'' if port == '443' else ':' + port}"


# ---------------------------------------------------------------- the automated test
class Report:
    """The site mirror test's checks, in order, each passed or failed with its detail."""
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []

    def check(self, ok: bool, what: str, detail: str = "") -> bool:
        """Records one check and says it on screen; whether it passed."""
        self.rows.append(("pass" if ok else "FAIL", what, detail))
        print(f"  {'pass' if ok else 'FAIL':<5} {what}{': ' + detail if detail and not ok else ''}", flush=True)
        return ok

    @property
    def failed(self) -> int:
        """How many checks failed."""
        return sum(1 for r in self.rows if r[0] == "FAIL")


class Stop(Exception):
    """A step the rest needs failed: the test ends there (its pairings and model removed)."""


def remote_key() -> str:
    """EAX_REMOTE_SECRET_KEY in the config file, which the pairings need to keep their keys (eax/remote_instances.py).
    None: one is made as `eax secrets rotate` makes one (written to the config file, never shown), and the services
    holding it made again. Says what it did, never the value."""
    from .core import setting
    if len(setting("EAX_REMOTE_SECRET_KEY", "")) >= 16:
        return "set"
    from . import secretsrot
    print("  The config file has no EAX_REMOTE_SECRET_KEY (site pairings keep their keys with it): making one, then the api again.")
    services = secretsrot.rotate_one("EAX_REMOTE_SECRET_KEY", {}, "eax test site-mirror")
    for _ in range(36):                        # the api container made again: wait until it answers
        try:
            if helper("host").get("host") is not None:
                break
        except RuntimeError:
            pass
        time.sleep(5)
    return f"made, written to the config file; made again: {', '.join(services) or 'none'}"


def _err(d: dict, status: int | None = None, words: str = "") -> bool:
    """A refusal as expected: an error, with that status and those words."""
    return bool(d.get("error")) and (status is None or d.get("status") == status) and words.lower() in str(d.get("error")).lower()


def _wait(what, seconds: int = 150) -> bool:
    """True as soon as what() is; checked every 5 seconds (the minute job of the installation does some steps)."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if what():
            return True
        time.sleep(5)
    return bool(what())


def run_test(port: int) -> int:
    """Every path of the site pairing, both ways, against this installation (owner, 29 Nov 2026, 15:33: "can you ensure
    its exhaustive and part of full test"). Each section runs on its own: one failing does not stop the others."""
    began = datetime.now()
    folder = ROOT / "work" / "tests" / f"site-mirror-{began:%Y%m%d-%H%M%S}"
    folder.mkdir(parents=True, exist_ok=True)
    r = Report()
    st = f"{began:%H%M%S}"
    n = {k: f"sync-sim {k} {st}" for k in ("out", "refused", "waiting", "trust", "inputs", "org", "site", "dr",
                                         "in", "in-refused", "in-auto", "in-site", "in-dr", "in-partial", "in-partial-auto")}
    model_name, project_name = f"Site mirror test {began:%Y-%m-%d %H%M%S}", f"Site mirror test project {st}"
    person_name = f"sync-sim-dr-{st}"
    print("eax test site-mirror: every path of the site pairing, both ways, with a model and a project of the test's own.")
    crt, key, pin = certificate()
    r.check(True, "EAX_REMOTE_SECRET_KEY in the config file", remote_key())
    reach = helper("host")
    r.check(bool(reach.get("host")), "the containers reach this computer", json.dumps(reach))
    url = f"https://{reach.get('host')}:{port}"
    sink = Sink(port, crt, key, folder / "out")
    made: dict = {}
    proj: dict = {}
    real: dict = {}                              # the real batches (and the organisation) Part 1 sent, sent back in Part 2

    def gone(name: str) -> bool:
        return helper("exists", name).get("exists") is False

    def section(title: str, steps) -> None:
        print(title)
        try:
            steps()
        except Stop as exc:
            r.check(False, f"{title}: ran to its end", f"stopped: {exc}")
        except Exception as exc:  # noqa: BLE001 - reported; the next section runs
            r.check(False, f"{title}: ran to its end", f"{type(exc).__name__}: {exc}")

    def scope(models=None, projects=None, org=False) -> dict:
        return {"all": False, "models": models or [], "projects": projects or [], "organisation": org}

    # ------------------------------------------------------------ Part 1: this site sends, the simulator is Site 2
    def content_out() -> None:
        m, pj = made["model"], proj.get("project")
        p = helper("pair", n["out"], url, sink.key, pin, json.dumps({"kind": "content", "scope": scope([m], [pj] if pj else [])}))
        if not r.check(p.get("status") == "accepted", "paired (the simulator accepted)", json.dumps(p)[:300]):
            raise Stop("not paired")
        r.check(bool(sink.sender.get("name")) and bool(sink.sender.get("version")), "the hello said who is sending", json.dumps(sink.sender))
        out = helper("send", n["out"])
        first = sink.received[0] if sink.received else {}
        got = {(i.get("kind"), i.get("id")) for i in first.get("items") or []}
        r.check(bool(first.get("ok")) and ("model", m) in got, "a batch with the test model, every item's SHA-256 right", json.dumps(out)[:300])
        first_id = first.get("batch") or ""
        r.check(time_ordered(first_id) and id_of((sink.folder / "00000001.zip").read_bytes()) == first_id,
                "the batch has an id of its own, time ordered (UUID v7), the same in its header and its batch.json",
                f"header {first_id!r}")
        if pj:
            r.check(("project", pj) in got, "the test project in the same batch", json.dumps(sorted(got))[:300])
        real[1] = folder / "real-1.zip"
        real[1].write_bytes((sink.folder / "00000001.zip").read_bytes())
        sink.forget()                            # the simulator lost what it had: it asks for batch 1 again
        out = helper("send", n["out"])
        out2 = helper("resend", n["out"])
        seqs = [b["seq"] for b in sink.received]
        r.check(seqs[-2:] == [1, 2] and any(a[2] == "gap" for a in sink.answers), "a gap: sent again from the batch expected, in order",
                f"received {seqs}, answers {sink.answers[-4:]}, {out} {out2}")
        again = [b for b in sink.received if b["seq"] == 1]
        r.check(len(again) >= 2 and again[-1].get("batch") == first_id, "batch 1 sent again keeps its id (the same batch)",
                json.dumps([b.get("batch") for b in again]))
        sink.damage_at = sink.last_seq + 1
        helper("send", n["out"])
        before = len(sink.received)
        helper("resend", n["out"])
        r.check(len(sink.received) == before + 1, "a damaged batch is sent again", f"answers {sink.answers[-3:]}")
        sink.stop()
        out = helper("send", n["out"])
        r.check(len(sink.received) == before + 1 and "did not answer" in json.dumps(out), "Site 2 down: the batch waits", json.dumps(out)[:300])
        sink.start()
        helper("resend", n["out"])
        r.check(len(sink.received) == before + 2, "Site 2 back: the waiting batch goes", f"received {[b['seq'] for b in sink.received]}")
        seqs = [b["seq"] for b in sink.received]
        r.check(seqs == sorted(seqs) and len(set(seqs[2:])) == len(seqs[2:]), "every batch taken once, in order", f"{seqs}")
        last = {b["seq"]: b.get("batch") or "" for b in sink.received}
        ids = [last[k] for k in sorted(last)]
        r.check(all(time_ordered(i) for i in ids) and ids == sorted(ids) and len(set(ids)) == len(ids),
                "each batch its own id, and the ids sort as the numbers do (time ordered)", json.dumps(ids)[:300])
        # Site 2 already has them all: sent again (as after a restore there), each is answered "duplicate" and this site moves
        # on, never sending them for ever (D1294)
        before_answers, before = len(sink.answers), len(sink.received)
        rw = helper("rewind", n["out"], "1")
        helper("resend", n["out"])
        # the minute job may send them at the same moment, so a batch can go twice: that is allowed, as long as Site 2
        # takes none of them (owner, 29 Dec 2026, 07:49: "Its ok for a site to send duplicates, as long as receiver doesnt
        # pick them"; D1345). Waited for until none is queued (at most 90 seconds), then each counted by its number
        waited = time.time() + 90
        while time.time() < waited and any(b.get("direction") == "out" and b.get("status") == "queued"
                                           for b in helper("batches", n["out"]).get("batches", [])):
            time.sleep(3)
            helper("resend", n["out"])
        dup = [a for a in sink.answers[before_answers:] if a[2] == "duplicate"]
        queued = rw.get("queued again") or 0
        r.check(queued >= 1 and len({a[0] for a in dup}) == queued and len(dup) == len(sink.answers[before_answers:])
                and len(sink.received) == before,
                "sent again to a Site 2 that has them: each answered duplicate (some perhaps twice), none taken",
                json.dumps({"rewind": rw, "answers": sink.answers[before_answers:][:8]})[:300])
        after = len(sink.answers)
        helper("resend", n["out"])
        sent = [b for b in helper("batches", n["out"]).get("batches", []) if b.get("direction") == "out"]
        r.check(len(sink.answers) == after and all(b["status"] == "sent" for b in sent)
                and all((b.get("reply") or {}).get("status") == "duplicate" for b in sent),
                "a duplicate answer counts as sent: this site moves on and does not send them again",
                json.dumps([(b["seq"], b["status"], (b.get("reply") or {}).get("status")) for b in sent])[:300])
        ch = helper("change-model", m)
        r.check(ch.get("entities") == made["entities"] + 1, "the test model changed (one capability more, committed)", json.dumps(ch))
        before = len(sink.received)
        out = helper("send-changed", n["out"])
        new = sink.received[before:]
        kinds = [(i.get("kind"), i.get("id")) for b in new for i in b.get("items") or []]
        r.check(len(new) == 1 and kinds == [("model", m)], "an incremental sync sends only what changed (the model, not the project)",
                json.dumps({"kinds": kinds, "out": out})[:300])
        if new:
            real[2] = folder / "real-2.zip"
            real[2].write_bytes((sink.folder / f"{new[0]['seq']:08d}.zip").read_bytes())
        out = helper("send-changed", n["out"])
        r.check((out.get("queued") or {}).get("items") == 0 and len(sink.received) == before + 1,
                "nothing changed since: nothing sent", json.dumps(out)[:300])
        c = helper("check", n["out"])
        r.check(c.get("pairing", {}).get("status") == "accepted", "the pairing's state asked of Site 2", json.dumps(c.get("pairing", {}))[:300])
        sink.status = "stopped"
        helper("send", n["out"])
        c = helper("check", n["out"])
        r.check(c.get("pairing", {}).get("status") == "stopped", "Site 2 stopped the pairing: this site stops sending",
                json.dumps(c.get("pairing", {}))[:300])
        res = helper("resume-out", n["out"])
        r.check(res.get("status") == "waiting", "resumed here: waiting for Site 2 again", json.dumps(res)[:300])
        sink.status = "accepted"
        c = helper("check", n["out"])
        r.check(c.get("pairing", {}).get("status") == "accepted", "Site 2 accepts again: accepted here", json.dumps(c.get("pairing", {}))[:300])
        before = len(sink.received)
        helper("send", n["out"])
        r.check(len(sink.received) > before, "sending again after the resume", f"received {[b['seq'] for b in sink.received]}")
        s = helper("stop-out", n["out"])
        r.check(s.get("status") == "stopped", "stopped on this (sending) site", json.dumps(s)[:300])
        r.check(_err(helper("send", n["out"]), 409, "stopped"), "a stopped pairing does not send", "")
        helper("remove", n["out"])
        r.check(gone(n["out"]), "the pairing removed (its queue with it)", "")

    def refused_out() -> None:
        sink.reset(folder / "refused", refuse=True)
        p = helper("pair", n["refused"], url, sink.key, pin, json.dumps({"scope": scope([made["model"]])}))
        r.check(_err(p, 403), "Site 2 refuses at once: the pairing is not made", json.dumps(p)[:300])
        r.check(gone(n["refused"]), "nothing left of the refused pairing", "")
        sink.reset(folder / "refused", accept=False)
        p = helper("pair", n["refused"], url, sink.key, pin, json.dumps({"scope": scope([made["model"]])}))
        r.check(p.get("status") == "waiting", "paired, waiting for Site 2", json.dumps(p)[:300])
        sink.status = "refused"
        c = helper("check", n["refused"])
        r.check(c.get("pairing", {}).get("status") == "refused", "Site 2's admin refuses later: refused here", json.dumps(c.get("pairing", {}))[:300])
        r.check(_err(helper("send", n["refused"]), 409), "a refused pairing does not send", "")
        helper("remove", n["refused"])

    def waiting_out() -> None:
        sink.reset(folder / "waiting", accept=False)
        p = helper("pair", n["waiting"], url, sink.key, pin,
                   json.dumps({"scope": scope([made["model"]]), "send_mode": "auto", "every_minutes": 5}))
        r.check(p.get("status") == "waiting", "Site 2 has not accepted yet: waiting", json.dumps(p)[:300])
        r.check(_err(helper("send", n["waiting"]), 409, "accept"), "nothing is sent before Site 2 accepts", "")
        sink.status = "accepted"
        c = helper("check", n["waiting"])
        r.check(c.get("pairing", {}).get("status") == "accepted", "Site 2 accepted: accepted here", json.dumps(c.get("pairing", {}))[:300])
        r.check(_wait(lambda: len(sink.received) >= 1), "sending by itself: the minute job sends without Sync now",
                f"received {[b['seq'] for b in sink.received]} within 150 seconds")
        helper("remove", n["waiting"])

    def trust_out() -> None:
        sink.reset(folder / "trust")
        p = helper("pair", n["trust"], url, sink.key, "0" * 64, json.dumps({"scope": scope([made["model"]])}))
        r.check(_err(p, 502, "certificate"), "a certificate other than the one trusted: refused", json.dumps(p)[:300])
        r.check(gone(n["trust"]) and not sink.received, "nothing paired or sent to it", "")

    def inputs_out() -> None:
        sink.reset(folder / "inputs")
        one = json.dumps({"scope": scope([made["model"]])})
        r.check(_err(helper("pair", n["inputs"], url.replace("https://", "http://"), sink.key, pin, one)),
                "an http:// address: refused (HTTPS only)", "")
        r.check(_err(helper("pair", n["inputs"], url, "not-a-key", pin, one), None, "pairing key"), "not a pairing key: refused", "")
        r.check(_err(helper("pair", n["inputs"], url, sink.key, pin, json.dumps({"scope": scope()})), None, "choose"),
                "nothing chosen to send: refused", "")
        r.check(gone(n["inputs"]), "none of them made a pairing", "")

    def org_out() -> None:
        sink.reset(folder / "org")
        p = helper("pair", n["org"], url, sink.key, pin, json.dumps({"scope": scope(org=True)}))
        r.check(p.get("status") == "accepted", "paired for the organisation's content", json.dumps(p)[:300])
        helper("send", n["org"])
        got = [i.get("kind") for b in sink.received for i in b.get("items") or []]
        r.check(bool(sink.received) and all(b["ok"] for b in sink.received) and "organisation" in got,
                "the organisation's content sent, every SHA-256 right", json.dumps(got)[:300])
        helper("remove", n["org"])

    def site_out() -> None:
        """Content sync of the entire site (not chosen models): every model, every project and the organisation."""
        sink.reset(folder / "site")
        p = helper("pair", n["site"], url, sink.key, pin, json.dumps({"kind": "content", "scope": {"all": True}}))
        r.check(p.get("status") == "accepted", "paired for content, the entire site", json.dumps(p)[:300])
        helper("send", n["site"])
        for _ in range(10):
            if not helper("resend", n["site"]).get("sent"):
                break
        items = {(i.get("kind"), i.get("id")) for b in sink.received for i in b.get("items") or []}
        kinds = {k for k, _i in items}
        r.check(bool(sink.received) and all(b["ok"] for b in sink.received), "every batch of the entire site whole",
                f"{len(sink.received)} batches, {len(items)} items")
        r.check(("model", made["model"]) in items and (not proj.get("project") or ("project", proj["project"]) in items)
                and "organisation" in kinds, "the entire site: every model (the test's among them), every project, the organisation",
                json.dumps(sorted(kinds)))
        r.check("users" not in kinds, "content sync never sends the people (DR only)", json.dumps(sorted(kinds)))
        for b in sink.received:                  # the organisation's content as this site has it, sent back in Part 2
            got = item_from((sink.folder / f"{b['seq']:08d}.zip").read_bytes(), "organisation", "organisation")
            if got:
                real["org"] = folder / "real-org.json"
                real["org"].write_text(json.dumps({"item": got[0]}), encoding="utf-8")
                (folder / "real-org.zip").write_bytes(got[1])
        helper("remove", n["site"])

    def dr_out() -> None:
        sink.reset(folder / "dr")
        p = helper("pair", n["dr"], url, sink.key, pin, json.dumps({"kind": "dr"}))
        r.check(p.get("status") == "accepted" and p.get("send_mode") == "auto", "paired for DR (the entire site, sent by itself)",
                json.dumps(p)[:300])
        helper("send", n["dr"])
        for _ in range(10):                      # the entire site may take more than one batch
            if not helper("resend", n["dr"]).get("sent"):
                break
        items = [i for b in sink.received for i in b.get("items") or []]
        kinds = [i.get("kind") for i in items]
        r.check(bool(sink.received) and all(b["ok"] for b in sink.received), "every DR batch whole (and no password among the people)",
                "; ".join(x for b in sink.received for x in b.get("bad") or [])[:300] or f"{len(sink.received)} batches")
        r.check("users" in kinds and "organisation" in kinds and ("model", made["model"]) in {(i.get("kind"), i.get("id")) for i in items},
                "DR sends the models, the organisation and the people with their roles", json.dumps(sorted(set(kinds))))
        r.check(helper("dr-copy").get("dr_copy") is None, "sending DR does not make this site read only", "")
        helper("remove", n["dr"])

    # ------------------------------------------------------------ Part 2: the simulator sends, this site is Site 2
    def content_in() -> None:
        k = helper("make-key", n["in"])
        src = Source(site_url(), k.get("key", ""))
        code, ans = src.hello()
        r.check(code == 200 and ans.get("status") == "waiting", "the hello: waiting for this site's Super Admin", f"{code} {ans}")
        code, ans = src.status()
        r.check(code == 200 and ans.get("status") == "waiting", "the status while waiting", f"{code} {ans}")
        code, ans = src.batch(1, empty_batch())
        r.check(code == 403, "a batch before it is accepted is refused", f"{code} {ans}")
        helper("accept", n["in"])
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
        if not real.get(1):
            raise Stop("Part 1 sent no real batch to send back")
        code, ans = src.batch(2, real[1].read_bytes())
        r.check(code == 200 and ans.get("status") == "received", "a real batch (the test model and project, as Part 1 sent them) received",
                f"{code} {ans}")
        b = helper("batches", n["in"])
        taken = [x for x in b.get("batches", []) if x["status"] != "duplicate"]
        r.check(all(x["status"] == "waiting" for x in taken) and len(taken) >= 2,
                "they wait for this site's admin (commit by hand)", json.dumps(b)[:300])
        dups = [x for x in b.get("batches", []) if x["status"] == "duplicate"]
        r.check(len(dups) == 1 and dups[0]["seq"] == 1 and not dups[0].get("file"),
                "batch 1 sent again: recorded as a duplicate, without its file", json.dumps(dups)[:300])
        g = helper("drop-model", made["model"])
        r.check(g.get("deleted") is True, "the test model deleted here, so the commit must make it again", json.dumps(g))
        r.check(_err(helper("commit-seq", n["in"], "2"), 409, "earlier"), "batch 2 before batch 1: refused (in order only)", "")
        d = helper("discard-seq", n["in"], "1")
        r.check(not d.get("error"), "batch 1 discarded (not taken)", json.dumps(d)[:300])
        c = helper("commit-seq", n["in"], "2")
        r.check(c.get("status") == "committed" and not c.get("failed"), "batch 2 committed, every item", json.dumps(c)[:400])
        if proj.get("project"):
            r.check(any(proj["name"] in x or proj["project"] in x for x in c.get("done") or []), "the project put back over itself",
                    json.dumps(c.get("done"))[:300])
        back = helper("model", made["model"])
        r.check(back.get("is_deleted") is False and back.get("entities") == made["entities"]
                and back.get("relationships") == made["relationships"],
                "the model is back from the batch: the same id, entities and relationships", json.dumps(back))
        if real.get(2):
            code, ans = src.batch(3, real[2].read_bytes())
            c = helper("commit-seq", n["in"], "3")
            now = helper("model", made["model"])
            r.check(code == 200 and c.get("status") == "committed" and now.get("entities") == made["entities"] + 1,
                    "the change sent later goes over the model already here", json.dumps({"answer": ans, "model": now})[:300])
        duplicates_in(src, 3 if real.get(2) else 2)
        at_once_in(src, 3 if real.get(2) else 2)
        helper("stop", n["in"])
        code, ans = src.batch(4, empty_batch())
        r.check(code == 403, "stopped on this site: refused", f"{code} {ans}")
        code, ans = src.status()
        r.check(code == 403, "stopped: the status refuses too", f"{code} {ans}")
        helper("remove", n["in"])
        code, ans = src.status()
        r.check(code == 401 and gone(n["in"]), "removed: the key is no longer known", f"{code} {ans}")

    def duplicates_in(src: Source, last: int) -> None:
        """The same batch sent twice, and three times (D1294; owner, 27 Dec 2026, 07:39: "A duplicate batch should be
        rejected by saying already in queue or something but still placed in the DB table as received with duplicate"):
        found by its id, by its SHA-256, and after Clear by its number; never committed again; an id the batch does not
        carry refused."""
        data = real[1].read_bytes()
        bid = id_of(data)
        r.check(time_ordered(bid), "the real batch carries its id (time ordered)", bid)
        model_before = helper("model", made["model"])
        code, ans = src.batch(2, data, batch=bid)
        r.check(code == 200 and ans.get("status") == "duplicate" and "Already in the queue" in (ans.get("message") or "")
                and (ans.get("already") or {}).get("by") == "id",
                "the same batch again: answered duplicate, already in the queue, found by its id", f"{code} {ans}")
        code, ans = src.batch(2, data, batch=bid)
        b = helper("batches", n["in"]).get("batches", [])
        twice = [x for x in b if x["status"] == "duplicate" and x["seq"] == 2]
        r.check(code == 200 and ans.get("status") == "duplicate" and len(twice) == 1 and twice[0].get("attempts") == 2
                and str(twice[0].get("batch_id")) == bid,
                "and a third time: still one duplicate row for it, counted twice, with its id",
                json.dumps({"answer": ans, "rows": twice})[:300])
        code, ans = src.batch(2, data)
        r.check(code == 200 and ans.get("status") == "duplicate" and (ans.get("already") or {}).get("by") == "SHA-256",
                "sent with no id: found by its SHA-256", f"{code} {ans}")
        code, ans = src.batch(last + 1, empty_batch(note="the same id, other content"), batch=bid)
        r.check(code == 200 and ans.get("status") == "duplicate", "another batch with that id: a duplicate too, not taken",
                f"{code} {ans}")
        code, ans = src.batch(last + 1, empty_batch(batch=str(uuid.uuid4())), batch=str(uuid.uuid4()))
        r.check(code == 400 and ans.get("status") == "refused", "an id the batch does not carry: refused", f"{code} {ans}")
        now = helper("model", made["model"])
        held = [x for x in helper("batches", n["in"]).get("batches", []) if x["status"] != "duplicate"]
        r.check(now.get("entities") == model_before.get("entities") and not any(x["status"] in ("waiting", "received") for x in held),
                "nothing committed twice: the model as it was, nothing new waiting", json.dumps({"model": now, "rows": held})[:300])
        cl = helper("clear", n["in"])
        left = helper("batches", n["in"]).get("batches", [])
        r.check((cl.get("cleared") or 0) >= 3 and not any(x["status"] in ("committed", "discarded", "duplicate") for x in left),
                "Clear: the batches done with gone (committed, discarded, duplicates)", json.dumps(cl)[:300])
        code, ans = src.batch(2, data, batch=bid)
        r.check(code == 200 and ans.get("status") == "duplicate" and (ans.get("already") or {}).get("by") == "number"
                and "taken before" in (ans.get("message") or ""),
                "after Clear the same batch is still refused, by its number", f"{code} {ans}")
        r.check(helper("model", made["model"]).get("entities") == model_before.get("entities"),
                "and the model is still as it was", "")

    def at_once_in(src: Source, last: int) -> None:
        """The same new batch sent twice at the same moment, as two senders on Site 1 can (D1345; owner, 29 Dec 2026,
        07:49: "Its ok for a site to send duplicates, as long as receiver doesnt pick them. I will call this a valid test
        and want it to be explictly tested"): one is taken, the other answered duplicate, one row kept for it."""
        data, seq = empty_batch(note=f"sent twice at once {uuid.uuid4().hex[:8]}"), last + 1
        answers: list = [None, None]
        go = threading.Event()

        def send(i: int) -> None:
            go.wait(10)
            answers[i] = src.batch(seq, data)
        threads = [threading.Thread(target=send, args=(i,)) for i in (0, 1)]
        for t in threads:
            t.start()
        go.set()
        for t in threads:
            t.join(120)
        said = sorted(str((a or (0, {}))[1].get("status")) for a in answers)
        rows = [x for x in helper("batches", n["in"]).get("batches", []) if x["seq"] == seq]
        taken = [x for x in rows if x["status"] != "duplicate"]
        r.check(all(a and a[0] == 200 for a in answers) and said == ["duplicate", "received"] and len(taken) == 1,
                "the same batch twice at the same moment: one taken, the other answered duplicate, never taken twice",
                json.dumps({"answers": answers, "rows": rows}, default=str)[:400])

    def refused_in() -> None:
        k = helper("make-key", n["in-refused"])
        src = Source(site_url(), k.get("key", ""))
        src.hello()
        helper("refuse", n["in-refused"])
        code, ans = src.status()
        r.check(code == 403 and "refused" in json.dumps(ans).lower(), "refused here: the status says so", f"{code} {ans}")
        code, ans = src.batch(1, empty_batch())
        r.check(code == 403, "refused here: a batch is refused", f"{code} {ans}")
        helper("remove", n["in-refused"])

    def auto_in() -> None:
        k = helper("make-key", n["in-auto"])
        src = Source(site_url(), k.get("key", ""))
        src.hello()
        helper("accept", n["in-auto"], "auto")
        code, ans = src.batch(1, real[1].read_bytes() if real.get(1) else empty_batch())
        r.check(code == 200 and ans.get("commit") == "by itself", "commit by itself: the batch says so", f"{code} {ans}")
        ok = _wait(lambda: any(x["status"] == "committed" for x in helper("batches", n["in-auto"]).get("batches", [])))
        r.check(ok, "committed by itself within 150 seconds (the minute job)", json.dumps(helper("batches", n["in-auto"]))[:300])
        helper("remove", n["in-auto"])

    def partial_in() -> None:
        """A batch with an item that cannot be taken (D1147): failed, not committed; the later batch waits behind it;
        Site 1 is told when it is discarded; and by itself the minute job tries a failed batch again."""
        broken = ({"kind": "model", "id": str(uuid.uuid4()), "name": "sync-sim broken model"}, b"not a model file")
        good = item_from(real[1].read_bytes(), "model", made["model"]) if real.get(1) and made.get("model") else None
        k = helper("make-key", n["in-partial"])
        src = Source(site_url(), k.get("key", ""))
        src.hello()
        helper("accept", n["in-partial"])
        src.batch(1, batch_of([x for x in (good, broken) if x]))
        src.batch(2, batch_of([good]) if good else empty_batch())
        c = helper("commit-seq", n["in-partial"], "1")
        r.check(c.get("status") == "failed" and len(c.get("failed") or []) == 1 and len(c.get("done") or []) == (1 if good else 0),
                "an item that cannot be taken: the batch is failed, not committed (the others still went in)", json.dumps(c)[:400])
        r.check(_err(helper("commit-seq", n["in-partial"], "2"), 409, "or it failed"),
                "the later batch waits behind the failed one (older content never goes over newer)", "")
        again = helper("commit-seq", n["in-partial"], "1")
        r.check(again.get("status") == "failed", "Try again: still failed while the item cannot be taken", json.dumps(again)[:300])
        d = helper("discard-seq", n["in-partial"], "1")
        c = helper("commit-seq", n["in-partial"], "2")
        r.check(d.get("status") == "discarded" and c.get("status") == "committed",
                "discarded by the admin: the later batch then goes in", json.dumps({"discard": d, "commit": c})[:300])
        code, st = src.status()
        told = {b.get("seq"): b.get("status") for b in st.get("batches") or []}
        r.check(code == 200 and told.get(1) == "discarded" and told.get(2) == "committed",
                "Site 1 is told: 1 discarded (its items go again), 2 committed", f"{code} {told}")
        helper("remove", n["in-partial"])
        k = helper("make-key", n["in-partial-auto"])
        src = Source(site_url(), k.get("key", ""))
        src.hello()
        helper("accept", n["in-partial-auto"], "auto")
        src.batch(1, batch_of([broken]))
        src.batch(2, empty_batch())

        def tries() -> dict:
            return {b["seq"]: b for b in helper("batches", n["in-partial-auto"]).get("batches", [])}
        ok = _wait(lambda: int(tries().get(1, {}).get("attempts") or 0) >= 2, 200)
        now = tries()
        r.check(ok and now.get(1, {}).get("status") == "failed" and now.get(2, {}).get("status") == "received",
                "by itself: the failed batch is tried again by the minute job, the next one waits",
                json.dumps({s: (b.get("status"), b.get("attempts")) for s, b in now.items()}))
        helper("remove", n["in-partial-auto"])

    def site_in() -> None:
        """Content of every kind an entire-site sync holds (a model, a project, the organisation), received and
        committed: this site's own, as Part 1 sent them minutes before, so nothing here changes."""
        k = helper("make-key", n["in-site"])
        src = Source(site_url(), k.get("key", ""))
        src.hello()
        helper("accept", n["in-site"])
        items = [x for x in (item_from(real[1].read_bytes(), "model", made["model"]) if real.get(1) else None,
                             item_from(real[1].read_bytes(), "project", proj["project"]) if real.get(1) and proj.get("project") else None)
                 if x]
        if real.get("org"):
            items.append((json.loads(real["org"].read_text(encoding="utf-8"))["item"], (folder / "real-org.zip").read_bytes()))
        if len(items) < 2:
            raise Stop("Part 1 sent too little to send back")
        code, ans = src.batch(1, batch_of(items))
        r.check(code == 200 and ans.get("status") == "received", "a batch with a model, a project and the organisation received",
                f"{code} {ans}")
        c = helper("commit-seq", n["in-site"], "1")
        r.check(c.get("status") == "committed" and not c.get("failed") and len(c.get("done") or []) == len(items),
                f"all {len(items)} kinds committed over what is here", json.dumps(c)[:400])
        m = helper("model", made["model"])
        r.check(m.get("is_deleted") is False and m.get("entities") == made["entities"], "the model as the batch had it", json.dumps(m))
        helper("remove", n["in-site"])

    def dr_in() -> None:
        """DR received and committed for real, safely: the batch holds the test model and the people exactly as this
        site has them (taken seconds before) plus one test person, so nobody here is disabled or changed."""
        k = helper("make-key", n["in-dr"])
        src = Source(site_url(), k.get("key", ""))
        code, ans = src.hello("dr")
        r.check(code == 200 and ans.get("status") == "waiting", "a DR pairing introduced: waiting", f"{code} {ans}")
        r.check(helper("dr-copy").get("dr_copy") is None, "waiting is not read only", "")
        helper("accept", n["in-dr"])
        d = helper("dr-copy")
        r.check(bool(d.get("dr_copy")) and bool(d.get("refused")), "accepted: this site is a DR copy, a change is refused (read only)",
                json.dumps(d)[:300])
        people = helper("users-out").get("users") or []
        role = next((x for u in people for x in u.get("roles") or []), "")
        person = {"username": person_name, "email": "", "firstName": "Sync", "lastName": "Simulator", "enabled": True,
                  "roles": [role] if role else []}
        model = item_from(real[1].read_bytes(), "model", made["model"]) if real.get(1) else None
        if not model:
            raise Stop("Part 1 sent no model to send back")
        users = ({"kind": "users", "id": "users", "name": "Users and their roles"},
                 json.dumps({"users": people + [person]}).encode())
        code, ans = src.batch(1, batch_of([model, users], kind="dr"))
        r.check(code == 200 and ans.get("commit") == "by itself", "a DR batch (the model, the people) received; it commits by itself",
                f"{code} {ans}")
        done = lambda: next((x for x in helper("batches", n["in-dr"]).get("batches", []) if x["status"] in ("committed", "failed")), None)
        r.check(_wait(lambda: done() is not None), "committed by itself within 150 seconds (the minute job)", "")
        b = done() or {}
        notes = json.dumps(b.get("notes") or [])
        r.check(b.get("status") == "committed" and "NOT DONE" not in notes, "the DR batch committed, every item", notes[:400])
        r.check(" 0 no longer on the sending site disabled" in notes or "0 no longer" in notes, "nobody here was disabled", notes[:300])
        who = helper("person", person_name)
        r.check(who.get("exists") is True and who.get("enabled") is True and set(person["roles"]) <= set(who.get("roles") or []),
                "the person from Site 1 made here with their role (no password)", json.dumps(who))
        m = helper("model", made["model"])
        r.check(m.get("is_deleted") is False and m.get("entities") == made["entities"], "the model put back from the DR batch",
                json.dumps(m))
        s = helper("stop", n["in-dr"])                # take over (fail over)
        d = helper("dr-copy")
        r.check(s.get("status") == "stopped" and d.get("dr_copy") is None and not d.get("refused"),
                "taken over: read only lifted, changes allowed", json.dumps({"pairing": s.get("status"), **d})[:300])
        helper("remove", n["in-dr"])
        g = helper("drop-person", person_name)
        r.check(g.get("deleted") is True, "the test person deleted from Keycloak", json.dumps(g))

    try:
        made = helper("make-model", model_name)
        if not r.check(bool(made.get("model")) and made.get("entities") == 5 and made.get("relationships") == 2,
                       f"a model of the test's own made and committed: {model_name}", json.dumps(made)[:300]):
            raise Stop("no test model")
        proj = helper("make-project", project_name, made["model"])
        if not r.check(bool(proj.get("project")), f"a project of the test's own on it: {project_name}", json.dumps(proj)[:300]):
            proj = {}
        sink.start()
        print(f"Part 1: this site sends to the simulator at {url}")
        section("  content: send, gap, damaged, down and back, incremental, stopped, resumed", content_out)
        section("  refused by Site 2", refused_out)
        section("  waiting for Site 2, then sending by itself", waiting_out)
        section("  a certificate not trusted", trust_out)
        section("  what pairing refuses", inputs_out)
        section("  the organisation's content (chosen)", org_out)
        section("  content, the entire site", site_out)
        section("  DR: the entire site and its people", dr_out)
        print("Part 2: the simulator sends to this site")
        section("  content: waiting, accepted, every answer, committed in order, the model back", content_in)
        section("  refused here", refused_in)
        section("  committed by itself", auto_in)
        section("  an item that cannot be taken: failed, the later batch waits, tried again, discarded", partial_in)
        section("  content of every kind an entire-site sync holds", site_in)
        section("  DR: read only while accepted, committed by itself (the model, the people), taken over", dr_in)
    except Stop as exc:
        r.check(False, "the test ran to its end", f"stopped: {exc}")
    except Exception as exc:  # noqa: BLE001 - reported, everything the test made cleaned up
        r.check(False, "the test ran to its end", f"{type(exc).__name__}: {exc}")
    finally:
        sink.stop()
        for name in n.values():                  # whatever is left of the test's pairings
            with contextlib.suppress(Exception):  # noqa: BLE001
                helper("remove", name)
        with contextlib.suppress(Exception):  # noqa: BLE001
            helper("drop-person", person_name)
        if proj.get("project"):
            try:
                g = helper("drop-project", proj["project"])
                r.check(g.get("deleted") is True or "already" in g.get("why", ""), "the test project deleted at the end", json.dumps(g)[:300])
            except Exception as exc:  # noqa: BLE001
                r.check(False, "the test project deleted at the end", f"{exc}: delete '{project_name}' on its About tab")
        if made.get("model"):
            try:
                g = helper("drop-model", made["model"])
                r.check(g.get("deleted") is True or "already" in g.get("why", ""), "the test model deleted at the end", json.dumps(g))
            except Exception as exc:  # noqa: BLE001
                r.check(False, "the test model deleted at the end", f"{exc}: delete '{model_name}' on Model Admin")
        try:
            r.check(helper("dr-copy").get("dr_copy") is None, "this site is not left read only", "")
        except Exception as exc:  # noqa: BLE001
            r.check(False, "this site is not left read only", str(exc))
    lines = [f"# eax test site-mirror, {began:%Y-%m-%d %H:%M}", "",
             f"{len(r.rows)} checks, {r.failed} failed. The test's own model ({model_name}) and project were sent, committed back "
             "and deleted; nothing else on this site was sent or changed (taking over a DR pairing starts a database integrity "
             "check, as a real takeover does). The DR batch received here held this site's own people as they were seconds "
             "before, plus a test person (made, checked and deleted), so nobody here was changed or disabled.", "",
             "| Result | Check | Detail |", "|---|---|---|"] + \
            [f"| {a} | {b} | {c.replace('|', '/')[:300]} |" for a, b, c in r.rows]
    (folder / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{'Passed' if not r.failed else 'FAILED'}: {len(r.rows)} checks, {r.failed} failed. The report: {folder / 'report.md'}")
    return 1 if r.failed else 0


# ---------------------------------------------------------------- by hand
def run_sink(a) -> int:
    """sync-sim sink: plays Site 2, receiving and checking what this site sends."""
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
    """sync-sim source: plays Site 1, sending batches to this site with the key it was given."""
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
    """eax sync-sim: the site mirror simulator; its exit code."""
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
