"""The installation's side of the site mirror tests (owner, 29 Nov 2026, 11:51: "a test utility for acting as source and
sink"; 11:52: "can site mirror be tested in an automated case too"). Run inside the api container by `eax sync-sim` and
`eax test site-mirror` (eaxcli/sync_sim.py), which play the other site; every answer is one line of JSON.

  python -m eax.testing.site_mirror cert                       a self-signed certificate for the simulator (PEM, its SHA-256)
  python -m eax.testing.site_mirror host                       how the containers reach the computer they run on
  python -m eax.testing.site_mirror make-model NAME            a small test model (3 capabilities, 2 applications, 2 links), committed
  python -m eax.testing.site_mirror model GUID                 a model's state: deleted or not, its entities and relationships
  python -m eax.testing.site_mirror drop-model GUID            the model deleted, as Model Admin › Delete does (no package kept)
  python -m eax.testing.site_mirror change-model GUID          one capability more, committed (what an incremental sync sends)
  python -m eax.testing.site_mirror make-project NAME MODEL    a project of the test's own on that model (the first template)
  python -m eax.testing.site_mirror drop-project GUID          the project to the archive as deleted (as Move to the archive)
  python -m eax.testing.site_mirror pair NAME URL KEY PIN [content|dr] [MODEL]
  python -m eax.testing.site_mirror pair NAME URL KEY PIN '{"kind":..,"scope":..,"send_mode":..,"every_minutes":..}'
                                                               this site sends to the simulator (MODEL, else the smallest model)
  python -m eax.testing.site_mirror send-changed NAME          what changed since the last sync queued (automatic sync), then sent
  python -m eax.testing.site_mirror stop-out|resume-out NAME   this (sending) site's Super Admin stops or resumes its pairing
  python -m eax.testing.site_mirror exists NAME                whether a pairing of that name is here, on either side
  python -m eax.testing.site_mirror dr-copy                    whether this site is a DR copy now, and whether a change is refused
  python -m eax.testing.site_mirror send-changed-peer GUID     what changed queued and sent, for the pairing sending to GUID
  python -m eax.testing.site_mirror accept-id GUID [auto]      a receiving pairing accepted, by its id (the key's)
  python -m eax.testing.site_mirror commit-id GUID SEQ         one received batch of that pairing committed
  python -m eax.testing.site_mirror demo-pairings              every pairing with the simulator, either side
  python -m eax.testing.site_mirror models                     every project model: id, name, entities (eax sync-demo)
  python -m eax.testing.site_mirror model-file GUID            the model's backup file, as a batch carries it (base64)
  python -m eax.testing.site_mirror census                     every model (entities, relationships), project and person
  python -m eax.testing.site_mirror users-out                  the people and their roles as DR sends them (never a password)
  python -m eax.testing.site_mirror person NAME                one person in Keycloak: there, enabled, roles
  python -m eax.testing.site_mirror drop-person NAME           that person deleted from Keycloak (the test's own only)
  python -m eax.testing.site_mirror send NAME                  queue the pairing's items and send what is queued
  python -m eax.testing.site_mirror check NAME                 ask the other site, then this pairing's state and batches
  python -m eax.testing.site_mirror make-key NAME              this site receives: a pairing key for the simulator
  python -m eax.testing.site_mirror accept|refuse|stop NAME [auto]
                                                               this site's Super Admin's decision on a receiving pairing
  python -m eax.testing.site_mirror commit-seq|discard-seq NAME SEQ
                                                               one received batch committed or discarded (out of order refused)
  python -m eax.testing.site_mirror batches NAME               the pairing's batches, newest first
  python -m eax.testing.site_mirror clear NAME                 a receiving pairing's batches done with cleared now (D1294)
  python -m eax.testing.site_mirror rewind NAME SEQ            a sending pairing sends again from batch SEQ (as a gap does)
  python -m eax.testing.site_mirror commit NAME                every batch of a receiving pairing still waiting (or failed),
                                                               committed in order, stopping at one that fails (D1147)
  python -m eax.testing.site_mirror discard NAME               every batch of a receiving pairing still waiting, not taken
  python -m eax.testing.site_mirror remove NAME                the pairing gone (its batches with it)

Its imports name eax in full, so `eax test site-mirror` can also send this file to an api container built before it
(python - on standard input) until the next rebuild. It uses eax.pairing as the screens do, as a Super Admin named "site-mirror test". The automated test makes a model of its own (owner, 29 Nov 2026,
14:41: "make a new model or something and commit as a part of this test"), sends it, deletes it here, commits the batch
that comes back so the model is made again from it, checks it, and deletes it at the end: the installation's own
content is never sent or changed.
"""

