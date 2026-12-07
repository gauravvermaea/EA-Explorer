"""An operating model in the sample project (D1115; owner, 7 Dec 2026, 15:16: "will the video of design an op model have
data in it. I want to see it with data", then "Yes build it"): laptop only, made once (a project with an operating model
already is left alone), removed with the sample project like the rest (proj.operating_models goes with its project).
Every name is invented.

Protea Claims Transformation 2028 (sample): "Motor claims operation", Protea's motor claims as they run today (every
area filled in, the value promise naming the "Make a motor claim (today)" journey, the information and systems linked to
the demo estate's elements where it has them) and the target in 2028, made as a copy of today and changed: the app and
straight-through payment in, the paper form and the call centre's first-notice role out. So the two compare, and the
How do I video and the website's picture show the gaps in orange (docs/site/how-do-i/design-an-operating-model.md).
"""

from __future__ import annotations

from sqlalchemy import text

PROJECT = "Protea Claims Transformation 2028 (sample)"
NAME = "Motor claims operation"
DESCRIPTION = "How Protea settles a motor claim today, and how it will in 2028 (sample, from the claims workshop)."
JOURNEYS = {"current": "Make a motor claim (today)", "target": "Make a motor claim (2028)"}

# today: (area, fields); a lane with its steps
TODAY = [
    ("value", {"text": "Every motor claim settled fairly, and the customer kept informed"}),
    ("triggers", {"text": "A claim reported by phone", "source": "Call centre"}),
    ("triggers", {"text": "A claim reported through a broker", "source": "Brokers"}),
    ("triggers", {"text": "A claim form by post or email", "source": "Post and email"}),
    ("triggers", {"text": "Another insurer's recovery demand", "source": "Other insurers"}),
    ("side", {"text": "Suspected fraud: to the special investigations unit"}),
    ("side", {"text": "Incomplete form: posted back to the customer"}),
    ("side", {"text": "Disputed amount: to the claims manager"}),
    ("outputs", {"text": "Car repaired and the repairer paid", "service_level": "21 days on average"}),
    ("outputs", {"text": "Cash settlement for a write-off", "service_level": "28 days"}),
    ("outputs", {"text": "Repudiation letter with the reasons", "service_level": "10 days"}),
    ("feedback", {"text": "Complaints and the customer survey", "to": "The monthly claims review"}),
    ("feedback", {"text": "Assessors' findings on repeat damage", "to": "Underwriting rules"}),
    ("teams", {"name": "Call centre", "count": "40", "does": "Takes claims by phone and answers questions",
               "decides": "Whether cover is in place"}),
    ("teams", {"name": "Claims handlers", "count": "25", "does": "Assess, decide and settle claims",
               "decides": "Claims up to R50 000"}),
    ("teams", {"name": "Special investigations", "count": "4", "does": "Investigate suspected fraud",
               "decides": "Whether to repudiate or refer a claim"}),
    ("forums", {"name": "Daily huddle", "cadence": "daily", "chair": "Claims team lead", "decides": "Today's queue and stuck claims"}),
    ("forums", {"name": "Claims committee", "cadence": "weekly", "chair": "Claims manager", "decides": "Claims above R50 000"}),
    ("forums", {"name": "Claims and customer review", "cadence": "monthly", "chair": "Head of claims",
                "decides": "Changes to the process and the service levels"}),
    ("escalation", {"text": "Claims team lead", "who": "The handler", "within": "2 days"}),
    ("escalation", {"text": "Claims manager", "who": "The team lead", "within": "5 days"}),
    ("escalation", {"text": "Head of claims, Protea's final answer", "who": "The claims manager", "within": "10 days"}),
    ("fast_track", {"text": "Vulnerable customers and write-offs go straight to a senior handler"}),
    ("measures", {"name": "Days to settle", "owner": "Head of claims", "current": "21 days", "target": "10 days", "cadence": "weekly"}),
    ("measures", {"name": "Claims reported within 24 hours", "owner": "Call centre manager", "current": "45%", "target": "70%",
                  "cadence": "monthly"}),
    ("measures", {"name": "Customer satisfaction (NPS)", "owner": "Head of claims", "current": "+12", "target": "+35", "cadence": "monthly"}),
    ("measures", {"name": "Claims leakage", "owner": "Claims manager", "current": "6%", "target": "3%", "cadence": "quarterly"}),
    ("risks", {"risk": "A fraudulent claim is paid", "control": "Fraud flags and the special investigations unit", "owner": "Head of claims"}),
    ("risks", {"risk": "A backlog after a hail storm", "control": "Overtime and a standby team of handlers", "owner": "Claims manager"}),
    ("risks", {"risk": "Customer details on paper forms go astray", "control": "Forms scanned and shredded within 5 days",
               "owner": "Information officer"}),
    ("suppliers", {"name": "Panel repairers"}),
    ("suppliers", {"name": "Independent assessors"}),
    ("suppliers", {"name": "Towing service"}),
    ("suppliers", {"name": "Courier for claim forms"}),
    ("locations", {"name": "Claims hall, head office"}),
    ("locations", {"name": "Call centre, Midrand"}),
    ("locations", {"name": "Repairers' premises"}),
    ("information", {"name": "Claim"}),
    ("information", {"name": "Policy"}),
    ("information", {"name": "Assessment report"}),
    ("information", {"name": "Repair quote"}),
    ("systems", {"name": "Legacy claims system"}),
    ("systems", {"name": "Policy administration"}),
    ("systems", {"name": "Call centre telephony"}),
    ("systems", {"name": "Finance payments"}),
]
LANES = [
    ({"name": "Report", "owner": "Call centre"},
     ["Take the details on the phone", "Send a paper claim form", "Key the form into the claims system"]),
    ({"name": "Assess", "owner": "Claims handlers"},
     ["Check the cover", "Book an assessor", "Wait for the assessor's report", "Decide and agree the amount"]),
    ({"name": "Repair and settle", "owner": "Claims handlers"},
     ["Choose a panel repairer", "Approve the quote on paper", "Pay the repairer", "Close the claim"]),
]
# the information and systems linked to the demo estate's elements: words in the element's name
LINK_WORDS = {"Claim": "Claim", "Policy": "Policy", "Legacy claims system": "Claims", "Finance payments": "Payment"}

