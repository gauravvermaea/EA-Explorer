"""Architecture trade-offs in a project (D1263; owner, 22 Dec 2026, 08:34 and 08:49): "a trade off screen for helping come
to architecture tradeoff. A project can have one or more trade offs for various architecture alternates".

A **trade-off** settles one architecture question, in four steps (TOGAF's architecture alternatives and trade-offs
technique: the criteria come from the vision, principles and requirements; the options are weighed against them; one is
chosen or features of several are combined; the stakeholders sign it off):

1. **The question and its criteria**: the question being decided, what is traded off, the key question or sponsor's ask
   it answers, the ADM phase; the criteria for selection, each weighted 1 to 5 and traced to where it comes from.
2. **The options**: each with what it is, an estimate, a view that shows it, pros and cons, a score of 1 to 5 on each
   criterion (4 or 5 supports it, 3 partly, 1 or 2 does not), and what it satisfies, partly satisfies or goes against.
3. **Compare**: the criteria side by side with each option's weighted score (weight times score), and what each option
   satisfies; downloaded as Excel.
4. **The decision**: what is selected (one option, or parts of several), and for each selected option the criteria it is
   taken for (none ticked: all of them); what the selection meets (the best score among the options taken for a
   criterion: Met, Partly, Not met) and which vision, principles, requirements, asks and key questions it meets; why it
   was selected, its consequences, notes; then the sign-off.

What an option or a criterion points to is one of the project's own items (KINDS): its vision (the Goal and Outcome
entities of its home model), its principles, the Requirement and Constraint elements of its models, the sponsor's asks
and its key questions; each kept with its name as it was, and marked gone when the project no longer has it.

**Sign-off** is the project's own, through its Governance log (eax/governance.py): sent, the trade-off becomes an
Architecture Decision Record (its template filled from the trade-off) sent to the project's sign-off people with the
project's quorum; a sign-off person approves or rejects there or here; a contributor records a decision taken outside
(a reason or a file). Approved, the trade-off is locked; changed while waiting, the request is withdrawn and it is sent
again. Not met and partly met are warnings only (D48): nothing is blocked.

Who: anyone on the project reads; contributors change (not the Stakeholder or the Project Manager); a sign-off person
decides. What can be abused: an option or criterion pointing to an item of another project or a model outside the
project (refused: only the project's own items are offered and taken, so no name of another model is ever read); a score
or weight outside 1 to 5 (refused); very long text (cut to its length); a trade-off changed after it was signed off
(refused while its record is approved). No rule lives in the database (D248).
"""

from __future__ import annotations

import json
import re
import uuid
from typing import Any

from sqlalchemy import text

from . import projects as pj
from .metamodel_edit import EditError

_rows, _one = pj._rows, pj._one

KINDS = {"vision": "Vision", "principle": "Principle", "requirement": "Requirement", "ask": "Ask", "question": "Key question"}
ANSWERS = ("question", "ask")                 # what a trade-off answers: a key question or a sponsor's ask
EFFECTS = {"satisfies": "Satisfies", "partly": "Partly", "against": "Goes against"}
MAX_CRITERIA, MAX_OPTIONS, MAX_LIST = 30, 12, 20
LETTERS = "ABCDEFGHIJKL"
STATUSES = {"open": "Open: add options", "weighed": "Options weighed", "decided": "Decided, not sent for sign-off",
            "waiting": "Waiting for sign-off", "rejected": "Sign-off rejected", "signed_off": "Signed off"}
ADR = "Architecture Decision Record"


# ---------------------------------------------------------------- plain words
def _text(v: Any, n: int) -> str:
    return " ".join(str(v or "").split())[:n] if n <= 300 else str(v or "").strip()[:n]


def score_label(score: int | None) -> str:
    """A score's word: 4 or 5 supports the criterion, 3 partly, 1 or 2 does not."""
    if score is None:
        return "not scored"
    return "supports" if score >= 4 else "partly" if score == 3 else "does not"


def result_of(score: int | None) -> str:
    """What the selection does for a criterion, from the score of the option taken for it: met, partly, not met."""
    if score is None:
        return "not met"
    return "met" if score >= 4 else "partly" if score == 3 else "not met"


def _int(v: Any, what: str, empty_ok: bool = False) -> int | None:
    if v in (None, "") and empty_ok:
        return None
    try:
        if isinstance(v, bool) or (isinstance(v, float) and not v.is_integer()):
            raise ValueError
        n = int(v)
        if not isinstance(v, (int, float)) and str(n) != str(v).strip():
            raise ValueError
    except (TypeError, ValueError) as exc:
        raise EditError(f"{what} is a whole number from 1 to 5.") from exc
    if not 1 <= n <= 5:
        raise EditError(f"{what} is from 1 to 5.")
    return n


def _new_id(prefix: str) -> str:
    return prefix + uuid.uuid4().hex[:8]


def _keep_id(given: Any, prefix: str, used: set[str]) -> str:
    """A criterion's or option's own id: the one sent when it is a short plain key not used twice (so options sent with
    their criteria in one call can name them), else a new one. Only a key inside the trade-off: it reaches nothing else."""
    g = str(given or "").strip()
    return g if re.fullmatch(r"[A-Za-z0-9_-]{1,40}", g) and g not in used else _new_id(prefix)


# ---------------------------------------------------------------- what may be linked
def _asks(p: dict) -> list[str]:
    a = p.get("sponsor_asks")
    if isinstance(a, str):
        try:
            a = json.loads(a or "[]")
        except ValueError:
            a = []
    return [_text(x.get("ask"), 500) for x in (a or []) if isinstance(x, dict) and _text(x.get("ask"), 500)]


