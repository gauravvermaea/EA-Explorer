"""Operating models in a project (Release 17, D1109; owner, 6 Dec 2026: "should we add operating model to our
projects?", the look agreed on the canvas the same day, then "Please build it I assume people will be able to add more
of the elements as they see fit in each area"). First-class and free-standing, like the Business Model Canvas
(eax/canvases.py) and the customer journeys (eax/journeys.py), on an Operating models tab beside them.

    an operating model  how a part of the organisation delivers its value promise, drawn on one page: the inputs and
                        triggers in the middle with the process lanes and the outputs, the side path and the feedback;
                        the teams top left, governance and its cadence top right, escalation bottom left, the measures
                        and the risks and controls below the flow; suppliers, locations, information and systems along
                        the foot. A project has any number, each draft or agreed
    areas               every area is a list: people add, change, move and remove as many items as they need. An
                        item's fields are the area's (a team: its name, how many people, what it does and decides; a
                        forum: its cadence and chair; a measure: owner, current, target, how often it is reviewed).
                        Suppliers, locations, information and systems may link to an element of the project's models
                        (the name is kept with the link); the value promise may name a customer journey of the project
    states              the current state, any number of transitions and the target state. A new state starts as a copy
                        of another, and every item keeps its id in each copy, so two states compare item by item
    gaps                what differs between two states (added, changed, removed), shown orange on the picture and
                        listed; the gaps chosen become tasks of the project (work to do), never by themselves
    templates           a new operating model starts blank, from the starter, or from a template the organisation saved
                        (a state saved as a template, usable in any project)
    export              PDF, PNG and PowerPoint of a state, or of two compared; the project report and the deck carry
                        the operating models too

Anyone on the project reads them; contributors change them; a change to an agreed one makes it a draft again. Every
change is kept (operating_model_events). Rules are here, never in the database (D248).
"""

from __future__ import annotations

import copy as _copy
import io
import json
import re
import textwrap
import uuid
from typing import Any
from xml.sax.saxutils import escape

from sqlalchemy import text

from . import blank_files as bf
from . import project_work as pw
from . import projects as pj
from .metamodel_edit import EditError

_rows, _one = pj._rows, pj._one

KINDS = {"current": "Current state", "transition": "Transition", "target": "Target state"}
STATUSES = {"draft": "Draft", "agreed": "Agreed"}
CADENCES = ["daily", "weekly", "fortnightly", "monthly", "quarterly", "yearly"]
MAX_ITEMS = 60                      # in one area (or lane): a picture still reads
MAX_STATES = 12

# the areas, in the order they are read (key, label, fields [(key, label)], the field that names the item, what it is)
AREAS = [
    ("value", "Value promise", [("text", "What we promise"), ("journey", "Customer journey")], "text",
     "What the customer gets from this part of the organisation, in a line"),
    ("triggers", "Inputs and triggers", [("text", "Input or trigger"), ("source", "Comes from")], "text",
     "What starts the work: a request, an event, a date, a file arriving"),
    ("lanes", "Process flows", [("name", "Lane"), ("owner", "Owner")], "name",
     "The main flow, lane by lane: who does each part, and its steps in order"),
    ("side", "Side path", [("text", "Exception or side path")], "text",
     "What happens off the main flow: exceptions, rework, referrals"),
    ("outputs", "Outputs", [("text", "Output"), ("service_level", "Service level")], "text",
     "What comes out, and the service level it is held to"),
    ("feedback", "Feedback", [("text", "Feedback loop"), ("to", "Feeds back to")], "text",
     "What is learned from the outputs and where it goes back in"),
    ("teams", "Teams", [("name", "Team"), ("count", "People"), ("does", "Does"), ("decides", "Decides")], "name",
     "Who does the work: each team, how many people, what it does and decides"),
    ("forums", "Governance and cadence", [("name", "Forum"), ("cadence", "Cadence"), ("chair", "Chair"), ("decides", "Decides")], "name",
     "The forums and committees, how often they meet, who chairs and what they decide"),
    ("escalation", "Escalation", [("text", "Step"), ("who", "Who"), ("within", "Within")], "text",
     "Where an issue goes when it cannot be settled, step by step"),
    ("fast_track", "Fast track", [("text", "Fast track")], "text",
     "What may skip the queue, and how"),
    ("measures", "Measures", [("name", "Measure"), ("owner", "Owner"), ("current", "Current"), ("target", "Target"), ("cadence", "Reviewed")], "name",
     "The key measures: who owns each, where it is now, the target, how often it is reviewed"),
    ("risks", "Risks and controls", [("risk", "Risk"), ("control", "Control"), ("owner", "Owner")], "risk",
     "What could go wrong and the control that holds it"),
    ("suppliers", "Suppliers", [("name", "Supplier")], "name", "Who the work depends on outside"),
    ("locations", "Locations", [("name", "Location")], "name", "Where the work is done"),
    ("information", "Information", [("name", "Information")], "name", "The information the work uses and makes"),
    ("systems", "Systems", [("name", "System")], "name", "The applications and systems it runs on"),
]
AREA_KEYS = [a[0] for a in AREAS]
LABEL = {a[0]: a[1] for a in AREAS}
FIELDS = {a[0]: [f for f, _l in a[2]] for a in AREAS}
MAIN = {a[0]: a[3] for a in AREAS}
STEPS = "steps"                     # a lane's own steps (an area inside a lane)
CHIPS = {"suppliers", "locations", "information", "systems"}     # may link to a model element
# the usual element types for each chip area (both metamodels' codes); "all" finds any type
LINK_TYPES = {
    "suppliers": ["BusinessActor", "Actor", "Organization", "OrganizationUnit", "Contract"],
    "locations": ["Location", "Facility", "Site"],
    "information": ["DataObject", "DataEntity", "BusinessObject", "LogicalDataComponent", "PhysicalDataComponent"],
    "systems": ["ApplicationComponent", "LogicalApplicationComponent", "PhysicalApplicationComponent", "ApplicationService",
                "SystemSoftware", "Node"],
}