# 2028, a copy of today: (area, the item's words today, the new fields); a lane's step: ("steps", lane, words, fields)
CHANGED = [
    ("value", "Every motor claim settled fairly", {"text": "Simple claims settled the same day; every customer sees where their claim is"}),
    ("triggers", "A claim reported by phone", {"text": "A claim reported in the app or online", "source": "Protea app and website"}),
    ("lanes", "Report", {"owner": "Digital claims team"}),
    ("outputs", "Car repaired and the repairer paid", {"service_level": "10 days on average"}),
    ("outputs", "Cash settlement for a write-off", {"service_level": "5 days"}),
    ("teams", "Call centre", {"count": "20", "does": "Helps customers who would rather call"}),
    ("teams", "Claims handlers", {"count": "18", "does": "Assess, decide and settle the complex claims"}),
    ("measures", "Claims reported within 24 hours", {"current": "70%", "target": "85%"}),
    ("measures", "Days to settle", {"current": "10 days", "target": "3 days"}),
    ("systems", "Legacy claims system", {"name": "Cloud claims platform"}),
]
STEPS_CHANGED = [
    ("Report", "Take the details on the phone", "The customer reports the claim with photos in the app"),
    ("Report", "Key the form into the claims system", "The claim is registered by itself"),
    ("Assess", "Book an assessor", "Simple damage assessed from the photos"),
    ("Repair and settle", "Approve the quote on paper", "The repairer's quote approved in the repairer portal"),
]
GONE = [("triggers", "A claim form by post or email"), ("side", "Incomplete form: posted back to the customer"),
        ("suppliers", "Courier for claim forms"), ("risks", "Customer details on paper forms go astray")]