def choices(conn, p: dict) -> dict[str, list[dict]]:
    """The project's own items an option or a criterion may point to, kind -> [{ref, label, detail}]: its vision (goals
    and outcomes), principles, the Requirement and Constraint elements of its models, the sponsor's asks, its key
    questions. Nothing outside the project is read."""
    from . import project_work as pw
    vision = []
    for g in pw.goals(conn, p):
        if g.get("id"):
            vision.append({"ref": g["id"], "label": g["name"], "detail": "Goal"})
        for o in g.get("outcomes") or []:
            vision.append({"ref": o["id"], "label": o["name"], "detail": "Outcome" + (f" of {g['name']}" if g.get("id") else "")})
    principles = [{"ref": str(r["id"]), "label": " ".join(x for x in (r["code"], r["name"]) if x), "detail": r["area"] or ""}
                  for r in _rows(conn, "SELECT id, code, name, coalesce(area, '') AS area FROM proj.principles WHERE project_id = :p ORDER BY sort_order, name",
                                 p=p["id"])]
    models = [r["g"] for r in _rows(conn, "SELECT model_guid::text AS g FROM proj.project_models WHERE project_id = :p", p=p["id"])]
    reqs = []
    if models:
        reqs = [{"ref": r["id"], "label": " ".join(x for x in (r["display_id"], r["name"]) if x), "detail": f"{r['type']} in {r['model']}"}
                for r in _rows(pj.core(conn), """SELECT e.guid::text AS id, coalesce(e.display_id, '') AS display_id, e.name,
                                                        t.name AS type, m.name AS model
                                                   FROM core.entities e JOIN core.entity_types t ON t.id = e.entity_type_id
                                                   JOIN core.models m ON m.id = e.model_id
                                                  WHERE m.guid = ANY (CAST(:ms AS uuid[])) AND NOT e.is_deleted
                                                    AND t.code IN ('Requirement', 'Constraint')
                                                  ORDER BY m.name, e.display_id, e.name LIMIT 2000""", ms=models)]
    asks = [{"ref": a, "label": a, "detail": "the sponsor's ask"} for a in _asks(p)]
    qs = [{"ref": r["g"], "label": f"Q{n} {r['question']}", "detail": r["status"]}
          for n, r in enumerate(_rows(conn, """SELECT guid::text AS g, question, status FROM proj.key_questions WHERE project_id = :p
                                                ORDER BY sort_order, id""", p=p["id"]), start=1)]
    return {"vision": vision, "principle": principles, "requirement": reqs, "ask": asks, "question": qs}


def _known(items: dict[str, list[dict]]) -> dict[str, dict[str, str]]:
    return {k: {x["ref"]: x["label"] for x in v} for k, v in items.items()}


def clean_ref(x: Any, known: dict[str, dict[str, str]], kinds: tuple[str, ...] = tuple(KINDS), effect: bool = False,
              before: dict[tuple[str, str], dict] | None = None) -> dict:
    """One pointer to a project item {kind, ref, label[, effect]}: refused when it is not the project's. One the project no
    longer has but the trade-off already held is kept as it was (marked gone when read), so nothing is lost silently."""
    if not isinstance(x, dict):
        raise EditError("A link is {kind, ref}.")
    kind, ref = str(x.get("kind") or "").strip(), str(x.get("ref") or "").strip()[:500]
    if kind not in kinds:
        raise EditError(f"A link is to one of: {', '.join(KINDS[k].lower() for k in kinds)}.")
    label = known.get(kind, {}).get(ref)
    if label is None:
        was = (before or {}).get((kind, ref))
        if not was:
            raise EditError(f"No such {KINDS[kind].lower()} in this project: {ref or '(none)'}.")
        label = was.get("label") or ref
    out = {"kind": kind, "ref": ref, "label": _text(label, 300)}
    if effect:
        e = str(x.get("effect") or "satisfies").strip()
        if e not in EFFECTS:
            raise EditError("A link satisfies, partly satisfies or goes against: satisfies, partly or against.")
        out["effect"] = e
    return out


def _refs(items: Any, known, kinds=tuple(KINDS), effect=False, before=None, what="links") -> list[dict]:
    if items in (None, ""):
        return []
    if not isinstance(items, list):
        raise EditError(f"The {what} are a list.")
    out, seen = [], set()
    for x in items[:100]:
        r = clean_ref(x, known, kinds, effect, before)
        if (r["kind"], r["ref"]) not in seen:
            seen.add((r["kind"], r["ref"]))
            out.append(r)
    return out


def _before_refs(*lists) -> dict[tuple[str, str], dict]:
    out = {}
    for lst in lists:
        for r in lst or []:
            out[(r.get("kind"), r.get("ref"))] = r
    return out