# the starter: a service operation, in our own words (not manufacturing: a request in, a decision and a service out)
STARTER = {
    "value": [{"text": "Requests settled right first time, within the promised time"}],
    "triggers": [{"text": "A customer request", "source": "Web, phone, branch"}, {"text": "A partner's referral", "source": "Partners"},
                 {"text": "A scheduled review", "source": "Calendar"}],
    "lanes": [{"name": "Intake", "owner": "Service desk", "steps": [{"text": "Receive"}, {"text": "Check it is complete"}, {"text": "Register"}]},
              {"name": "Assessment", "owner": "Specialists", "steps": [{"text": "Assess"}, {"text": "Decide"}]},
              {"name": "Fulfilment", "owner": "Operations", "steps": [{"text": "Fulfil"}, {"text": "Tell the customer"}, {"text": "Close"}]}],
    "side": [{"text": "Incomplete: back to the customer for what is missing"}],
    "outputs": [{"text": "Decision and service delivered", "service_level": "5 working days"}],
    "feedback": [{"text": "Customer satisfaction and complaints", "to": "Intake and assessment rules"}],
    "teams": [{"name": "Service desk", "count": "", "does": "Takes requests in", "decides": "Whether it is complete"},
              {"name": "Specialists", "count": "", "does": "Assess", "decides": "The outcome within their mandate"}],
    "forums": [{"name": "Daily stand-up", "cadence": "daily", "chair": "Team lead", "decides": "Today's priorities"},
               {"name": "Operations review", "cadence": "monthly", "chair": "Head of operations", "decides": "Changes to the process"}],
    "escalation": [{"text": "Team lead", "who": "", "within": "1 day"}, {"text": "Head of operations", "who": "", "within": "3 days"}],
    "fast_track": [{"text": "Vulnerable customers go straight to a specialist"}],
    "measures": [{"name": "Time to settle", "owner": "Head of operations", "current": "", "target": "5 days", "cadence": "weekly"},
                 {"name": "Right first time", "owner": "Team lead", "current": "", "target": "95%", "cadence": "monthly"}],
    "risks": [{"risk": "A backlog builds up", "control": "Daily queue check and the fast track", "owner": "Team lead"}],
    "suppliers": [], "locations": [], "information": [], "systems": [],
}
TEMPLATES = {"blank": "Blank: every area empty", "starter": "Starter: a service operation to adjust"}


def _clean(s: Any, n: int = 300) -> str:
    return " ".join(str(s or "").split())[:n]


def _id() -> str:
    return uuid.uuid4().hex[:12]


def _empty() -> dict:
    return {k: [] for k in AREA_KEYS}


def _norm_content(c: Any) -> dict:
    """A content document with every area, every item with an id (and a lane with its steps)."""
    c = c if isinstance(c, dict) else {}
    out = _empty()
    for k in AREA_KEYS:
        for it in c.get(k) or []:
            if not isinstance(it, dict):
                continue
            row = {"id": str(it.get("id") or _id())}
            for f in FIELDS[k]:
                row[f] = _clean(it.get(f), 1000 if f in ("does", "decides", "text", "control", "risk") else 300)
            if k in CHIPS and isinstance(it.get("link"), dict):
                row["link"] = {x: _clean(it["link"].get(x), 300) for x in ("model", "entity", "display_id", "entity_type")}
            if k == "value" and it.get("journey_id"):
                row["journey_id"] = _clean(it.get("journey_id"), 60)
            if k == "lanes":
                row[STEPS] = [{"id": str(s.get("id") or _id()), "text": _clean(s.get("text"), 300)}
                              for s in (it.get(STEPS) or []) if isinstance(s, dict)]
            out[k].append(row)
    return out


def _fresh_ids(c: dict) -> dict:
    """A copy with new ids: a template or a starter is not the same item as anyone else's."""
    c = _norm_content(_copy.deepcopy(c))
    for k in AREA_KEYS:
        for it in c[k]:
            it["id"] = _id()
            for s in it.get(STEPS, []):
                s["id"] = _id()
    return c


def count(c: dict) -> int:
    """How many items a state holds (a lane's steps too)."""
    c = c or {}
    return sum(len(c.get(k) or []) for k in AREA_KEYS) + sum(len(x.get(STEPS) or []) for x in c.get("lanes") or [])


def areas() -> list[dict]:
    """What an operating model is made of, for the screen and the AI."""
    return [{"key": k, "label": label, "fields": [{"key": f, "label": fl} for f, fl in fields], "main": main, "help": h,
             "chips": k in CHIPS, "link_types": LINK_TYPES.get(k, [])} for k, label, fields, main, h in AREAS]


# ---------------------------------------------------------------- reading
def _project(conn, project: Any, user, what: str) -> dict:
    p = pj.project_row(conn, project)
    pw.need(conn, p, user, what)
    return p


def _model(conn, p: dict, mid: str) -> dict:
    m = _one(conn, "SELECT * FROM proj.operating_models WHERE project_id = :p AND guid::text = :g", p=p["id"], g=str(mid))
    if not m:
        raise EditError("No such operating model in this project.", 404)
    return m


def _state(conn, p: dict, sid: str) -> tuple[dict, dict]:
    s = _one(conn, """SELECT s.*, m.guid::text AS model_guid FROM proj.operating_model_states s
                        JOIN proj.operating_models m ON m.id = s.model_id
                       WHERE m.project_id = :p AND s.guid::text = :g""", p=p["id"], g=str(sid))
    if not s:
        raise EditError("No such state of an operating model in this project.", 404)
    return s, _one(conn, "SELECT * FROM proj.operating_models WHERE id = :i", i=s["model_id"])


def _states(conn, model_id: int) -> list[dict]:
    rows = _rows(conn, """SELECT id AS _id, guid::text AS id, kind, name, sort_order, content, changed_by, changed_at
                            FROM proj.operating_model_states WHERE model_id = :m""", m=model_id)
    for r in rows:
        r["content"] = _norm_content(r["content"] if isinstance(r["content"], dict) else json.loads(r["content"] or "{}"))
    return sorted(rows, key=lambda r: ({"current": 0, "transition": 1, "target": 2}[r["kind"]], r["sort_order"], r["_id"]))


def templates(conn) -> list[dict]:
    """The built-in starts and the organisation's own templates."""
    own = _rows(conn, """SELECT guid::text AS id, name, description, from_project, created_by, created_at, content
                           FROM proj.operating_model_templates ORDER BY lower(name)""")
    return ([{"id": k, "name": v, "builtin": True} for k, v in TEMPLATES.items()]
            + [{**{k: v for k, v in t.items() if k != "content"}, "builtin": False, "items": count(t["content"] or {})} for t in own])


def listing(conn, project: Any, user) -> dict:
    """A project's operating models with their states, and what one is made of."""
    p = _project(conn, project, user, "read")
    rows = _rows(conn, """SELECT id AS _id, guid::text AS id, name, description, status, created_by, created_at, changed_by, changed_at
                            FROM proj.operating_models WHERE project_id = :p ORDER BY created_at, id""", p=p["id"])
    for r in rows:
        r["states"] = [{"id": s["id"], "kind": s["kind"], "name": s["name"], "items": count(s["content"])} for s in _states(conn, r["_id"])]
        r.pop("_id")
    return {"models": rows, "areas": areas(), "kinds": KINDS, "statuses": STATUSES, "cadences": CADENCES,
            "templates": templates(conn)}


def get(conn, project: Any, user, mid: str) -> dict:
    """One operating model: its states (each with its areas), and its history."""
    p = _project(conn, project, user, "read")
    m = _model(conn, p, mid)
    return {"id": str(m["guid"]), "name": m["name"], "description": m["description"], "status": m["status"],
            "created_by": m["created_by"], "created_at": m["created_at"], "changed_by": m["changed_by"], "changed_at": m["changed_at"],
            "states": [{k: v for k, v in s.items() if k != "_id"} | {"items": count(s["content"])} for s in _states(conn, m["id"])],
            "journeys": _rows(conn, "SELECT guid::text AS id, name FROM proj.journeys WHERE project_id = :p ORDER BY name", p=p["id"]),
            "history": _rows(conn, "SELECT action, username, at, note FROM proj.operating_model_events WHERE model_id = :m ORDER BY at, id",
                             m=m["id"])}


