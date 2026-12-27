"""Virus scanning of every upload (D1236; owner, 18 Dec 2026, 19:31: "How do we know someone didnt upload a virus";
19:33: "Please build this feature with warning that the container is off"; "On the file screens show a logo its been
scanned by clam av when it has been done").

The optional service antivirus (EAX_SERVICE_ANTIVIRUS, off by default: ClamAV's signatures take about 1 to 1.5 GB of
memory) runs ClamAV in the container clamav. While it is on, every file is sent to it before it is kept:

  documents     everything that goes into Documents (mayan.upload, mayan.new_version): a project's documents and
                deliverables, its other uploads, check-ins, templates
  deliveries    a model's import (deliveries.deliver)
  attachments   the service desk's files
  backups       a backup uploaded to be restored

A file with a virus is refused, with the virus's name, and an audit entry (security.virus_found); nothing of it is kept.
While the service is on but ClamAV does not answer (starting, loading or downloading its signatures, stopped), the
admin setting antivirus_unavailable decides (owner, 18 Dec 2026, 19:53: "this needs to be an admin setting, what to do.
By default enable documents to be uploaded"): keep (the default) keeps the file unchecked, without the mark; refuse
refuses the upload until ClamAV answers. ClamAV starts in the background (eax up never waits for it) and its own
freshclam keeps its signatures up to date in the background. While it is off, files are kept unchecked and the upload
screens say so.

Every scan of a document is kept in core.file_scans (its Documents id, the result, ClamAV's version and when): the file
screens show a "Scanned by ClamAV" mark on a document whose newest file was scanned clean, and nothing on one whose
newest file came in while scanning was off. ClamAV is spoken to over its own protocol (clamd INSTREAM on port 3310):
no library is needed.
"""

from __future__ import annotations

import hashlib
import logging
import os
import socket
import struct

from . import services
from .metamodel_edit import EditError