# ---------------------------------------------------------------- cleaning what the screen sends
def clean_criteria(items: Any, known, before: list[dict] | None = None) -> list[dict]:
    """The criteria as they should be: [{id (kept when it is one of the trade-off's), name, description, weight 1-5,
    sources [{kind, ref}]}]. Names unique; at most 30."""
    if not isinstance(items, list):
        raise EditError("The criteria are a list.")
    if len(items) > MAX_CRITERIA:
        raise EditError(f"At most {MAX_CRITERIA} criteria.")
    had = {c["id"]: c for c in before or []}
    out, names = [], set()
    for n, c in enumerate(items, start=1):
        if not isinstance(c, dict):
            raise EditError("A criterion is {name, weight, ...}.")
        name = _text(c.get("name"), 200)
        if not name:
            raise EditError(f"Criterion {n} needs a name.")
        if name.lower() in names:
            raise EditError(f"Two criteria are called {name}: give each its own name.")
        names.add(name.lower())
        cid = _keep_id(c.get("id"), "c", {x["id"] for x in out})
        out.append({"id": cid, "name": name, "description": _text(c.get("description"), 1000),
                    "weight": _int(c.get("weight", 3), f"The weight of {name}"),
                    "sources": _refs(c.get("sources"), known, before=_before_refs(had.get(cid, {}).get("sources")), what="sources")})
    return out


def _lines(v: Any, what: str) -> list[str]:
    if v in (None, ""):
        return []
    if isinstance(v, str):
        v = v.split("\n")
    if not isinstance(v, list):
        raise EditError(f"The {what} are a list.")
    return [s for s in (_text(x, 300) for x in v) if s][:MAX_LIST]


def clean_options(items: Any, criteria: list[dict], known, before: list[dict] | None = None) -> list[dict]:
    """The options as they should be, lettered A, B, C in order: [{id, letter, name, description, estimate, view, pros,
    cons, scores {criterion id: 1-5}, links [{kind, ref, effect}], selected, part, taken_for [criterion ids]}]."""
    if not isinstance(items, list):
        raise EditError("The options are a list.")
    if len(items) > MAX_OPTIONS:
        raise EditError(f"At most {MAX_OPTIONS} options.")
    crit = {c["id"]: c for c in criteria}
    had = {o["id"]: o for o in before or []}
    out, names = [], set()
    for n, o in enumerate(items):
        if not isinstance(o, dict):
            raise EditError("An option is {name, ...}.")
        name = _text(o.get("name"), 200)
        if not name:
            raise EditError(f"Option {LETTERS[n]} needs a name.")
        if name.lower() in names:
            raise EditError(f"Two options are called {name}: give each its own name.")
        names.add(name.lower())
        oid = _keep_id(o.get("id"), "o", {x["id"] for x in out})
        scores: dict[str, int] = {}
        for k, v in (o.get("scores") or {}).items() if isinstance(o.get("scores"), dict) else []:
            if k not in crit:
                raise EditError(f"Option {LETTERS[n]} is scored on a criterion this trade-off does not have.")
            s = _int(v, f"Option {LETTERS[n]}'s score on {crit[k]['name']}", empty_ok=True)
            if s is not None:
                scores[k] = s
        selected = bool(o.get("selected"))
        taken = [k for k in dict.fromkeys(str(x) for x in (o.get("taken_for") or []))] if selected else []
        if any(k not in crit for k in taken):
            raise EditError(f"Option {LETTERS[n]} is taken for a criterion this trade-off does not have.")
        view = _text(o.get("view"), 60)
        if view and not re.fullmatch(r"[A-Za-z0-9_.\- ]{1,60}", view):
            raise EditError(f"Option {LETTERS[n]}'s view is the code of one of the project's views.")
        out.append({"id": oid, "letter": LETTERS[n], "name": name, "description": _text(o.get("description"), 2000),
                    "estimate": _text(o.get("estimate"), 200), "view": view,
                    "pros": _lines(o.get("pros"), "pros"), "cons": _lines(o.get("cons"), "cons"), "scores": scores,
                    "links": _refs(o.get("links"), known, effect=True, before=_before_refs(had.get(oid, {}).get("links"))),
                    "selected": selected, "part": _text(o.get("part"), 500) if selected else "", "taken_for": taken})
    return out


def _prune(options: list[dict], criteria: list[dict]) -> list[dict]:
    """A criterion taken away takes its scores and its ticks with it."""
    ids = {c["id"] for c in criteria}
    return [{**o, "scores": {k: v for k, v in (o.get("scores") or {}).items() if k in ids},
             "taken_for": [k for k in o.get("taken_for") or [] if k in ids]} for o in options]