# ---------------------------------------------------------------- operating models
def _event(conn, mid: int, user, action: str, note: str = "") -> None:
    conn.execute(text("INSERT INTO proj.operating_model_events (model_id, action, username, note) VALUES (:m, :a, :u, :n)"),
                 {"m": mid, "a": action, "u": user.username, "n": _clean(note, 1000)})


def _touch(conn, m: dict, user, action: str, note: str = "") -> str:
    """A change: kept, and an agreed operating model is a draft again."""
    again = m["status"] == "agreed"
    conn.execute(text("UPDATE proj.operating_models SET changed_by = :u, changed_at = now(), status = 'draft' WHERE id = :i"),
                 {"u": user.username, "i": m["id"]})
    _event(conn, m["id"], user, action, note + (" (it was agreed: a draft again)" if again else ""))
    return " It was agreed: it is a draft again." if again else ""


def _start(conn, template: str) -> tuple[dict, str]:
    """The content a new operating model starts from, and how to say so."""
    if template in ("", "blank"):
        return _empty(), ""
    if template == "starter":
        return _fresh_ids(STARTER), "from the starter"
    t = _one(conn, "SELECT name, content FROM proj.operating_model_templates WHERE guid::text = :g", g=str(template))
    if not t:
        raise EditError("Start blank, from the starter, or from one of the organisation's templates.")
    return _fresh_ids(t["content"] or {}), f"from the template {t['name']}"


def create(conn, project: Any, user, data: dict) -> dict:
    """Makes an operating model with its current state: blank, from the starter, or from a template."""
    p = _project(conn, project, user, "contribute")
    name = _clean(data.get("name"), 200)
    if not name:
        raise EditError("Name the operating model.")
    if _one(conn, "SELECT 1 AS x FROM proj.operating_models WHERE project_id = :p AND lower(name) = lower(:n)", p=p["id"], n=name):
        raise EditError(f"The project has an operating model called {name} already.", 409)
    content, note = _start(conn, str(data.get("template") or "blank"))
    m = _one(conn, """INSERT INTO proj.operating_models (project_id, name, description, created_by)
                      VALUES (:p, :n, :d, :u) RETURNING *""", p=p["id"], n=name, d=_clean(data.get("description"), 2000), u=user.username)
    s = _one(conn, """INSERT INTO proj.operating_model_states (model_id, kind, name, sort_order, content, changed_by, changed_at)
                      VALUES (:m, 'current', :n, 0, CAST(:c AS jsonb), :u, now()) RETURNING guid::text AS id""",
             m=m["id"], n=_clean(data.get("state_name"), 120) or KINDS["current"], c=json.dumps(content), u=user.username)
    _event(conn, m["id"], user, "made", note)
    return {"id": str(m["guid"]), "state": s["id"], "message": f"Operating model {name} made" + (f" {note}." if note else ".")}


def change(conn, project: Any, user, mid: str, data: dict) -> dict:
    """Name, description or status (draft | agreed)."""
    p = _project(conn, project, user, "contribute")
    m = _model(conn, p, mid)
    name = _clean(data.get("name", m["name"]), 200)
    status = data.get("status", m["status"])
    if not name:
        raise EditError("Name the operating model.")
    if status not in STATUSES:
        raise EditError("An operating model is a draft or agreed.")
    if name.lower() != m["name"].lower() and _one(conn, """SELECT 1 AS x FROM proj.operating_models
                                                            WHERE project_id = :p AND lower(name) = lower(:n)""", p=p["id"], n=name):
        raise EditError(f"The project has an operating model called {name} already.", 409)
    conn.execute(text("""UPDATE proj.operating_models SET name = :n, description = :d, status = :s, changed_by = :u, changed_at = now()
                          WHERE id = :i"""),
                 {"n": name, "d": _clean(data.get("description", m["description"]), 2000), "s": status, "u": user.username, "i": m["id"]})
    what = [w for w, on in (("renamed", name != m["name"]), ("agreed" if status == "agreed" else "a draft again", status != m["status"]))
            if on]
    _event(conn, m["id"], user, "changed", ", ".join(what))
    return {"id": mid, "message": f"{name}: {', '.join(what) or 'saved'}."}


def delete(conn, project: Any, user, mid: str) -> dict:
    """Removes an operating model with its states and history."""
    p = _project(conn, project, user, "contribute")
    m = _model(conn, p, mid)
    conn.execute(text("DELETE FROM proj.operating_models WHERE id = :i"), {"i": m["id"]})
    return {"id": mid, "message": f"Operating model {m['name']} removed."}


# ---------------------------------------------------------------- states
def add_state(conn, project: Any, user, mid: str, data: dict) -> dict:
    """A new state {kind: current | transition | target, name, from: a state to copy (its items keep their ids)}. There
    is one current state and one target state; transitions as many as needed."""
    p = _project(conn, project, user, "contribute")
    m = _model(conn, p, mid)
    kind = data.get("kind") or "transition"
    if kind not in KINDS:
        raise EditError("A state is the current state, a transition or the target state.")
    have = _states(conn, m["id"])
    if len(have) >= MAX_STATES:
        raise EditError(f"At most {MAX_STATES} states in one operating model.", 409)
    if kind != "transition" and any(s["kind"] == kind for s in have):
        raise EditError(f"It has a {KINDS[kind].lower()} already: add a transition, or change that one.", 409)
    src = next((s for s in have if s["id"] == str(data.get("from") or "")), None)
    if data.get("from") and not src:
        raise EditError("Copy from a state of this operating model.", 404)
    if src is None and have and data.get("from") is None:
        src = have[-1] if kind == "target" else (next((s for s in reversed(have) if s["kind"] != "target"), have[-1]))
    n_tr = sum(s["kind"] == "transition" for s in have)
    name = _clean(data.get("name"), 120) or (f"Transition {n_tr + 1}" if kind == "transition" else KINDS[kind])
    if any(s["name"].lower() == name.lower() for s in have):
        raise EditError(f"It has a state called {name} already.", 409)
    content = _norm_content(src["content"]) if src else _empty()
    order = max([s["sort_order"] for s in have] or [0]) + 1
    s = _one(conn, """INSERT INTO proj.operating_model_states (model_id, kind, name, sort_order, content, changed_by, changed_at)
                      VALUES (:m, :k, :n, :o, CAST(:c AS jsonb), :u, now()) RETURNING guid::text AS id""",
             m=m["id"], k=kind, n=name, o=order, c=json.dumps(content), u=user.username)
    again = _touch(conn, m, user, "state added", f"{name}" + (f", a copy of {src['name']}" if src else ", empty"))
    return {"id": s["id"], "message": f"{name} added" + (f" as a copy of {src['name']}." if src else ", empty.") + again}


