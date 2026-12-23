"""Architecture trade-offs, the sample (D1263): laptop only, made once, in "Protea Claims Transformation 2028 (sample)",
one in each state the Trade-offs tab shows. Every name and number is invented.

* **TO-001 Where should claim documents live after the move?** (Phase C): six criteria, three options; the current
  system's retention rules and the cloud store selected together; sent for sign-off and signed by one of the two needed
  (waiting).
* **TO-002 Build, buy or extend the claims platform?** (Phase B): bought; signed off by two (locked, its Architecture
  Decision Record accepted in the Governance log).
* **TO-003 How do brokers submit claims: portal, API or both?** (Phase C): three options scored, nothing selected yet.
* **TO-004 Single cloud or two clouds for disaster recovery?** (Phase D): its criteria only (open).

Links go to the project's own items as they are after the sample projects are made (its goal and outcome, principles,
requirements, key questions): whatever is there; none is invented. Made through eax/tradeoffs.py, as the screen does.
"""

from __future__ import annotations

from sqlalchemy import text

PROJECT = "Protea Claims Transformation 2028 (sample)"
LEAD, SIGN2 = "user_lead_architect", "user_model_admin"


def _first(items: dict, kind: str, n: int = 0) -> list[dict]:
    xs = items.get(kind) or []
    return [{"kind": kind, "ref": xs[n]["ref"]}] if len(xs) > n else []


def _specs(items: dict) -> list[dict]:
    """The four trade-offs, linked to what the project holds."""
    v0, pr0, pr1, pr2 = _first(items, "vision"), _first(items, "principle"), _first(items, "principle", 1), _first(items, "principle", 2)
    rq0, rq1, kq0 = _first(items, "requirement"), _first(items, "requirement", 1), _first(items, "question")
    sat = lambda refs, e="satisfies": [{**r, "effect": e} for r in refs]  # noqa: E731
    docs = {
        "question": "Where should claim documents live after the move?", "phase": "C", "answers": kq0,
        "traded_off": "Speed and five-year cost against legal retention, the claims platform's response time and freedom to move later.",
        "criteria": [
            {"id": "keep", "name": "Keeps documents legally for 7 years", "weight": 5, "description": "Retention and legal hold", "sources": rq0 + pr2},
            {"id": "cost", "name": "Total cost over 5 years", "weight": 4, "description": "Run and change cost, including the move"},
            {"id": "time", "name": "Time to deliver", "weight": 4, "description": "Live before the March 2027 cut-over", "sources": v0},
            {"id": "fits", "name": "Fits the claims platform", "weight": 3, "description": "A document opens inside the claim in under 2 seconds", "sources": rq1},
            {"id": "lock", "name": "Avoids lock-in", "weight": 3, "description": "Documents and metadata can leave in an open format", "sources": pr1},
            {"id": "risk", "name": "Operational risk", "weight": 2, "description": "Skills, support and how often it fails", "sources": pr0}],
        "options": [
            {"id": "a", "name": "Extend the current document system", "description": "Add the new claims platform as a client of today's on-premise document system.",
             "estimate": "R 1.9 m over 5 years · 4 months", "pros": ["Retention and legal hold already approved by Legal", "Team knows it well", "No data to move"],
             "cons": ["Hardware due for renewal in 2027", "Slow to open from the cloud platform (4 to 6 s)", "Licence tied to one vendor"],
             "scores": {"keep": 5, "cost": 3, "time": 4, "fits": 2, "lock": 2, "risk": 4}, "links": sat(rq0 + pr2) + sat(pr0, "against"),
             "selected": True, "part": "its approved retention and legal-hold rules", "taken_for": ["keep"]},
            {"id": "b", "name": "Cloud document store with a metadata service", "description": "Object storage in the group's cloud, with a small metadata service the claims platform calls.",
             "estimate": "R 1.2 m over 5 years · 6 months", "pros": ["Opens a document in about 1 s", "Lowest five-year cost", "Documents in open formats: easy to move"],
             "cons": ["Retention and legal hold must be built and approved", "New skills for the run team", "Move of 14 million documents"],
             "scores": {"keep": 4, "cost": 4, "time": 3, "fits": 5, "lock": 4, "risk": 3}, "links": sat(pr0 + pr1 + rq1 + kq0),
             "selected": True, "part": "the target for claim documents", "taken_for": ["cost", "time", "fits", "lock", "risk"]},
            {"id": "c", "name": "The claims platform's own document storage", "description": "Use the storage built into the claims SaaS the project is buying.",
             "estimate": "R 1.4 m over 5 years · 3 months", "pros": ["Nothing extra to build", "Fastest to deliver", "Support from one supplier"],
             "cons": ["Documents locked in the supplier's format", "Retention rules are the supplier's, not ours", "Cost grows with volume"],
             "scores": {"keep": 3, "cost": 4, "time": 5, "fits": 4, "lock": 1, "risk": 3}, "links": sat(v0 + rq1) + sat(pr1, "against")}],
        "why": "B scores highest and is the only option that opens a document in under 2 seconds while keeping documents in an open format. "
               "Its gap is retention: A's approved retention and legal-hold rules are carried over, so Legal does not need to approve new ones. "
               "C was faster to deliver but locks documents into the supplier's format.",
        "consequences": "Move of 14 million documents in two waves; the run team trained on the cloud store before cut-over; the old system "
                        "read-only until its last legal hold ends.",
        "notes": "Reviewed with Legal on 19 Dec. Re-assess if the claims SaaS adds open export of documents.",
        "signoff": "one"}
    platform = {
        "question": "Build, buy or extend the claims platform?", "phase": "B",
        "criteria": [{"id": "fit", "name": "Fits our claims process", "weight": 5, "sources": v0},
                     {"id": "cost", "name": "Five-year cost", "weight": 4}, {"id": "time", "name": "Time to value", "weight": 4},
                     {"id": "own", "name": "We keep control of the rules", "weight": 3, "sources": pr0}],
        "options": [{"id": "build", "name": "Build in house", "scores": {"fit": 5, "cost": 2, "time": 1, "own": 5}, "pros": ["Exactly our process"], "cons": ["Two years to build"]},
                    {"id": "buy", "name": "Buy a claims SaaS", "scores": {"fit": 4, "cost": 4, "time": 5, "own": 3}, "pros": ["Live in a year"],
                     "cons": ["Rules configured, not coded"], "selected": True, "links": sat(v0)},
                    {"id": "extend", "name": "Extend today's platform", "scores": {"fit": 3, "cost": 3, "time": 4, "own": 4}, "cons": ["End of support in 2028"]}],
        "why": "Buying gives the fastest value and fits the process well enough; the rules we must own are configurable.",
        "signoff": "two"}
    brokers = {
        "question": "How do brokers submit claims: portal, API or both?", "phase": "C",
        "criteria": [{"id": "reach", "name": "Brokers it reaches", "weight": 4}, {"id": "cost", "name": "Cost to build and run", "weight": 3},
                     {"id": "data", "name": "Clean data at first notice", "weight": 4, "sources": rq0}],
        "options": [{"id": "portal", "name": "A broker portal", "scores": {"reach": 4, "cost": 4, "data": 3}},
                    {"id": "api", "name": "An API for brokers' own systems", "scores": {"reach": 2, "cost": 3, "data": 5}},
                    {"id": "both", "name": "Both, the portal first", "scores": {"reach": 5, "cost": 2, "data": 4}}]}
    dr = {"question": "Single cloud or two clouds for disaster recovery?", "phase": "D",
          "criteria": [{"id": "rto", "name": "Back within 4 hours", "weight": 5}, {"id": "cost", "name": "Yearly cost", "weight": 3, "sources": pr0}]}
    return [docs, platform, brokers, dr]