# ---------------------------------------------------------------- the figures (every one here, none in the database)
def evaluate(t: dict) -> dict:
    """Each option's weighted score and the highest; what the selection meets, criterion by criterion (the best score
    among the selected options taken for it; a selected option with no criteria ticked is taken for all) and item by
    item (the best effect among the selected options that link it); the warnings to read before signing."""
    crit, opts = t.get("criteria") or [], t.get("options") or []
    mx = sum(5 * c["weight"] for c in crit)
    options = []
    for o in opts:
        sc = o.get("scores") or {}
        options.append({"id": o["id"], "letter": o["letter"], "name": o["name"], "selected": o.get("selected", False),
                        "total": sum(c["weight"] * sc.get(c["id"], 0) for c in crit),
                        "scored": sum(1 for c in crit if c["id"] in sc),
                        "scores": {c["id"]: {"score": sc.get(c["id"]), "label": score_label(sc.get(c["id"]))} for c in crit}})
    full = [o for o in options if o["scored"]]
    best = max(full, key=lambda o: o["total"])["id"] if full else None
    chosen = [o for o in opts if o.get("selected")]
    out: dict[str, Any] = {"max": mx, "options": options, "highest": best, "selection": None, "items": [], "warnings": []}
    # every item an option links or a criterion comes from, each option's effect on it
    items: dict[tuple[str, str], dict] = {}
    for c in crit:
        for r in c.get("sources") or []:
            items.setdefault((r["kind"], r["ref"]), {"kind": r["kind"], "ref": r["ref"], "label": r["label"], "effects": {}})
    for o in opts:
        for r in o.get("links") or []:
            it = items.setdefault((r["kind"], r["ref"]), {"kind": r["kind"], "ref": r["ref"], "label": r["label"], "effects": {}})
            it["effects"][o["id"]] = r.get("effect", "satisfies")
    order = list(KINDS)
    out["items"] = sorted(items.values(), key=lambda i: (order.index(i["kind"]), i["label"].lower()))
    if not chosen:
        return out
    rows, combined = [], 0
    for c in crit:
        takers = [o for o in chosen if not o.get("taken_for") or c["id"] in o["taken_for"]]
        scored = [(o["scores"].get(c["id"]), o) for o in takers if (o.get("scores") or {}).get(c["id"]) is not None]
        s, by = max(scored, key=lambda x: x[0]) if scored else (None, None)
        combined += c["weight"] * (s or 0)
        rows.append({"id": c["id"], "name": c["name"], "weight": c["weight"], "by": by["letter"] if by else None,
                     "score": s, "result": result_of(s)})
    met = []
    for it in out["items"]:
        eff = {o["letter"]: it["effects"].get(o["id"]) for o in chosen}
        sat = [k for k, e in eff.items() if e == "satisfies"]
        part = [k for k, e in eff.items() if e == "partly"]
        res = "met" if sat else "partly" if part else "not met"
        met.append({"kind": it["kind"], "ref": it["ref"], "label": it["label"], "by": sat or part, "result": res,
                    "against": [k for k, e in eff.items() if e == "against"]})
    count = lambda xs: {k: sum(1 for x in xs if x["result"] == k) for k in ("met", "partly", "not met")}  # noqa: E731
    out["selection"] = {"options": [o["letter"] for o in chosen], "criteria": rows, "score": combined,
                        "alone": {o["letter"]: next(x["total"] for x in options if x["id"] == o["id"]) for o in chosen},
                        "criteria_counts": count(rows), "items": met, "item_counts": count(met)}
    w = out["warnings"]
    for r in rows:
        if r["result"] != "met":
            w.append(f"Criterion {r['name']} is {r['result']}" + (f" (by {r['by']}, score {r['score']})." if r["by"] else ": no selected option is taken for it."))
    for m in met:
        if m["result"] != "met":
            w.append(f"{KINDS[m['kind']]} {m['label']} is {m['result']}" + ("" if m["by"] else ": no selected option satisfies it") + ".")
        if m["against"]:
            w.append(f"{', '.join(m['against'])} goes against {KINDS[m['kind']].lower()} {m['label']}.")
    return out


def status_of(t: dict, approval: str | None) -> str:
    """Where a trade-off is: open, weighed, decided, waiting, rejected or signed_off."""
    if approval == "Approved":
        return "signed_off"
    if approval == "Waiting for approval":
        return "waiting"
    if approval == "Rejected":
        return "rejected"
    opts = t.get("options") or []
    if any(o.get("selected") for o in opts):
        return "decided"
    if opts and all(o.get("scores") for o in opts) and len(opts) >= 2:
        return "weighed"
    return "open"


def adr_fields(t: dict, ev: dict) -> dict:
    """The Architecture Decision Record's template filled from the trade-off (its context, options, decision, why and
    consequences), so the Governance log holds the decision in its own words."""
    crit = ", ".join(f"{c['name']} (weight {c['weight']})" for c in t.get("criteria") or [])
    opts = []
    for o, e in zip(t.get("options") or [], ev["options"], strict=False):
        opts.append(f"{o['letter']} {o['name']}: weighted score {e['total']} of {ev['max']}."
                    + (f" Pros: {'; '.join(o['pros'])}." if o.get("pros") else "") + (f" Cons: {'; '.join(o['cons'])}." if o.get("cons") else ""))
    sel = ev.get("selection") or {}
    parts = [f"{o['letter']} {o['name']}" + (f" ({o['part']})" if o.get("part") else "") for o in t.get("options") or [] if o.get("selected")]
    cc = sel.get("criteria_counts") or {}
    decision = (f"Selected: {'; '.join(parts)}. Combined weighted score {sel.get('score', 0)} of {ev['max']}. Criteria: "
                f"{cc.get('met', 0)} met, {cc.get('partly', 0)} partly, {cc.get('not met', 0)} not met.") if parts else ""
    context = t.get("question", "")
    if t.get("traded_off"):
        context += f"\nWhat is traded off: {t['traded_off']}"
    if crit:
        context += f"\nCriteria: {crit}"
    return {"context": context.strip(), "options": "\n".join(opts), "decision": decision, "rationale": t.get("why", ""),
            "consequences": t.get("consequences", "") or (("Not fully met: " + " ".join(ev["warnings"])) if ev.get("warnings") else "")}


# ---------------------------------------------------------------- the rows
def _project(conn, project: Any, user, what: str = "read") -> dict:
    from . import project_work as pw
    p = pj.project_row(conn, project)
    pw.need(conn, p, user, what)
    return p


def _load(r: dict) -> dict:
    for k in ("answers", "criteria", "options"):
        if isinstance(r.get(k), str):
            r[k] = json.loads(r[k] or "[]")
        r[k] = r.get(k) or []
    return r


