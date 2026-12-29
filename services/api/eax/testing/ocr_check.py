"""The OCR suite's helper in the api container (owner, 1 Dec 2026, 14:16: "we need a test to check OCR case, can you build
automated and I will run it. We can have a seperate suite just for OCR"; D1044). eax test ocr (eaxcli/ocr_test.py) runs
it one command at a time, the state as JSON on standard input, its answer as one JSON line.

  start    what the start left: the config file's EAX_DOCUMENTS_OCR, the setting, every document type's automatic OCR,
           the progress kept (the documents already there asked, before the industry packs went in), the OCR jobs
           waiting, the OCR line of the start-up list
  again    the config file applied again by a later run of the packs job does nothing: a change made on the screen
           stays until the next start (only when this start has applied it)
  window   the queue parked outside the OCR window and put back inside it, on a probe queue of the test's own (never a
           real job; the progress it writes is rolled back)
  read     a scanned page of the test's own (ocr_page.png) uploaded to Documents and read: its words found
           (the document deleted after)
  wait     how far the page's reading has got (the host waits)
  finish   the test's document removed

Nothing else is changed: the setting is never switched, no real OCR job is moved for good."""

from __future__ import annotations

import contextlib
import json
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

PAGE = Path(__file__).with_name("ocr_page.png")
WORDS = ("QUOKKA", "7319")                 # on ocr_page.png
PROBE = "ocr_eax_selftest_probe"           # a queue no worker reads: Documents' workers read the queue named ocr only


def _engine():
    from ..db import get_engine
    return get_engine()


def _types() -> list[dict]:
    """Every document type with its automatic OCR, as Documents keeps it."""
    from .. import mayan
    out = []
    for t in mayan.document_types():
        try:
            s = mayan._first_path("GET", mayan.OCR_SETTINGS_PATHS, t["id"])
            auto = bool((s or {}).get("auto_ocr"))
        except Exception as exc:  # noqa: BLE001 - said, the check judges it
            auto = f"not read: {str(exc)[:120]}"
        out.append({"id": t["id"], "label": t.get("label"), "auto_ocr": auto})
    return out


def _packs(conn) -> dict:
    """The industry packs' line of the start-up list (its state and how far): only said with O3, never waited for."""
    from .. import startup_status as ss
    try:
        return ss._packs(conn) or {}
    except Exception:  # noqa: BLE001 - before the migration
        return {}


def start(state: dict) -> dict:
    """What the start left (see the module)."""
    import os

    from .. import documents_ocr as docr
    from .. import settings as S
    from .. import startup_status as ss
    with _engine().connect() as conn:
        values = S.values(conn)
        progress = docr._read(conn)
        line = ss._ocr(conn)
        packs = _packs(conn)
    q = docr.queue()
    return {"env_raw": os.environ.get(docr.ENV), "deployment": os.environ.get("EAX_DEPLOYMENT") or "laptop",
            "env": docr.env_choice(), "setting": bool(values.get("documents_ocr")), "progress": progress,
            "types": _types(), "queue": q, "startup": line, "packs": packs}


def again(state: dict) -> dict:
    """A later run of the packs job applying the config file again: it must do nothing (rolled back either way)."""
    from .. import documents_ocr as docr
    from .. import settings as S
    with _engine().connect() as conn:
        # the transaction is opened before anything is read: SQLAlchemy 2 begins one on the first statement, and begin()
        # after that fails (D1056: "This connection has already initialized a SQLAlchemy Transaction()")
        tx = conn.begin()
        touched: list[str] = []
        saved = (docr.mayan.set_auto_ocr, docr.mayan.ocr_existing, docr.clear)
        try:
            progress = docr._read(conn)
            if progress.get("apply_pending"):
                return {"skipped": "this start has not applied the config file yet (Documents not answering, or the packs "
                                   "not started): looked at again after it has"}
            # Documents is never touched here: its calls are taken down instead of made, and the database rolled back
            docr.mayan.set_auto_ocr = lambda on: touched.append(f"automatic OCR {'on' if on else 'off'}") or 0
            docr.mayan.ocr_existing = lambda limit=None, **kw: touched.append("the documents there asked to be read") or 0
            docr.clear = lambda: touched.append("the OCR jobs cleared") or 0
            before = bool(S.values(conn, fresh=True).get("documents_ocr"))
            opposite = {docr.ENV: "off" if before else "on", "EAX_DEPLOYMENT": "server"}
            said = docr.apply_at_start(conn, opposite)
            after = bool(S.values(conn, fresh=True).get("documents_ocr"))
        finally:
            tx.rollback()
            docr.mayan.set_auto_ocr, docr.mayan.ocr_existing, docr.clear = saved
    return {"before": before, "after": after, "said": said, "touched": touched}


