"""Laptop sample (owner, 19 Dec 2026, 12:02: "Can you make some seed data for projects in various stages of completion";
"4-5 projects"; D1251): five architecture projects, one at each stage a project goes through, so the project list, the
portfolio and each project's Project plan tab show real progress:

  1. just started       nothing done yet: set up, a kick-off status report, the first milestone ahead
  2. vision agreed      the Preliminary phase and the Architecture Vision (A) complete, their steps done
  3. in development     A to C complete, half of D's steps done, an amber status report
  4. planning the move  A to E complete, half of F's steps done, one milestone late, an amber status report
  5. complete           every phase complete and the project marked complete

Each is made from the Transformation template as the wizard makes it (sample_projects.payload), refers to existing
models only (no copies, so it is quick), and is then run by its Project Manager (user_project_manager, Release 19.7,
D1247) through the same functions as the screens: steps marked done, phases marked complete, the phases planned,
milestones, status reports and tasks. Made once: a project of the same name is left as it is.
"""

from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import text

ADM = ["P", "A", "B", "C", "C-D", "C-A", "D", "E", "F", "G", "H"]   # the ADM's phases in order (RM and X sit beside)
PART_OF = {"C-D": "C", "C-A": "C"}                    # phase C's data and application parts are done with C

# (name, description, models [(how, model, role, extra)], done_through (phase code, "" none, "*" all), half_of (phase
#  whose steps are half done, or ""), started (weeks ago), status [(rag, summary, next_steps)], milestones
#  [(name, phase, due in weeks from today, done)], tasks [(title, status, assigned_to)])
STAGES: list[dict] = [
    {"name": "Stage 1, just started: Protea motor claims intake (sample)",
     "description": "Sample project at its start: Protea's motor claims intake redesigned. Set up last week; nothing "
                    "done yet.",
     "models": [("refer", "Protea Insurance (demo estate)", "current", {}), ("refer", "Insurance reference model", "reference", {})],
     "done_through": "", "half_of": "", "started": 1,
     "status": [("green", "Kick-off held with the sponsor; the team and the scope agreed.",
                 "Run the stakeholder workshops; draft the Architecture Vision.")],
     "milestones": [("Kick-off", "P", -1, True), ("Architecture Vision signed off", "A", 5, False)],
     "tasks": [("Book the stakeholder workshops", "Open", "user_project_manager"),
               ("Collect the current claims process documents", "Open", "user_architect")]},
    {"name": "Stage 2, vision agreed: Fynbos broker onboarding (sample)",
     "description": "Sample project with its vision agreed: Fynbos's broker onboarding, the Preliminary phase and the "
                    "Architecture Vision complete.",
     "models": [("refer", "Fynbos Commercial", "current", {}), ("refer", "Insurance reference model", "reference", {})],
     "done_through": "A", "half_of": "", "started": 8,
     "status": [("green", "The Architecture Vision is signed off by the sponsor.", "Start the business architecture (B).")],
     "milestones": [("Kick-off", "P", -8, True), ("Architecture Vision signed off", "A", -1, True),
                    ("Business architecture reviewed", "B", 6, False)],
     "tasks": [("Interview the broker channel managers", "Open", "user_architect"),
               ("Plan the business architecture workshops", "Open", "user_project_manager")]},
    {"name": "Stage 3, in development: Karoo Re finance systems (sample)",
     "description": "Sample project half way: Karoo Re's finance systems, the business, data and application "
                    "architectures complete, the technology architecture under way.",
     "models": [("refer", "Karoo Re (independent)", "current", {}), ("refer", "Insurance reference model", "reference", {})],
     "done_through": "C", "half_of": "D", "started": 16,
     "status": [("green", "Business, data and applications signed off.", "Technology architecture."),
                ("amber", "Technology architecture is two weeks behind: the hosting options need the infrastructure "
                          "team, who are on a data centre move.", "Agree a date with the infrastructure lead.")],
     "milestones": [("Kick-off", "P", -16, True), ("Architecture Vision signed off", "A", -12, True),
                    ("Business, data and application architectures signed off", "C", -2, True),
                    ("Technology architecture signed off", "D", 2, False)],
     "tasks": [("Compare the two hosting options", "Open", "user_architect"),
               ("Chase the infrastructure team for a review date", "Open", "user_project_manager"),
               ("Update the risk register after the hosting review", "Open", "user_lead_architect")]},
    {"name": "Stage 4, planning the move: Protea policy platform (sample)",
     "description": "Sample project near its end: Protea's policy platform, the architectures and the options agreed, "
                    "the migration being planned; one milestone late.",
     "models": [("refer", "Protea Insurance (demo estate)", "current", {}), ("refer", "Insurance reference model", "reference", {})],
     "done_through": "E", "half_of": "F", "started": 26,
     "status": [("green", "Opportunities and solutions agreed: replace the policy platform in two waves.",
                 "Migration planning."),
                ("amber", "The migration plan is late: the work packages wait on the vendor's delivery dates.",
                 "Agree the vendor's dates; then the roadmap goes to the board.")],
     "milestones": [("Kick-off", "P", -26, True), ("Architecture Vision signed off", "A", -22, True),
                    ("Target architecture signed off", "D", -9, True), ("Options agreed", "E", -4, True),
                    ("Migration plan to the board", "F", -1, False)],
     "tasks": [("Get the vendor's delivery dates", "Open", "user_project_manager"),
               ("Group the gaps into work packages", "Open", "user_lead_architect"),
               ("Draft the roadmap sheet", "Open", "user_architect")]},
    {"name": "Stage 5, complete: Fynbos HR systems consolidation (sample)",
     "description": "Sample project that is finished: Fynbos's HR systems consolidated, every phase complete and the "
                    "project marked complete.",
     "models": [("refer", "Fynbos Life", "current", {}), ("refer", "Insurance reference model", "reference", {})],
     "done_through": "*", "half_of": "", "started": 40,
     "status": [("green", "All phases complete; the architecture contract is with delivery and change management is "
                          "in place.", "None: the project is complete.")],
     "milestones": [("Kick-off", "P", -40, True), ("Architecture Vision signed off", "A", -36, True),
                    ("Target architecture signed off", "D", -22, True), ("Migration plan approved", "F", -12, True),
                    ("Project closed", "H", -1, True)],
     "tasks": [("Hand the architecture contract to delivery", "Done", "user_lead_architect"),
               ("Close the project's risks", "Done", "user_project_manager")]},
]

