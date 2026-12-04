"""D1030 (owner, 1 Dec 2026, 06:21: "please fix, I will not do a full test after this, can we only run the failed ones"):
the 24 checks that failed in self-test run 6 and the six unit tests and lint of that night's dev check, each put right and
held here, positive and negative. A repeat (eax test failed 6) runs only those checks again."""
import re
from pathlib import Path

import pytest

from eax.testing import api_scenarios, api_writes, story

ROOT = Path(__file__).resolve().parents[3]
API = ROOT / "services" / "api" / "eax" / "api"


def _src(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _scenario(code: str) -> dict:
    return next(s for s in api_scenarios.catalogue(api_scenarios.DOC_IDS) if s["id"] == code)


def _steps(code: str) -> list[dict]:
    sc = _scenario(code)
    return sc["steps"] + sc["cleanup"]


# ---------------------------------------------------------------- every path a test calls is one the API has
def api_routes() -> list[re.Pattern]:
    """Every route of services/api/eax/api, as a pattern: each blueprint's url_prefix (also through an imported alias,
    as personal_blp) and each route, f-string routes too; <converter:name> and {name} match one part of the path."""
    texts = {p.stem: p.read_text(encoding="utf-8") for p in API.glob("*.py")}
    prefixes, out = {}, []
    for stem, t in texts.items():
        for var, body in re.findall(r"^(\w+)\s*=\s*Blueprint\((.*?)\)\s*$", t, re.S | re.M):
            m = re.search(r'url_prefix\s*=\s*"([^"]*)"', body)
            prefixes[(stem, var)] = m.group(1) if m else ""
    for stem, t in texts.items():
        alias = {al: (mod, var) for mod, var, al in re.findall(r"^from \.(\w+) import (\w+) as (\w+)", t, re.M)}
        for var, path in re.findall(r'(\w+)\.route\(f?"([^"]*)"', t):
            key = alias.get(var, (stem, var))
            if key in prefixes:
                out.append(prefixes[key] + path)
    one = "[^/]+"
    return [re.compile("^" + re.sub(r"\{[^}]*\}", one, re.sub(r"<(?:[^:>]+:)?[^>]+>", one, r)) + "/?$") for r in out]


ROUTES = api_routes()


def _unknown(paths: list[str]) -> list[str]:
    bad = []
    for path in paths:
        if not path.startswith("/api/"):                  # a saved link (a calendar feed), not an API path
            continue
        p = re.sub(r"\{[^}]*\}", "X", path.split("?")[0])
        if not any(r.match(p) for r in ROUTES):
            bad.append(path.split("?")[0])
    return sorted(set(bad))


def test_the_routes_are_read():
    assert len(ROUTES) > 500
    assert _unknown(["/api/v1/views", "/api/v1/me/requests", "/api/v1/models/{own}/changes/commit"]) == []


def test_a_path_the_api_does_not_have_is_found():
    assert _unknown(["/api/v1/viewpoints", "/api/v1/requests", "/api/v1/no-such-thing/{x}"]) == \
        ["/api/v1/no-such-thing/{x}", "/api/v1/requests", "/api/v1/viewpoints"]


def test_every_api_scenario_calls_a_path_the_api_has():
    paths = [s["path"] for sc in api_scenarios.catalogue(api_scenarios.DOC_IDS) for s in sc["steps"] + sc["cleanup"]]
    assert _unknown(paths) == []                         # run 6: /viewpoints and /requests answered 404


def test_every_older_api_write_calls_a_path_the_api_has():
    assert _unknown([s["path"] for s in api_writes.plan(api_scenarios.DOC_IDS, "sid")]) == []


# ---------------------------------------------------------------- the API scenarios put right
def test_a_missing_field_the_form_needs_is_a_422():
    for code, says in (("AS-02", "Name is needed"), ("AS-75", "Name is needed")):
        first = _scenario(code)["steps"][0]
        assert first["ok"] == {422} and first["says"] == says and first["refusal"]


def test_a_backup_answered_as_the_task_itself_is_kept():
    step = {"save_at": "task"}
    task = {"id": "t-1", "kind": "backup.model", "status": "queued", "done": False}
    assert api_scenarios._keep(step, task, {}) == "t-1"
    assert api_scenarios._keep(step, {"task": {"id": "t-2"}}, {}) == "t-2"
    assert api_scenarios._keep(step, {"id": "x", "name": "not a task"}, {}) is None      # not a task: nothing kept
    assert api_scenarios._keep(step, ["not", "a", "dict"], {}) is None


def test_the_type_list_is_read_after_a_commit():
    st = [s["what"] for s in _steps("AS-05")]
    assert st.index("commit it") < st.index("the applications list holds it") < st.index("delete it") \
        < st.index("commit the delete") < st.index("the applications list no longer holds it")


def test_a_relationship_just_made_reads_back_with_the_persons_own_changes():
    src = _src("services/api/eax/api/content.py")
    i = src.index('@blp.route("/<uuid:model_id>/content/relationships/<string:relationship_id>")')
    get = src[i:src.index("def patch", i)]
    assert "_overlay(model_id, lambda c: ct.relationship_detail(c, model_id, relationship_id))" in get
    assert "get_engine().connect()" not in get


def test_levels_are_checked_as_the_list_gives_them():
    finds = [s["finds"] for s in _steps("AS-23") if s.get("finds")]
    assert {"name": finds[0]["name"], "power": "H", "interest": "L"} == finds[0] and finds[1]["interest"] == "H"
    assert not any(v in ("High", "Low") for f in finds for k, v in f.items() if k != "name")


def test_a_project_is_found_by_its_id_in_the_list():
    found = next(s for s in _steps("AS-68") if s["what"] == "the projects list holds it")
    assert "find_key" not in found and found["find"]["name"].endswith("project")   # the list's id is the guid


def test_the_common_analysis_has_a_type_on_both_sides():
    st = [s["what"] for s in _steps("AS-76")]
    assert st.index("an application in the scenario's model") < st.index("commit it") < st.index("make the common analysis")


def test_a_common_analysis_with_no_name_is_refused_at_once():
    src = _src("services/api/eax/api/commons.py")
    i = src.index('@blp.route("/commons")')
    post = src[src.index("def post", i):src.index('@blp.route("/commons/<string:analysis_id>")')]
    assert post.index('if not (d.get("name") or "").strip():') < post.index("if not waiting():")
    assert 'abort(400, message="Give the common analysis a name' in post
    assert _scenario("AS-77")["steps"][0]["ok"] == {400}


def test_the_test_data_is_left_out_of_the_organisations_report():
    last = _scenario("AS-88")["steps"][-1]
    assert last["path"] == "/api/v1/governance/report" and last.get("hides") and not last.get("shows")
    assert "self\\\\_test\\\\_%" in _src("services/api/eax/decisions.py")       # the report leaves self_test_ out


def test_views_and_requests_are_called_where_they_are():
    for code in ("AS-96", "AS-97"):
        assert all(s["path"].startswith("/api/v1/views") for s in _steps(code)), code
    for code in ("AS-100", "AS-101"):
        assert all(s["path"].startswith("/api/v1/me/requests") for s in _steps(code)), code
    no_types = next(s for s in _steps("AS-97") if s["what"] == "no element types")
    assert no_types["body"]["element_types"] == [] and no_types["ok"] == {400}


def test_the_people_list_is_searched_for_the_runs_account():
    """Run 6 (D1030): the list is searched, not read whole. Run 9 (D1046): the people list is Keycloak's people, and the
    run's accounts are service accounts, not people, so it searches for the first administrator, who is always there."""
    first = _scenario("AS-102")["steps"][0]
    assert first["path"] == f"/api/v1/people?search={api_scenarios.FIRST_ADMIN}"
    assert first["finds"] == {"username": api_scenarios.FIRST_ADMIN}
    assert "svc-self-test-" not in first["path"]


def test_the_job_runner_is_opened_before_a_job_is_queued():
    s = _src("services/api/eax/settings.py")
    i = s.index('if "documents_ocr" in clean:')
    part = s[i:s.index("applied.append(\"Documents' OCR\")", i)]
    assert part.index("with jobs_app.open():") < part.index("documents_ocr.defer(")
    a = _src("services/api/eax/api/admin.py")
    i = a.index("from ..jobs import admin_sign_in_check")
    part = a[i:a.index("except Exception", i)]
    assert part.index("with jobs_app.open():") < part.index(".defer(")


def test_no_defer_is_left_without_the_runner_open():
    bad = []
    for p in list((ROOT / "services/api/eax").glob("*.py")) + list(API.glob("*.py")):
        lines = p.read_text(encoding="utf-8").splitlines()
        for n, line in enumerate(lines):
            if ".defer(" in line and "def " not in line and not line.lstrip().startswith("#"):
                before = "\n".join(lines[max(0, n - 4):n + 1])
                if "open()" not in before and "jobs.py" not in str(p) and "jobs_schema.py" not in str(p):
                    bad.append(f"{p.name}:{n + 1}")
    assert not bad, bad


# ---------------------------------------------------------------- the older API writes
IDS = {"sid": "sid", "model": "m1", "other_model": "m2", "project": "p1"}


def _checked() -> list[dict]:
    return api_writes.with_checks(api_writes.plan(IDS, "sid"), IDS)


def test_a_level_changed_is_checked_in_the_form_the_list_holds():
    w = _checked()
    chk = next(x for x in w if x.get("area") == "project stakeholders" and x["what"].startswith("change it:"))
    assert chk["finds"]["interest"] == "H"


def test_without_listed_the_plain_values_are_checked():
    ids = {"project": "p"}
    w = [dict(area="project stakeholders", what="add", method="post", path="/api/v1/projects/p/stakeholders",
              body={"name": "self_test_x one"}, save="s"),
         dict(area="project stakeholders", what="change", method="put", path="/api/v1/projects/p/stakeholders/{s}",
              body={"concerns": "new words"})]
    got = api_writes.with_checks(w, ids)
    assert got[-1]["finds"] == {"name": "self_test_x one", "concerns": "new words"}
    w[-1]["listed"] = {"interest": "H"}
    assert api_writes.with_checks(w, ids)[-1]["finds"] == {"name": "self_test_x one", "interest": "H"}


def test_a_persons_own_list_is_read_as_that_person():
    w = _checked()
    saved = next(x for x in w if x.get("area") == "saved views" and x["what"].endswith("the list holds it (checked)"))
    made = next(x for x in w if x.get("area") == "saved views" and x["what"] == "save a grid view")
    assert saved["who"] == made["who"] != "super-admin"
    other = next(x for x in w if x.get("area") == "project tasks" and x["what"].endswith("(checked)"))
    assert other["who"] == "super-admin"                 # a shared list is still read by the Super Admin


# ---------------------------------------------------------------- the story
def test_the_mistake_is_committed_so_the_restore_takes_it_away():
    scenes = story.PARTS[-1]["scenes"]
    caps = [s["caption"] for s in scenes]
    for cap in ("After the work, the model admin commits what is pending and backs the model up",
                "A mistake: an application added by accident"):
        steps = scenes[caps.index(cap)]["steps"]
        assert {"click": "Commit all", "optional": True, "wait": 3000} in steps, cap
    before = scenes[caps.index("After the work, the model admin commits what is pending and backs the model up")]["steps"]
    assert before.index({"open": "#/metamodel/{m}/changes"}) < next(i for i, s in enumerate(before) if s.get("click") == "Back up now")


# ---------------------------------------------------------------- the deploy page inside EA Explorer
def _deploy_repo():
    import importlib.util
    spec = importlib.util.spec_from_file_location("deploy_repo", ROOT / "tools" / "deploy_repo.py")
    d = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(d)
    return d


def test_the_deploy_page_never_asks_github_from_inside_ea_explorer():
    d = _deploy_repo()
    page = _src("deploy/repo/index.html")
    assert d.IN_APP_OFF in page and d.IN_APP_ON not in page            # the deploy repository's page asks GitHub
    assert "if (IN_APP) {" in page and "if (!IN_APP && !candidate) { try { const res = await fetch(basicUrl(v, kind, which)" in page   # D1088
    js = _src("services/web/public/deploy/deploy.js")
    assert d.IN_APP_ON in js and d.IN_APP_OFF not in js                 # EA Explorer's copy does not
    got = d.web_copy("1.0.0", "[]")
    assert d.IN_APP_ON.encode() in got[f"{d.WEB_DEPLOY}/deploy.js"]


def test_a_page_without_the_in_app_line_is_refused(tmp_path, monkeypatch):
    d = _deploy_repo()
    (tmp_path / "deploy/repo/downloads").mkdir(parents=True)
    (tmp_path / "deploy/repo/index.html").write_text(_src("deploy/repo/index.html").replace(d.IN_APP_OFF, ""),
                                                     encoding="utf-8")
    monkeypatch.setattr(d, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="no IN_APP line"):
        d.web_copy("1.0.0", "[]")


def test_setup_is_acted_on_in_the_area_journey():
    from eax.testing import ui_flows as U
    i = next(i for j in U.AREA_JOURNEYS for i, s in enumerate(j["steps"]) if s.get("open") == "#/admin/setup")
    j = next(j for j in U.AREA_JOURNEYS if any(s.get("open") == "#/admin/setup" for s in j["steps"]))
    assert U.acts(j["steps"][i + 1]) and j["steps"][i + 1]["click"] == "in a tab of its own"


# ---------------------------------------------------------------- a wrong kind of value in the address, said so
def test_a_wrong_value_in_the_address_says_where_it_is():
    for rel in ("services/api/eax/api/tasks.py", "services/api/eax/api/change_log.py"):
        src = _src(rel)
        msgs = re.findall(r'abort\(422, message=f"([^"]*)', src)
        assert msgs and all(m.startswith("Check the address: {name} (in the address) ") for m in msgs), rel
