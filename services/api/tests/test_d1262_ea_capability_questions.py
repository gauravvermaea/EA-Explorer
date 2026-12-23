"""D1262 (owner, 21 Dec 2026, 20:31): the "Establish or evolve the EA capability" kind of project asks what the
capability supports (strategy, portfolio, projects or solutions), the parts of the capability model, the type of team
and how success is measured. Answered: as suggested key questions only, a warning only (nothing is blocked), this kind
of project only. What can be abused here: a template_key is bookkeeping sent by the browser; a person can give one to a
question of their own, but the warning still only goes once a stakeholder accepts it, and the key is trimmed to 60
characters like any other field."""
import json
import re
from pathlib import Path

from eax import key_questions as kq
from eax import project_templates as pt

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT.parent / "web" / "src"
SEED = ROOT / "eax" / "seed" / "project_templates.json"
SQL = ROOT / "migrations" / "sql" / "0152_ea_capability_questions.sql"


def _template():
    return next(t for t in json.loads(SEED.read_text(encoding="utf-8"))["templates"] if t["code"] == "ea-capability")


def test_the_ea_capability_kind_of_project_asks_what_the_owner_listed():
    t = _template()
    qs = t["key_questions"]
    keys = [q["key"] for q in qs]
    assert len(qs) == 12 and len(set(keys)) == 12
    for k in ("what-it-serves", "capability-model", "team-type", "success-measures"):
        assert k in keys
    by = {q["key"]: q for q in qs}
    serves = (by["what-it-serves"]["question"] + by["what-it-serves"]["approach"]).lower()
    assert all(w in serves for w in ("strategy", "portfolio", "projects", "solutions"))
    team = by["team-type"]["approach"]
    assert all(w in team for w in ("Function-centric", "Strategy-centric", "IT-centric"))
    assert "KPI" in by["success-measures"]["approach"] and "target" in by["success-measures"]["approach"]
    # each is asked by one of the template's own suggested stakeholders
    names = {s["name"] for s in t["stakeholders"]}
    assert all(q["asked_by"] in names for q in qs)
    # the description says so; the other templates suggest none (this kind of project only)
    assert "type of team" in t["description"]
    others = [x for x in json.loads(SEED.read_text(encoding="utf-8"))["templates"] if x["code"] != "ea-capability"]
    assert not any(x.get("key_questions") for x in others)


def test_a_template_spec_keeps_its_suggested_questions_cleaned():
    spec = {k: v for k, v in _template().items() if k not in ("code", "name", "icon", "description", "sort")}
    assert [q["key"] for q in pt.clean_spec(spec)["key_questions"]] == [q["key"] for q in _template()["key_questions"]]
    got = pt.suggested_questions({"key_questions": [
        {"question": "  Who   asks?  ", "asked_by": " CIO "}, {"question": ""}, "not a question", {"key": "Same", "question": "a"},
        {"key": "same", "question": "b"}, {"question": "x" * 2000, "key": "k" * 99}]})
    assert [q["key"] for q in got] == ["who-asks", "same", "same-2", "k" * 60]
    assert got[0] == {"key": "who-asks", "question": "Who asks?", "asked_by": "CIO", "approach": ""}
    assert len(got[3]["question"]) == 1000
    assert len(pt.suggested_questions({"key_questions": [{"question": f"q{i}"} for i in range(60)]})) == 40
    assert "key_questions" in pt.__doc__


def test_the_warning_names_what_is_not_accepted_known_by_its_key():
    sugg = [{"key": "a", "question": "A?"}, {"key": "b", "question": "B?"}, {"key": "c", "question": "C?"}, {"key": "d", "question": "D?"}]
    mine = [{"id": "1", "template_key": "a", "question": "A, in our words?", "status": "accepted"},
            {"id": "2", "template_key": "b", "question": "B, reworded?", "status": "answered"},
            {"id": "3", "template_key": "c", "question": "C?", "status": "open"},
            {"id": "4", "template_key": "", "question": "Our own?", "status": "open"}]
    out = kq.open_suggestions(sugg, mine)
    assert [(x["key"], x["state"], x["id"]) for x in out] == [("b", "answered", "2"), ("c", "open", "3"), ("d", "removed", None)]
    assert out[0]["question"] == "B, reworded?" and out[2]["question"] == "D?"
    assert kq.open_suggestions(sugg, [{"id": str(i), "template_key": k, "question": k, "status": "accepted"} for i, k in enumerate("abcd")]) == []
    assert "warn only" in kq.open_suggestions.__doc__


