"""D1386: the run makes one of each kind of data the API matrix reads, before the matrix, and takes back what lives
outside its model and project after it (owner, 1 Jan 2027, 11:37: "Close them all in one go all the gaps")."""

from pathlib import Path

from eax.testing import api_matrix as am
from eax.testing import api_scenarios as S
from eax.testing import seed_data as SD

IDS = {"sid": "abc123", "model": "M1", "other_model": "M2", "project": "P1"}


def test_every_placeholder_is_kept_by_an_earlier_step_and_every_name_is_the_runs():
    steps, back = SD.plan(IDS)
    kept: set[str] = set()
    for s in steps:
        assert set(S._left([s["path"], s.get("body")])) <= kept, s["what"]
        if s.get("save"):
            kept.add(s["save"])
        body = s.get("body") or {}
        for k in ("name", "title", "topic", "question", "subject"):
            if k in body:
                assert body[k].startswith("self_test_abc123"), (s["what"], body[k])
    for s in back:
        assert set(S._left([s["path"], s.get("body")])) <= kept, s["what"]


def test_what_lives_outside_the_model_and_project_is_taken_back():
    steps, back = SD.plan(IDS)
    made = {s["save"] for s in steps if s.get("save")}
    assert {"draft", "mr", "ticket", "req"} <= made
    taken = " ".join(s["path"] for s in back)
    for k in ("{draft}", "{mr}", "{ticket}", "{req}"):
        assert k in taken


def test_nothing_is_planned_without_the_runs_fixtures():
    steps, _back = SD.plan({"sid": "x"})
    assert all("/projects/" not in s["path"] and "/models/" not in s["path"] for s in steps)


def test_a_step_that_fails_is_said_and_the_rest_go_on(monkeypatch):
    said, calls = [], []

    def do(base, step, token, saved):
        calls.append(step["path"])
        if "tickets" in step["path"]:
            return 500, {"message": "no"}, ""
        return (200 if step.get("mcp") else 201), {"id": "X1", "task": "T1"}, ""
    monkeypatch.setattr(S, "_do", do)
    monkeypatch.setattr(S, "wait_for", lambda *a, **k: ("passed", "done"))
    forms = []
    monkeypatch.setattr(S, "upload_parts", lambda base, path, token, parts, fields: forms.append((path, parts, fields)) or (201, {}))
    made = SD.make("http://x", {"super-admin": "S", "architect": "A"}, IDS, said.append)
    assert any("a service desk ticket: not made" in m for m in said)
    assert any("kinds of test data made" in m for m in said)
    assert any("/tradeoffs" in c for c in calls)              # went on after the ticket
    SD.remove("http://x", {"super-admin": "S", "architect": "A", "report-viewer": "R"}, made, said.append)
    assert any("/reject" in c for c in calls) and not any("{ticket}" in c for c in calls)
    assert forms and forms[0][1] == {} and forms[0][2]["title"].startswith("self_test_abc123")   # a planned document: no file


def test_the_run_makes_it_before_the_matrix_and_takes_it_back_after():
    src = (Path(__file__).resolve().parents[1] / "eax" / "testing" / "run.py").read_text(encoding="utf-8")
    first = src.index("seeded = seed_data.make(API, test_tokens, ids, r.log)")
    assert first < src.index("api_matrix.run(API, spec, test_tokens, ids", first)
    assert src.index("seed_data.remove(API, test_tokens, seeded, r.log)") > first


def test_a_calendar_and_a_sheet_are_read_in_the_runs_project():
    ep = {"path": "/api/v1/calendars/{cal}", "method": "get", "words": {}}
    assert am.words_for(ep, {"project": "P1"}) == {"cal": "P1"}
    assert am.words_for(ep, {}) == {}
    sheet = {"path": "/api/v1/tracking-sheets/{scope}/{sid}", "method": "get", "words": {}}
    assert am.words_for(sheet, {"project": "P1"}) == {"scope": "P1"}


def test_a_discovery_source_and_a_load_are_made_and_taken_back():
    steps, back = SD.plan(IDS)
    made = {s["save"] for s in steps if s.get("save")}
    assert {"dsrc", "load"} <= made
    taken = " ".join(f"{s['method']} {s['path']}" for s in back)
    assert "delete /api/v1/discovery-sources/{dsrc}" in taken and "delete /api/v1/loads/{load}" in taken
    assert any(s["path"] == "/api/v1/admin/optimisation" for s in steps)


def test_a_monte_carlo_run_a_planned_document_and_a_scenario_assessment():
    steps, _back = SD.plan(IDS)
    what = [s["what"] for s in steps]
    i = what.index("a Monte Carlo study")
    assert what[i + 1].startswith("the study's inputs") and what[i + 2] == "a Monte Carlo run of the study"
    assert steps[i + 2]["path"].endswith("/monte-carlo/{study}/run")
    doc = next(s for s in steps if s.get("form_only"))
    assert doc["path"].endswith("/items/{item}/documents") and "file" not in doc["form_only"]
    assert any(s.get("mcp") == "record_scenario_assessment" and s.get("confirm") for s in steps)
