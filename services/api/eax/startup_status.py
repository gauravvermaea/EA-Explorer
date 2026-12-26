"""The start-up status (D255): what is up, starting or down, for everyone (red, amber, green in the header).

The start-up has two tiers. The core (database, sign-in, the API, the screens) is up whenever anyone can read this. The
second tier starts after it, in the background: Reports (Superset), Documents (Mayan), Diagrams (draw.io) and the work
after the API has started (the sample data and the first data quality measurement, eax/seed/later.py). For each:
  up        it answers (its health check) or the work is done        green
  starting  its container is still starting (or set up, or waiting), or the work is going on   amber
  down      its container stopped or failed, or the work failed   red
  off       switched off in the config file (D191)   grey
Whether a part that does not answer is starting or down comes from the operations helper (its container's state); when
the helper is not reachable either, the first 15 minutes after this API server started count as starting.
The answer is kept for a few seconds, so many screens asking cost one check. Nothing is calculated in the database (D248).
"""

from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import text

from . import databases
from . import health as hc

STARTED = time.time()            # when this API server started
GRACE_SECONDS = 15 * 60
STALE_MINUTES = 30               # loading with no step for this long: its process was stopped (R2.39)          # without the operations helper: starting for this long, then down
KEEP_SECONDS = 8
ONE_SHOT = {"reports-init", "setup"}
PARTS = [  # key, name, what it is, its check, its containers (in start order)
    ("reports", "Reports", "Apache Superset", hc.check_reports, ["reports-init", "reports"]),
    ("documents", "Documents", "Mayan EDMS", hc.check_dms, ["dms-broker", "dms"]),
    ("drawio", "Diagrams", "draw.io", hc.check_drawio, ["drawio"]),
    ("library", "Library", "the library service", hc.check_library, ["library"]),
    ("views", "Drawn views", "the views service", hc.check_views, ["views"]),
    ("operations", "Operations", "housekeeping, usage, deployments, updates (in the API, D677)", hc.check_operations, ["api"]),
    ("personal", "Personal data", "each person's notifications, requests, settings (in the API, D677)", hc.check_personal, ["api"]),
]
CORE = ["db", "setup", "proxy", "web", "keycloak", "api"]     # the first tier: started before anyone can sign in
CORE_LITE = [c for c in CORE if c != "keycloak"]               # EA Explorer Lite runs no Keycloak (D1078)


def core() -> list[str]:
    """The first tier of this installation: without Keycloak on EA Explorer Lite."""
    import os
    return CORE_LITE if os.environ.get("EAX_DEPLOYMENT", "laptop") == "lite" else CORE

_lock = threading.Lock()
_kept: dict = {"at": 0.0, "data": None}


def container_state(c: dict) -> str:
    """A container's start-up state from Docker: up, starting or down (a one-shot set-up container that finished
    well is up)."""
    state, status = (c.get("state") or "").lower(), (c.get("status") or "").lower()
    if c.get("service") in ONE_SHOT:
        if state == "exited":
            return "up" if "exited (0)" in status else "down"
        return "starting"
    if state == "running":
        if "health: starting" in status or "(starting)" in status:
            return "starting"
        if "unhealthy" in status:
            return "down"
        return "up"
    if c.get("switched_off") and state != "running":
        # an optional service switched off (the ops helper says so) is created and never started, or stopped (D191):
        # off, not starting (the owner, 26 Dec 2026, 10:11: "says ... clam av is starting" with virus scanning off)
        return "off"
    if state in ("created", "restarting"):
        return "starting"
    return "down"             # exited, dead, paused, removing


def _ops_status() -> dict | None:
    from .api.admin import _ops_raw
    try:
        return _ops_raw("GET", "/status", timeout=8) or {}
    except Exception:  # noqa: BLE001 - not reachable (it starts in the second tier too)
        return None


def _containers() -> list[dict] | None:
    got = _ops_status()
    return None if got is None else (got.get("containers") or [])


