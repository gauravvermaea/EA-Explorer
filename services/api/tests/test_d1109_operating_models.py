"""Operating models in a project (Release 17, D1109; owner, 6 Dec 2026: "Please build it I assume people will be able to
add more of the elements as they see fit in each area"). What they promise, without a database: every area a list
that takes more items, states that keep their items' ids so they compare, gaps made tasks, the agreed picture as PDF,
PNG and PowerPoint, the tab, the help, the How do I page, the backups, the story and the API scenarios."""

from __future__ import annotations

import copy
import io
import json
import re
import zipfile
from pathlib import Path

import pytest

from eax import operating_models as om
from eax import org_backup as ob
from eax import project_backup as pb
from eax.metamodel_edit import EditError

ROOT = Path(__file__).resolve().parents[1]          # services/api
REPO = ROOT.parents[1]
WEB = REPO / "services" / "web" / "src"


def _starter() -> dict:
    return om._fresh_ids(om.STARTER)


# ---------------------------------------------------------------- what an operating model is made of
def test_every_agreed_area_is_there_and_is_a_list():
    keys = [a["key"] for a in om.areas()]
    for k in ("value", "triggers", "lanes", "side", "outputs", "feedback", "teams", "forums", "escalation", "fast_track",
              "measures", "risks", "suppliers", "locations", "information", "systems"):
        assert k in keys, k
    assert set(om.KINDS) == {"current", "transition", "target"}
    teams = next(a for a in om.areas() if a["key"] == "teams")
    assert [f["key"] for f in teams["fields"]] == ["name", "count", "does", "decides"]
    forums = next(a for a in om.areas() if a["key"] == "forums")
    assert "cadence" in [f["key"] for f in forums["fields"]] and "monthly" in om.CADENCES
    assert {a["key"] for a in om.areas() if a["chips"]} == {"suppliers", "locations", "information", "systems"}


def test_the_starter_is_a_service_operation_with_every_item_given_an_id():
    c = _starter()
    assert set(c) == set(om.AREA_KEYS)
    ids = [x["id"] for k in om.AREA_KEYS for x in c[k]] + [s["id"] for ln in c["lanes"] for s in ln["steps"]]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r"[0-9a-f]{12}", i) for i in ids)
    assert "manufactur" not in json.dumps(om.STARTER).lower()           # the owner: not manufacturing
    assert om._fresh_ids(c)["teams"][0]["id"] != c["teams"][0]["id"]      # a template's items are new items


def test_content_is_cleaned_and_unknown_areas_and_fields_are_dropped():
    c = om._norm_content({"teams": [{"name": "  Desk  ", "count": "3", "secret": "x"}], "nope": [{"x": 1}],
                          "lanes": [{"name": "Intake", "steps": [{"text": "Receive"}, "junk"]}]})
    assert c["teams"][0]["name"] == "Desk" and "secret" not in c["teams"][0] and "nope" not in c
    assert [s["text"] for s in c["lanes"][0]["steps"]] == ["Receive"]
    assert om.count(c) == 3


# ---------------------------------------------------------------- an item's fields, checked
def test_an_item_needs_its_name_a_whole_number_of_people_and_a_known_cadence():
    with pytest.raises(EditError, match="Write the team."):
        om._values(None, {"id": 1}, "teams", {"does": "x"})
    with pytest.raises(EditError, match="whole number"):
        om._values(None, {"id": 1}, "teams", {"name": "Desk", "count": "many"})
    with pytest.raises(EditError, match="The cadence is one of"):
        om._values(None, {"id": 1}, "forums", {"name": "Board", "cadence": "sometimes"})
    with pytest.raises(EditError, match="Write the step."):
        om._values(None, {"id": 1}, "steps", {"text": " "})
    row = om._values(None, {"id": 1}, "forums", {"name": "Board", "cadence": "Monthly"})
    assert row["cadence"] == "monthly" and row["chair"] == ""
    with pytest.raises(EditError, match="Choose the area"):
        om._area("nowhere")