def test_questions_keep_their_key_and_the_project_page_reads_the_checks():
    src = (ROOT / "eax" / "key_questions.py").read_text()
    assert "INSERT INTO proj.key_questions (project_id, sort_order, question, asked_by, approach, template_key, created_by)" in src
    assert 'k=_clean(data.get("template_key"), 60)' in src and "q.template_key" in src and '"template_key": q["template_key"]' in src
    assert len(kq._clean("x" * 100, 60)) == 60          # what can be abused: a key sent by the browser is trimmed
    proj = (ROOT / "eax" / "projects.py").read_text()
    assert 'out["template_checks"] = None if out["frozen"] else kq.template_checks(conn, p, out["key_questions"])' in proj


def test_the_migration_brings_the_same_questions_to_every_installation():
    sql = SQL.read_text(encoding="utf-8")
    assert "ALTER TABLE proj.key_questions ADD COLUMN IF NOT EXISTS template_key text NOT NULL DEFAULT ''" in sql
    assert "WHERE code = 'ea-capability' AND NOT (spec ? 'key_questions')" in sql      # a Super Admin's own are kept
    body = re.search(r"\$q\$(.*)\$q\$", sql, re.S).group(1)
    assert json.loads(body) == _template()["key_questions"]
    assert "Its key questions cover" in sql and "AND description = $d$" in sql
    v = (ROOT / "migrations" / "versions" / "0152_ea_capability_questions.py").read_text()
    assert 'revision = "0152_ea_capability_questions"' in v and 'down_revision = "0151_release_19_5_0"' in v
    assert "0152_ea_capability_questions.sql" in v and "DROP COLUMN IF EXISTS template_key" in v
    raw = SQL.read_bytes()
    assert b"\r\n" not in raw or b"\n" not in raw.replace(b"\r\n", b"")  # one line ending throughout (git keeps LF, a Windows checkout CRLF: either is right, never a mix)


def test_the_wizard_offers_them_and_the_project_home_warns():
    wiz = (WEB / "Projects.jsx").read_text(encoding="utf-8")
    assert "template_key: q.key })" in wiz and 'template_key: q.template_key || ""' in wiz
    assert "function TemplateChecks" in wiz and "<TemplateChecks p={p} id={id} />" in wiz and "nothing is blocked" in wiz
    assert '<Row label="Suggested key questions">' in wiz
    assert 'q.template_key && <span className="chip"' in (WEB / "KeyQuestions.jsx").read_text(encoding="utf-8")


def test_the_self_test_covers_it_in_the_api_a_journey_and_the_story():
    from eax.testing import api_scenarios as a
    from eax.testing import story
    from eax.testing import ui_flows as uf
    assert [q["template_key"] for q in a.EA_QUESTIONS] == [q["key"] for q in _template()["key_questions"]]
    got = {x["id"]: x for x in a.catalogue({"sid": "abc", "model": "m", "other_model": "o", "project": "p"})}
    pos, neg = got["AS-142"], got["AS-143"]
    assert pos["kind"] == "positive" and neg["kind"] == "negative" and neg["needs"] == ["project"]
    made = next(s for s in pos["steps"] if s["method"] == "post" and s["path"] == "/api/v1/projects")
    assert made["body"]["template"] == "ea-capability" and len(made["body"]["key_questions"]) == 12
    whats = " ".join(s["what"] for s in pos["steps"])
    assert "record the CIO's acceptance" in whats and "names it removed" in whats
    assert any(s.get("finds") == {"key": "success-measures", "state": "removed"} for s in pos["steps"])
    assert any(s.get("body", {}).get("template_key") == "x" * 80 for s in neg["steps"] if isinstance(s.get("body"), dict))
    j = next(x for x in uf.EA_CAPABILITY_JOURNEYS if x["name"].startswith("EA capability project:"))
    assert j in uf.JOURNEYS and j["roles"] == ["super-admin"] and j.get("why_no_refusal") and j.get("why_headless")
    assert all(next(iter(s)) in uf.STEP_KINDS for s in j["steps"])
    texts = json.dumps(j["steps"])
    assert "#/projects/new?template=ea-capability" in texts and "EA capability model template" in texts
    assert "12 of 12 key questions suggested" in texts and "11 of 12 key questions suggested" in texts
    part = next(p for p in story.PARTS if p["title"] == "Northwind sets up its EA capability")
    assert story.PARTS[-1]["title"] == "Wrap-up" and story.PARTS[-2] is part
    told = json.dumps(part["scenes"])
    for want in ("Establish or evolve the EA capability", "EA capability model template", "Key questions",
                 "12 of 12 key questions", "Record the stakeholder's decision", "11 of 12 key questions"):
        assert want in told
    assert story.EA_PROJECT.startswith("self_test_{sid}_") and story.EA_MODEL.startswith("self_test_{sid}_")   # removed at the run's end
    assert "Northwind sets up its EA capability" in (ROOT.parents[1] / "docs" / "story.md").read_text(encoding="utf-8")
    assert "| AS-142 |" in (ROOT.parents[1] / "docs" / "api-scenarios.md").read_text(encoding="utf-8")
