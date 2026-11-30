"""Full site replication: the site pairing tested inside the test runner (owner, 29 Nov 2026, 15:56: "Its ok to DR
incomming site, even if it overrides content this will not run in prod, mark it one of the risky tests ... Make 2
more entries and tabs: Risky test, Full site replication tests").

It runs in the self-test's own runner container (python -m eax.testing run --replication, or a run with --risky), so it
starts from System admin > Self-test as any run, and its results are the run's suite "replication". Like the attack
test it runs only on a laptop or an installation marked as a test one (the operations helper checks): it puts the
entire site back over itself.

The simulator (Sink, Source) plays the other site inside the runner: the installation reaches it at
https://<the runner's container>:8443 on their shared network, and it reaches the installation at https://proxy. The
installation's own side is eax.testing.site_mirror, run here as a command (its own transaction each time).

What it tests, both ways, content sync and DR sync, chosen models and the entire site:
  sending      a model and a project of its own (a gap, a damaged batch, Site 2 down and back, an incremental sync,
               nothing when nothing changed, stopped by Site 2, resumed, stopped here); refused at once and later;
               waiting, then sent by the minute job; a certificate not trusted; what pairing refuses; the
               organisation; content of the entire site (never the people); DR of the entire site (never a password)
  receiving    every answer; committed in order only; discarded; the model made again from the batch, a later change
               over it; stopped; removed; refused; committed by the minute job; then the ENTIRE SITE received as
               content and committed, and the ENTIRE SITE received as DR (with one test person more) and committed by
               itself, read only while it is a DR copy, every model, project and person checked against what was sent,
               then taken over (read only lifted)
Everything it makes is removed at its end (its model, project, person and pairings). The installation's content is put
back over itself from what it sent minutes before: anything changed between the two is overwritten. eaxcli/sync_sim.py
(eax test site-mirror, eax sync-sim) is the same simulator on the machine itself, without the entire-site commits.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import secrets
import socket
import ssl
import subprocess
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

from .. import httpopen

FORMAT = "eax-sync/1"
PORT = int(os.environ.get("EAX_REPLICATION_PORT", "8443"))
SITE = os.environ.get("EAX_TEST_PROXY", "https://proxy")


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
        """Stops the simulated Site 2 and frees its port."""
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
        """Calls the installation as the simulated Site 1 would, with the pairing key; the status and the answer."""
        h = {"Authorization": f"Pairing {key or self.key}", **(headers or {})}
        req = urllib.request.Request(self.url + path, data=body, method=method, headers=h)
        try:
            with httpopen.urlopen(req, timeout=60, context=self.ctx) as r:   # http and https only (B310)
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

    def batch(self, seq: int, data: bytes, digest: str | None = None, key: str | None = None) -> tuple[int, dict]:
        """Sends one batch (its number, its bytes and their digest) to the installation; its answer."""
        return self.call("POST", "/api/v1/sync/batch", data, {"Content-Type": "application/zip", "X-Eax-Seq": str(seq),
                                                              "X-Eax-Sha256": digest if digest is not None else sha(data)}, key)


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


def empty_batch(version: str = "0.0.1", note: str = "") -> bytes:
    """A batch with nothing in it (Site 2 takes it; committing it changes nothing)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("batch.json", json.dumps({"format": FORMAT, "version": version, "created": datetime.now().isoformat(),
                                             "site": {"name": "eax sync simulator"}, "seq": 0, "kind": "content",
                                             "by": "sync-sim", "items": [], "note": note}))
    return buf.getvalue()