def window(state: dict) -> dict:
    """The probe queue parked outside the window and put back inside it (see the module)."""
    from .. import documents_ocr as docr
    from .. import mayan
    out: dict = {}
    mayan._broker(("SELECT", "0"), ("DEL", PROBE), ("RPUSH", PROBE, "eax self-test probe: never read"))
    try:
        with _engine().connect() as conn:
            tx = conn.begin()
            try:
                now = datetime.now()
                hh = now.hour
                outside = {"documents_ocr": True, "documents_ocr_from": f"{(hh + 2) % 24:02d}:00",
                           "documents_ocr_to": f"{(hh + 3) % 24:02d}:00"}
                inside_ = {"documents_ocr": True, "documents_ocr_from": "", "documents_ocr_to": ""}
                docr.tick(conn, outside, now.time())
                out["parked_probe"] = not mayan._broker(("SELECT", "0"), ("EXISTS", PROBE))[1] and any(
                    k.endswith("|" + PROBE) for k in docr._keys(docr.PARKED + "*"))
                out["status_parked"] = docr.status(conn, outside)["state"]
                docr.tick(conn, inside_, now.time())
                out["back"] = bool(mayan._broker(("SELECT", "0"), ("EXISTS", PROBE))[1])
                out["left_parked"] = [k for k in docr._keys(docr.PARKED + "*") if k.endswith("|" + PROBE)]
            finally:
                tx.rollback()
    finally:
        for k in [PROBE, *[k for k in docr._keys(docr.PARKED + "*") if k.endswith("|" + PROBE)]]:
            mayan._broker(("SELECT", "0"), ("DEL", k))
    out["probe_gone"] = not mayan._broker(("SELECT", "0"), ("EXISTS", PROBE))[1]
    return out


def read(state: dict) -> dict:
    """The test's scanned page uploaded and asked to be read."""
    from .. import documents_ocr as docr
    from .. import mayan
    label = f"self-test OCR page {uuid.uuid4().hex[:12]}"
    doc = mayan.upload(f"{label}.png", PAGE.read_bytes(), "image/png", label=label)
    did = doc.get("id")
    ahead = docr.queue()
    pages = _pages_made(did)
    return {"document": did, "label": label, "asked": _ask(did), "ahead": ahead, "pages": pages}


PAGES_WAIT = 180                   # seconds for Documents to make the uploaded page before it is asked to be read


def _pages_made(document_id: int, seconds: float = PAGES_WAIT, sleep=time.sleep, clock=time.time) -> str:
    """Waits until Documents has made the document's pages (Fix, D1345; the full test of 29 Dec 2026, O7: "not read
    within 15 minutes ... asked to read it: yes; the OCR queue now: 0 waiting": an upload is made into pages in the
    background, and the page was asked to be read before it had any, so the reading found nothing to read and, with
    automatic OCR off, nothing read it later). Where it stands, in words."""
    end, where = clock() + seconds, ""
    while True:
        try:
            _, where = page_text(document_id)
        except Exception as exc:  # noqa: BLE001 - Documents still making it: looked at again
            where = f"not readable yet: {str(exc)[:120]}"
        if where in ("not read yet", "read") or clock() >= end:
            return where
        sleep(5)


def _ask(document_id: int):
    """Documents asked to read the document: True, or why not."""
    from .. import mayan
    try:
        mayan._first_path("POST", mayan.OCR_SUBMIT_PATHS, document_id, {})
        return True
    except Exception as exc:  # noqa: BLE001 - with automatic OCR on it is read anyway
        return f"not asked: {str(exc)[:200]}"


def ask(state: dict) -> dict:
    """The test's page asked to be read once more (when it is still not read with nothing waiting, D1345)."""
    return {"asked": _ask(int(state.get("document") or 0))}


def page_text(document_id: int) -> tuple[str, str]:
    """The words Documents read on the document's first page, and where it stands ("" while it is not read)."""
    from .. import mayan
    d = mayan._json("GET", f"/documents/{document_id}/")
    v = (d.get("version_active") or {}).get("id")
    if not v:
        return "", "the document's pages are not made yet"
    pages = mayan._json("GET", f"/documents/{document_id}/versions/{v}/pages/").get("results") or []
    if not pages:
        return "", "the document has no page yet"
    o = mayan._json("GET", f"/documents/{document_id}/versions/{v}/pages/{pages[0]['id']}/ocr/")
    return str((o or {}).get("content") or ""), "read" if (o or {}).get("content") else "not read yet"


def wait(state: dict) -> dict:
    """How far the test's page has got: its words, found or not."""
    from .. import documents_ocr as docr
    did = int(state.get("document") or 0)
    words, where = page_text(did)
    found = [w for w in WORDS if w in words.upper()]
    return {"document": did, "where": where, "found": found, "all": len(found) == len(WORDS),
            "text": words[:300], "queue": docr.queue()}


def finish(state: dict) -> dict:
    """The test's document removed (and the probe, if a broken run left it)."""
    from .. import mayan
    out: dict = {}
    if state.get("document"):
        try:
            mayan.delete_document(int(state["document"]))
            out["deleted"] = True
        except Exception as exc:  # noqa: BLE001
            out["delete_error"] = str(exc)[:300]
    with contextlib.suppress(Exception):  # noqa: BLE001
        mayan._broker(("SELECT", "0"), ("DEL", PROBE))
    return out


COMMANDS = {"start": start, "again": again, "window": window, "read": read, "wait": wait, "ask": ask, "finish": finish}


def main(argv: list[str]) -> int:
    """python -m eax.testing.ocr_check <command> (the state as JSON on standard input)."""
    cmd = argv[0] if argv else ""
    if cmd not in COMMANDS:
        print(json.dumps({"error": f"one of {', '.join(COMMANDS)}"}))
        return 2
    try:
        raw = sys.stdin.read() if not sys.stdin.isatty() else ""
        out = COMMANDS[cmd](json.loads(raw) if raw.strip() else {})
    except Exception as exc:  # noqa: BLE001 - said to the test, which records it and goes on
        out = {"error": f"{type(exc).__name__}: {exc}"[:1000]}
    out["at"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(json.dumps(out, default=str), flush=True)
    return 1 if out.get("error") else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