from __future__ import annotations

import contextlib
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


def make_model(name: str) -> dict:
    """A small model of the test's own, made and committed through the MCP build tools as the screens do."""
    import asyncio

    from eax import mcp_build as mb
    from eax import (
        mcp_server,  # noqa: F401 - loads the MCP tools in their order (mcp_build is one of them)
    )
    from eax import permissions as perms

    def run(coro):
        token = perms.current.set(perms.Principal("svc-site-mirror-test", (perms.SUPER_ADMIN,)))
        try:
            out = asyncio.run(coro)
        finally:
            perms.current.reset(token)
        if isinstance(out, dict) and out.get("error"):
            raise SystemExit(json.dumps({"error": f"make-model: {out['error']}"}))
        return out
    m = run(mb.create_model(name, start="empty", source="ArchiMate 4",
                            description="Made by eax test site-mirror; deleted at its end."))
    run(mb.add_entities(m["model"], "Capability", [{"name": f"Mirror capability {i}"} for i in (1, 2, 3)]))
    run(mb.add_entities(m["model"], "ApplicationComponent", [{"name": f"Mirror application {i}"} for i in (1, 2)]))
    run(mb.add_relationships(m["model"], [
        {"relationship_type": "Association", "source": "Mirror application 1", "target": "Mirror capability 1"},
        {"relationship_type": "Association", "source": "Mirror application 2", "target": "Mirror capability 2"}]))
    try:
        run(mb.commit_my_changes(m["model"], "eax test site-mirror"))
    except SystemExit:
        pass                                       # nothing to commit: the model saves straight away
    core_e, _ = _engines()
    with core_e.begin() as core:
        return {"model": str(m["model"]), "name": name, **model_state(core, str(m["model"]))}


def change_model(guid: str) -> dict:
    """One capability more in the test model, committed: an incremental sync then sends the model again."""
    import asyncio

    from eax import mcp_build as mb
    from eax import mcp_server  # noqa: F401
    from eax import permissions as perms
    token = perms.current.set(perms.Principal("svc-site-mirror-test", (perms.SUPER_ADMIN,)))
    try:
        out = asyncio.run(mb.add_entities(guid, "Capability", [{"name": "Mirror capability 4"}]))
        if isinstance(out, dict) and out.get("error"):
            raise SystemExit(json.dumps({"error": f"change-model: {out['error']}"}))
        with contextlib.suppress(Exception):  # noqa: BLE001 - nothing to commit: the model saves straight away
            asyncio.run(mb.commit_my_changes(guid, "eax test site-mirror: one more"))
    finally:
        perms.current.reset(token)
    core_e, _ = _engines()
    with core_e.begin() as core:
        return {"model": guid, **model_state(core, guid)}


def make_project(name: str, model: str) -> dict:
    """A project of the test's own, on the test model, from the first project template (as the self-test's fixtures)."""
    import asyncio

    from eax import mcp_build as mb
    from eax import mcp_server  # noqa: F401
    from eax import permissions as perms
    from eax import project_templates as pt
    from eax import projects as pj
    with pj.connections() as pc:
        tpl = (pt.listing(pc) or [{}])[0].get("code")
    if not tpl:
        raise SystemExit(json.dumps({"error": "make-project: no project template here"}))
    token = perms.current.set(perms.Principal("svc-site-mirror-test", (perms.SUPER_ADMIN,)))
    try:
        p = asyncio.run(mb.create_project(name, tpl, [{"how": "referred", "model": model, "role": "current", "home": True}],
                                          description="Made by eax test site-mirror; deleted at its end."))
    finally:
        perms.current.reset(token)
    if isinstance(p, dict) and p.get("error"):
        raise SystemExit(json.dumps({"error": f"make-project: {p['error']}"}))
    state, note = repository_built(str(p["project"]))
    return {"project": str(p["project"]), "name": name, "template": tpl, "repository": state, "repository_note": note}