# ---------------------------------------------------------------- the installation's own side, in this container
def helper(*args: str, timeout: int = 3600) -> dict:
    """python -m eax.testing.site_mirror <args> here (the runner has the installation's code, database and secrets):
    its one line of JSON."""
    p = subprocess.run([sys.executable, "-m", "eax.testing.site_mirror", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout, check=False)
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    if not lines:
        raise RuntimeError(f"site_mirror {args[0]}: no answer (exit {p.returncode}): {(p.stderr or p.stdout).strip()[-1200:]}")
    return json.loads(lines[-1])


def certificate(folder: Path) -> tuple[Path, Path, str]:
    """A self-signed certificate for the simulator, made in the folder: the certificate, the key and its fingerprint."""
    c = helper("cert")
    folder.mkdir(parents=True, exist_ok=True)
    crt, key = folder / "sim.crt", folder / "sim.key"
    crt.write_text(c["crt"], encoding="utf-8")
    key.write_text(c["key"], encoding="utf-8")
    os.chmod(key, 0o600)
    return crt, key, c["sha256"]


def own_address() -> str:
    """How the installation's containers reach this one: its container name (the operations helper gives it), else
    its host name (Docker's short id, an alias on the shared network)."""
    return os.environ.get("EAX_RUNNER_NAME") or socket.gethostname()


class Stop(Exception):
    """A step the rest of its section needs failed."""


def _err(d: dict, status: int | None = None, words: str = "") -> bool:
    return bool(d.get("error")) and (status is None or d.get("status") == status) and words.lower() in str(d.get("error")).lower()


def _wait(what, seconds: int = 150) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if what():
            return True
        time.sleep(5)
    return bool(what())


def _diff(before: dict, after: dict) -> list[str]:
    """What differs between two censuses (models by id: name, entities, relationships; projects; people)."""
    out = []
    for g, m in (before.get("models") or {}).items():
        a = (after.get("models") or {}).get(g)
        if a != m:
            out.append(f"model {m[0] if m else g}: {m} then {a}")
    for kind in ("projects", "people"):
        b, a = set(before.get(kind) or []), set(after.get(kind) or [])
        if b - a:
            out.append(f"{kind} gone: {', '.join(sorted(b - a))[:200]}")
    return out


def run(record, folder: Path, log=print) -> dict:
    """Every section, each on its own; record(name, outcome, detail, ms) is the run's recorder for the suite
    "replication". Returns the counts."""
    folder.mkdir(parents=True, exist_ok=True)
    counts = {"checks": 0, "failed": 0}
    t0 = [time.time()]

    def check(ok: bool, what: str, detail: str = "") -> bool:
        counts["checks"] += 1
        counts["failed"] += 0 if ok else 1
        record(what, "passed" if ok else "failed", "" if ok and len(detail) > 200 else detail[:1500], int((time.time() - t0[0]) * 1000))
        t0[0] = time.time()
        return ok

    st = datetime.now().strftime("%H%M%S")
    n = {k: f"replication {k} {st}" for k in ("out", "refused", "waiting", "trust", "inputs", "org", "site", "dr",
                                             "in", "in-refused", "in-auto", "in-site", "in-dr")}
    model_name, project_name, person_name = f"Replication test {st}", f"Replication test project {st}", f"sync-sim-dr-{st}"
    crt, key, pin = certificate(folder)
    url = f"https://{own_address()}:{PORT}"
    sink = Sink(PORT, crt, key, folder / "out")
    made: dict = {}
    proj: dict = {}
    real: dict = {}
    batches_of: dict[str, list[Path]] = {}       # the entire site as Part 1 sent it: content and DR
    census: dict = {}

    def gone(name: str) -> bool:
        return helper("exists", name).get("exists") is False

    def kept(name: str) -> list[Path]:
        return [sink.folder / f"{b['seq']:08d}.zip" for b in sink.received]

    def section(title: str, steps) -> None:
        log(f"replication: {title}")
        try:
            steps()
        except Stop as exc:
            check(False, f"{title}: ran to its end", f"stopped: {exc}")
        except Exception as exc:  # noqa: BLE001 - recorded; the next section runs
            check(False, f"{title}: ran to its end", f"{type(exc).__name__}: {exc}")

    def scope(models=None, projects=None, org=False) -> dict:
        return {"all": False, "models": models or [], "projects": projects or [], "organisation": org}

    def send_all(name: str) -> None:
        helper("send", name)
        for _ in range(20):
            if not helper("resend", name).get("sent"):
                break

    # ------------------------------------------------------------ Part 1: this site sends, the simulator is Site 2
    def content_out() -> None:
        m, pj = made["model"], proj.get("project")
        p = helper("pair", n["out"], url, sink.key, pin, json.dumps({"kind": "content", "scope": scope([m], [pj] if pj else [])}))
        if not check(p.get("status") == "accepted", "content, chosen: paired (Site 2 accepted)", json.dumps(p)[:300]):
            raise Stop("not paired")
        check(bool(sink.sender.get("name")) and bool(sink.sender.get("version")), "the hello said who is sending", json.dumps(sink.sender))
        out = helper("send", n["out"])
        first = sink.received[0] if sink.received else {}
        got = {(i.get("kind"), i.get("id")) for i in first.get("items") or []}
        check(bool(first.get("ok")) and ("model", m) in got, "a batch with the chosen model, every SHA-256 right", json.dumps(out)[:300])
        if pj:
            check(("project", pj) in got, "the chosen project in the same batch", json.dumps(sorted(got))[:300])
        real[1] = folder / "real-1.zip"
        real[1].write_bytes((sink.folder / "00000001.zip").read_bytes())
        sink.forget()
        out, out2 = helper("send", n["out"]), helper("resend", n["out"])
        seqs = [b["seq"] for b in sink.received]
        check(seqs[-2:] == [1, 2] and any(a[2] == "gap" for a in sink.answers), "a gap: sent again from the batch expected",
              f"received {seqs}, {out} {out2}"[:300])
        sink.damage_at = sink.last_seq + 1
        helper("send", n["out"])
        before = len(sink.received)
        helper("resend", n["out"])
        check(len(sink.received) == before + 1, "a damaged batch is sent again", f"answers {sink.answers[-3:]}")
        sink.stop()
        out = helper("send", n["out"])
        check(len(sink.received) == before + 1 and "did not answer" in json.dumps(out), "Site 2 down: the batch waits", json.dumps(out)[:300])
        sink.start()
        helper("resend", n["out"])
        check(len(sink.received) == before + 2, "Site 2 back: the waiting batch goes", f"{[b['seq'] for b in sink.received]}")
        seqs = [b["seq"] for b in sink.received]
        check(seqs == sorted(seqs) and len(set(seqs[2:])) == len(seqs[2:]), "every batch taken once, in order", f"{seqs}")
        ch = helper("change-model", m)
        check(ch.get("entities") == made["entities"] + 1, "the model changed (one capability more, committed)", json.dumps(ch))
        before = len(sink.received)
        out = helper("send-changed", n["out"])
        new = sink.received[before:]
        kinds = [(i.get("kind"), i.get("id")) for b in new for i in b.get("items") or []]
        check(len(new) == 1 and kinds == [("model", m)], "an incremental sync sends only what changed", json.dumps(kinds)[:300])
        if new:
            real[2] = folder / "real-2.zip"
            real[2].write_bytes((sink.folder / f"{new[0]['seq']:08d}.zip").read_bytes())
        out = helper("send-changed", n["out"])
        check((out.get("queued") or {}).get("items") == 0 and len(sink.received) == before + 1, "nothing changed: nothing sent",
              json.dumps(out)[:300])
        sink.status = "stopped"
        helper("send", n["out"])
        c = helper("check", n["out"])
        check(c.get("pairing", {}).get("status") == "stopped", "Site 2 stopped the pairing: this site stops sending",
              json.dumps(c.get("pairing", {}))[:300])
        check(helper("resume-out", n["out"]).get("status") == "waiting", "resumed here: waiting for Site 2", "")
        sink.status = "accepted"
        c = helper("check", n["out"])
        check(c.get("pairing", {}).get("status") == "accepted", "Site 2 accepts again", json.dumps(c.get("pairing", {}))[:300])
        before = len(sink.received)
        helper("send", n["out"])
        check(len(sink.received) > before, "sending again after the resume", "")
        check(helper("stop-out", n["out"]).get("status") == "stopped", "stopped on this (sending) site", "")
        check(_err(helper("send", n["out"]), 409, "stopped"), "a stopped pairing does not send", "")
        helper("remove", n["out"])
        check(gone(n["out"]), "the pairing removed", "")

    def refused_out() -> None:
        sink.reset(folder / "refused", refuse=True)
        p = helper("pair", n["refused"], url, sink.key, pin, json.dumps({"scope": scope([made["model"]])}))
        check(_err(p, 403) and gone(n["refused"]), "Site 2 refuses at once: no pairing", json.dumps(p)[:300])
        sink.reset(folder / "refused", accept=False)
        p = helper("pair", n["refused"], url, sink.key, pin, json.dumps({"scope": scope([made["model"]])}))
        sink.status = "refused"
        c = helper("check", n["refused"])
        check(p.get("status") == "waiting" and c.get("pairing", {}).get("status") == "refused", "Site 2 refuses later: refused here",
              json.dumps(c.get("pairing", {}))[:300])
        check(_err(helper("send", n["refused"]), 409), "a refused pairing does not send", "")
        helper("remove", n["refused"])

    def waiting_out() -> None:
        sink.reset(folder / "waiting", accept=False)
        p = helper("pair", n["waiting"], url, sink.key, pin, json.dumps({"scope": scope([made["model"]]), "send_mode": "auto",
                                                                         "every_minutes": 5}))
        check(p.get("status") == "waiting", "Site 2 has not accepted yet: waiting", json.dumps(p)[:300])
        check(_err(helper("send", n["waiting"]), 409, "accept"), "nothing is sent before Site 2 accepts", "")
        sink.status = "accepted"
        c = helper("check", n["waiting"])
        check(c.get("pairing", {}).get("status") == "accepted", "Site 2 accepted: accepted here", "")
        check(_wait(lambda: len(sink.received) >= 1), "sending by itself: the minute job sends without Sync now",
              f"received {[b['seq'] for b in sink.received]} within 150 seconds (the job runner must reach {url})")
        helper("remove", n["waiting"])

    def trust_out() -> None:
        sink.reset(folder / "trust")
        p = helper("pair", n["trust"], url, sink.key, "0" * 64, json.dumps({"scope": scope([made["model"]])}))
        check(_err(p, 502, "certificate") and gone(n["trust"]) and not sink.received, "a certificate other than the one trusted: refused",
              json.dumps(p)[:300])

    def inputs_out() -> None:
        sink.reset(folder / "inputs")
        one = json.dumps({"scope": scope([made["model"]])})
        check(_err(helper("pair", n["inputs"], url.replace("https://", "http://"), sink.key, pin, one)), "an http:// address: refused", "")
        check(_err(helper("pair", n["inputs"], url, "not-a-key", pin, one), None, "pairing key"), "not a pairing key: refused", "")
        check(_err(helper("pair", n["inputs"], url, sink.key, pin, json.dumps({"scope": scope()})), None, "choose"),
              "nothing chosen to send: refused", "")
        check(gone(n["inputs"]), "none of them made a pairing", "")

    def org_out() -> None:
        sink.reset(folder / "org")
        p = helper("pair", n["org"], url, sink.key, pin, json.dumps({"scope": scope(org=True)}))
        helper("send", n["org"])
        got = [i.get("kind") for b in sink.received for i in b.get("items") or []]
        check(p.get("status") == "accepted" and all(b["ok"] for b in sink.received) and got == ["organisation"],
              "content, chosen: the organisation's content alone", json.dumps(got)[:300])
        helper("remove", n["org"])

    def site_out() -> None:
        sink.reset(folder / "site")
        census["site"] = helper("census")
        p = helper("pair", n["site"], url, sink.key, pin, json.dumps({"kind": "content", "scope": {"all": True}}))
        check(p.get("status") == "accepted", "content, the entire site: paired", json.dumps(p)[:300])
        send_all(n["site"])
        items = {(i.get("kind"), i.get("id")) for b in sink.received for i in b.get("items") or []}
        kinds = {k for k, _i in items}
        check(bool(sink.received) and all(b["ok"] for b in sink.received), "every batch of the entire site whole",
              f"{len(sink.received)} batches, {len(items)} items")
        want = {("model", g) for g in census["site"].get("models") or {}}
        check(want <= items and "organisation" in kinds and "users" not in kinds,
              "the entire site: every model and project and the organisation, never the people",
              f"missing {sorted(want - items)[:5]}; kinds {sorted(kinds)}")
        batches_of["site"] = kept(n["site"])
        helper("remove", n["site"])

    def dr_out() -> None:
        sink.reset(folder / "dr")
        census["dr"] = helper("census")
        p = helper("pair", n["dr"], url, sink.key, pin, json.dumps({"kind": "dr"}))
        check(p.get("status") == "accepted" and p.get("send_mode") == "auto", "DR: paired for the entire site, sent by itself",
              json.dumps(p)[:300])
        send_all(n["dr"])
        items = [i for b in sink.received for i in b.get("items") or []]
        kinds = {i.get("kind") for i in items}
        check(bool(sink.received) and all(b["ok"] for b in sink.received), "every DR batch whole, no password among the people",
              "; ".join(x for b in sink.received for x in b.get("bad") or [])[:300])
        check({"users", "organisation", "model"} <= kinds, "DR sends the models, projects, the organisation and the people",
              json.dumps(sorted(kinds)))
        check(helper("dr-copy").get("dr_copy") is None, "sending DR does not make this site read only", "")
        batches_of["dr"] = kept(n["dr"])
        helper("remove", n["dr"])

    # ------------------------------------------------------------ Part 2: the simulator sends, this site is Site 2
    def content_in() -> None:
        k = helper("make-key", n["in"])
        src = Source(SITE, k.get("key", ""))
        code, ans = src.hello()
        check(code == 200 and ans.get("status") == "waiting", "receiving: the hello waits for this site's Super Admin", f"{code} {ans}")
        check(src.status()[0] == 200 and src.batch(1, empty_batch())[0] == 403, "the status while waiting; a batch refused", "")
        helper("accept", n["in"])
        code, ans = src.status()
        check(code == 200 and ans.get("status") == "accepted", "accepted: the status says so", f"{code} {ans}")
        check(src.batch(1, empty_batch())[1].get("status") == "received", "batch 1 received", "")
        check(src.batch(1, empty_batch())[1].get("status") == "duplicate", "batch 1 again: already had", "")
        code, ans = src.batch(3, empty_batch())
        check(code == 409 and ans.get("expect") == 2, "batch 3 before 2: a gap", f"{code} {ans}")
        check(src.batch(2, empty_batch(), digest="0" * 64)[0] == 400, "a damaged batch", "")
        check(src.batch(2, b"not a zip at all")[0] == 400, "something that is not a batch", "")
        check(src.batch(2, empty_batch("99.0.0"))[0] == 409, "a batch from a newer EA Explorer", "")
        check(src.batch(2, empty_batch(), key="eaxp_" + "0" * 32 + "_" + "x" * 30)[0] == 401, "a wrong key", "")
        if not real.get(1):
            raise Stop("Part 1 sent no real batch")
        code, ans = src.batch(2, real[1].read_bytes())
        check(code == 200 and ans.get("status") == "received", "a real batch received (the model and project)", f"{code} {ans}")
        g = helper("drop-model", made["model"])
        check(g.get("deleted") is True, "the model deleted here, so the commit must make it again", json.dumps(g))
        check(_err(helper("commit-seq", n["in"], "2"), 409, "earlier"), "batch 2 before batch 1: refused (in order only)", "")
        check(not helper("discard-seq", n["in"], "1").get("error"), "batch 1 discarded", "")
        c = helper("commit-seq", n["in"], "2")
        check(c.get("status") == "committed" and not c.get("failed"), "batch 2 committed, every item", json.dumps(c)[:400])
        back = helper("model", made["model"])
        check(back.get("is_deleted") is False and back.get("entities") == made["entities"]
              and back.get("relationships") == made["relationships"], "the model is back from the batch, the same id", json.dumps(back))
        if real.get(2):
            src.batch(3, real[2].read_bytes())
            c = helper("commit-seq", n["in"], "3")
            check(c.get("status") == "committed" and helper("model", made["model"]).get("entities") == made["entities"] + 1,
                  "the later change goes over the model already here", json.dumps(c)[:300])
        helper("stop", n["in"])
        check(src.batch(4, empty_batch())[0] == 403 and src.status()[0] == 403, "stopped here: batches and the status refused", "")
        helper("remove", n["in"])
        check(src.status()[0] == 401, "removed: the key is no longer known", "")

    def refused_in() -> None:
        k = helper("make-key", n["in-refused"])
        src = Source(SITE, k.get("key", ""))
        src.hello()
        helper("refuse", n["in-refused"])
        code, ans = src.status()
        check(code == 403 and "refused" in json.dumps(ans).lower() and src.batch(1, empty_batch())[0] == 403,
              "refused here: the status and a batch refused", f"{code} {ans}")
        helper("remove", n["in-refused"])

    def auto_in() -> None:
        k = helper("make-key", n["in-auto"])
        src = Source(SITE, k.get("key", ""))
        src.hello()
        helper("accept", n["in-auto"], "auto")
        code, ans = src.batch(1, real[1].read_bytes() if real.get(1) else empty_batch())
        check(code == 200 and ans.get("commit") == "by itself", "commit by itself: the answer says so", f"{code} {ans}")
        check(_wait(lambda: any(x["status"] == "committed" for x in helper("batches", n["in-auto"]).get("batches", []))),
              "committed by itself within 150 seconds (the minute job)", "")
        helper("remove", n["in-auto"])

    def site_in() -> None:
        """The ENTIRE SITE received as content and committed over itself, batch by batch, in order."""
        files = batches_of.get("site") or []
        if not files:
            raise Stop("Part 1 sent no entire-site batches")
        k = helper("make-key", n["in-site"])
        src = Source(SITE, k.get("key", ""))
        src.hello()
        helper("accept", n["in-site"])
        for seq, f in enumerate(files, 1):
            code, ans = src.batch(seq, f.read_bytes())
            if code != 200:
                raise Stop(f"batch {seq} not taken: {code} {ans}")
        failed = []
        for seq in range(1, len(files) + 1):
            c = helper("commit-seq", n["in-site"], str(seq))
            failed += [f"batch {seq}: {x}" for x in c.get("failed") or []] + ([f"batch {seq}: {c.get('error')}"] if c.get("error") else [])
        check(not failed, f"content, the entire site received: {len(files)} batches committed, every item", "; ".join(failed)[:1500])
        diff = _diff(census.get("site") or {}, helper("census"))
        check(not diff, "every model and project as the entire site was sent", "; ".join(diff)[:1500])
        helper("remove", n["in-site"])

    def dr_in() -> None:
        """The ENTIRE SITE received as DR (one test person more) and committed by itself; read only while a DR copy."""
        files = batches_of.get("dr") or []
        if not files:
            raise Stop("Part 1 sent no DR batches")
        k = helper("make-key", n["in-dr"])
        src = Source(SITE, k.get("key", ""))
        code, ans = src.hello("dr")
        check(code == 200 and ans.get("status") == "waiting" and helper("dr-copy").get("dr_copy") is None,
              "DR received: introduced, waiting, not read only yet", f"{code} {ans}")
        helper("accept", n["in-dr"])
        d = helper("dr-copy")
        check(bool(d.get("dr_copy")) and bool(d.get("refused")), "DR accepted: this site is a DR copy, a change is refused",
              json.dumps(d)[:300])
        datas = [f.read_bytes() for f in files]
        for i, data in enumerate(datas):          # one test person more with the people (made here, checked, deleted)
            got = item_from(data, "users", "users")
            if got:
                people = json.loads(got[1]).get("users") or []
                role = next((x for u in people for x in u.get("roles") or []), "")
                people.append({"username": person_name, "email": "", "firstName": "Sync", "lastName": "Simulator",
                               "enabled": True, "roles": [role] if role else []})
                z = zipfile.ZipFile(io.BytesIO(data))
                head = json.loads(z.read("batch.json"))
                items = [({"kind": it["kind"], "id": it["id"], "name": it.get("name") or it["id"]},
                          json.dumps({"users": people}).encode() if it["kind"] == "users" else z.read(it["file"]))
                         for it in head.get("items") or []]
                datas[i] = batch_of(items, kind="dr")
        for seq, data in enumerate(datas, 1):
            code, ans = src.batch(seq, data)
            if code != 200:
                raise Stop(f"DR batch {seq} not taken: {code} {ans}")
        done = lambda: [x for x in helper("batches", n["in-dr"]).get("batches", []) if x["status"] in ("committed", "failed")]
        check(_wait(lambda: len(done()) >= len(datas), 60 * 20), f"all {len(datas)} DR batches committed by themselves (the minute job)",
              f"{len(done())} of {len(datas)} within 20 minutes")
        notes = json.dumps([x.get("notes") for x in done()])
        check(all(x["status"] == "committed" for x in done()) and "NOT DONE" not in notes, "every DR item committed", notes[:1500])
        diff = _diff(census.get("dr") or {}, helper("census"))
        check(not diff, "DR: every model, project and person as the entire site was sent", "; ".join(diff)[:1500])
        who = helper("person", person_name)
        check(who.get("exists") is True and who.get("enabled") is True, "DR: the person from Site 1 made here with their role",
              json.dumps(who))
        s = helper("stop", n["in-dr"])
        d = helper("dr-copy")
        check(s.get("status") == "stopped" and d.get("dr_copy") is None and not d.get("refused"),
              "DR taken over: read only lifted, changes allowed", json.dumps(d)[:300])
        helper("remove", n["in-dr"])

    try:
        made = helper("make-model", model_name)
        if not check(bool(made.get("model")) and made.get("entities") == 5, f"a model of the test's own: {model_name}", json.dumps(made)[:300]):
            raise Stop("no test model")
        proj = helper("make-project", project_name, made["model"])
        if not check(bool(proj.get("project")), f"a project of the test's own: {project_name}", json.dumps(proj)[:300]):
            proj = {}
        sink.start()
        log(f"replication: the simulator listens at {url}")
        for title, fn in (("content, chosen: send, gap, damaged, down and back, incremental, stopped, resumed", content_out),
                          ("refused by Site 2", refused_out), ("waiting, then sent by itself", waiting_out),
                          ("a certificate not trusted", trust_out), ("what pairing refuses", inputs_out),
                          ("content, chosen: the organisation", org_out), ("content, the entire site, sent", site_out),
                          ("DR, the entire site, sent", dr_out),
                          ("content, chosen, received: every answer, in order, the model made again", content_in),
                          ("refused here", refused_in), ("committed by itself", auto_in),
                          ("content, the entire site, received and committed", site_in),
                          ("DR, the entire site, received, committed by itself, taken over", dr_in)):
            section(title, fn)
    except Stop as exc:
        check(False, "the replication test ran to its end", f"stopped: {exc}")
    except Exception as exc:  # noqa: BLE001
        check(False, "the replication test ran to its end", f"{type(exc).__name__}: {exc}")
    finally:
        sink.stop()
        for name in n.values():
            try:
                helper("remove", name)
            except Exception:  # noqa: BLE001
                pass
        for what in (("drop-person", person_name), ("drop-project", proj.get("project")), ("drop-model", made.get("model"))):
            if what[1]:
                try:
                    helper(*what)
                except Exception as exc:  # noqa: BLE001
                    check(False, f"cleaning up: {what[0]}", str(exc)[:300])
        try:
            check(helper("dr-copy").get("dr_copy") is None, "this site is not left read only", "")
        except Exception as exc:  # noqa: BLE001
            check(False, "this site is not left read only", str(exc)[:300])
    return counts
