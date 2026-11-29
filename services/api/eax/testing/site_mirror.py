"""The installation's side of the site mirror tests (owner, 29 Nov 2026, 11:51: "a test utility for acting as source and
sink"; 11:52: "can site mirror be tested in an automated case too"). Run inside the api container by `eax sync-sim` and
`eax test site-mirror` (eaxcli/sync_sim.py), which play the other site; every answer is one line of JSON.

  python -m eax.testing.site_mirror cert                       a self-signed certificate for the simulator (PEM, its SHA-256)
  python -m eax.testing.site_mirror host                       how the containers reach the computer they run on
  python -m eax.testing.site_mirror pair NAME URL KEY PIN [content|dr]
                                                               this site sends to the simulator (the smallest model only)
  python -m eax.testing.site_mirror send NAME                  queue the pairing's items and send what is queued
  python -m eax.testing.site_mirror check NAME                 ask the other site, then this pairing's state and batches
  python -m eax.testing.site_mirror make-key NAME              this site receives: a pairing key for the simulator
  python -m eax.testing.site_mirror accept|refuse|stop NAME    this site's Super Admin's decision on a receiving pairing
  python -m eax.testing.site_mirror batches NAME               the pairing's batches, newest first
  python -m eax.testing.site_mirror discard NAME               every batch of a receiving pairing still waiting, not taken
  python -m eax.testing.site_mirror remove NAME                the pairing gone (its batches with it)

Its imports name eax in full, so `eax test site-mirror` can also send this file to an api container built before it
(python - on standard input) until the next rebuild. It uses eax.pairing as the screens do, as a Super Admin named "site-mirror test"; it never commits what arrives (the
manual tests do that), so the installation's content is never changed by the automated test.
"""

from __future__ import annotations

import hashlib
import json
import socket
import struct
import sys
from datetime import UTC, datetime, timedelta

from sqlalchemy import text

WHO = "site-mirror test"


def _out(obj) -> int:
    print(json.dumps(obj, default=str))
    return 0


def cert() -> dict:
    """A self-signed certificate and key for the simulator (cryptography, as eax.certs uses)."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "eax sync simulator")])
    now = datetime.now(UTC)
    c = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(now - timedelta(minutes=5))
         .not_valid_after(now + timedelta(days=7))
         .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost"), x509.DNSName("host.docker.internal")]), False)
         .sign(key, hashes.SHA256()))
    der = c.public_bytes(serialization.Encoding.DER)
    return {"crt": c.public_bytes(serialization.Encoding.PEM).decode(),
            "key": key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                     serialization.NoEncryption()).decode(),
            "sha256": hashlib.sha256(der).hexdigest()}


def host() -> dict:
    """The computer's address as the containers see it: host.docker.internal (Docker Desktop), else the default gateway."""
    try:
        return {"host": "host.docker.internal", "ip": socket.gethostbyname("host.docker.internal")}
    except OSError:
        pass
    try:
        with open("/proc/net/route", encoding="utf-8") as f:
            for line in f.readlines()[1:]:
                parts = line.split()
                if parts[1] == "00000000":
                    ip = socket.inet_ntoa(struct.pack("<L", int(parts[2], 16)))
                    return {"host": ip, "ip": ip}
    except (OSError, IndexError, ValueError):
        pass
    return {"host": "", "ip": "", "say": "The computer cannot be reached from the containers."}


def _engines():
    from eax.db import get_engine, get_projects_engine
    return get_engine(), get_projects_engine()


def _guid(core, name: str, side: str) -> str:
    r = core.execute(text("SELECT guid FROM core.site_pairings WHERE side = :s AND lower(name) = lower(:n)"),
                     {"s": side, "n": name}).first()
    if not r:
        raise SystemExit(json.dumps({"error": f"no {side} pairing called {name}"}))
    return str(r[0])


def _smallest_model(core) -> str:
    core.execute(text("SELECT set_config('eax.rls_bypass', 'on', true)"))
    r = core.execute(text("""SELECT m.guid FROM core.models m WHERE NOT m.is_deleted AND m.kind_code <> 'template'
                              ORDER BY (SELECT count(*) FROM core.entities e WHERE e.model_id = m.id), m.id LIMIT 1""")).first()
    if not r:
        raise SystemExit(json.dumps({"error": "this installation has no model to send"}))
    return str(r[0])


def main(argv: list[str]) -> int:
    from eax import pairing as sp
    from eax.metamodel_edit import EditError
    who = sp.SyncUser(WHO)
    action, args = (argv[0] if argv else ""), argv[1:]
    if action == "cert":
        return _out(cert())
    if action == "host":
        return _out(host())
    core_e, pc_e = _engines()
    try:
        if action == "pair" and len(args) >= 4:
            name, url, key, pin = args[:4]
            kind = args[4] if len(args) > 4 else "content"
            with core_e.begin() as core:
                scope = {"all": False, "models": [_smallest_model(core)], "projects": [], "organisation": False}
                return _out(sp.pair(core, who, {"name": name, "url": url, "key": key, "kind": kind, "scope": scope,
                                                "send_mode": "manual", "trust": pin}))
        if action == "send" and args:
            with core_e.begin() as core, pc_e.begin() as pc:
                q = sp.enqueue(core, pc, _guid(core, args[0], "sender"), WHO)
            with core_e.begin() as core:
                return _out({"queued": q, "sent": sp.send_queued(core)})
        if action == "resend" and args:
            with core_e.begin() as core:
                return _out({"sent": sp.send_queued(core)})
        if action == "check" and args:
            with core_e.begin() as core:
                said = sp.check_peers(core)
                g = _guid(core, args[0], "sender")
                p = [x for x in sp.listing(core)["pairings"] if str(x["id"]) == g][0]
                return _out({"said": said, "pairing": p, "batches": sp.batches(core, g)})
        if action == "make-key" and args:
            with core_e.begin() as core:
                return _out(sp.make_key(core, who, args[0], "made by eax test site-mirror"))
        if action in ("accept", "refuse", "stop") and args:
            with core_e.begin() as core:
                return _out(sp.decide(core, who, _guid(core, args[0], "receiver"), action, {"commit_mode": "manual"}))
        if action == "batches" and args:
            with core_e.begin() as core:
                side = "receiver" if core.execute(text("SELECT 1 FROM core.site_pairings WHERE side = 'receiver' AND lower(name) = lower(:n)"),
                                                  {"n": args[0]}).first() else "sender"
                return _out({"batches": sp.batches(core, _guid(core, args[0], side))})
        if action == "discard" and args:
            with core_e.begin() as core:
                g = _guid(core, args[0], "receiver")
                done = []
                for b in sp.batches(core, g):
                    if b["status"] in ("waiting", "received", "failed"):
                        done.append(sp.discard(core, who, b["id"]))
                return _out({"discarded": len(done)})
        if action == "remove" and args:
            with core_e.begin() as core:
                for side in ("sender", "receiver"):
                    r = core.execute(text("SELECT guid FROM core.site_pairings WHERE side = :s AND lower(name) = lower(:n)"),
                                     {"s": side, "n": args[0]}).first()
                    if r:
                        sp.remove(core, who, str(r[0]))
                return _out({"removed": args[0]})
    except EditError as exc:
        return _out({"error": str(exc), "status": getattr(exc, "status", 400)}) or 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