STEPS_GONE = [("Report", "Send a paper claim form"), ("Assess", "Wait for the assessor's report")]
ADDED = [
    ("triggers", {"text": "A crash alert from the car's tracker", "source": "Telematics partner"}),
    ("side", {"text": "Complex damage: an assessor booked in the app"}),
    ("feedback", {"text": "Where customers stop in the app", "to": "The digital claims team's backlog"}),
    ("teams", {"name": "Digital claims team", "count": "8", "does": "Runs the app's claims and the straight-through rules",
               "decides": "The straight-through limits"}),
    ("forums", {"name": "Straight-through rules review", "cadence": "fortnightly", "chair": "Digital claims lead",
                "decides": "The limits and the fraud rules"}),
    ("fast_track", {"text": "Claims under R15 000 with clear photos pay straight through, the same day"}),
    ("measures", {"name": "Claims paid straight through", "owner": "Digital claims lead", "current": "0%", "target": "40%",
                  "cadence": "weekly"}),
    ("risks", {"risk": "Straight-through pays a fraudulent claim", "control": "A fraud score before every payment; limits reviewed fortnightly",
               "owner": "Digital claims lead"}),
    ("suppliers", {"name": "Photo assessment service"}),
    ("suppliers", {"name": "Telematics partner"}),
    ("information", {"name": "Claim photos"}),
    ("systems", {"name": "Protea app"}),
    ("systems", {"name": "Repairer portal"}),
]
STEPS_ADDED = [("Assess", "Check the fraud score", "Check the cover")]     # (lane, the step, after which step)


def _main(area: str) -> str:
    from .. import operating_models as om
    return "text" if area == om.STEPS else om.MAIN[area]


def _item(content: dict, area: str, words: str) -> dict:
    return next(i for i in content[area] if (i.get(_main(area)) or "").startswith(words))


def _step(content: dict, lane: str, words: str) -> tuple[dict, dict]:
    ln = _item(content, "lanes", lane)
    return ln, next(s for s in ln["steps"] if s["text"].startswith(words))


def check() -> list[str]:
    """What is wrong with the sample (nothing, when it can be loaded): every area known, every change, removal and step
    naming an item today has, cadences and counts the operating models take (D1115's test, without a database)."""
    from .. import operating_models as om
    bad: list[str] = []
    today = {k: [] for k in om.AREA_KEYS}
    for area, fields in TODAY:
        if area not in om.AREA_KEYS or area == "lanes":
            bad.append(f"today: {area} is not an area here")
            continue
        today[area].append(fields)
    for area, fields in TODAY + ADDED:
        if fields.get("cadence") and fields["cadence"] not in om.CADENCES:
            bad.append(f"{fields}: cadence")
        if fields.get("count") and not fields["count"].isdigit():
            bad.append(f"{fields}: count")
        if not fields.get(om.MAIN.get(area, "text")):
            bad.append(f"{area}: {fields} has no {om.MAIN.get(area)}")
        if any(f not in om.FIELDS.get(area, []) for f in fields):
            bad.append(f"{area}: {fields} has a field the area does not")
    today["lanes"] = [{**lane, "steps": [{"text": s} for s in steps]} for lane, steps in LANES]
    for area, words, _new in CHANGED:
        if not any((i.get(_main(area)) or "").startswith(words) for i in today.get(area, [])):
            bad.append(f"changed: no {words!r} in {area}")
    for area, words in GONE:
        if not any((i.get(_main(area)) or "").startswith(words) for i in today.get(area, [])):
            bad.append(f"gone: no {words!r} in {area}")
    for lane, words, *_ in STEPS_CHANGED + STEPS_GONE + [(a, c) for a, _b, c in STEPS_ADDED]:
        ln = next((x for x in today["lanes"] if x["name"] == lane), None)
        if not ln or not any(s["text"].startswith(words) for s in ln["steps"]):
            bad.append(f"no step {words!r} in the lane {lane}")
    for name in LINK_WORDS:
        if not any(i["name"] == name for a in ("information", "systems") for i in today[a]):
            bad.append(f"link: no {name}")
    return bad