class _State:
    """Enough of a state in memory: the module's reads and writes go to it."""

    def __init__(self, monkeypatch, content):
        self.content = content
        self.events = []
        s = {"id": 5, "guid": "s1", "name": "Current state", "content": content, "model_id": 9}
        m = {"id": 9, "status": "agreed", "name": "Claims operations"}
        monkeypatch.setattr(om, "_project", lambda conn, project, user, what: {"id": 1, "name": "P", "guid": "p1"})
        monkeypatch.setattr(om, "_state", lambda conn, p, sid: (s, m))
        monkeypatch.setattr(om, "_save", lambda conn, st, c, user: setattr(self, "content", c) or s.update(content=c))
        monkeypatch.setattr(om, "_touch", lambda conn, m_, user, action, note="": self.events.append(action) or " It was agreed: it is a draft again.")


class _U:
    username = "thandi"
    roles = ["user"]


def test_people_add_as_many_items_as_they_need_in_every_area(monkeypatch):
    st = _State(monkeypatch, _starter())
    before = len(st.content["teams"])
    for n in range(3):
        om.add_item(None, "p1", _U(), "s1", {"area": "teams", "name": f"Team {n}", "count": str(n + 1)})
    assert len(st.content["teams"]) == before + 3
    lane = st.content["lanes"][0]["id"]
    r = om.add_item(None, "p1", _U(), "s1", {"area": "steps", "lane": lane, "text": "Triage by AI"})
    assert st.content["lanes"][0]["steps"][-1]["text"] == "Triage by AI" and "draft again" in r["message"]
    om.add_item(None, "p1", _U(), "s1", {"area": "lanes", "name": "Recoveries", "owner": "Legal"})
    assert st.content["lanes"][-1]["steps"] == []
    first = st.content["measures"][0]["id"]
    om.add_item(None, "p1", _U(), "s1", {"area": "measures", "name": "Leakage", "after": first})
    assert st.content["measures"][1]["name"] == "Leakage"                  # after the item named
    with pytest.raises(EditError, match="Choose the lane"):
        om.add_item(None, "p1", _U(), "s1", {"area": "steps", "lane": "nope", "text": "x"})


def test_an_item_changes_moves_goes_to_another_lane_and_is_removed(monkeypatch):
    st = _State(monkeypatch, _starter())
    t0, t1 = (x["id"] for x in st.content["teams"][:2])
    om.change_item(None, "p1", _U(), "s1", "teams", t0, {"count": "12"})
    assert st.content["teams"][0]["count"] == "12" and st.content["teams"][0]["name"] == "Service desk"
    om.change_item(None, "p1", _U(), "s1", "teams", t0, {"move": 1})
    assert [x["id"] for x in st.content["teams"][:2]] == [t1, t0]
    step = st.content["lanes"][0]["steps"][0]["id"]
    om.change_item(None, "p1", _U(), "s1", "steps", step, {"lane": st.content["lanes"][2]["id"]})
    assert step in [s["id"] for s in st.content["lanes"][2]["steps"]] and step not in [s["id"] for s in st.content["lanes"][0]["steps"]]
    om.remove_item(None, "p1", _U(), "s1", "teams", t0)
    assert t0 not in [x["id"] for x in st.content["teams"]]
    with pytest.raises(EditError, match="No such item"):
        om.remove_item(None, "p1", _U(), "s1", "teams", t0)


