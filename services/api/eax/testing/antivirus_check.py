"""Virus scanning, tried for real (D1236; owner, 18 Dec 2026, 19:33: "during testing add test to turn it on, ensure a
file is uploaded and checked by it"; 19:41: "off by default and one test tries it and turns it off again").

In the security suite, as the run's Super Admin and Architect, in the run's own project:
  1. virus scanning switched on (System Admin › Services › Virus scan: PUT /admin/services/antivirus), unless it is on
  2. waited for until ClamAV answers (its first start downloads its signatures: up to 15 minutes)
  3. the EICAR test file (harmless; every scanner reports it) uploaded to the project's own uploads: refused, naming it
  4. a clean file uploaded: kept, its row marked "Scanned by ClamAV", and it downloads as it was sent; then deleted
  5. virus scanning switched off again (only when this check switched it on), whatever happened
One result each, "attack: virus scan: ...", counted by the security gate's trend with the other attacks.
"""

from __future__ import annotations

import time
from collections.abc import Callable

from .upload_attacks import _json, ask, when_stored

EICAR = (b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*")
WAIT = 15 * 60
NAME = "attack: virus scan"


def _status(base: str, token: str) -> dict:
    s, _h, raw = ask(base, "GET", "/api/v1/antivirus", token, timeout=60)
    return _json(raw) if s == 200 else {}


NOT_HERE = "not here"


def _was_on(base: str, admin: str) -> bool | str | None:
    """Whether virus scanning is on; NOT_HERE when this kind of installation has none (Lite, the Lab); None when the
    services cannot be read."""
    s, _h, raw = ask(base, "GET", "/api/v1/admin/services", admin, timeout=60)
    if s != 200:
        return None
    for sv in _json(raw).get("services") or []:
        if sv.get("key") == "antivirus":
            return bool(sv.get("on"))
    return NOT_HERE


def switch(base: str, admin: str, on: bool) -> tuple[int, str]:
    """Virus scanning switched on or off as the Super Admin (System Admin › Services); the answer's status and words."""
    s, _h, raw = ask(base, "PUT", "/api/v1/admin/services/antivirus", admin, {"on": on}, timeout=120)
    return s, raw.decode("utf-8", "replace")[:300]


def wait_answering(base: str, token: str, wait: float = WAIT, pause: float = 15.0, clock=time.time, sleep=time.sleep) -> dict:
    """ClamAV's status asked every pause seconds until it is on and answering, or wait is over (its first start
    downloads its signatures); the last status seen."""
    until = clock() + wait
    got = {}
    while clock() < until:
        got = _status(base, token)
        if got.get("on") and got.get("answering"):
            return got
        sleep(pause)
    return got


def run(base: str, tokens: dict[str, str], ids: dict[str, str], record: Callable, wait: float = WAIT,
        sleep=time.sleep) -> None:
    """The check itself (steps 1 to 5 above), one result each through record; switched off again whatever happens."""
    admin, member, project = tokens.get("super-admin"), tokens.get("architect") or tokens.get("super-admin"), ids.get("project")
    if not (admin and member and project):
        record(NAME, "skipped", "no Super Admin, Architect or test project in this run", 0)
        return
    before = _was_on(base, admin)
    if before is None:
        record(NAME, "failed", "the services could not be read", 0)
        return
    if before == NOT_HERE:
        record(NAME, "skipped", "this kind of installation has no virus scanning (Lite and the Lab, D1236)", 0)
        return
    switched = False
    checks_off = _status(base, admin).get("scan_uploads") is False     # the check of uploads set off (D1281)
    try:
        if checks_off:
            s, _h, raw = ask(base, "PUT", "/api/v1/admin/settings", admin, {"antivirus_scan_uploads": True}, timeout=60)
            if s != 200:
                record(f"{NAME}: the check of uploads on for this check", "failed", f"{s}: {raw.decode('utf-8', 'replace')[:200]}", 0)
                return
        if not before:
            s, said = switch(base, admin, True)
            if s not in (200, 202):
                record(f"{NAME}: switched on for this check", "skipped" if "eax up" in said else "failed",
                       f"{s}: {said}", 0)
                return
            switched = True
            record(f"{NAME}: switched on for this check", "passed", "it was off (the default); it goes off again at the end", 0)
        t0 = time.time()
        st = wait_answering(base, member, wait, sleep=sleep)
        if not st.get("answering"):
            record(f"{NAME}: ClamAV answers", "warning", f"no answer within {int(wait // 60)} minutes (its first start "
                   "downloads its signatures: is the internet reachable?); nothing else could be checked", 0)
            return
        record(f"{NAME}: ClamAV answers", "passed", f"{st.get('engine')} after {int(time.time() - t0)} s", 0)
        base_up = f"/api/v1/projects/{project}/other-uploads"
        s, _h, raw = ask(base, "POST", base_up, member, files={"file": ("eicar-test.txt", EICAR)})
        text = raw.decode("utf-8", "replace")
        record(f"{NAME}: a file with a virus is refused", "passed" if s == 422 and "virus" in text.lower() else "failed",
               f"{s}: {text[:200]}", 0)
        clean = b"A clean file from the self-test: nothing to find here.\n"
        s, _h, raw = ask(base, "POST", base_up, member, files={"file": ("self-test-clean.txt", clean)})
        made = (_json(raw).get("uploads") or [{}])[0].get("id") if s in (200, 201) else ""
        if not made:
            record(f"{NAME}: a clean file is kept and marked", "failed", f"{s}: {raw.decode('utf-8', 'replace')[:200]}", 0)
            return
        try:
            _s, _h, raw = ask(base, "GET", base_up, member)
            row = next((u for u in _json(raw).get("uploads") or [] if u.get("id") == made), {})
            record(f"{NAME}: a clean file is kept and marked", "passed" if row.get("scanned_by") else "failed",
                   f"scanned by {row.get('scanned_by')}" if row.get("scanned_by") else "kept, but not marked as scanned", 0)
            ds, _h, body = when_stored(base, f"{base_up}/{made}/download", member)   # stored in the background (D1243)
            record(f"{NAME}: the scanned file downloads as it was sent", "passed" if ds == 200 and body == clean else "failed",
                   f"{ds}, {len(body)} bytes", 0)
        finally:
            ask(base, "DELETE", f"{base_up}/{made}", member)
    finally:
        if checks_off:             # back to off, as the admin had it
            ask(base, "PUT", "/api/v1/admin/settings", admin, {"antivirus_scan_uploads": False}, timeout=60)
        if switched:
            s, said = switch(base, admin, False)
            record(f"{NAME}: switched off again", "passed" if s in (200, 202) else "failed",
                   "back to off, as it was" if s in (200, 202) else f"{s}: {said}: switch it off on System Admin › Services", 0)