def run() -> list[str]:
    """Loads the sample operating model."""
    from .. import operating_models as om
    from .. import permissions as perms
    from .. import projects as pj

    la = perms.Principal("user_lead_architect", ("user",))
    ar = perms.Principal("user_architect", ("user",))
    token = perms.current.set(perms.Principal("user_super_admin", ("super-admin",)))
    said: list[str] = []
    try:
        with pj.connections(True) as conn:
            pg = conn.execute(text("""SELECT guid::text FROM proj.projects p WHERE name = :n
                                       AND NOT EXISTS (SELECT 1 FROM proj.operating_models m WHERE m.project_id = p.id)"""),
                              {"n": PROJECT}).scalar()
            if not pg:
                return [f"{PROJECT}: not there, or it has an operating model already"]
            journeys = {r[0]: r[1] for r in conn.execute(text("""SELECT j.name, j.guid::text FROM proj.journeys j
                                                                   JOIN proj.projects p ON p.id = j.project_id WHERE p.guid::text = :g"""),
                                                          {"g": pg})}
            made = om.create(conn, pg, la, {"name": NAME, "description": DESCRIPTION, "template": "blank", "state_name": "Today"})
            mid, today = made["id"], made["state"]
            linked = 0
            for area, fields in TODAY:
                data = {"area": area, **fields}
                if area == "value" and journeys.get(JOURNEYS["current"]):
                    data["journey_id"] = journeys[JOURNEYS["current"]]
                if fields.get("name") in LINK_WORDS:
                    found = om.elements(conn, pg, la, area, LINK_WORDS[fields["name"]])["elements"]
                    if found:
                        data["entity"] = found[0]["entity"]
                        linked += 1
                om.add_item(conn, pg, la, today, data)
            for lane, steps in LANES:
                lid = om.add_item(conn, pg, la, today, {"area": "lanes", **lane})["id"]
                for s in steps:
                    om.add_item(conn, pg, la, today, {"area": om.STEPS, "lane": lid, "text": s})
            target = om.add_state(conn, pg, ar, mid, {"kind": "target", "name": "2028", "from": today})["id"]

            def content() -> dict:
                return next(s for s in om.get(conn, pg, ar, mid)["states"] if s["id"] == target)["content"]

            for area, words, new in CHANGED:
                data = dict(new)
                if area == "value" and journeys.get(JOURNEYS["target"]):
                    data["journey_id"] = journeys[JOURNEYS["target"]]
                if area == "systems":
                    data["entity"] = ""          # the new platform is not the legacy system's element
                om.change_item(conn, pg, ar, target, area, _item(content(), area, words)["id"], data)
            for lane, words, new in STEPS_CHANGED:
                _ln, st = _step(content(), lane, words)
                om.change_item(conn, pg, ar, target, om.STEPS, st["id"], {"text": new})
            for area, words in GONE:
                om.remove_item(conn, pg, ar, target, area, _item(content(), area, words)["id"])
            for lane, words in STEPS_GONE:
                _ln, st = _step(content(), lane, words)
                om.remove_item(conn, pg, ar, target, om.STEPS, st["id"])
            for area, fields in ADDED:
                om.add_item(conn, pg, ar, target, {"area": area, **fields})
            for lane, words, after in STEPS_ADDED:
                ln, st = _step(content(), lane, after)
                om.add_item(conn, pg, ar, target, {"area": om.STEPS, "lane": ln["id"], "after": st["id"], "text": words})
            om.change(conn, pg, la, mid, {"status": "agreed"})     # agreed in the claims workshop
            gaps = om.gaps(conn, pg, ar, mid, today, target)
            n = len(gaps.get("gaps") or [])
            said.append(f"{PROJECT}: {NAME}, today and 2028 ({n} gaps), {linked} links to the model")
    finally:
        perms.current.reset(token)
    return said
