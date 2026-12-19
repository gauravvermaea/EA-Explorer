"""D1251 (owner, 19 Dec 2026, 12:02: "Can you make some seed data for projects in various stages of completion"; "4-5
projects"): five laptop sample projects, just started, vision agreed, in development, planning the move and complete,
each run to its stage by its Project Manager through the screens' own functions (eax/seed/sample_stages.py).

What can be abused here: nothing new: laptop sample data only, made by the seed as the test users, through the same
permission checks as the screens (the Project Manager's own rights, D1247).
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from eax.seed import sample_stages as S

REPO = Path(__file__).resolve().parents[3]
PHASES = ["P", "A", "B", "C", "C-D", "C-A", "D", "E", "F", "G", "H", "RM", "X"]


def test_five_stages_from_nothing_to_complete():
    assert len(S.STAGES) == 5 and len({s["name"] for s in S.STAGES}) == 5
    assert all(s["name"].endswith("(sample)") for s in S.STAGES)
    done = [len(S.done_phases(PHASES, s["done_through"])) for s in S.STAGES]
    assert done == sorted(done) and done[0] == 0 and done[-1] == len(PHASES)
    assert S.done_phases(PHASES, "A") == ["P", "A"]
    assert S.done_phases(PHASES, "C") == ["P", "A", "B", "C", "C-D", "C-A"]      # C's parts with it
    assert S.done_phases(PHASES, "E") == ["P", "A", "B", "C", "C-D", "C-A", "D", "E"]
    assert S.done_phases(PHASES, "") == [] and S.done_phases(PHASES, "*") == PHASES


def test_the_plan_runs_phase_after_phase_from_the_start():
    got = S.plan_dates(["P", "A", "B"], 8, date(2026, 12, 19))
    assert got["P"][0] == date(2026, 10, 24) and got["A"][0] == date(2026, 11, 21) and got["B"][1] == date(2027, 1, 15)
    assert all(a <= b for a, b in got.values())


def test_each_stage_reads_like_its_stage():
    by = {s["done_through"]: s for s in S.STAGES}
    assert not any(done for *_x, done in by[""]["milestones"][1:])                          # just started: ahead
    late = [m for m in by["E"]["milestones"] if m[2] < 0 and not m[3]]
    assert late, "planning the move has a late milestone"
    assert any(r == "amber" for r, *_x in by["C"]["status"]) and any(r == "amber" for r, *_x in by["E"]["status"])
    assert all(st == "Done" for _t, st, _w in by["*"]["tasks"])
    for s in S.STAGES:
        assert all(st in ("Open", "Done") for _t, st, _w in s["tasks"])                     # standard statuses
        assert {w for _t, _s, w in s["tasks"]} <= {"user_project_manager", "user_architect", "user_lead_architect"}


def test_run_by_the_project_manager_and_made_in_the_seed():
    assert S.PM == ("user_project_manager", ("user",))
    src = (REPO / "services/api/eax/seed/sample_stages.py").read_text(encoding="utf-8")
    for call in ("pm.set_phase_plan(", "pj.mark_step(", "pj.mark_phase(", "pm.add_milestone(", "pm.add_status(", "tk.add(",
                 "pj.mark_project("):
        assert call in src, call
    assert "conn.begin_nested()" in src and 'pt.get(conn, "transformation")' in src
    later = (REPO / "services/api/eax/seed/later.py").read_text(encoding="utf-8")
    assert later.index('steps.append(("Sample projects, one per project template"') < later.index("sample_stages))")