def version_part(api: str, database: str | None, code: str | None) -> dict:
    """The versions, as one row of the start-up status (R5.48; owner, 16 Nov 2026: "A mismatch should show on screen on
    startup"): the API running, the database it uses, and the code on this machine. Down when the API and the database
    differ (the migrations did not run, or the API is older than the database); a warning when the code on this machine
    is not what runs (changed and not rebuilt: the self-test's runner, built from that code, then tests the wrong
    version); up when all agree. Pure."""
    detail = f"API {api}, database {database or 'unknown'}" + (f", code on this machine {code}" if code else "")
    if database != api:
        return {"key": "version", "name": "Versions", "product": "the API, its database and the code", "status": "down",
                "detail": f"{detail}: they do not match. The database migrations have not run for this API, or the API is "
                          "older than the database: rebuild (.\\eax clean-restart) and see the API's log."}
    if code and code != api:
        return {"key": "version", "name": "Versions", "product": "the API, its database and the code", "status": "warning",
                "detail": f"{detail}: the code on this machine is not what runs; rebuild (.\\eax clean-restart) before "
                          "testing, or the self-test tests the newer code against the older installation."}
    return {"key": "version", "name": "Versions", "product": "the API, its database and the code", "status": "up",
            "detail": detail}


def _version(conn, code: str | None) -> dict | None:
    from . import __version__
    from .versioning import database_version
    try:
        return version_part(__version__, database_version(conn), code)
    except Exception:  # noqa: BLE001 - before the migrations: nothing to say yet
        return None


def _later(conn) -> dict | None:
    try:
        r = databases.on("operations", conn).execute(text("""SELECT part, name, state, done, total, detail, started_at, finished_at,
                                        updated_at < now() - make_interval(mins => :m) AS stale
                                   FROM operations.startup_parts WHERE part = 'later'"""), {"m": STALE_MINUTES}).mappings().first()
    except Exception:  # noqa: BLE001 - before the migration
        return None
    if not r:
        return None
    state = {"waiting": "starting", "skipped": "up"}.get(r["state"], r["state"])
    if state == "starting" and r.get("stale"):        # its process was stopped (R2.39: out of memory): say so
        return {"key": "later", "name": r["name"], "product": "after the start", "status": "down",
                "detail": f"stopped at {r['done']} of {r['total']} (nothing for {STALE_MINUTES} minutes); the next start "
                          "carries on from there", "done": r["done"], "total": r["total"],
                "started_at": r["started_at"].isoformat() if r["started_at"] else None, "finished_at": None}
    loading = f"loading ({r['done']} of {r['total']})" if state == "starting" else ""
    return {"key": "later", "name": r["name"], "product": "after the start", "status": state,
            "detail": loading or r["detail"], "done": r["done"], "total": r["total"],
            "started_at": r["started_at"].isoformat() if r["started_at"] else None,
            "finished_at": r["finished_at"].isoformat() if r["finished_at"] else None}


def _part_state(check: dict, containers: list[dict] | None, names: list[str], now: float) -> tuple[str, str]:
    if check["status"] in ("up", "warning"):
        return "up", check.get("detail") or "answering"
    if check["status"] == "off":
        return "off", check.get("detail") or "switched off"
    if containers is None:
        if now - STARTED < GRACE_SECONDS:
            return "starting", "not answering yet"
        return "down", check.get("detail") or "not answering"
    mine = [c for c in containers if c.get("service") in names]
    if not mine:
        return ("starting", "not created yet") if now - STARTED < GRACE_SECONDS else ("down", "no container")
    states = [container_state(c) for c in mine]
    if "down" in states:
        bad = next(c for c, s in zip(mine, states, strict=True) if s == "down")
        return "down", f"{bad.get('service')}: {bad.get('status') or bad.get('state')}"
    if "starting" in states:
        busy = next(c for c, s in zip(mine, states, strict=True) if s == "starting")
        what = "setting up" if busy.get("service") in ONE_SHOT else (busy.get("status") or busy.get("state") or "starting")
        return "starting", f"{busy.get('service')}: {what}"
    return "starting", "running, not answering yet"