def _all(conn, p: dict) -> list[dict]:
    return [_load(r) for r in _rows(conn, """SELECT id, guid::text AS guid, ref, question, traded_off, phase, answers, criteria,
                                                  options, why, consequences, notes, record_guid::text AS record_guid, created_by,
                                                  created_at, changed_by, changed_at
                                             FROM proj.tradeoffs WHERE project_id = :p ORDER BY id""", p=p["id"])]


def _get(conn, p: dict, tid: str) -> dict:
    try:
        uuid.UUID(str(tid))
    except ValueError as exc:
        raise EditError("No such trade-off in this project.", 404) from exc
    r = _one(conn, """SELECT id, guid::text AS guid, ref, question, traded_off, phase, answers, criteria, options, why,
                             consequences, notes, record_guid::text AS record_guid, created_by, created_at, changed_by, changed_at
                        FROM proj.tradeoffs WHERE project_id = :p AND guid = CAST(:g AS uuid)""", p=p["id"], g=str(tid))
    if not r:
        raise EditError("No such trade-off in this project.", 404)
    return _load(r)


def _save(conn, t: dict, user) -> None:
    conn.execute(text("""UPDATE proj.tradeoffs SET question = :question, traded_off = :traded_off, phase = :phase,
                                answers = CAST(:answers AS jsonb), criteria = CAST(:criteria AS jsonb), options = CAST(:options AS jsonb),
                                why = :why, consequences = :consequences, notes = :notes, record_guid = CAST(:rec AS uuid),
                                changed_by = :u, changed_at = now() WHERE id = :id"""),
                 {**{k: t[k] for k in ("question", "traded_off", "phase", "why", "consequences", "notes", "id")},
                  **{k: json.dumps(t[k]) for k in ("answers", "criteria", "options")}, "rec": t.get("record_guid"), "u": user.username})


def _event(conn, tid: int, user, action: str, note: str = "") -> None:
    conn.execute(text("INSERT INTO proj.tradeoff_events (tradeoff_id, by_user, action, note) VALUES (:t, :u, :a, :n)"),
                 {"t": tid, "u": user.username, "a": action, "n": _text(note, 2000)})


def _record(conn, p: dict, t: dict) -> dict | None:
    """The trade-off's decision record in the Governance log, with its latest request for sign-off and its decisions."""
    if not t.get("record_guid"):
        return None
    r = _one(conn, """SELECT id, guid::text AS id_guid, ref, approval, approved_by, approved_at, approval_note, evidence_name
                        FROM proj.gov_records WHERE project_id = :p AND guid = CAST(:g AS uuid)""", p=p["id"], g=t["record_guid"])
    if not r:
        return None
    a = _one(conn, """SELECT id, state, signers, quorum, raised_by, raised_at FROM proj.gov_approvals WHERE record_id = :r
                       ORDER BY raised_at DESC, id DESC LIMIT 1""", r=r["id"])
    decs = _rows(conn, "SELECT signer, decision, comment, at FROM proj.gov_decisions WHERE approval_id = :a ORDER BY at", a=a["id"]) if a else []
    for x in decs:
        x["at"] = x["at"].isoformat() if hasattr(x.get("at"), "isoformat") else x.get("at")
    when = r.get("approved_at")
    return {"id": r["id_guid"], "ref": r["ref"], "approval": r["approval"], "approved_by": r["approved_by"],
            "approved_at": when.isoformat() if hasattr(when, "isoformat") else when, "note": r["approval_note"],
            "evidence": r["evidence_name"],
            "request": {"state": a["state"], "signers": list(a["signers"] or []), "quorum": a["quorum"], "raised_by": a["raised_by"],
                        "raised_at": a["raised_at"].isoformat() if hasattr(a["raised_at"], "isoformat") else a["raised_at"],
                        "decisions": decs} if a else None}


def _signoff(conn, p: dict, t: dict, user) -> dict:
    """Who signs off (the project's sign-off people), how many must agree, each one's decision, and whether it is mine."""
    from . import governance as gv
    from . import project_work as pw
    rec = _record(conn, p, t)
    signers = gv._signers(conn, p)
    req = (rec or {}).get("request")
    if req and req["state"] == "open":
        signers = req["signers"]
    done = {d["signer"].lower(): d for d in (req or {}).get("decisions") or []}
    me = user.username.lower()
    return {"record": rec, "quorum": (req or {}).get("quorum") or (pw.quorum_of(p, len(signers)) if signers else 0),
            "people": [{"who": s, **({k: done[s.lower()][k] for k in ("decision", "comment", "at")} if s.lower() in done else
                                     {"decision": "waiting" if req and req["state"] == "open" else "", "comment": "", "at": None})}
                       for s in signers],
            "approved": sum(1 for d in done.values() if d["decision"] == "approved"),
            "mine": bool(req and req["state"] == "open" and me in [s.lower() for s in signers] and me not in done)}