def repository_built(guid: str, wait: float = 600.0, pause: float = 5.0) -> tuple[str, str]:
    """Waits until the project's repository is built by the minute job: its folders made and the templates copied in.
    Until then the project keeps changing by itself, so an incremental sync sent it again though the test had not
    touched it (D1162: the full test of 12 Dec 2026, "an incremental sync sends only what changed (the model, not the
    project)" and "nothing changed since: nothing sent", the batches growing from 0.3 to 12 MB). Its state and note."""
    import time

    from eax import projects as pj
    end = time.monotonic() + wait
    state, note = "", ""
    while True:
        with pj.connections() as pc:
            row = pc.execute(text("SELECT repo_state, repo_note FROM proj.projects WHERE guid = CAST(:g AS uuid)"),
                             {"g": guid}).first()
        state, note = (str(row[0] or ""), str(row[1] or "")) if row else ("", "")
        if state not in ("pending", "building") or time.monotonic() >= end:
            return state, note
        time.sleep(pause)


def drop_project(guid: str) -> dict:
    """The test project to the archive as deleted, as Move to the archive does (its own models stay: the test model is
    the test's, removed on its own)."""
    from eax import archive
    from eax import pairing as sp
    from eax import projects as pj
    with pj.connections() as pc:
        try:
            pj.project_row(pc, guid)
        except Exception:  # noqa: BLE001
            return {"deleted": False, "why": "not here or already deleted"}
        out = archive.move_project(pc, sp.SyncUser(WHO), guid, "deleted", "eax test site-mirror")
    return {"deleted": True, "message": str(out.get("message") or "")}


def model_state(core, guid: str) -> dict:
    """A model's state on this installation for the site mirror test: whether it is there, its version and its counts."""
    core.execute(text("SELECT set_config('eax.rls_bypass', 'on', true)"))
    r = core.execute(text("""SELECT m.name, m.is_deleted,
                                    (SELECT count(*) FROM core.entities e WHERE e.model_id = m.id AND NOT e.is_deleted) AS entities,
                                    (SELECT count(*) FROM core.relationships r WHERE r.model_id = m.id AND NOT r.is_deleted) AS relationships
                               FROM core.models m WHERE m.guid = CAST(:g AS uuid)"""), {"g": guid}).mappings().first()
    return dict(r) if r else {"missing": True}


def drop_model(core, guid: str) -> dict:
    """Removes a model the site mirror test made, with what it had; nothing else is touched."""
    from eax import model_ops
    core.execute(text("SELECT set_config('eax.rls_bypass', 'on', true)"))
    r = core.execute(text("SELECT name, is_deleted FROM core.models WHERE guid = CAST(:g AS uuid)"), {"g": guid}).first()
    if not r or r[1]:
        return {"deleted": False, "why": "not here or already deleted"}
    model_ops.delete_model(core, guid, r[0], WHO, None)
    return {"deleted": True, "name": r[0]}