def change_state(conn, project: Any, user, sid: str, data: dict) -> dict:
    """A state's name, kind or place among the transitions {name, kind, move: -1 | 1}."""
    p = _project(conn, project, user, "contribute")
    s, m = _state(conn, p, sid)
    have = _states(conn, m["id"])
    name = _clean(data.get("name", s["name"]), 120)
    kind = data.get("kind", s["kind"])
    if not name:
        raise EditError("Name the state.")
    if kind not in KINDS:
        raise EditError("A state is the current state, a transition or the target state.")
    if kind != s["kind"] and kind != "transition" and any(x["kind"] == kind for x in have):
        raise EditError(f"It has a {KINDS[kind].lower()} already.", 409)
    if name.lower() != s["name"].lower() and any(x["name"].lower() == name.lower() for x in have):
        raise EditError(f"It has a state called {name} already.", 409)
    order = s["sort_order"]
    if data.get("move") in (-1, 1) and kind == "transition":
        trans = [x for x in have if x["kind"] == "transition"]
        i = next(n for n, x in enumerate(trans) if x["id"] == str(s["guid"]))
        j = i + int(data["move"])
        if 0 <= j < len(trans):
            other = trans[j]
            conn.execute(text("UPDATE proj.operating_model_states SET sort_order = :o WHERE id = :i"),
                         {"o": order, "i": other["_id"]})
            order = other["sort_order"] if other["sort_order"] != order else order + int(data["move"])
    conn.execute(text("""UPDATE proj.operating_model_states SET name = :n, kind = :k, sort_order = :o, changed_by = :u, changed_at = now()
                          WHERE id = :i"""), {"n": name, "k": kind, "o": order, "u": user.username, "i": s["id"]})
    again = _touch(conn, m, user, "state changed", name)
    return {"id": sid, "message": f"{name} saved.{again}"}


def remove_state(conn, project: Any, user, sid: str) -> dict:
    """Removes a state with its items; the last state stays (remove the operating model instead)."""
    p = _project(conn, project, user, "contribute")
    s, m = _state(conn, p, sid)
    if len(_states(conn, m["id"])) <= 1:
        raise EditError("This is its only state: remove the operating model instead.", 409)
    conn.execute(text("DELETE FROM proj.operating_model_states WHERE id = :i"), {"i": s["id"]})
    again = _touch(conn, m, user, "state removed", s["name"])
    return {"id": sid, "message": f"{s['name']} removed.{again}"}


# ---------------------------------------------------------------- items: every area is a list people add to
def _save(conn, s: dict, content: dict, user) -> None:
    conn.execute(text("""UPDATE proj.operating_model_states SET content = CAST(:c AS jsonb), changed_by = :u, changed_at = now()
                          WHERE id = :i"""), {"c": json.dumps(content), "u": user.username, "i": s["id"]})


def _content(s: dict) -> dict:
    c = s["content"]
    return _norm_content(c if isinstance(c, dict) else json.loads(c or "{}"))


def _area(area: Any) -> str:
    if area == STEPS:
        return STEPS
    if area not in AREA_KEYS:
        raise EditError("Choose the area: " + ", ".join(LABEL.values()) + ", or a lane's steps.")
    return area


def _list_of(content: dict, area: str, lane: Any) -> list[dict]:
    """The list an item lives in: an area, or a lane's steps."""
    if area != STEPS:
        return content[area]
    ln = next((x for x in content["lanes"] if x["id"] == str(lane or "")), None)
    if not ln:
        raise EditError("Choose the lane the step is in.", 404)
    return ln[STEPS]


def _values(conn, p: dict, area: str, data: dict, old: dict | None = None) -> dict:
    """An item's fields from what was sent, checked: its name or text, a whole number of people, a known cadence, a
    linked element of the project's models, a customer journey of the project."""
    fields = ["text"] if area == STEPS else FIELDS[area]
    main = "text" if area == STEPS else MAIN[area]
    row = dict(old or {})
    for f in fields:
        if f in data:
            row[f] = _clean(data.get(f), 1000 if f in ("does", "decides", "text", "control", "risk") else 300)
        row.setdefault(f, "")
    if not row[main]:
        label = "the step" if area == STEPS else dict(next(a[2] for a in AREAS if a[0] == area))[main].lower()
        raise EditError(f"Write {label if label.startswith('the') else 'the ' + label} first: an item needs it.")
    if area == "teams" and row.get("count"):
        if not re.fullmatch(r"\d{1,6}", str(row["count"])):
            raise EditError("How many people is a whole number, e.g. 12.")
    if "cadence" in fields and row.get("cadence"):
        row["cadence"] = row["cadence"].lower()
        if row["cadence"] not in CADENCES:
            raise EditError("The cadence is one of: " + ", ".join(CADENCES) + ".")
    if area in CHIPS and "entity" in data:
        if data.get("entity"):
            from . import journeys as jy
            e = jy._entity(conn, p, str(data["entity"]))
            if not e:
                raise EditError("Link to an element of one of the project's models.", 404)
            row["link"] = {k: str(e.get(k) or "") for k in ("model", "entity", "display_id", "entity_type")}
            if "name" not in data or not _clean(data.get("name")):
                row["name"] = e["name"]
        else:
            row.pop("link", None)
    if area == "value" and "journey_id" in data:
        if data.get("journey_id"):
            j = _one(conn, "SELECT guid::text AS id, name FROM proj.journeys WHERE project_id = :p AND guid::text = :g",
                     p=p["id"], g=str(data["journey_id"]))
            if not j:
                raise EditError("Name a customer journey of this project.", 404)
            row["journey_id"], row["journey"] = j["id"], j["name"]
        else:
            row.pop("journey_id", None)
            row["journey"] = ""
    return row


def add_item(conn, project: Any, user, sid: str, data: dict) -> dict:
    """Adds an item to an area of a state {area, lane (for a step), after (an item's id; else at the end), fields}."""
    p = _project(conn, project, user, "contribute")
    s, m = _state(conn, p, sid)
    area = _area(data.get("area"))
    content = _content(s)
    lst = _list_of(content, area, data.get("lane"))
    if len(lst) >= MAX_ITEMS:
        raise EditError(f"At most {MAX_ITEMS} in one area: the picture would not read.", 409)
    row = {"id": _id(), **_values(conn, p, area, data)}
    if area == "lanes":
        row[STEPS] = []
    at = next((n + 1 for n, x in enumerate(lst) if x["id"] == str(data.get("after") or "")), len(lst))
    lst.insert(at, row)
    _save(conn, s, content, user)
    what = "a step" if area == STEPS else LABEL[area]
    again = _touch(conn, m, user, "item added", f"{s['name']} › {what}: {row.get('text') or row.get('name') or row.get('risk')}")
    return {"id": row["id"], "message": f"Added to {what if area == STEPS else what.lower()} in {s['name']}.{again}"}


def _find(content: dict, area: str, iid: str, lane: Any = None) -> tuple[list[dict], int]:
    if area == STEPS:
        lanes = [x for x in content["lanes"] if not lane or x["id"] == str(lane)]
        for ln in lanes:
            for n, x in enumerate(ln[STEPS]):
                if x["id"] == str(iid):
                    return ln[STEPS], n
    else:
        for n, x in enumerate(content[area]):
            if x["id"] == str(iid):
                return content[area], n
    raise EditError("No such item in this state.", 404)