def _out(conn, p: dict, t: dict, user, full: bool = True, known: dict | None = None) -> dict:
    ev = evaluate(t)
    rec = _record(conn, p, t)
    st = status_of(t, (rec or {}).get("approval"))
    sel = [o for o in t["options"] if o.get("selected")]
    out = {"id": t["guid"], "ref": t["ref"], "question": t["question"], "traded_off": t["traded_off"], "phase": t["phase"],
           "status": st, "status_label": STATUSES[st], "criteria_count": len(t["criteria"]), "options_count": len(t["options"]),
           "selected": [f"{o['letter']} · {o['name']}" for o in sel], "answers": t["answers"],
           "record": {"id": rec["id"], "ref": rec["ref"], "approval": rec["approval"]} if rec else None,
           "created_by": t["created_by"], "changed_by": t["changed_by"] or t["created_by"],
           "changed_at": (t["changed_at"] or t["created_at"]).isoformat() if hasattr(t.get("changed_at") or t.get("created_at"), "isoformat") else t.get("changed_at")}
    if not full:
        return out
    if known is not None:            # an item the project no longer has is marked gone, its name kept as it was
        for lst in [t["answers"], *[c["sources"] for c in t["criteria"]], *[o["links"] for o in t["options"]]]:
            for r in lst:
                now = known.get(r["kind"], {}).get(r["ref"])
                r["gone"] = now is None
                if now:
                    r["label"] = now
    events = _rows(conn, "SELECT by_user, action, note, at FROM proj.tradeoff_events WHERE tradeoff_id = :t ORDER BY at DESC, id DESC LIMIT 200",
                   t=t["id"])
    for e in events:
        e["at"] = e["at"].isoformat() if hasattr(e.get("at"), "isoformat") else e.get("at")
    return {**out, "criteria": t["criteria"], "options": t["options"], "why": t["why"], "consequences": t["consequences"],
            "notes": t["notes"], "evaluation": ev, "signoff": _signoff(conn, p, t, user), "history": events,
            "locked": st == "signed_off"}


# ---------------------------------------------------------------- reading
def listing(conn, project: Any, user) -> dict:
    """A project's trade-offs, each with its status, and who may change them."""
    p = _project(conn, project, user)
    from . import project_work as pw
    may = True
    try:
        pw.need(conn, p, user, "contribute")
    except EditError:
        may = False
    rows = [_out(conn, p, t, user, full=False) for t in _all(conn, p)]
    return {"tradeoffs": rows, "may_edit": may, "statuses": STATUSES, "counts": {k: sum(1 for r in rows if r["status"] == k) for k in STATUSES}}


def read(conn, project: Any, user, tid: str) -> dict:
    """One trade-off in full: its criteria, options, the figures, the sign-off and its history."""
    p = _project(conn, project, user)
    from . import project_work as pw
    t = _get(conn, p, tid)
    out = _out(conn, p, t, user, known=_known(choices(conn, p)))
    try:
        pw.need(conn, p, user, "contribute")
        out["may_edit"] = not out["locked"]
    except EditError:
        out["may_edit"] = False
    return out


def linkable(conn, project: Any, user) -> dict:
    """What an option or a criterion may point to: the project's own vision, principles, requirements, asks, questions."""
    from . import governance as gv
    p = _project(conn, project, user)
    return {"kinds": KINDS, "effects": EFFECTS, "items": choices(conn, p), "phases": list(gv.PHASES)}


# ---------------------------------------------------------------- writing
def _phase(v: Any) -> str:
    from . import governance as gv
    ph = _text(v, 40)
    if ph and ph not in gv.PHASES:
        raise EditError(f"The ADM phase is one of: {', '.join(gv.PHASES)}.")
    return ph


def _next_ref(conn, p: dict) -> str:
    used = [r["ref"] for r in _rows(conn, "SELECT ref FROM proj.tradeoffs WHERE project_id = :p", p=p["id"])]
    n = max([int(m.group(1)) for r in used if (m := re.match(r"^TO-(\d+)$", r))] or [0]) + 1
    return f"TO-{n:03d}"


def create(conn, project: Any, user, data: dict) -> dict:
    """A new trade-off (contributors): {question, traded_off?, phase?, answers?, criteria?, options?}."""
    p = _project(conn, project, user, "contribute")
    q = _text(data.get("question"), 1000)
    if not q:
        raise EditError("Write the architecture question the trade-off settles.")
    known = _known(choices(conn, p))
    criteria = clean_criteria(data.get("criteria") or [], known)
    options = clean_options(data.get("options") or [], criteria, known)
    ref = _next_ref(conn, p)
    row = _one(conn, """INSERT INTO proj.tradeoffs (project_id, ref, question, traded_off, phase, answers, criteria, options,
                                                    created_by)
                        VALUES (:p, :r, :q, :to, :ph, CAST(:a AS jsonb), CAST(:c AS jsonb), CAST(:o AS jsonb), :u)
                        RETURNING id, guid::text AS guid""",
               p=p["id"], r=ref, q=q, to=_text(data.get("traded_off"), 2000), ph=_phase(data.get("phase")),
               a=json.dumps(_refs(data.get("answers"), known, ANSWERS, what="answers")), c=json.dumps(criteria),
               o=json.dumps(options), u=user.username)
    _event(conn, row["id"], user, "made", q)
    return {"id": row["guid"], "ref": ref, "message": f"{ref} made: now its criteria, then its options."}


