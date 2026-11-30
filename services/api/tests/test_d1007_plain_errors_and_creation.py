"""D1007 (owner, 29 Nov 2026, 18:31 to 18:37): "ensure error messages are more user friendly. Today I had no idea that I
had to select an icon"; "when an error happens in UI, we need the error message on top and some sort of red pointer
where we need to fix it"; "Can you ensure test cases from UI and api have 1. Model creation scratch derive from library
2. Same for project"; "all these should have new tests"."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

REPO = Path(__file__).resolve().parents[3]
WEB = REPO / "services/web"
CASES = json.loads((WEB / "tests/error_cases.json").read_text(encoding="utf-8"))["cases"]
API = REPO / "services/api/eax"


# ---------------------------------------------------------------- the API's plain words
@pytest.mark.parametrize("case", CASES, ids=[c["what"] for c in CASES])
def test_each_refusal_has_its_plain_words(case):
    from eax import friendly_errors as fe
    assert fe.explain(case["errors"]) == case["message"]
    assert fe.fields(case["errors"]) == case["fields"]


def test_the_words_a_person_can_act_on():
    from eax import friendly_errors as fe
    # the owner's own 422: the form sent a field the server did not take; it now says which and what to do
    icon = fe.explain({"json": {"icon": ["Unknown field."]}})
    assert icon.startswith("Icon is not something this form takes") and "reload the page" in icon
    assert fe.explain({"json": {"name": ["Missing data for required field."]}}) == "Name is needed: fill it in."
    many = fe.explain({"json": {"name": ["Missing data for required field."], "url": ["Not a valid string."]}})
    assert many.startswith("Please check these:") and "Name is needed" in many and "Address must be text" in many
    assert fe.fields({"json": {"scope": {"models": {"0": ["Not a valid string."]}}}})[0]["label"] == "Scope › Models, item 1"
    assert "(in the address)" in fe.explain({"query": {"limit": ["Not a valid integer."]}})
    for raw in ("Unprocessable Entity", "UNPROCESSABLE ENTITY", "Unknown field.", "422"):
        assert raw not in fe.explain({"json": {"x": ["Unknown field."]}}).split(":")[0]


def test_a_value_the_database_could_not_take_says_what_it_should_be():
    from eax import friendly_errors as fe
    assert fe.database_value('invalid input syntax for type uuid: "model"') == 'A value given is not valid: "model" is not an id (a guid).'
    assert "a whole number" in fe.database_value('invalid input syntax for type integer: "x"')
    assert "longer than this field takes" in fe.database_value("value too long for type character varying(120)")
    assert fe.database_value("something else").startswith("A value given is not valid")


def test_the_screens_give_the_same_words():
    """The browser's copy (src/errorText.js) against the same cases: node services/web/tests/error_text.test.mjs."""
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed here: services/web/tests/error_text.test.mjs runs where it is")
    out = subprocess.run([node, str(WEB / "tests/error_text.test.mjs")], capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stdout + out.stderr


def _app(monkeypatch):
    pytest.importorskip("flask_smorest")
    from eax import auth
    from eax.app import create_app
    user = auth.User(username="t", roles=["super-admin"])
    monkeypatch.setattr(auth, "current_user", lambda: user)
    return create_app(testing=True)


def test_a_new_model_with_no_name_is_refused_in_plain_words(monkeypatch):
    """API: POST /api/v1/models without a name is refused by its checks before anything is done (no database), and the
    answer says "Name is needed", names the field, and puts the message first."""
    r = _app(monkeypatch).test_client().post("/api/v1/models", json={"kind": "project"})
    assert r.status_code == 422, r.get_data(as_text=True)[:300]
    body = r.get_json()
    assert body["message"] == "Name is needed: fill it in."
    assert body["fields"] == [{"field": "name", "label": "Name", "problem": "Name is needed: fill it in"}]
    assert body["error_code"] == "EAX-API-422" and body["to_do"]
    assert next(iter(json.loads(r.get_data(as_text=True)))) == "message"      # first: the self-test reads 800 bytes


def test_a_field_the_form_does_not_take_says_so(monkeypatch):
    """The owner's case (17:26): a field the server did not know answered "422 UNPROCESSABLE ENTITY" and nothing else."""
    r = _app(monkeypatch).test_client().post("/api/v1/models", json={"kind": "project", "name": "x", "no_such_field": 1})
    assert r.status_code == 422
    msg = r.get_json()["message"]
    assert msg.startswith("No such field is not something this form takes") and "reload the page" in msg


def test_the_new_model_form_takes_the_icon_it_sends():
    """The bug itself (D1001's fix, kept): the New model dialog sends icon, and the API's form takes it."""
    src = (API / "api/models.py").read_text(encoding="utf-8")
    assert "icon = fields.String(load_default=None" in src[src.index("class CreateIn"):src.index("class CreateOut")]
    assert "icon: iconName" in (WEB / "src/ModelOps.jsx").read_text(encoding="utf-8")


def test_every_error_answer_says_something():
    """An answer with only its status (abort(404)) gets its meaning and what to do; a server error says it was not the
    person's doing and the request id to give."""
    src = (API / "app.py").read_text(encoding="utf-8")
    assert "friendly_errors.explain(body[\"errors\"])" in src and '"fields": friendly_errors.fields(body["errors"])' in src
    assert "an answer with only its status" in src
    assert "it was not something you did" in src and "give your System Admin this request id" in src
    assert "friendly_errors.database_value(first)" in src


# ---------------------------------------------------------------- the screens: on top, and a red pointer
def test_the_screens_never_show_a_status_alone():
    auth = (WEB / "src/auth.js").read_text(encoding="utf-8")
    assert 'import { errorText, fields as errorFields } from "./errorText.js";' in auth
    assert auth.count("errorText(") >= 3                       # apiFetch, apiBlob and apiUpload
    assert "`${response.status} ${response.statusText}`" not in auth
    assert 'new CustomEvent("eax:api-error"' in auth and 'new CustomEvent("eax:api-call"' in auth


def test_a_popup_shows_the_message_on_top_and_points_at_each_field():
    jsx = (WEB / "src/ModelOps.jsx").read_text(encoding="utf-8")
    modal = jsx[jsx.index("export function Modal("):jsx.index("export function Field(")]
    assert 'window.addEventListener("eax:api-error", failed)' in modal and 'className="ed-problem" role="alert"' in modal
    assert modal.index('className="ed-problem"') < modal.index("{children}")          # on top, above the form
    field = jsx[jsx.index("export function Field("):jsx.index("// ------------------------------------------------------------------ create a model")]
    assert '"ed-field bad"' in field and 'className="ed-pointer"' in field and "▲ {bad.problem}" in field
    css = (WEB / "src/styles.css").read_text(encoding="utf-8")
    assert ".ed-problem {" in css and ".ed-pointer {" in css and ".ed-field.bad > input" in css


def test_the_field_named_is_the_one_marked():
    """problemFor matches a field by its label as the screen shows it (or its API name)."""
    jsx = (WEB / "src/ModelOps.jsx").read_text(encoding="utf-8")
    assert "export function problemFor(fields, text, name)" in jsx
    assert "norm(f.label) === t" in jsx and "norm(f.field) === n" in jsx


def test_new_model_says_what_is_missing_instead_of_a_grey_button():
    jsx = (WEB / "src/ModelOps.jsx").read_text(encoding="utf-8")
    dlg = jsx[jsx.index("function NewModelDialog") if "function NewModelDialog" in jsx else jsx.index("const [needsShown"):]
    assert '{ field: "name", label: "Name", problem: "Give it a name" }' in dlg
    assert '{ field: "source", label: "Start from", problem: "Choose the model to start from" }' in dlg
    assert "disabled={busy || !!createWhy}" in dlg and "!name.trim() || (kind !== \"root\" && !source)} onClick={create}" not in dlg
    assert "Before it can be created:" in dlg


# ---------------------------------------------------------------- models and projects made every way: the API
def test_the_api_makes_models_every_way():
    from eax.testing import creation_check as cc
    root = {"id": "r1", "kind": "template", "name": "ArchiMate 4"}
    lib = {"id": "l1", "kind": "reference", "name": "Insurance reference", "entity_count": 40}
    assert cc.sources([{"id": "x", "kind": "template", "name": "Other"}, root, lib,
                       {"id": "s", "kind": "reference", "name": "self_test_ab other"}]) == (root, lib)
    cases = cc.model_cases("ab12", root, lib, "m1")
    assert [c["what"] for c in cases] == ["model from scratch", "model from the library", "model derived from the run's model"]
    assert all(c["body"]["name"].startswith("self_test_ab12 ") and c["body"]["wait"] for c in cases)
    scratch, library, derived = (c["body"] for c in cases)
    assert scratch["source"] == "r1" and scratch["copy"] == "metamodel" and "parent" not in scratch
    assert library["source"] == "l1" and library["copy"] == "content" and "parent" not in library
    assert derived["source"] == derived["parent"] == "m1" and derived["copy"] == "content"
    assert not cc.model_cases("ab12", None, None, None)          # none of them: each skipped, saying why


def test_the_api_makes_projects_every_way():
    from eax.testing import creation_check as cc
    cases = cc.project_cases("ab12", {"id": "r1"}, {"id": "l1"}, "m1")
    assert [c["what"] for c in cases] == ["project from scratch", "project from the library", "project derived from the run's model"]
    models = [c["body"]["models"][0] for c in cases]
    assert [m["how"] for m in models] == ["created", "created", "derived"]
    assert [m["start"] for m in models] == ["empty", "copy", "child"] and [m["from"] for m in models] == ["r1", "l1", "m1"]
    assert all(m["home"] and m["name"].startswith("self_test_ab12 ") for m in models)
    assert all(c["body"]["name"].startswith("self_test_ab12 project ") and c["body"]["purpose"] for c in cases)


def test_the_api_refusals_are_checked_in_plain_words():
    from eax.testing import creation_check as cc
    words = {what: w for what, _p, _b, w in cc.REFUSALS}
    assert words["refused in plain words: a model with no name"] == "Name is needed"
    assert words["refused in plain words: a field the form does not take"] == "not something this form takes"
    assert words["refused in plain words: a project with no name"] == "Give the project a name"


def test_every_model_and_project_made_is_removed_at_the_end():
    from eax.testing import creation_check as cc
    run_src = (API / "testing/run.py").read_text(encoding="utf-8")
    assert "creation_tests(r, tokens, ids)" in run_src and "store.add_fixture(conn, r.id, kind, ident, name)" in run_src
    src = (API / "testing/creation_check.py").read_text(encoding="utf-8")
    assert src.count('register("model"') >= 2 and 'register("project"' in src
    fx = (API / "testing/fixtures.py").read_text(encoding="utf-8")
    assert "def adopt_named(repo, run_id: int" in fx and "adopt_named(repo, run_id, log)" in fx
    assert '"self\\\\_test\\\\_" + store.short(g) + "%"' in fx      # only this run's names: nothing else is touched
    assert cc.__doc__ and "removed" not in "".join(cc.REFUSALS[0][2])


def test_the_self_test_fails_a_refusal_without_words():
    from eax.testing import negative
    assert negative.judge(422, "bad JSON", '{"message": "Name is needed: fill it in.", "code": 422}')[0] == "passed"
    assert negative.judge(422, "bad JSON", '{"code": 422, "status": "Unprocessable Entity", "errors": {}}')[0] == "failed"
    assert negative.judge(400, "bad JSON", '{"message": "Bad Request"}')[0] == "failed"
    assert negative.judge(422, "bad JSON", "")[0] == "passed"           # not JSON (a proxy's page): not judged here
    assert negative.judge(404, "unknown id", '{"code": 404}')[0] == "passed"


# ---------------------------------------------------------------- models and projects made every way: the screens
def _journeys():
    from eax.testing import ui_flows
    return {j["name"]: j for j in ui_flows.JOURNEYS}


def test_the_screens_make_models_every_way():
    js = _journeys()
    for name, option in (("new model from scratch: on the ArchiMate 4 root", "ArchiMate 4"),
                         ("new model from the library: with its content", "{library_name}"),
                         ("new model derived: a child of the run's model", None)):
        steps = js[name]["steps"]
        if option:
            assert {"select": "Start from", "option": option} in steps, name
        assert any(s.get("click") == "Create" for s in steps) and steps[-1]["expect"].startswith("self_test_{sid} ui model"), name
        assert js[name]["refused"]["disabled_or_absent"] == "+ New model"
    # the derived one from the model's own page (run 6, D1015: the New model list leaves the self-test's models out)
    assert {"click": "Start…", "exact": True, "within": ".wiz-card:has(h4:text-is(\"Copy with the parent-child link\"))"} in js["new model derived: a child of the run's model"]["steps"]   # its card's Start… (D1027)


def test_the_screens_make_a_projects_model_every_way():
    js = _journeys()
    for name, start, label, option in (
            ("new project's model from scratch: Create empty", "Create empty", "Its metamodel comes from", "ArchiMate 4"),
            ("new project's model from the library: Copy from the library", "Copy from the library", "The library model", "{library_name}"),
            ("new project's model derived: Derive and keep the parent-child link", "Derive and keep the parent-child link",
             "The parent model", "{model_name}")):
        steps = js[name]["steps"]
        assert {"click": start} in steps and {"select": label, "option": option} in steps, name
        assert {"click": "Add the model"} in steps and steps[-1] == {"click": "Cancel", "exact": True}, name
    pj = (WEB / "src/Projects.jsx").read_text(encoding="utf-8")
    assert 'aria-label={m.start === "empty" ? "Its metamodel comes from" : m.start === "child" ? "The parent model"' in pj
    assert '<input aria-label="Name" value={m.name}' in pj


def test_the_screens_say_what_is_missing_on_top():
    steps = _journeys()["new model check: what is missing is said on top, with a red pointer"]["steps"]
    assert {"expect_sel": ".ed-problem"} in steps and {"expect_sel": ".ed-field.bad .ed-pointer"} in steps
    assert {"expect": "Give it a name"} in steps


def test_the_journeys_have_a_library_model_and_unique_keys():
    from eax.testing import ui_flows
    assert ui_flows.NEEDS["library_name"] == ("{library_name}",)
    assert "library_name" in (API / "testing/fixtures.py").read_text(encoding="utf-8")
    assert ui_flows.fill_text("{library_name}", {"library_name": "Insurance"}, "x") == "Insurance"
    keys = [ui_flows.key(j) for j in ui_flows.JOURNEYS]
    assert len(keys) == len(set(keys))