def main(argv: list[str]) -> int:
    """The site mirror test's commands, run in the installation (python -m eax.testing.site_mirror ...); its exit code."""
    from eax import pairing as sp
    from eax.metamodel_edit import EditError
    who = sp.SyncUser(WHO)
    action, args = (argv[0] if argv else ""), argv[1:]
    if action == "cert":
        return _out(cert())
    if action == "host":
        return _out(host())
    if action == "make-model" and args:
        return _out(make_model(args[0]))
    if action == "change-model" and args:
        return _out(change_model(args[0]))
    if action == "make-project" and len(args) >= 2:
        return _out(make_project(args[0], args[1]))
    if action == "drop-project" and args:
        try:
            return _out(drop_project(args[0]))
        except EditError as exc:
            return _out({"error": str(exc), "status": getattr(exc, "status", 400)}) or 1
    core_e, pc_e = _engines()
    try:
        if action == "model" and args:
            with core_e.begin() as core:
                return _out(model_state(core, args[0]))
        if action == "drop-model" and args:
            with core_e.begin() as core:
                return _out(drop_model(core, args[0]))
        if action == "pair" and len(args) >= 4:
            name, url, key, pin = args[:4]
            opts = json.loads(args[4]) if len(args) > 4 and args[4].startswith("{") else {}
            kind = opts.get("kind") or (args[4] if len(args) > 4 and not args[4].startswith("{") else "content")
            with core_e.begin() as core:
                scope = opts.get("scope") or {"all": False, "models": [args[5] if len(args) > 5 else _smallest_model(core)],
                                              "projects": [], "organisation": False}
                return _out(sp.pair(core, who, {"name": name, "url": url, "key": key, "kind": kind, "scope": scope,
                                                "send_mode": opts.get("send_mode") or "manual",
                                                "every_minutes": opts.get("every_minutes") or 60, "trust": pin}))
        if action == "send-changed" and args:
            with core_e.begin() as core, pc_e.begin() as pc:
                q = sp.enqueue(core, pc, _guid(core, args[0], "sender"), WHO, only_changed=True)
            with core_e.begin() as core:
                return _out({"queued": q, "sent": sp.send_queued(core)})
        if action in ("stop-out", "resume-out") and args:
            with core_e.begin() as core:
                return _out(sp.decide(core, who, _guid(core, args[0], "sender"), action.split("-")[0]))
        if action == "exists" and args:
            with core_e.begin() as core:
                r = core.execute(text("SELECT side, status FROM core.site_pairings WHERE lower(name) = lower(:n)"),
                                 {"n": args[0]}).mappings().all()
                return _out({"exists": bool(r), "pairings": [dict(x) for x in r]})
        if action == "dr-copy":
            with core_e.begin() as core:
                d = sp.dr_copy(core)
            sp.forget_dr()
            return _out({"dr_copy": d, "refused": sp.refused_on_dr("POST", "/api/v1/models") if d else None})
        if action == "send-changed-peer" and args:  # eax sync-demo out: the pairing that sends to the demo (by its id there)
            with core_e.begin() as core:
                r = core.execute(text("SELECT guid FROM core.site_pairings WHERE side = 'sender' AND status = 'accepted' "
                                      "AND peer_guid = CAST(:g AS uuid) ORDER BY id DESC LIMIT 1"), {"g": args[0]}).first()
            if not r:
                return _out({"queued": {"items": 0}, "sent": [], "none": True})
            with core_e.begin() as core, pc_e.begin() as pc:
                q = sp.enqueue(core, pc, str(r[0]), WHO, only_changed=True)
            with core_e.begin() as core:
                return _out({"queued": q, "sent": sp.send_queued(core)})
        if action in ("accept-id", "commit-id") and args:   # eax sync-demo in: the pairing its key opens (by its id)
            with core_e.begin() as core:
                if action == "accept-id":
                    mode = "auto" if args[1:2] == ["auto"] else "manual"
                    return _out(sp.decide(core, who, args[0], "accept", {"commit_mode": mode}))
                b = [x for x in sp.batches(core, args[0]) if int(x["seq"]) == int(args[1])]
            if not b:
                return _out({"error": f"no batch {args[1]}"}) or 1
            with core_e.begin() as core, pc_e.begin() as pc:
                return _out(sp.commit(core, pc, b[0]["id"], WHO))
        if action == "demo-pairings":             # every pairing with the simulator (eax sync-demo clean)
            with core_e.begin() as core:
                rows = core.execute(text("SELECT name, side FROM core.site_pairings WHERE peer_name = 'eax sync simulator' "
                                         "ORDER BY id")).mappings().all()
            return _out({"pairings": [dict(r) for r in rows]})
        if action == "models":                     # every model to choose from (eax sync-demo)
            with core_e.begin() as core:
                core.execute(text("SELECT set_config('eax.rls_bypass', 'on', true)"))
                rows = core.execute(text("""SELECT m.guid::text AS id, m.name, m.kind_code AS kind,
                        (SELECT count(*) FROM core.entities e WHERE e.model_id = m.id AND NOT e.is_deleted) AS entities
                        FROM core.models m WHERE NOT m.is_deleted AND m.kind_code = 'project'
                         AND NOT coalesce(m.is_test_data, false) ORDER BY m.name""")).mappings().all()
            return _out({"models": [dict(r) for r in rows]})
        if action == "model-file" and args:        # the model's backup file as a sync batch carries it (base64)
            import base64

            from eax import backups as bk
            with core_e.begin() as core:
                core.execute(text("SELECT set_config('eax.rls_bypass', 'on', true)"))
                data, info = bk.model_file(core, args[0], WHO, "eax sync-demo")
            return _out({"model": args[0], "name": info["model"]["name"], "file": base64.b64encode(data).decode()})
        if action == "census":                     # what the site holds, to compare after a replication
            with core_e.begin() as core:
                core.execute(text("SELECT set_config('eax.rls_bypass', 'on', true)"))
                models = core.execute(text("""SELECT m.guid::text AS g, m.name,
                        (SELECT count(*) FROM core.entities e WHERE e.model_id = m.id AND NOT e.is_deleted) AS e,
                        (SELECT count(*) FROM core.relationships r WHERE r.model_id = m.id AND NOT r.is_deleted) AS r
                        FROM core.models m WHERE NOT m.is_deleted AND m.kind_code <> 'template'
                         AND NOT coalesce(m.is_test_data, false)""")).mappings().all()
            with pc_e.begin() as pc:
                projects = [str(x[0]) for x in pc.execute(text(
                    "SELECT guid FROM proj.projects WHERE NOT coalesce(is_test_data, false)")).all()]
            try:
                people = [u["username"] for u in sp.users_out().get("users") or []]
            except Exception:  # noqa: BLE001 - Keycloak not reachable: the people are left out of the census
                people = []
            return _out({"models": {m["g"]: [m["name"], int(m["e"]), int(m["r"])] for m in models}, "projects": projects,
                         "people": people})
        if action == "users-out":
            return _out(sp.users_out())
        if action in ("person", "drop-person") and args:
            if not args[0].startswith("sync-sim-"):
                return _out({"error": "only the test's own people (sync-sim-...)"}) or 1
            kc = sp._kc()
            s, found, _ = kc._call("GET", f"/users?username={args[0]}&exact=true")
            u = (found or [None])[0] if s == 200 else None
            if action == "drop-person":
                if u:
                    kc._call("DELETE", f"/users/{u['id']}")
                return _out({"deleted": bool(u)})
            if not u:
                return _out({"exists": False})
            s, roles, _ = kc._call("GET", f"/users/{u['id']}/role-mappings/realm")
            return _out({"exists": True, "enabled": bool(u.get("enabled", True)),
                         "roles": sorted(r["name"] for r in roles or [] if s == 200 and not r["name"].startswith("default-roles-"))})
        if action in ("commit-seq", "discard-seq") and len(args) >= 2:
            with core_e.begin() as core:
                g = _guid(core, args[0], "receiver")
                b = [x for x in sp.batches(core, g) if int(x["seq"]) == int(args[1]) and x["status"] != "duplicate"]
                if not b:
                    return _out({"error": f"no batch {args[1]}"}) or 1
            with core_e.begin() as core, pc_e.begin() as pc:
                if action == "commit-seq":
                    return _out(sp.commit(core, pc, b[0]["id"], WHO))
                return _out(sp.discard(core, who, b[0]["id"]))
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
            mode = "auto" if args[1:2] == ["auto"] else "manual"
            with core_e.begin() as core:
                return _out(sp.decide(core, who, _guid(core, args[0], "receiver"), action, {"commit_mode": mode}))
        if action == "clear" and args:
            with core_e.begin() as core:
                return _out(sp.clear_batches(core, _guid(core, args[0], "receiver")))
        if action == "rewind" and len(args) >= 2:
            with core_e.begin() as core:
                g = _guid(core, args[0], "sender")
                return _out({"queued again": sp.rewind(core, sp._one(core, g)["_id"], int(args[1]))})
        if action == "batches" and args:
            with core_e.begin() as core:
                side = "receiver" if core.execute(text("SELECT 1 FROM core.site_pairings WHERE side = 'receiver' AND lower(name) = lower(:n)"),
                                                  {"n": args[0]}).first() else "sender"
                return _out({"batches": sp.batches(core, _guid(core, args[0], side))})
        if action == "commit" and args:
            with core_e.begin() as core:
                g = _guid(core, args[0], "receiver")
                todo = sorted((b for b in sp.batches(core, g) if b["status"] in ("waiting", "received", "failed")),
                              key=lambda b: b["seq"])
            done = []
            for b in todo:                             # each in its own transaction, in order, as Commit on the screen
                with core_e.begin() as core, pc_e.begin() as pc:
                    done.append({"seq": b["seq"], **sp.commit(core, pc, b["id"], WHO)})
                if done[-1]["status"] == "failed":     # the later ones wait behind it (D1147)
                    break
            return _out({"committed": done})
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