def change_item(conn, project: Any, user, sid: str, area: str, iid: str, data: dict) -> dict:
    """Changes an item's fields, or moves it up or down its list {move: -1 | 1}, or a step to another lane {lane}."""
    p = _project(conn, project, user, "contribute")
    s, m = _state(conn, p, sid)
    area = _area(area)
    content = _content(s)
    lst, n = _find(content, area, iid)
    row = _values(conn, p, area, data, lst[n])
    lst[n] = row
    note = "changed"
    if data.get("move") in (-1, 1):
        j = n + int(data["move"])
        if 0 <= j < len(lst):
            lst[n], lst[j] = lst[j], lst[n]
            note = "moved"
    if area == STEPS and data.get("lane"):
        to = _list_of(content, STEPS, data["lane"])
        if to is not lst:
            to.append(lst.pop(lst.index(row)))
            note = "moved to another lane"
    _save(conn, s, content, user)
    again = _touch(conn, m, user, f"item {note}", f"{s['name']} › {LABEL.get(area, 'a step')}: {row.get('text') or row.get('name') or row.get('risk')}")
    return {"id": iid, "message": f"{note.capitalize()}.{again}"}


def remove_item(conn, project: Any, user, sid: str, area: str, iid: str) -> dict:
    """Removes an item (a lane with its steps)."""
    p = _project(conn, project, user, "contribute")
    s, m = _state(conn, p, sid)
    area = _area(area)
    content = _content(s)
    lst, n = _find(content, area, iid)
    row = lst.pop(n)
    _save(conn, s, content, user)
    again = _touch(conn, m, user, "item removed", f"{s['name']} › {LABEL.get(area, 'a step')}: {row.get('text') or row.get('name') or row.get('risk')}")
    return {"id": iid, "message": f"Removed.{again}"}


def elements(conn, project: Any, user, area: str, q: str = "") -> dict:
    """Elements of the project's models a supplier, location, information or system chip may link to (the usual types
    for that area; area=all for any type)."""
    from . import journeys as jy
    types = ["all"] if area not in CHIPS else LINK_TYPES[area]
    return jy.elements(conn, project, user, q, types)


# ---------------------------------------------------------------- gaps between two states
def _text(area: str, it: dict) -> str:
    """An item in one line, as the picture and the gap list say it."""
    g = lambda k: (it.get(k) or "").strip()   # noqa: E731
    if area == STEPS:
        return g("text")
    if area == "value":
        return g("text") + (f" (journey: {g('journey')})" if g("journey") else "")
    if area == "triggers":
        return g("text") + (f" ← {g('source')}" if g("source") else "")
    if area == "lanes":
        return g("name") + (f" ({g('owner')})" if g("owner") else "")
    if area == "outputs":
        return g("text") + (f" · {g('service_level')}" if g("service_level") else "")
    if area == "feedback":
        return g("text") + (f" → {g('to')}" if g("to") else "")
    if area == "teams":
        head = g("name") + (f" ({g('count')})" if g("count") else "")
        return head + (f": {g('does')}" if g("does") else "") + (f"; decides {g('decides')}" if g("decides") else "")
    if area == "forums":
        bits = [b for b in (g("cadence"), f"chair {g('chair')}" if g("chair") else "") if b]
        return g("name") + (f" · {' · '.join(bits)}" if bits else "") + (f": {g('decides')}" if g("decides") else "")
    if area == "escalation":
        bits = [b for b in (g("who"), f"within {g('within')}" if g("within") else "") if b]
        return g("text") + (f" ({', '.join(bits)})" if bits else "")
    if area == "measures":
        now = f"{g('current') or '?'} → {g('target')}" if g("target") else g("current")
        bits = [b for b in (g("owner"), g("cadence")) if b]
        return g("name") + (f": {now}" if now else "") + (f" ({', '.join(bits)})" if bits else "")
    if area == "risks":
        return g("risk") + (f" → {g('control')}" if g("control") else "") + (f" ({g('owner')})" if g("owner") else "")
    return g("name") or g("text")


def _same(area: str, a: dict, b: dict) -> bool:
    keys = ["text"] if area == STEPS else FIELDS[area]
    return all((a.get(k) or "") == (b.get(k) or "") for k in keys) and (a.get("link") or {}).get("entity") == (b.get("link") or {}).get("entity")


def diff(a: dict, b: dict) -> dict:
    """From state a to state b, item by item (by the id each item keeps in every copy): {marks: {key: added | changed
    | removed}, gaps: [{key, area, label, change, text, was, lane}], counts}. A key is "<area>:<id>" (a step:
    "steps:<id>"). Removed items are not in b: the gap says what they were."""
    a, b = _norm_content(a), _norm_content(b)
    gaps, marks = [], {}

    def walk(area: str, la: list[dict], lb: list[dict], lane: str = "") -> None:
        old = {x["id"]: x for x in la}
        new = {x["id"]: x for x in lb}
        for x in lb:
            key = f"{area}:{x['id']}"
            if x["id"] not in old:
                gaps.append({"key": key, "area": area, "label": LABEL.get(area, "Steps"), "change": "added", "text": _text(area, x),
                             "was": "", "lane": lane})
                marks[key] = "added"
            elif not _same(area, old[x["id"]], x):
                gaps.append({"key": key, "area": area, "label": LABEL.get(area, "Steps"), "change": "changed", "text": _text(area, x),
                             "was": _text(area, old[x["id"]]), "lane": lane})
                marks[key] = "changed"
        for x in la:
            if x["id"] not in new:
                key = f"{area}:{x['id']}"
                gaps.append({"key": key, "area": area, "label": LABEL.get(area, "Steps"), "change": "removed", "text": _text(area, x),
                             "was": "", "lane": lane})
                marks[key] = "removed"

    for k in AREA_KEYS:
        walk(k, a[k], b[k])
    by_a = {x["id"]: x for x in a["lanes"]}
    for ln in b["lanes"]:
        walk(STEPS, (by_a.get(ln["id"]) or {}).get(STEPS, []), ln[STEPS], ln["name"])
    for ln in a["lanes"]:
        if ln["id"] not in {x["id"] for x in b["lanes"]}:
            walk(STEPS, ln[STEPS], [], ln["name"])
    counts = {c: sum(g["change"] == c for g in gaps) for c in ("added", "changed", "removed")}
    return {"gaps": gaps, "marks": marks, "counts": counts}


def _pair(conn, p: dict, m: dict, a: str, b: str) -> tuple[dict, dict]:
    have = {s["id"]: s for s in _states(conn, m["id"])}
    if str(a) not in have or str(b) not in have:
        raise EditError("Compare two states of this operating model.", 404)
    if str(a) == str(b):
        raise EditError("Compare two different states.")
    return have[str(a)], have[str(b)]