# ---------------------------------------------------------------- states compare by the ids items keep
def test_gaps_between_two_states_item_by_item():
    a = _starter()
    b = copy.deepcopy(a)                       # a new state is a copy: the same ids
    b["teams"][0]["count"] = "12"
    b["teams"].append({"id": "t9", "name": "Claims bots", "does": "Triage"})
    removed_forum = b["forums"].pop(1)
    b["lanes"][0]["steps"].append({"id": "s9", "text": "Triage by AI"})
    gone_step = b["lanes"][2]["steps"].pop(0)
    d = om.diff(a, b)
    assert d["counts"] == {"added": 2, "changed": 1, "removed": 2}
    assert d["marks"][f"teams:{a['teams'][0]['id']}"] == "changed" and d["marks"]["teams:t9"] == "added"
    assert d["marks"][f"forums:{removed_forum['id']}"] == "removed" and d["marks"][f"steps:{gone_step['id']}"] == "removed"
    ch = next(g for g in d["gaps"] if g["change"] == "changed")
    assert ch["text"].startswith("Service desk (12)") and ch["was"].startswith("Service desk:")
    assert next(g for g in d["gaps"] if g["key"] == "steps:s9")["lane"] == "Intake"
    assert om.diff(a, copy.deepcopy(a))["gaps"] == []


def test_the_gaps_chosen_become_tasks_never_by_themselves(monkeypatch):
    from eax import project_tasks as pt
    a = _starter()
    b = copy.deepcopy(a)
    b["teams"][0]["count"] = "12"
    b["risks"].append({"id": "r9", "risk": "Fraud", "control": "Analytics"})
    made = []
    monkeypatch.setattr(om, "_project", lambda conn, project, user, what: {"id": 1, "guid": "p1", "name": "P"})
    monkeypatch.setattr(om, "_model", lambda conn, p, mid: {"id": 9, "name": "Claims operations"})
    monkeypatch.setattr(om, "_pair", lambda conn, p, m, x, y: ({"name": "Current state", "content": a}, {"name": "Target state", "content": b}))
    monkeypatch.setattr(om, "_event", lambda *a_, **k: None)
    monkeypatch.setattr(pt, "add", lambda conn, project, user, d: made.append(d) or {"id": "t"})
    r = om.gaps_to_tasks(None, "p1", _U(), "m1", {"from": "a", "to": "b", "keys": ["risks:r9"]})
    assert r["made"] == 1 and len(made) == 1
    assert made[0]["title"] == "Claims operations: Bring in risks and controls: Fraud → Analytics"
    with pytest.raises(EditError, match="Choose the gaps"):
        om.gaps_to_tasks(None, "p1", _U(), "m1", {"from": "a", "to": "b", "keys": []})
    with pytest.raises(EditError, match="compare them again"):
        om.gaps_to_tasks(None, "p1", _U(), "m1", {"from": "a", "to": "b", "keys": ["teams:gone"]})


# ---------------------------------------------------------------- the picture
def _view(compare: bool = True) -> dict:
    a = _starter()
    b = copy.deepcopy(a)
    b["teams"].append({"id": "t9", "name": "Claims & bots <AI>", "does": "Triage"})
    gone = b["forums"].pop(1)
    d = om.diff(a, b) if compare else {"marks": {}}
    removed = {"forums": [gone]} if compare else {}
    return {"title": "Claims operations", "subtitle": "Target state", "content": om._norm_content(b), "marks": d["marks"],
            "removed": removed}


def test_the_layout_is_the_agreed_one():
    boxes = {b.get("area"): b for b in om.layout(_view())}
    mid = lambda b: b["x"] + b["w"] / 2   # noqa: E731
    assert boxes["teams"]["x"] < boxes["forums"]["x"] and boxes["teams"]["y"] == boxes["forums"]["y"]     # teams left, governance right
    assert boxes["triggers"]["x"] < boxes["lanes"]["x"] < boxes["outputs"]["x"]                            # the flow in the middle
    assert boxes["teams"]["y"] < boxes["lanes"]["y"] < boxes["escalation"]["y"] < boxes["suppliers"]["y"]
    assert mid(boxes["escalation"]) < mid(boxes["measures"]) < mid(boxes["risks"])                          # escalation bottom left
    for b in om.layout(_view()):
        assert 0 <= b["x"] and b["x"] + b["w"] <= om.W and b["y"] + b["h"] <= om.H
        assert len(b["lines"]) * om.LINE <= max(b["h"], 60)                                                  # never spills out