def change(conn, project: Any, user, tid: str, data: dict) -> dict:
    """Changes any part of a trade-off (contributors): {question, traded_off, phase, answers, criteria, options, why,
    consequences, notes}, each as it should be. Refused once signed off; while it waits for sign-off (or was rejected),
    its request is withdrawn and its record is a draft again, to be sent again."""
    p = _project(conn, project, user, "contribute")
    t = _get(conn, p, tid)
    rec = _record(conn, p, t)
    if rec and rec["approval"] == "Approved":
        raise EditError(f"{t['ref']} is signed off: it is locked. Make a new trade-off, or change its decision record "
                        f"{rec['ref']} in the Governance log to open it again.", 409)
    known = _known(choices(conn, p))
    new = dict(t)
    if "question" in data:
        new["question"] = _text(data.get("question"), 1000)
        if not new["question"]:
            raise EditError("Write the architecture question the trade-off settles.")
    for k, n in (("traded_off", 2000), ("why", 8000), ("consequences", 8000), ("notes", 8000)):
        if k in data:
            new[k] = _text(data.get(k), n)
    if "phase" in data:
        new["phase"] = _phase(data.get("phase"))
    if "answers" in data:
        new["answers"] = _refs(data.get("answers"), known, ANSWERS, before=_before_refs(t["answers"]), what="answers")
    if "criteria" in data:
        new["criteria"] = clean_criteria(data.get("criteria"), known, t["criteria"])
    if "options" in data:
        new["options"] = clean_options(data.get("options"), new["criteria"], known, t["options"])
    else:
        new["options"] = _prune(t["options"], new["criteria"])
    changed = [k for k in ("question", "traded_off", "phase", "answers", "criteria", "options", "why", "consequences", "notes")
               if new[k] != t[k]]
    if not changed:
        return {"id": tid, "message": "Nothing changed."}
    _save(conn, new, user)
    _event(conn, t["id"], user, "changed", ", ".join(changed))
    msg = f"{t['ref']} saved."
    if rec and rec["approval"] in ("Waiting for approval", "Rejected"):
        _sync_record(conn, p, new, user, rec)
        msg += (" It was waiting for sign-off: the request is withdrawn; send it again." if rec["approval"] == "Waiting for approval"
                else " Its decision record is a draft again: send it again.")
    return {"id": tid, "message": msg}


def delete(conn, project: Any, user, tid: str) -> dict:
    """Removes a trade-off (contributors); not one signed off. A request waiting for sign-off is withdrawn; its decision
    record stays in the Governance log, a draft."""
    p = _project(conn, project, user, "contribute")
    t = _get(conn, p, tid)
    rec = _record(conn, p, t)
    if rec and rec["approval"] == "Approved":
        raise EditError(f"{t['ref']} is signed off: it is kept.", 409)
    extra = ""
    if rec:
        from . import governance as gv
        row = _one(conn, "SELECT * FROM proj.gov_records WHERE guid = CAST(:g AS uuid)", g=rec["id"])
        gv._withdraw(conn, row, user, f"trade-off {t['ref']} removed")
        conn.execute(text("UPDATE proj.gov_records SET approval = 'Draft' WHERE id = :i AND approval <> 'Approved'"), {"i": row["id"]})
        extra = f" Its decision record {rec['ref']} stays in the Governance log, a draft."
    conn.execute(text("DELETE FROM proj.tradeoffs WHERE id = :i"), {"i": t["id"]})
    return {"id": tid, "message": f"{t['ref']} removed.{extra}"}


# ---------------------------------------------------------------- sign-off, through the Governance log
def _ready(t: dict) -> None:
    if not any(o.get("selected") for o in t["options"]):
        raise EditError(f"{t['ref']}: select what is chosen first (one option, or parts of several).")
    if not _text(t.get("why"), 10):
        raise EditError(f"{t['ref']}: say why it was selected first.")


def _record_data(conn, p: dict, t: dict, user) -> dict:
    ev = evaluate(t)
    sel = ev.get("selection") or {}
    rows = "".join(f"<tr><td>{_esc(r['name'])}</td><td>{r['weight']}</td><td>{r['by'] or 'none'}</td><td>{r['result']}</td></tr>"
                   for r in sel.get("criteria") or [])
    html = (f"<p>Made from trade-off {t['ref']} (Architecture › Trade-offs).</p>"
            + (f"<table><tr><th>Criterion</th><th>Weight</th><th>Met by</th><th>Result</th></tr>{rows}</table>" if rows else "")
            + (f"<p>To read before signing: {_esc(' '.join(ev['warnings']))}</p>" if ev["warnings"] else ""))
    return {"title": _text(f"{t['ref']} {t['question']}", 300), "html": html, "owner": user.username, "record_type": "Architecture",
            "phase": t.get("phase") or "", "related": f"#/projects/{p['guid']}/tradeoffs/{t['guid']}", "fields": adr_fields(t, ev)}


def _esc(s: str) -> str:
    from html import escape
    return escape(str(s or ""))


def _sync_record(conn, p: dict, t: dict, user, rec: dict | None) -> str:
    """Makes or brings up to date the trade-off's Architecture Decision Record; returns its id."""
    from . import governance as gv
    d = _record_data(conn, p, t, user)
    if rec:          # a draft again (its earlier version kept in its history), to be sent again
        gv.update(conn, p["guid"], user, rec["id"], {**d, "status": "Draft"})
        return rec["id"]
    made = gv.add(conn, p["guid"], user, {"kind": ADR, **d})
    t["record_guid"] = made["id"]
    conn.execute(text("UPDATE proj.tradeoffs SET record_guid = CAST(:g AS uuid) WHERE id = :i"), {"g": made["id"], "i": t["id"]})
    return made["id"]