def status(conn, fresh: bool = False) -> dict:
    """Every second-tier part's state, the work after the start, and the containers (for admins to read)."""
    now = time.time()
    with _lock:
        if not fresh and _kept["data"] and now - _kept["at"] < KEEP_SECONDS:
            data = dict(_kept["data"])
            data["later"] = _later(conn)
            data["packs"] = _packs(conn)
            data["ocr"] = _ocr(conn)
            data["version"] = _version(conn, data.get("code_version"))
            return _finish(data)
    with ThreadPoolExecutor(max_workers=len(PARTS) + 1) as pool:
        checks = {k: pool.submit(f) for k, _n, _p, f, _c in PARTS}
        cs = pool.submit(_ops_status)
        got = cs.result()
        containers = None if got is None else (got.get("containers") or [])
        results = {k: f.result() for k, f in checks.items()}
    parts = []
    for key, name, product, _f, names in PARTS:
        st, detail = _part_state(results[key], containers, names, now)
        parts.append({"key": key, "name": name, "product": product, "status": st, "detail": detail})
    data = {"parts": parts, "containers": [
        {"key": c.get("key") or c.get("service"), "service": c.get("service"), "state": c.get("state"),
         "status": c.get("status"), "startup": container_state(c), "switched_off": bool(c.get("switched_off")),
         "tier": "first" if c.get("service") in core() else "after"} for c in (containers or [])],
            "helper": containers is not None, "api_started": STARTED, "checked_at": now,
            "code_version": (got or {}).get("code_version") or None,
            "antivirus": _antivirus()}                  # kept with the rest: ClamAV is asked at most every KEEP_SECONDS
    with _lock:
        _kept.update(at=now, data=data)
    data = dict(data)
    data["later"] = _later(conn)
    data["packs"] = _packs(conn)
    data["ocr"] = _ocr(conn)
    data["version"] = _version(conn, data.get("code_version"))
    return _finish(data)


def _antivirus() -> dict | None:
    """Virus scanning in the start-up list (D1279; owner, 26 Dec 2026, 08:51: "AV status needs to be shown in this"): off
    (grey: the switch is off and ClamAV's container stopped), working (on, ClamAV loading its virus list: shown, never
    counted against EA Explorer being up or loaded) or up (answering, with its version). None in Lite, which has none
    (D1236)."""
    import os
    if os.environ.get("EAX_DEPLOYMENT", "laptop").strip().lower() == "lite":
        return None
    try:
        from . import antivirus as av
        st = av.status()
    except Exception:  # noqa: BLE001 - nothing to say: left out of the list
        return None
    base = {"key": "antivirus", "name": "Virus scan", "product": "ClamAV: uploaded files checked"}
    if not st.get("on"):
        return {**base, "status": "off",
                "detail": "off: uploaded files are not checked (Settings > Antivirus, or eax service antivirus on)"}
    if st.get("answering"):
        return {**base, "status": "up", "detail": f"answering ({st.get('engine') or 'ClamAV'})"}
    return {**base, "status": "working", "detail": "on, loading its virus list: " + (st.get("warning") or "not answering yet")}


def _ocr(conn) -> dict | None:
    """Documents' OCR in the start-up list (owner, 1 Dec 2026, 07:31: "add the OCR status how many documents are being
    processed", D1035): off (grey), working (how far it has got: the documents asked to be read, the pages to go, held for
    the window) or up (every page read). Working is shown, never counted as starting: OCR can take hours, and EA Explorer
    is up meanwhile. None when the settings cannot be read."""
    try:
        from . import documents_ocr as docr
        from . import settings as S
        st = docr.status(conn, S.values(conn))
    except Exception:  # noqa: BLE001 - before the migration, or the settings table is not there yet
        return None
    base = {"key": "ocr", "name": "OCR", "product": "Documents reading scanned pages", "documents": st.get("documents"),
            "waiting": st["waiting"], "parked": st["parked"], "percent": st["percent"]}
    if not st["on"]:
        try:                                         # pages queued all the same (D1097): Documents is still busy reading
            left = sum(docr.queue().values())
        except Exception:  # noqa: BLE001 - the broker not reachable: nothing to say
            left = 0
        if left:
            return {**base, "status": "working", "waiting": left,
                    "detail": f"OCR is off, but Documents still has {left} page(s) queued to read"}
        return {**base, "status": "off", "detail": "off (EAX_DOCUMENTS_OCR in the config file, or Settings > Documents)"}
    asked = f"; {st['documents']} document(s) asked to be read" if st.get("documents") else ""
    return {**base, "status": "up" if st["state"] == "done" else "working", "detail": f"{st['words']}{asked}"}