log = logging.getLogger(__name__)
HOST = os.environ.get("EAX_CLAMAV_HOST", "clamav")
PORT = int(os.environ.get("EAX_CLAMAV_PORT", "3310") or 3310)
CHUNK = 64 * 1024
MAX_BYTES = int(os.environ.get("EAX_CLAMAV_MAX_MB", "200") or 200) * 1024 * 1024   # as clamd's StreamMaxLength (compose)
TIMEOUT = 120
EICAR = (b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*")   # the harmless standard test file


class VirusFound(EditError):
    """A file with a virus: refused, nothing kept."""

    def __init__(self, name: str, virus: str):
        super().__init__(f"{name or 'The file'} holds a virus ({virus}): it was not kept.", 422)
        self.virus = virus


def container_on() -> bool:
    """Whether the ClamAV container is switched on (the service switch, EAX_SERVICE_ANTIVIRUS; D1281)."""
    return services.enabled("antivirus")


def scan_uploads() -> bool:
    """The admin setting antivirus_scan_uploads: whether uploads are sent to ClamAV while it runs (on by default, D1281)."""
    try:
        from . import settings as st
        return bool(st.values().get("antivirus_scan_uploads", True))
    except Exception:  # noqa: BLE001 - no database at hand: the default, checked
        return True


def on() -> bool:
    """Whether uploads are checked for viruses: the ClamAV container on and the check of uploads on (D1281)."""
    return container_on() and scan_uploads()


def when_down() -> str:
    """The admin setting antivirus_unavailable: keep (the default) or refuse an upload while ClamAV does not answer."""
    try:
        from . import settings as st
        return str(st.values().get("antivirus_unavailable") or "keep")
    except Exception:  # noqa: BLE001 - no database at hand: the default
        return "keep"


def _talk(command: bytes, payload: bytes | None = None, connect=socket.create_connection) -> str:
    """One clamd command (z-form, answers end with a zero byte); with a payload, INSTREAM in chunks."""
    with connect((HOST, PORT), timeout=TIMEOUT) as s:
        s.sendall(b"z" + command + b"\0")
        if payload is not None:
            for i in range(0, len(payload), CHUNK):
                part = payload[i:i + CHUNK]
                s.sendall(struct.pack("!L", len(part)) + part)
            s.sendall(struct.pack("!L", 0))
        out = b""
        while not out.endswith(b"\0"):
            got = s.recv(4096)
            if not got:
                break
            out += got
    return out.rstrip(b"\0").decode("utf-8", "replace").strip()


def engine(connect=socket.create_connection) -> str:
    """ClamAV's version and its signatures' (\"ClamAV 1.4.1/27490/...\"); empty when it does not answer."""
    try:
        return _talk(b"VERSION", connect=connect)
    except OSError:
        return ""


def status(connect=socket.create_connection) -> dict:
    """For the screens and the health page: on, answering, its version."""
    if not container_on():
        # chosen: switched off by someone, so no red banner says so (owner, 27 Dec 2026, 06:42: "if clamav has stopped
        # because the user has stopped it, please do not show the red banner"; D1292)
        return {"on": False, "chosen": True, "container_on": False, "scan_uploads": scan_uploads(), "answering": False,
                "engine": "",
                "warning": "Virus scanning is switched off: uploaded files are not checked for viruses (System Admin › "
                           "Settings › Antivirus)."}
    got = engine(connect)
    if not scan_uploads():         # ClamAV runs, uploads are not sent to it (D1281)
        return {"on": False, "chosen": True, "container_on": True, "scan_uploads": False, "answering": bool(got),
                "engine": got,
                "warning": "Checking uploads for viruses is switched off: uploaded files are not checked, though ClamAV "
                           "runs (System Admin › Settings › Antivirus)."}
    down = ("uploads are refused until it does" if when_down() == "refuse" else
            "files are kept unchecked, without the mark, until it does")
    return {"on": True, "container_on": True, "scan_uploads": True, "answering": bool(got), "engine": got,
            **({} if got else {"warning": f"Virus scanning is on but ClamAV is not answering (it may still be loading or "
                                          f"downloading its signatures): {down}."})}


def scan(content: bytes, name: str = "", connect=socket.create_connection) -> dict:
    """The file checked before it is kept: {scanned, clean, engine, sha256}. Off: {scanned: False}. A virus: VirusFound.
    On but not answering: refused (503), so nothing goes in unchecked while the switch says files are checked."""
    sha = hashlib.sha256(content or b"").hexdigest()
    if not on():
        return {"scanned": False, "sha256": sha}
    if len(content or b"") > MAX_BYTES:                # larger than ClamAV takes: kept, without the mark
        return {"scanned": False, "sha256": sha, "why": f"larger than {MAX_BYTES // (1024 * 1024)} MB, which ClamAV does not take"}
    try:
        said = _talk(b"INSTREAM", content or b"", connect)
    except OSError as exc:
        if when_down() == "refuse":
            raise EditError("Virus scanning is on but ClamAV is not answering, so the file was not kept: try again in a "
                            "minute (it may be loading its signatures), or ask an IT Admin (System Admin › Settings › Antivirus).",
                            503) from exc
        log.warning("ClamAV is not answering: %s kept unchecked (antivirus_unavailable is keep)", name)
        return {"scanned": False, "sha256": sha, "why": "ClamAV is not answering: kept unchecked"}
    if said.endswith("FOUND"):
        virus = said.split(":", 1)[-1].removesuffix("FOUND").strip() or "a virus"
        _audit(name, virus, sha)
        raise VirusFound(name, virus)
    if "size limit exceeded" in said.lower():
        return {"scanned": False, "sha256": sha, "why": "larger than ClamAV takes"}
    if not said.endswith("OK"):
        raise EditError(f"ClamAV could not check {name or 'the file'} ({said[:200]}), so it was not kept.", 503)
    return {"scanned": True, "clean": True, "engine": engine(connect) or "ClamAV", "sha256": sha}


def _audit(name: str, virus: str, sha: str) -> None:
    """A virus found: in the audit trail, as the system (who sent it is in the request's own audit entry)."""
    try:
        from . import audit
        from .db import get_engine
        with get_engine().connect() as conn, conn.begin():
            audit.record(conn, actor="system", action="security.virus_found", object_type="file", object_id=sha[:64],
                         details={"file": name[:200], "virus": virus[:200]})
            _keep(conn, None, name, sha, "infected", virus, "ClamAV")
    except Exception:  # noqa: BLE001 - the refusal stands without the record
        log.warning("virus %s in %s: not recorded", virus, name)


def _keep(conn, document_id, name: str, sha: str, result: str, virus: str = "", eng: str = "") -> None:
    from sqlalchemy import text
    conn.execute(text("""INSERT INTO core.file_scans (mayan_document_id, file_name, sha256, result, virus, engine)
                         VALUES (:d, :n, :s, :r, :v, :e)"""),
                 {"d": document_id, "n": (name or "")[:250], "s": sha, "r": result, "v": virus or None, "e": eng[:200]})


def record(document_id, name: str, result: dict) -> None:
    """A document's newest file and how it came in: scanned clean, or not scanned (scanning off), so the file screens
    show the mark only for a file that was scanned. Best effort: the upload stands without it."""
    try:
        from .db import get_engine
        with get_engine().connect() as conn, conn.begin():
            _keep(conn, int(document_id) if document_id is not None else None, name, result.get("sha256") or "",
                  "clean" if result.get("scanned") else "not scanned", "", result.get("engine") or "")
    except Exception:  # noqa: BLE001
        log.warning("the scan of %s was not recorded", name)


def summary(conn) -> dict:
    """What the Antivirus tab shows (D1242; owner, 18 Dec 2026, 22:08: "antivurus need its own tab"): the switch and
    ClamAV's state, the setting for while it does not answer, how many files were scanned clean, kept unchecked and refused
    with a virus, when the last was scanned, and the newest viruses found (the file's name, the virus, when; never the
    file itself, which was not kept)."""
    from sqlalchemy import text
    out = {**status(), "used": services.used("antivirus"), "when_down": when_down()}
    counts = {"clean": 0, "not scanned": 0, "infected": 0}
    for r in conn.execute(text("SELECT result, count(*) AS n FROM core.file_scans GROUP BY result")).mappings():
        counts[r["result"]] = int(r["n"])
    out["counts"] = {"clean": counts["clean"], "unchecked": counts["not scanned"], "infected": counts["infected"]}
    out["last_scan_at"] = conn.execute(text("SELECT max(scanned_at) FROM core.file_scans WHERE result <> 'not scanned'")).scalar()
    out["found"] = [dict(r) for r in conn.execute(text(
        """SELECT file_name, virus, scanned_at FROM core.file_scans WHERE result = 'infected'
           ORDER BY id DESC LIMIT 20""")).mappings()]
    return out


MARK_SQL = """(SELECT CASE WHEN s.result = 'clean' THEN s.engine END FROM core.file_scans s
                WHERE s.mayan_document_id = {col} ORDER BY s.id DESC LIMIT 1)"""
MARK_AT_SQL = """(SELECT CASE WHEN s.result = 'clean' THEN s.scanned_at END FROM core.file_scans s
                   WHERE s.mayan_document_id = {col} ORDER BY s.id DESC LIMIT 1)"""


def mark_columns(col: str = "d.mayan_document_id") -> str:
    """The two columns a listing adds for the mark: scanned_by (ClamAV's version) and scanned_at, from the newest scan of
    the document's newest file; empty when that file was not scanned."""
    return f"{MARK_SQL.format(col=col)} AS scanned_by, {MARK_AT_SQL.format(col=col)} AS scanned_at"