def signoff(conn, project: Any, user, tid: str, data: dict, file_name: str = "", content: bytes = b"") -> dict:
    """The sign-off: {action: send (contributors: to the project's sign-off people, note), approve | reject (a sign-off
    person, comment; a rejection needs one), record (contributors: a decision taken outside, with a reason or a file)}."""
    from . import governance as gv
    act = str(data.get("action") or "").strip()
    if act not in ("send", "approve", "reject", "record"):
        raise EditError("The action is send, approve, reject or record.")
    p = _project(conn, project, user, "read" if act in ("approve", "reject") else "contribute")
    t = _get(conn, p, tid)
    rec = _record(conn, p, t)
    if act in ("approve", "reject"):
        if not rec or rec["approval"] != "Waiting for approval":
            raise EditError(f"{t['ref']} is not waiting for sign-off.", 409)
        out = gv.decide(conn, p["guid"], user, rec["id"], "approved" if act == "approve" else "rejected", data.get("comment") or "")
        _event(conn, t["id"], user, "approved" if act == "approve" else "rejected", data.get("comment") or "")
        return {"id": tid, "message": out["message"].replace(rec["ref"], f"{t['ref']} ({rec['ref']})")}
    if rec and rec["approval"] == "Approved":
        raise EditError(f"{t['ref']} is signed off already.", 409)
    if act == "send" and rec and rec["approval"] == "Waiting for approval":
        raise EditError(f"{t['ref']} is already waiting for sign-off.", 409)
    _ready(t)
    rid = _sync_record(conn, p, t, user, rec)
    if act == "send":
        out = gv.send_for_approval(conn, p["guid"], user, rid, data.get("note") or "")
        _event(conn, t["id"], user, "sent for sign-off", data.get("note") or "")
        return {"id": tid, "message": f"{t['ref']}: " + out["message"]}
    reason = _text(data.get("reason") or data.get("note"), 2000)
    out = gv.approve_with_evidence(conn, p["guid"], user, rid, reason, file_name, content)
    _event(conn, t["id"], user, "decision recorded", reason + (f" (file: {file_name})" if content else ""))
    return {"id": tid, "message": f"{t['ref']} signed off: " + out["message"]}


# ---------------------------------------------------------------- the comparison as Excel
def workbook(conn, project: Any, user, tid: str) -> tuple[str, bytes]:
    """The comparison as an Excel workbook: the criteria side by side (weighted scores as formulas), what each option
    satisfies, and what the selection meets."""
    import io

    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter as col
    t = read(conn, project, user, tid)
    ev = t["evaluation"]
    wb = Workbook()
    bold, head = Font(name="Arial", bold=True), PatternFill("solid", fgColor="EEF2F7")
    plain = Font(name="Arial")

    def sheet(ws, header: list[str], rows: list[list]):
        ws.append(header)
        for r in rows:
            ws.append(r)
        for c in ws[1]:
            c.font, c.fill = bold, head
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = plain
                c.alignment = Alignment(vertical="top", wrap_text=True)
        for i in range(1, len(header) + 1):
            ws.column_dimensions[col(i)].width = 38 if i == 1 else 18

    ws = wb.active
    ws.title = "Criteria side by side"
    opts = t["options"]
    rows = [[c["name"], c["weight"], *[o["scores"].get(c["id"]) for o in opts]] for c in t["criteria"]]
    sheet(ws, ["Criterion", "Weight", *[f"{o['letter']} · {o['name']}" for o in opts]], rows)
    n = len(rows)
    last = ws.max_row + 1
    ws.cell(last, 1, "Weighted score").font = bold
    ws.cell(last, 2, f"=5*SUM(B2:B{n + 1})" if n else 0).font = bold
    for i in range(len(opts)):
        c = col(3 + i)
        ws.cell(last, 3 + i, f"=SUMPRODUCT($B$2:$B${n + 1},{c}2:{c}{n + 1})" if n else 0).font = bold
    ws.cell(last + 2, 1, "Scores are 1 to 5: 4 or 5 supports the criterion, 3 partly, 1 or 2 does not. Weighted score: the "
                         "sum of weight times score; the Weight column's total is the most there is.").font = plain
    ws2 = wb.create_sheet("What each option satisfies")
    sheet(ws2, ["Kind", "Item", *[f"{o['letter']} · {o['name']}" for o in opts]],
          [[KINDS[i["kind"]], i["label"], *[EFFECTS.get(i["effects"].get(o["id"]) or "", "") for o in opts]] for i in ev["items"]])
    sel = ev.get("selection")
    ws3 = wb.create_sheet("What the selection meets")
    if sel:
        sheet(ws3, ["Criterion", "Weight", "Met by", "Score", "Result"],
              [[r["name"], r["weight"], r["by"] or "none", r["score"], r["result"]] for r in sel["criteria"]])
        k = len(sel["criteria"])
        ws3.cell(k + 2, 1, "Combined weighted score").font = bold
        ws3.cell(k + 2, 4, f"=SUMPRODUCT(B2:B{k + 1},D2:D{k + 1})" if k else 0).font = bold
        start = k + 4
        for j, h in enumerate(["Kind", "Item", "Met by", "Result", "Goes against"], start=1):
            c = ws3.cell(start, j, h)
            c.font, c.fill = bold, head
        for m, it in enumerate(sel["items"], start=start + 1):
            for j, v in enumerate([KINDS[it["kind"]], it["label"], ", ".join(it["by"]) or "none", it["result"], ", ".join(it["against"])], start=1):
                ws3.cell(m, j, v).font = plain
        ws3.cell(ws3.max_row + 2, 1, "Selected: " + "; ".join(t["selected"])).font = plain
    else:
        ws3.append(["Nothing is selected yet."])
    buf = io.BytesIO()
    wb.save(buf)
    name = re.sub(r"[^\w .,()-]+", "", f"{t['ref']} {t['question']}")[:80].strip() or t["ref"]
    return f"{name}.xlsx", buf.getvalue()