def _packs(conn) -> dict | None:
    """The industry packs shipped with this version going into Documents (D584): "loading n of N", then up. From the
    loader's own row (operations.startup_parts 'packs', written file by file, R2.23); before a loader has run, from the files
    not in Documents yet. None when no packs are shipped or the table is not there yet."""
    try:
        r = databases.on("operations", conn).execute(text("""SELECT state, done, total, detail, updated_at < now() - make_interval(mins => :m) AS stale
                                   FROM operations.startup_parts WHERE part = 'packs'"""), {"m": STALE_MINUTES}).mappings().first()
    except Exception:  # noqa: BLE001 - before the migration
        r = None
    if r:
        state = {"waiting": "starting", "skipped": "up"}.get(r["state"], r["state"])
        if state == "starting" and r.get("stale") and r["total"]:   # its loader was stopped: the job carries on
            return {"key": "packs", "name": "Industry packs", "product": "into Documents", "status": "down",
                    "detail": f"stopped at {r['done']} of {r['total']}; tried again within 10 minutes",
                    "done": r["done"], "total": r["total"]}
        if state == "starting" and r["total"]:
            detail = f"loading ({r['done']} of {r['total']})"
        else:
            detail = r["detail"] or state
        return {"key": "packs", "name": "Industry packs", "product": "into Documents", "status": state, "detail": detail,
                "done": r["done"], "total": r["total"]}
    try:
        from . import industry_packs as IP
        if not IP.PACKS_DIR.is_dir():
            return None
        total = sum(1 for d in IP.PACKS_DIR.iterdir() if d.is_dir() and IP.industry_of(d.name)
                    for f in d.iterdir() if f.is_file() and IP.classify(f.name[:-len(".parts.json")] if f.name.endswith(".parts.json") else f.name))
        if not total:
            return None
        missing = len(IP.missing_shipped(conn))
    except Exception:  # noqa: BLE001 - before the migration, or the folder is not mounted
        return None
    done = total - missing
    return {"key": "packs", "name": "Industry packs", "product": "into Documents", "status": "starting" if missing else "up",
            "detail": f"loading ({done} of {total})" if missing else f"{total} files loaded", "done": done, "total": total}


def _finish(data: dict) -> dict:
    parts = list(data["parts"]) + ([data["later"]] if data.get("later") else []) + ([data["packs"]] if data.get("packs") else []) \
        + ([data["ocr"]] if data.get("ocr") else []) + ([data["antivirus"]] if data.get("antivirus") else [])
    parts += [data["version"]] if data.get("version") else []
    # virus scanning loading its list is shown, never held against EA Explorer being up or loaded (D1279): its test
    # switches it on in the middle of a full test
    states = [p["status"] for p in parts if p.get("key") != "antivirus"]
    data["overall"] = "down" if "down" in states else "starting" if "starting" in states else "up"
    # fully loaded (owner, 4 Dec 2026, 15:27: "let everything load and then run tests. We can have a status to tell if
    # system is fully loaded"; D1097): everything up and Documents not still reading pages. OCR working stays out of
    # overall (it can take hours and EA Explorer is usable meanwhile, D1035) but keeps loaded false
    data["loaded"] = data["overall"] == "up" and "working" not in states
    data["all"] = parts
    return data