PM = ("user_project_manager", ("user",))


def _phases(conn, p: dict) -> list[str]:
    """The project's phases in the ADM's order (those with steps in its cycle)."""
    have = {r["phase"] for r in conn.execute(text("""SELECT DISTINCT phase FROM proj.steps WHERE project_id = :p AND cycle = :c
                                                       AND NOT removed"""), {"p": p["id"], "c": p.get("cycle") or 1}).mappings()}
    return [x for x in ADM if x in have] + sorted(have - set(ADM))


def done_phases(phases: list[str], through: str) -> list[str]:
    """The phases complete at a stage: none (""), all ("*"), or every one up to and including through (pure)."""
    if not through:
        return []
    if through == "*":
        return list(phases)
    order = {x: i for i, x in enumerate(ADM)}
    last = max([order.get(through, -1), *(order[k] for k, v in PART_OF.items() if v == through)])
    return [x for x in phases if order.get(x, len(ADM)) <= last]


def _steps(conn, p: dict, phase: str) -> list[int]:
    return [r["id"] for r in conn.execute(text("""SELECT id FROM proj.steps WHERE project_id = :p AND cycle = :c AND phase = :ph
                                                   AND parent_step_id IS NULL AND NOT removed ORDER BY seq, id"""),
                                          {"p": p["id"], "c": p.get("cycle") or 1, "ph": phase}).mappings()]