def gaps(conn, project: Any, user, mid: str, a: str, b: str) -> dict:
    """What changes from state a to state b: the gaps, and the marks for the picture of b."""
    p = _project(conn, project, user, "read")
    m = _model(conn, p, mid)
    sa, sb = _pair(conn, p, m, a, b)
    return {"from": {"id": sa["id"], "name": sa["name"], "kind": sa["kind"]}, "to": {"id": sb["id"], "name": sb["name"], "kind": sb["kind"]},
            **diff(sa["content"], sb["content"])}


def gaps_to_tasks(conn, project: Any, user, mid: str, data: dict) -> dict:
    """The gaps chosen {from, to, keys: [...], assigned_to} become tasks of the project, one each (never by themselves)."""
    from . import project_tasks as pt
    p = _project(conn, project, user, "contribute")
    m = _model(conn, p, mid)
    sa, sb = _pair(conn, p, m, data.get("from") or "", data.get("to") or "")
    keys = [str(k) for k in (data.get("keys") or [])]
    if not keys:
        raise EditError("Choose the gaps to make tasks of.")
    found = {g["key"]: g for g in diff(sa["content"], sb["content"])["gaps"]}
    chosen = [found[k] for k in keys if k in found]
    if not chosen:
        raise EditError("Those gaps are not between these two states any more: compare them again.", 409)
    verb = {"added": "Bring in", "changed": "Change", "removed": "Retire"}
    made = 0
    for g in chosen:
        where = g["label"] + (f" ({g['lane']})" if g["lane"] else "")
        title = f"{m['name']}: {verb[g['change']]} {where.lower()}: {g['text']}"[:300]
        notes = (f"<p>Operating model <b>{escape(m['name'])}</b>, from {escape(sa['name'])} to {escape(sb['name'])}.</p>"
                 f"<p>{escape(where)}: {escape(g['change'])}.</p>"
                 + (f"<p>Was: {escape(g['was'])}</p><p>Becomes: {escape(g['text'])}</p>" if g["change"] == "changed" else ""))
        pt.add(conn, p["guid"], user, {"title": title, "notes_html": notes, "assigned_to": data.get("assigned_to") or ""})
        made += 1
    _event(conn, m["id"], user, "gaps made tasks", f"{made} from {sa['name']} to {sb['name']}")
    return {"made": made, "message": f"{made} task{'s' if made != 1 else ''} made from the gaps: see the Tasks tab."}


# ---------------------------------------------------------------- copies and templates
def copy(conn, project: Any, user, mid: str, data: dict) -> dict:
    """A copy of the whole operating model in this project {name} (or another {project}), states and items with them
    (new ids: the copy is a model of its own)."""
    p = _project(conn, project, user, "read")
    m = _model(conn, p, mid)
    to = pj.project_row(conn, data.get("project")) if data.get("project") else p
    pw.need(conn, to, user, "contribute")
    name = _clean(data.get("name"), 200) or (m["name"] if to["id"] != p["id"] else f"{m['name']} (copy)")
    if _one(conn, "SELECT 1 AS x FROM proj.operating_models WHERE project_id = :p AND lower(name) = lower(:n)", p=to["id"], n=name):
        raise EditError(f"{to['name']} has an operating model called {name} already.", 409)
    new = _one(conn, """INSERT INTO proj.operating_models (project_id, name, description, created_by)
                        VALUES (:p, :n, :d, :u) RETURNING *""", p=to["id"], n=name, d=m["description"], u=user.username)
    for s in _states(conn, m["id"]):
        conn.execute(text("""INSERT INTO proj.operating_model_states (model_id, kind, name, sort_order, content, changed_by, changed_at)
                             VALUES (:m, :k, :n, :o, CAST(:c AS jsonb), :u, now())"""),
                     {"m": new["id"], "k": s["kind"], "n": s["name"], "o": s["sort_order"], "c": json.dumps(s["content"]), "u": user.username})
    _event(conn, new["id"], user, "made", f"a copy of {m['name']}" + (f" in {p['name']}" if to["id"] != p["id"] else ""))
    return {"id": str(new["guid"]), "message": f"{name} made" + (f" in {to['name']}." if to["id"] != p["id"] else ".")}


def save_template(conn, project: Any, user, mid: str, data: dict) -> dict:
    """A state saved as one of the organisation's templates {state, name, description} (any project can start from it)."""
    p = _project(conn, project, user, "contribute")
    m = _model(conn, p, mid)
    have = {s["id"]: s for s in _states(conn, m["id"])}
    s = have.get(str(data.get("state") or ""))
    if not s:
        raise EditError("Choose the state to save as a template.")
    name = _clean(data.get("name"), 120)
    if not name:
        raise EditError("Name the template.")
    if name.lower() in {v.split(":")[0].lower() for v in TEMPLATES.values()} or _one(
            conn, "SELECT 1 AS x FROM proj.operating_model_templates WHERE lower(name) = lower(:n)", n=name):
        raise EditError(f"There is a template called {name} already.", 409)
    t = _one(conn, """INSERT INTO proj.operating_model_templates (name, description, content, from_project, created_by)
                      VALUES (:n, :d, CAST(:c AS jsonb), :p, :u) RETURNING guid::text AS id""",
             n=name, d=_clean(data.get("description"), 2000), c=json.dumps(s["content"]), p=p["name"], u=user.username)
    _event(conn, m["id"], user, "saved as a template", f"{s['name']} as {name}")
    return {"id": t["id"], "message": f"Template {name} saved: any project can start an operating model from it."}


def delete_template(conn, user, tid: str) -> dict:
    """Removes one of the organisation's templates: the person who saved it, or a Super Admin."""
    from . import permissions as perms
    t = _one(conn, "SELECT * FROM proj.operating_model_templates WHERE guid::text = :g", g=str(tid))
    if not t:
        raise EditError("No such template.", 404)
    if t["created_by"].lower() != user.username.lower() and perms.SUPER_ADMIN not in user.roles:
        raise EditError(f"Only {t['created_by']}, who saved it, or a Super Admin removes this template.", 403)
    conn.execute(text("DELETE FROM proj.operating_model_templates WHERE id = :i"), {"i": t["id"]})
    return {"id": tid, "message": f"Template {t['name']} removed (operating models made from it keep what they have)."}


def list_templates(conn, user) -> dict:
    """The templates a new operating model may start from."""
    return {"templates": templates(conn)}


# ---------------------------------------------------------------- the project report and the deck
def report_section(conn, p: dict) -> list[dict]:
    """Each operating model in a few lines for the project report and the deck: its states, the count of items in each,
    and what changes from the current state to the target."""
    out = []
    for m in _rows(conn, "SELECT * FROM proj.operating_models WHERE project_id = :p ORDER BY created_at, id", p=p["id"]):
        states = _states(conn, m["id"])
        cur = next((s for s in states if s["kind"] == "current"), None)
        tgt = next((s for s in states if s["kind"] == "target"), None)
        row = {"id": str(m["guid"]), "name": m["name"], "status": m["status"], "description": m["description"],
               "states": [{"name": s["name"], "kind": s["kind"], "items": count(s["content"])} for s in states]}
        if cur and tgt:
            d = diff(cur["content"], tgt["content"])
            row["changes"] = d["counts"]
            row["gaps"] = [f"{g['label']}: {g['change']} {g['text']}" for g in d["gaps"][:25]]
        last = tgt or (states[-1] if states else None)
        if last:
            c = last["content"]
            row["value"] = [x["text"] for x in c["value"]]
            row["teams"] = [_text("teams", x) for x in c["teams"]]
            row["forums"] = [_text("forums", x) for x in c["forums"]]
            row["measures"] = [_text("measures", x) for x in c["measures"]]
        out.append(row)
    return out