def test_the_differences_are_orange_and_what_is_gone_is_crossed_out():
    lines = [ln for b in om.layout(_view()) for ln in b["lines"]]
    assert any(st == "added" and "Claims & bots" in t for t, st, _b in lines)
    assert any(st == "removed" and "Operations review" in t for t, st, _b in lines)
    assert not any(st for t, st, _b in (ln for b in om.layout(_view(False)) for ln in b["lines"]))


def test_a_long_area_says_how_much_more_there_is():
    v = _view(False)
    v["content"]["risks"] = [{"id": f"r{n}", "risk": f"Risk {n}", "control": "c", "owner": "o"} for n in range(40)]
    box = next(b for b in om.layout(v) if b.get("area") == "risks")
    assert box["lines"][-1][0].startswith("… and ")


def test_exports_are_files():
    assert om._pdf(_view()).startswith(b"%PDF")
    assert om._png(_view(), scale=1).startswith(b"\x89PNG")
    z = zipfile.ZipFile(io.BytesIO(om._pptx(_view())))
    slide = z.read("ppt/slides/slide1.xml").decode()
    assert "Claims &amp; bots &lt;AI&gt;" in slide and 'strike="sngStrike"' in slide and om.ORANGE in slide
    assert "Governance and cadence" in slide and "Escalation and fast track" in slide


def test_export_refuses_another_format(monkeypatch):
    with pytest.raises(EditError, match="Export as pdf, png or pptx."):
        om.export(None, "p1", _U(), "m1", "svg")


# ---------------------------------------------------------------- tables, routes, backups, report
def test_the_migration_and_its_tables():
    sql = (ROOT / "migrations" / "sql" / "0136_r17_operating_models.sql").read_text(encoding="utf-8")
    for t in ("operating_models", "operating_model_states", "operating_model_events", "operating_model_templates"):
        assert f"CREATE TABLE IF NOT EXISTS proj.{t} " in sql, t
    assert "CHECK (kind IN ('current', 'transition', 'target'))" in sql and "content     jsonb" in sql
    for fk in ("operating_models (project_id)", "operating_model_states (model_id", "operating_model_events (model_id"):
        assert fk in sql, fk                                                    # every foreign key indexed
    py = (ROOT / "migrations" / "versions" / "0136_r17_operating_models.py").read_text(encoding="utf-8")
    assert 'revision = "0136_r17_operating_models"' in py and 'down_revision = "0135_release_16_5_0"' in py


def test_the_routes(monkeypatch):
    from eax.app import create_app
    rules = {(r.rule, m) for r in create_app(testing=True).url_map.iter_rules() for m in r.methods}
    for want in (("/api/v1/projects/<string:project>/operating-models", "GET"), ("/api/v1/projects/<string:project>/operating-models", "POST"),
                 ("/api/v1/projects/<string:project>/operating-models/elements", "GET"),
                 ("/api/v1/projects/<string:project>/operating-models/<string:mid>", "PUT"),
                 ("/api/v1/projects/<string:project>/operating-models/<string:mid>/<string:act>", "POST"),
                 ("/api/v1/projects/<string:project>/operating-models/<string:mid>/<string:act>", "GET"),
                 ("/api/v1/projects/<string:project>/operating-model-states/<string:sid>", "POST"),
                 ("/api/v1/projects/<string:project>/operating-model-states/<string:sid>/<string:area>/<string:iid>", "DELETE"),
                 ("/api/v1/operating-model-templates/<string:tid>", "DELETE")):
        assert want in rules, want


def test_a_project_backup_and_the_organisation_part_carry_them():
    tables = [t for t, *_ in pb.TABLES]
    assert tables.index("operating_models") < tables.index("operating_model_states") < tables.index("operating_model_events")
    states = next(x for x in pb.TABLES if x[0] == "operating_model_states")
    assert states[2] == {"model_id": "operating_models"}
    assert {"operating_models", "operating_model_states"} <= pb.NEW_GUID
    assert ob.PROJ_TABLES["operating_model_templates"][1] == "guid"