def plan_dates(phases: list[str], started_weeks: int, today: date | None = None) -> dict[str, tuple[date, date]]:
    """Each phase planned four weeks long, one after another from the project's start (pure)."""
    start = (today or date.today()) - timedelta(weeks=started_weeks)
    return {ph: (start + timedelta(weeks=4 * i), start + timedelta(weeks=4 * i + 4) - timedelta(days=1))
            for i, ph in enumerate(phases)}


def _advance(conn, pid: str, s: dict, pm_user) -> str:
    """The project run to its stage by its Project Manager, through the screens' own functions."""
    from .. import pm
    from .. import project_tasks as tk
    from .. import projects as pj
    p = pj.project_row(conn, pid)
    phases = _phases(conn, p)
    for ph, (a, b) in plan_dates(phases, s["started"]).items():
        pm.set_phase_plan(conn, pid, pm_user, ph, {"starts_on": a.isoformat(), "ends_on": b.isoformat()})
    done = done_phases(phases, s["done_through"])
    for ph in done:
        for sid in _steps(conn, p, ph):
            pj.mark_step(conn, pid, pm_user, sid, True, "Done (sample)")
        pj.mark_phase(conn, pid, pm_user, ph, True, f"Phase {ph} complete (sample).")
    if s["half_of"] and s["half_of"] in phases:
        ids = _steps(conn, p, s["half_of"])
        for sid in ids[: len(ids) // 2]:
            pj.mark_step(conn, pid, pm_user, sid, True, "Done (sample)")
    today = date.today()
    for name, phase, weeks, is_done in s["milestones"]:
        m = pm.add_milestone(conn, pid, pm_user, {"name": name, "phase": phase if phase in phases else "",
                                                  "due_on": (today + timedelta(weeks=weeks)).isoformat()})
        if is_done:
            pm.change_milestone(conn, pid, pm_user, m["id"], {"done": True})
    for rag, summary, nxt in s["status"]:
        pm.add_status(conn, pid, pm_user, {"rag": rag, "summary": summary, "next_steps": nxt})
    for title, status, who in s["tasks"]:
        try:
            tk.add(conn, pid, pm_user, {"title": title, "status": status, "assigned_to": who})
        except Exception:  # noqa: BLE001 - a status this installation does not have: the task with the default status
            tk.add(conn, pid, pm_user, {"title": title, "assigned_to": who})
    if s["done_through"] == "*":
        pj.mark_project(conn, pid, pm_user, True)
    pct = pj.completion(conn, [p["id"]]).get(p["id"], {}).get("percent", 0)
    return f"{s['name']}: made, {len(done)} of {len(phases)} phases complete ({pct}%)"


def run() -> list[str]:
    """Makes the stage samples that are not there yet; returns what it made (or skipped and why)."""
    from .. import permissions as perms
    from .. import project_templates as pt
    from .. import projects as pj
    from . import sample_projects as sp
    admin = perms.Principal("user_super_admin", ("super-admin",))
    maker = perms.Principal("user_project_admin", ("user",))
    pm_user = perms.Principal(*PM)
    token = perms.current.set(admin)
    said: list[str] = []
    try:
        for s in STAGES:
            with pj.connections() as conn:
                if conn.execute(text("SELECT 1 FROM proj.projects WHERE name = :n"), {"n": s["name"]}).first():
                    continue
                try:
                    tpl = pt.get(conn, "transformation")
                except Exception:  # noqa: BLE001 - the template was retired or renamed
                    said.append(f"{s['name']}: no Transformation template")
                    continue
                core = pj.core(conn)
                links = [x for x in (sp._model_link(core, *m) for m in s["models"]) if x]
                if not links:
                    said.append(f"{s['name']}: none of its models is here")
                    continue
                out = pj.create(conn, maker, sp.payload(conn, tpl, s["name"], s["description"], None, links, []), sample=True)
                try:
                    with conn.begin_nested():           # a step that fails takes back only the stage, not the project
                        said.append(_advance(conn, out["project"]["id"], s, pm_user))
                except Exception as exc:  # noqa: BLE001 - the project stays; how far it got is said
                    said.append(f"{s['name']}: made, but not taken to its stage: {str(exc)[:200]}")
    finally:
        perms.current.reset(token)
    return said