# ---------------------------------------------------------------- the picture: one layout, three renderers
W, H = 1600, 1000                  # the page, in layout units (a 16:10 board)
# (area, title, x, y, w, h, colour): the agreed look (6 Dec 2026): inputs, flow and outputs in the middle, teams top
# left, governance top right, escalation bottom left, measures and risks beside it, the footers along the foot
BOXES = [
    ("value", "Value promise", 20, 74, 1560, 46, "1F5FB8"),
    ("teams", "Teams", 20, 128, 770, 170, "2E7D6B"),
    ("forums", "Governance and cadence", 810, 128, 770, 170, "6F42C1"),
    ("triggers", "Inputs and triggers", 20, 306, 270, 330, "8A5A00"),
    ("lanes", "Process flows", 300, 306, 1000, 270, "1F5FB8"),
    ("side", "Side path", 300, 582, 1000, 54, "8A96A3"),
    ("outputs", "Outputs", 1310, 306, 270, 330, "1A7F37"),
    ("feedback", "Feedback", 20, 644, 1560, 44, "8A5A00"),
    ("escalation", "Escalation and fast track", 20, 696, 500, 200, "CF222E"),
    ("measures", "Measures", 530, 696, 540, 200, "0969DA"),
    ("risks", "Risks and controls", 1080, 696, 500, 200, "9A6700"),
    ("suppliers", "Suppliers", 20, 904, 380, 80, "57606A"),
    ("locations", "Locations", 413, 904, 380, 80, "57606A"),
    ("information", "Information", 806, 904, 380, 80, "57606A"),
    ("systems", "Systems", 1200, 904, 380, 80, "57606A"),
]
ORANGE = "D9822B"
FONT = 11                          # units
LINE = 14


def _wrap(s: str, width: float, size: float = FONT) -> list[str]:
    per = max(8, int(width / (size * 0.52)))
    return textwrap.wrap(s, per) or [""]


def _line_items(area: str, items: list[dict], marks: dict, removed: list[dict]) -> list[tuple[str, str]]:
    """The lines of an area: (text, state), the removed ones (from the other state) last, struck through."""
    out = []
    for n, it in enumerate(items, start=1):
        t = _text(area, it)
        if area == "escalation":
            t = f"{n}. {t}"
        out.append((t, marks.get(f"{area}:{it['id']}", "")))
    out += [(_text(area, it), "removed") for it in removed]
    return out


def view(conn, project: Any, user, mid: str, state: str = "", other: str = "") -> dict:
    """What a picture shows: a state, or a state compared with another (other: the state it is compared from)."""
    g = get(conn, project, user, mid)
    states = {s["id"]: s for s in g["states"]}
    s = states.get(str(state)) or (g["states"][-1] if not state else None)
    if not s:
        raise EditError("Choose a state of this operating model.", 404)
    marks: dict = {}
    removed: dict[str, list] = {}
    subtitle = f"{KINDS[s['kind']]}: {s['name']} · {STATUSES[g['status']]}"
    if other:
        o = states.get(str(other))
        if not o or o["id"] == s["id"]:
            raise EditError("Compare with another state of this operating model.", 404)
        d = diff(o["content"], s["content"])
        marks = d["marks"]
        old = _norm_content(o["content"])
        for k in AREA_KEYS:
            removed[k] = [x for x in old[k] if marks.get(f"{k}:{x['id']}") == "removed"]
        removed["steps_by_lane"] = {ln["id"]: [x for x in ln[STEPS] if marks.get(f"steps:{x['id']}") == "removed"] for ln in old["lanes"]}
        c = d["counts"]
        subtitle += f" · compared with {o['name']}: {c['added']} added, {c['changed']} changed, {c['removed']} removed (orange)"
    return {"title": g["name"], "subtitle": subtitle, "content": _norm_content(s["content"]), "marks": marks, "removed": removed}


