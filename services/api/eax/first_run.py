"""The first-run setup of a new installation (UI-009, phase 16.3, D339).

The first Super Admin is walked once through the essentials, each step a link to the screen where it is done: the
application settings, the people and their roles, the parts in use, the template libraries, the organisation's charter
and principles, and when backups run. A step is done when the installation shows it (settings changed, the charter
approved) or when the Super Admin marks it done; the whole is put away with "finished" (it can be opened again from
System admin > Wizards). Kept in core.settings under the key first_run (not a setting of the console).
"""

from __future__ import annotations

import json

from sqlalchemy import text

from . import permissions as perms
from .metamodel_edit import EditError

KEY = "first_run"
STEPS = [
    ("settings", "Application settings", "The currency, the time zone, the date and number formats everyone sees.", "#/admin/application"),
    ("people", "People and their roles", "Who signs in and with which global role (given in Keycloak); the first architects and admins.",
     "#/admin/users"),
    ("parts", "The parts in use", "Projects, Repository and References, and the optional services (reports, documents, draw.io, MCP).",
     "#/admin/system"),
    ("templates", "Template libraries for projects", "EA Explorer's own is ready; add TOGAF 10 (your licensed copy) or your own.",
     "#/project-admin/library"),
    ("charter", "The organisation's architecture charter", "Filled in from the seed: read it, change it, approve it.", ""),
    ("principles", "The organisation's principles", "Areas, the principles, and which are enforced in every project.", "#/project-admin/principles"),
    # the organisation's own guides (owner, 23 Nov 2026, R12.12, D885): optional, "in a folder structure they see fit"
    ("guides", "Your organisation's guides (optional)", "Upload your own guides as a zip: their folders are kept, each file is "
     "stored in Documents and shown in the Reference library for everyone.", "#/reference-library?upload=guides"),
    # Documents' OCR (owner, 23 Nov 2026, 22:48: "Make this turning on OCR part of the initial setup on start page"; D903)
    ("ocr", "Turn on OCR: read scanned pages (optional)", "Off unless you choose it. On: every page of each document is "
     "read as a picture, so scanned paper can be searched, and the documents already there are read too (the industry "
     "packs alone take an hour or more on a laptop). Off: each document's own text is still searched.", "#/admin/system"),
    # virus scanning (owner, 18 Dec 2026, 19:59: "When we do a first time clean-restart the system shows a set of tasks
    # to that add 1. Turn on OCR 2. Turn on antivirus"; D1237): on a server it is on already, so the step shows done;
    # never offered where the installation has none (Lite, D1236)
    ("antivirus", "Turn on antivirus: check uploaded files for viruses (ClamAV)", "Off on a laptop unless you choose it. "
     "On: every uploaded file is checked by ClamAV and marked Scanned; a file with a virus is refused and logged. The "
     "first start downloads ClamAV's virus list in the background (a few minutes); uploads keep working meanwhile.",
     "#/admin/antivirus"),
    ("backups", "When backups run", "The infrastructure and application backups, and how many are kept.", "#/admin/backups"),
    # the owner, 18 Nov 2026, 10:21: "The user needs to be able to enable the key rotation and all these schedules as one
    # of the initial configuration tasks": what can take EA Explorer down for a moment is off until chosen here
    ("upkeep", "Scheduled upkeep", "Rotating passwords when due, Rotate all regularly, database fixes by themselves: off until "
     "you choose, as each can put the maintenance page up for a few minutes.", "#/admin/commands/schedules"),
]


def _state(conn) -> dict:
    r = conn.execute(text("SELECT value FROM core.settings WHERE key = :k"), {"k": KEY}).scalar()
    if isinstance(r, str):
        try:
            r = json.loads(r)
        except ValueError:
            r = None
    return r if isinstance(r, dict) else {"done": False, "marked": {}}


def _save(conn, state: dict) -> None:
    conn.execute(text("""INSERT INTO core.settings (key, value, name) VALUES (:k, CAST(:v AS jsonb), 'First-run setup')
                         ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, modified_at = now(),
                             modified_by = core.current_actor(), row_version = core.settings.row_version + 1"""),
                 {"k": KEY, "v": json.dumps(state)})


def _seen(conn) -> dict[str, bool]:
    """What the installation shows is done already."""
    seen: dict[str, bool] = {}
    from . import settings as st
    try:
        app = [s for s in st.describe(conn)["application"] if s.get("modified_by")]
        seen["settings"] = bool(app)
    except Exception:  # noqa: BLE001 - only a hint
        pass
    try:                                   # OCR chosen, on or off, by a person (D903)
        seen["ocr"] = any(s.get("key") == "documents_ocr" and s.get("modified_by") for s in st.describe(conn)["documents"])
    except Exception:  # noqa: BLE001 - only a hint
        pass
    try:                                   # virus scanning on (D1237)
        from . import services as sv
        seen["antivirus"] = sv.enabled("antivirus")
    except Exception:  # noqa: BLE001 - only a hint
        pass
    try:
        from . import org_repository as orgr
        from . import projects as pj
        with pj.connections(False) as pc:
            seen["templates"] = bool(pj._one(pc, "SELECT 1 AS x FROM proj.template_setup WHERE id = 1"))
            ch = pj._one(pc, """SELECT c.state FROM proj.charters c JOIN proj.projects p ON p.id = c.project_id WHERE p.base_kind = 'org'""")
            seen["charter"] = bool(ch and ch["state"] == "Approved")
            seen["_org"] = orgr.org_base(pc)
            seen["guides"] = bool(pj._one(pc, "SELECT 1 AS x FROM proj.org_ref_entries WHERE :t = ANY (tags) LIMIT 1",
                                          t="Organisation guide"))
    except Exception:  # noqa: BLE001 - projects may be switched off or not set up
        pass
    return seen


def _has_antivirus() -> bool:
    try:
        from . import services as sv
        return sv.used("antivirus")
    except Exception:  # noqa: BLE001 - offered when unsure
        return True


def status(conn, user) -> dict:
    """What the first-run guide shows this person: the steps done and still to do."""
    st_ = _state(conn)
    seen = _seen(conn)
    org = seen.pop("_org", None)
    steps = []
    for key, label, why, link in STEPS:
        if key == "antivirus" and not _has_antivirus():
            continue                       # Lite and the Lab have none (D1236)
        if key == "charter":
            link = f"#/projects/{org['id']}/charter" if org else "#/repository"
        done = bool(st_.get("marked", {}).get(key)) or bool(seen.get(key))
        steps.append({"key": key, "label": label, "why": why, "link": link, "done": done,
                      "seen": bool(seen.get(key)), "marked": bool(st_.get("marked", {}).get(key))})
    return {"finished": bool(st_.get("done")), "steps": steps, "done": sum(1 for s in steps if s["done"]), "total": len(steps),
            "show": perms.SUPER_ADMIN in (user.roles or []) and not st_.get("done")}


def mark(conn, user, d: dict) -> dict:
    """{step, done} marks one step; {finished: true|false} puts the setup away (or opens it again). Super Admins."""
    if perms.SUPER_ADMIN not in (user.roles or []):
        raise EditError("The first-run setup is for Super Admins.", 403)
    st_ = _state(conn)
    if "finished" in d:
        st_["done"] = bool(d["finished"])
    if d.get("step"):
        if d["step"] not in {k for k, *_ in STEPS}:
            raise EditError("No such step.", 404)
        st_.setdefault("marked", {})[d["step"]] = bool(d.get("done", True))
    _save(conn, st_)
    return status(conn, user)