def run() -> list[str]:
    """Loads the four sample trade-offs (made once)."""
    from .. import permissions as perms
    from .. import projects as pj
    from .. import tradeoffs as to
    try:
        with pj.connections(True) as pc:
            p = pc.execute(text("SELECT id, guid::text AS g FROM proj.projects WHERE name = :n"), {"n": PROJECT}).mappings().first()
            if not p:
                return [f"Trade-offs sample skipped: {PROJECT} is not there"]
            if pc.execute(text("SELECT 1 FROM proj.tradeoffs WHERE project_id = :p LIMIT 1"), {"p": p["id"]}).first():
                return []
    except Exception as exc:  # noqa: BLE001 - an older database: nothing to do
        return [f"Trade-offs sample skipped: {exc}"]
    lead = perms.Principal(LEAD, ("user",))
    token = perms.current.set(perms.Principal("user_super_admin", ("super-admin",)))
    said = []
    try:
        with pj.connections(True) as pc:
            items = to.choices(pc, pj.project_row(pc, p["g"]))
        for spec in _specs(items):
            with pj.connections(True) as pc:
                made = to.create(pc, p["g"], lead, {k: spec[k] for k in ("question", "phase", "answers", "traded_off") if k in spec})
                to.change(pc, p["g"], lead, made["id"], {k: spec[k] for k in ("criteria", "options", "why", "consequences", "notes") if k in spec})
            if spec.get("signoff"):
                with pj.connections(True) as pc:
                    to.signoff(pc, p["g"], lead, made["id"], {"action": "send", "note": "Sample: please sign off"})
                for who in (LEAD, SIGN2)[: 1 if spec["signoff"] == "one" else 2]:
                    with pj.connections(True) as pc:
                        to.signoff(pc, p["g"], perms.Principal(who, ("user",)), made["id"], {"action": "approve", "comment": "Agreed (sample)."})
            said.append(made["ref"])
        return [f"{PROJECT}: trade-offs {', '.join(said)} (waiting for sign-off, signed off, options weighed, open)"]
    except Exception as exc:  # noqa: BLE001 - the sample never stops the rest
        return [f"Trade-offs sample stopped after {', '.join(said) or 'none'}: {exc}"]
    finally:
        perms.current.reset(token)