def layout(v: dict) -> list[dict]:
    """The picture as boxes of lines, in layout units: {x, y, w, h, title, colour, lines: [(text, state, bold)]}."""
    c, marks, removed = v["content"], v["marks"], v["removed"]
    out = [{"x": 20, "y": 14, "w": 1560, "h": 52, "title": "", "colour": "", "head": True,
            "lines": [(v["title"], "", True), (v["subtitle"], "", False)]}]
    for area, title, x, y, w, h, colour in BOXES:
        lines: list[tuple[str, str, bool]] = []
        if area == "lanes":
            gone_lanes = removed.get("lanes", [])
            for ln in c["lanes"] + gone_lanes:
                st = "removed" if ln in gone_lanes else marks.get(f"lanes:{ln['id']}", "")
                lines.append((_text("lanes", ln), st, True))
                if st == "removed":
                    steps = [(x_["text"], "removed") for x_ in ln[STEPS]]
                else:
                    steps = [(x_["text"], marks.get(f"steps:{x_['id']}", "")) for x_ in ln[STEPS]]
                    steps += [(x_["text"], "removed") for x_ in removed.get("steps_by_lane", {}).get(ln["id"], [])]
                if steps and not any(s_ for _t, s_ in steps):
                    lines += [(part, "", False) for part in _wrap("  →  ".join(t for t, _s in steps), w - 24)]
                else:
                    for t, s_ in steps:
                        lines += [(("• " if i == 0 else "  ") + part, s_, False) for i, part in enumerate(_wrap(t, w - 24))]
        else:
            items = _line_items(area, c[area], marks, removed.get(area, []))
            if area == "escalation":
                items += [(f"Fast track: {_text('fast_track', it)}", marks.get(f"fast_track:{it['id']}", "")) for it in c["fast_track"]]
                items += [(f"Fast track: {_text('fast_track', it)}", "removed") for it in removed.get("fast_track", [])]
            if area in CHIPS:
                items = [("  ·  ".join(t for t, s_ in items if not s_), "")] if items and not any(s_ for _t, s_ in items) else items
            plain = area in CHIPS or area in ("value", "feedback", "side")
            for t, s_ in items:
                lines += [(part if plain else ("• " if i == 0 else "  ") + part, s_, False) for i, part in enumerate(_wrap(t, w - 24))]
        room = int((h - 26) // LINE)
        if len(lines) > room:
            lines = lines[:max(0, room - 1)] + [(f"… and {len(lines) - room + 1} more lines", "", False)]
        out.append({"x": x, "y": y, "w": w, "h": h, "title": title, "colour": colour, "lines": lines, "area": area})
    return out


def _hex(h: str) -> tuple[int, int, int]:
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _pdf(v: dict) -> bytes:
    from reportlab.lib.pagesizes import A3, landscape
    from reportlab.pdfgen import canvas as rl
    pw_, ph = landscape(A3)
    k = min((pw_ - 40) / W, (ph - 40) / H)
    ox, oy = (pw_ - W * k) / 2, (ph - H * k) / 2
    buf = io.BytesIO()
    c = rl.Canvas(buf, pagesize=(pw_, ph))
    c.setTitle(v["title"])
    X = lambda x: ox + x * k            # noqa: E731
    Y = lambda y: ph - oy - y * k       # noqa: E731
    for b in layout(v):
        if not b.get("head"):
            r, g_, bl = (n / 255 for n in _hex(b["colour"]))
            c.setStrokeColorRGB(r, g_, bl)
            c.setFillColorRGB(1, 1, 1)
            c.roundRect(X(b["x"]), Y(b["y"] + b["h"]), b["w"] * k, b["h"] * k, 4, stroke=1, fill=1)
            c.setFillColorRGB(r, g_, bl)
            c.setFont("Helvetica-Bold", 12 * k)
            c.drawString(X(b["x"] + 8), Y(b["y"] + 16), b["title"])
        y = b["y"] + (34 if not b.get("head") else 24)
        for t, st, bold in b["lines"]:
            size = (22 if b.get("head") and bold else 13 if b.get("head") else FONT) * k
            colour = ORANGE if st else "1F2328"
            c.setFillColorRGB(*(n / 255 for n in _hex(colour)))
            c.setFont("Helvetica-Bold" if bold or st == "added" else "Helvetica", size)
            label = t + ({"added": "  (new)", "changed": "  (changed)", "removed": "  (gone)"}.get(st, ""))
            c.drawString(X(b["x"] + 10), Y(y), label)
            if st == "removed":
                c.setStrokeColorRGB(*(n / 255 for n in _hex(ORANGE)))
                wid = c.stringWidth(t, "Helvetica", size)
                c.line(X(b["x"] + 10), Y(y) + size * 0.35, X(b["x"] + 10) + wid, Y(y) + size * 0.35)
            y += 30 if b.get("head") and bold else LINE
    c.save()
    return buf.getvalue()


def _png(v: dict, scale: int = 2) -> bytes:
    from PIL import Image, ImageDraw, ImageFont

    def font(size: float, bold: bool = False):
        for name in (("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), ("Arial Bold.ttf" if bold else "Arial.ttf")):
            try:
                return ImageFont.truetype(name, int(size * scale))
            except Exception:  # noqa: BLE001 - not this font here: the next
                continue
        return ImageFont.load_default(size=int(size * scale))
    img = Image.new("RGB", (W * scale, H * scale), "white")
    d = ImageDraw.Draw(img)
    for b in layout(v):
        if not b.get("head"):
            col = _hex(b["colour"])
            d.rounded_rectangle([b["x"] * scale, b["y"] * scale, (b["x"] + b["w"]) * scale, (b["y"] + b["h"]) * scale],
                                radius=6 * scale, outline=col, width=2 * scale)
            d.text(((b["x"] + 8) * scale, (b["y"] + 5) * scale), b["title"], fill=col, font=font(12, True))
        y = b["y"] + (24 if not b.get("head") else 2)
        for t, st, bold in b["lines"]:
            size = 22 if b.get("head") and bold else 13 if b.get("head") else FONT
            f = font(size, bold or st == "added")
            colour = _hex(ORANGE) if st else (31, 35, 40)
            label = t + ({"added": "  (new)", "changed": "  (changed)", "removed": "  (gone)"}.get(st, ""))
            d.text(((b["x"] + 10) * scale, y * scale), label, fill=colour, font=f)
            if st == "removed":
                wid = d.textlength(t, font=f)
                mid = (y + size * 0.6) * scale
                d.line([((b["x"] + 10) * scale, mid), ((b["x"] + 10) * scale + wid, mid)], fill=colour, width=scale)
            y += 30 if b.get("head") and bold else LINE
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def _pptx(v: dict) -> bytes:
    """One 16:9 slide: a rounded box per area, its lines as paragraphs; differences orange, the removed struck through."""
    kx, ky = 12192000 / W, 6858000 / H
    shapes, sid = [], 1

    def run(t, colour="1F2328", strike=False, bold=False, sz=700):
        b = ' b="1"' if bold else ""
        s = ' strike="sngStrike"' if strike else ""
        return (f'<a:r><a:rPr lang="en-GB" sz="{sz}"{b}{s}><a:solidFill><a:srgbClr val="{colour}"/></a:solidFill></a:rPr>'
                f'<a:t>{escape(t)}</a:t></a:r>')
    for b in layout(v):
        sid += 1
        line = "FFFFFF" if b.get("head") else b["colour"]
        paras = [] if b.get("head") else [f'<a:p>{run(b["title"], b["colour"], bold=True, sz=800)}</a:p>']
        for t, st, bold in b["lines"]:
            sz = 2000 if b.get("head") and bold else 1100 if b.get("head") else 650
            tag = {"added": " (new)", "changed": " (changed)", "removed": " (gone)"}.get(st, "")
            paras.append(f"<a:p>{run(t, ORANGE if st else '1F2328', st == 'removed', bold or st == 'added', sz)}"
                         + (run(tag, ORANGE, sz=sz) if tag else "") + "</a:p>")
        shapes.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{escape(b["title"] or "Title")}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                      f'<p:spPr><a:xfrm><a:off x="{int(b["x"] * kx)}" y="{int(b["y"] * ky)}"/><a:ext cx="{int(b["w"] * kx)}" cy="{int(b["h"] * ky)}"/></a:xfrm>'
                      '<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 4000"/></a:avLst></a:prstGeom>'
                      '<a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>'
                      f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln></p:spPr>'
                      '<p:txBody><a:bodyPr wrap="square" lIns="54864" tIns="27432" rIns="54864" bIns="27432" anchor="t">'
                      '<a:normAutofit fontScale="85000" lnSpcReduction="10000"/></a:bodyPr><a:lstStyle/>' + "".join(paras) + "</p:txBody></p:sp>")
    return bf.pptx_slide(v["title"], "".join(shapes))


def export(conn, project: Any, user, mid: str, fmt: str, state: str = "", other: str = "") -> tuple[bytes, str, str]:
    """A state (or a state compared with another) as PDF, PNG or PowerPoint, with its file name and type."""
    if fmt not in ("pdf", "png", "pptx"):
        raise EditError("Export as pdf, png or pptx.")
    v = view(conn, project, user, mid, state, other)
    name = bf.file_name(f"{v['title']} {v['subtitle'].split(' · ')[0].replace(':', '')}", fmt)
    if fmt == "pdf":
        return _pdf(v), name, "application/pdf"
    if fmt == "png":
        return _png(v), name, "image/png"
    return _pptx(v), name, "application/vnd.openxmlformats-officedocument.presentationml.presentation"