def test_the_deck_and_the_report_carry_them():
    src = (ROOT / "eax" / "deck.py").read_text(encoding="utf-8")
    assert '"operating_models"' in src and "om.report_section(" in src and "How we will operate" in src


def test_the_report_section_says_what_changes_to_the_target(monkeypatch):
    a = _starter()
    b = copy.deepcopy(a)
    b["teams"].append({"id": "t9", "name": "Claims bots"})
    monkeypatch.setattr(om, "_rows", lambda conn, sql, **k: [{"id": 9, "guid": "m1", "name": "Claims operations", "status": "draft",
                                                               "description": ""}])
    monkeypatch.setattr(om, "_states", lambda conn, mid: [{"name": "Current state", "kind": "current", "content": a},
                                                         {"name": "Target state", "kind": "target", "content": b}])
    sec = om.report_section(None, {"id": 1})
    assert sec[0]["changes"] == {"added": 1, "changed": 0, "removed": 0} and "Teams: added Claims bots" in sec[0]["gaps"]
    assert sec[0]["teams"][-1] == "Claims bots" and sec[0]["states"][1]["kind"] == "target"


# ---------------------------------------------------------------- the screen, its help, its page, the story
def test_the_tab_beside_the_canvas_and_the_journeys():
    projects = (WEB / "Projects.jsx").read_text(encoding="utf-8")
    assert '["journeys", "Customer journeys"], ["opmodels", "Operating models"]' in projects
    assert '"canvas", "journeys", "opmodels", "business"]' in projects
    assert '{tab === "opmodels" && <OperatingModelsTab p={p} />}' in projects
    tab = (WEB / "OperatingModels.jsx").read_text(encoding="utf-8")
    for words in ("＋ New operating model", "＋ add", "＋ step", "＋ lane", "＋ state", "Compare with…", "Make tasks of the chosen gaps",
                  '<option value="png">PNG picture</option>', "Save this state as a template…", 'import "./operating-models.css";'):
        assert words in tab, words
    css = (WEB / "operating-models.css").read_text(encoding="utf-8")   # not OperatingModels.css: one stem per file
    assert ".om-teams { grid-column: 1 / 7;" in css and ".om-forums { grid-column: 7 / 13;" in css and ".om-escalation { grid-column: 1 / 5;" in css


def test_the_help_and_the_how_do_i_page():
    cat = json.loads((WEB / "help" / "catalogue.json").read_text(encoding="utf-8"))
    assert "Make tasks of the chosen gaps" in " ".join(cat["tab:Operating models"]["how"])
    page = (REPO / "docs/site/how-do-i/design-an-operating-model.md").read_text(encoding="utf-8")
    assert "screen: #/projects/{p}/opmodels" in page and page.count("## Steps") == 1 and "**The goal:**" in page
    steps = [ln for ln in page.splitlines() if re.match(r"^\d+\.\s", ln)]
    assert len(steps) == 5                                                      # the video's scenes (make_all.how_do_i)
    rows = json.loads((REPO / "docs/site/shots/screens.json").read_text(encoding="utf-8"))
    row = next(r for r in rows if r["page"] == "design-an-operating-model")
    assert {k: row[k] for k in ("title", "screen", "file")} == {"title": "Design an operating model", "screen": "#/projects/{p}/opmodels",
                                                                "file": "design-an-operating-model.png"}
    assert row.get("do") == 'compare "Today"'                                  # the picture compares 2028 with Today (D1115)
    assert "design-an-operating-model" in (REPO / "docs/manuals/manuals.json").read_text(encoding="utf-8")


def test_the_story_opens_the_tab_and_the_api_scenarios_use_it():
    from eax.testing import story
    assert "#/projects/{id}/opmodels" in set(story.planned_screens())
    from eax.testing import api_scenarios as A
    src = (ROOT / "eax" / "testing" / "api_scenarios.py").read_text(encoding="utf-8")
    assert 'sc("AS-109", "Project › Operating models"' in src and 'sc("AS-110", "Project › Operating models"' in src
    assert hasattr(A, "st")
