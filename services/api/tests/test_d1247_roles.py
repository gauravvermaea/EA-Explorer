"""D1247, Release 19.7: the roles (owner, 17 Dec 2026, 19:53: "add new roles - Model admin, Project admin, architect
(currently user) and project manager. Please make a release for these next before connectors"; 19 Dec 2026, 08:09: "Can
you build 19.7 now, I will test it with 19.5 and 6").

- The global role User is shown as Architect: its code stays "user" (every mapping, row and token keeps working); the
  Keycloak role eax-architect gives it too.
- A project role, Project Manager: runs the project (plan, phases and steps, tasks, sprints, risks, stakeholders,
  organisation, calendar, governance, charter, people, sign-off), never its model or architecture content.
- Model Admin and Project Admin stay as they were; the laptop's test users get the Project Manager.

What can be abused here: a Project Manager raising their own rights or someone else's (giving Project Admin, Lead
Architect, Model Admin or Model Sub Admin, each of which gives a model role above Architect on the project's models), or
changing content through the new "manage" and "plan" rights. Each refused, tested below.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from eax import permissions as perms
from eax import projects as pj
from eax.metamodel_edit import EditError

REPO = Path(__file__).resolve().parents[3]
API = REPO / "services" / "api"
PM = pj.PROJECT_MANAGER


class _User:
    def __init__(self, name="pat", roles=("user",)):
        self.username, self.roles = name, roles


def _need(monkeypatch, roles: set[str], what: str):
    monkeypatch.setattr(pj, "my_roles", lambda _c, _p, _u: set(roles))
    return pj._need(None, {"id": 1, "name": "Claims", "status": "active"}, _User(), what)


# ---------------------------------------------------------------- the global role User, shown as Architect
def test_user_is_shown_as_architect_with_the_same_code():
    assert perms.USER == "user" and perms.ROLE_LABELS[perms.USER] == "Architect"
    assert perms.GLOBAL_PERMISSIONS["projects.create"] >= {perms.USER}          # the same rights as before
    js = (REPO / "services/web/src/auth.js").read_text(encoding="utf-8")
    assert 'user: "Architect"' in js and 'user: "User"' not in js
    assert 'user: "Architect"' in (REPO / "services/web/src/Surveys.jsx").read_text(encoding="utf-8")


def test_eax_architect_is_made_in_keycloak_and_mapped():
    from eax import keycloak_upkeep as ku
    assert any(r["name"] == "eax-architect" for r in ku.LATER_ROLES)       # made in realms imported before 19.7
    realm = (REPO / "deploy/keycloak/realm-eaexplorer.json.tmpl").read_text(encoding="utf-8")
    assert '"name": "eax-architect"' in realm and '"name": "eax-user"' in realm   # eax-user stays every new person's
    sql = (API / "migrations/sql/0150_r19_7_roles.sql").read_text(encoding="utf-8")
    assert "VALUES ('eax-architect', 'user'" in sql
    assert re.search(r"UPDATE core\.app_roles\s+SET name = 'Architect'.*WHERE code = 'user'", sql, re.S)


def test_the_migration_follows_the_virus_scans_and_takes_the_new_project_role():
    py = (API / "migrations/versions/0150_r19_7_roles.py").read_text(encoding="utf-8")
    assert 'revision = "0150_r19_7_roles"' in py and 'down_revision = "0149_virus_scans"' in py
    sql = (API / "migrations/sql/0150_r19_7_roles.sql").read_text(encoding="utf-8")
    assert "DROP CONSTRAINT IF EXISTS members_role_check" in sql
    allowed = re.search(r"CHECK \(role IN \(([^)]*)\)\)", sql, re.S).group(1)
    assert set(re.findall(r"'([a-z-]+)'", allowed)) == set(pj.ROLES)          # the database and the API agree
    sql = (API / "migrations/sql/0150_r19_7_roles.sql").read_bytes()
    assert b"\r\n" not in sql or b"\n" not in sql.replace(b"\r\n", b"")  # one line ending throughout (git keeps LF, a Windows checkout CRLF: either is right, never a mix)


# ---------------------------------------------------------------- the Project Manager
def test_the_project_manager_is_a_project_role_that_reads_the_models():
    assert PM in pj.ROLES and pj.ROLE_NAMES[PM] == "Project Manager"
    assert pj.MODEL_ROLE_FOR[PM] == perms.REPORT_VIEWER                       # reads the project's models, changes none
    assert PM not in pj.CONTRIBUTORS and PM not in pj.ADMINS and PM not in pj.UNDO_CHECKOUT
    assert pj.MANAGERS == pj.CONTRIBUTORS | {PM} and pj.PLANNERS == pj.ADMINS | {PM}


@pytest.mark.parametrize("what", ["read", "manage", "plan"])
def test_the_manager_runs_the_project(monkeypatch, what):
    assert PM in _need(monkeypatch, {PM}, what)


@pytest.mark.parametrize("what", ["contribute", "admin", "undo"])
def test_the_manager_may_not_change_content_or_the_project_itself(monkeypatch, what):
    with pytest.raises(EditError) as e:
        _need(monkeypatch, {PM}, what)
    assert e.value.status == 403
    if what == "contribute":
        assert "not Stakeholder or Project Manager" in str(e.value)


def test_who_else_may_manage_and_plan(monkeypatch):
    for r in pj.CONTRIBUTORS:
        assert _need(monkeypatch, {r}, "manage")                              # nobody who could before loses it
    for r in pj.ADMINS:
        assert _need(monkeypatch, {r}, "plan")
    for r, what in (("stakeholder", "manage"), ("architect", "plan"), ("stakeholder", "plan")):
        with pytest.raises(EditError):
            _need(monkeypatch, {r}, what)


def test_a_manager_gives_architects_stakeholders_and_managers_to_others():
    now = {("pat", PM), ("ada", "project-admin")}
    pj.manager_may_change(now, now | {("sam", "architect"), ("lee", "stakeholder"), ("kim", PM)}, "pat")
    pj.manager_may_change(now | {("sam", "architect")}, now, "pat")          # and takes them away


@pytest.mark.parametrize("change", [
    {("pat", "project-admin")},              # themselves Project Admin
    {("sam", "lead-architect")},             # anyone Lead Architect
    {("sam", "model-admin")},                # Model Admin on the project's models
    {("sam", "model-sub-admin")},
])
def test_a_manager_never_gives_more(change):
    now = {("pat", PM), ("ada", "project-admin")}
    with pytest.raises(EditError) as e:
        pj.manager_may_change(now, now | change, "pat")
    assert e.value.status == 403 and "A Project Manager" in str(e.value)


def test_a_manager_never_changes_their_own_roles_or_takes_an_admin_away():
    now = {("pat", PM), ("pat", "architect"), ("ada", "project-admin"), ("bo", "lead-architect")}
    with pytest.raises(EditError, match="their own roles"):
        pj.manager_may_change(now, now - {("pat", "architect")}, "pat")
    with pytest.raises(EditError, match="Lead Architect is given by"):
        pj.manager_may_change(now, now - {("bo", "lead-architect")}, "pat")


def test_set_people_checks_the_manager_only_when_not_an_admin():
    src = (API / "eax/projects.py").read_text(encoding="utf-8")
    body = src[src.index("def set_people("):src.index("def choose_item(")]
    assert 'roles = _need(conn, p, user, "plan")' in body
    assert "if not roles & (ADMINS | {\"super-admin\"}):" in body and "manager_may_change(now, rows, user.username)" in body
    assert body.index("manager_may_change(") < body.index("DELETE FROM proj.members")    # before anything is changed


def test_the_project_running_asks_manage_or_plan_and_content_still_contribute():
    eax = API / "eax"
    for mod in ("pm.py", "agile.py", "project_tasks.py", "risk_register.py", "stakeholders.py", "governance.py",
                "calendars.py", "project_org.py"):
        src = (eax / mod).read_text(encoding="utf-8")
        assert not re.search(r'user, "(contribute|admin)"\)', src), f"{mod} still asks contribute or admin"
    pw = (eax / "project_work.py").read_text(encoding="utf-8")
    for fn in ("raise_signoff", "record_signoff"):
        body = pw[pw.index(f"def {fn}("):][:1200]
        assert 'need(conn, p, user, "manage")' in body, fn
    for fn in ("add_principle", "add_view", "upload_project_file"):              # content: still contribute
        body = pw[pw.index(f"def {fn}("):][:1500]
        assert '"contribute"' in body and '"manage"' not in body, fn
    pj_src = (eax / "projects.py").read_text(encoding="utf-8")
    for fn in ("move_step", "mark_step", "add_step", "add_substep", "delete_substep", "mark_phase"):
        body = pj_src[pj_src.index(f"def {fn}("):][:900]
        assert '_need(conn, p, user, "manage")' in body, fn
    for fn in ("upload", "check_out", "check_in", "add_item", "set_tags"):    # documents: still contribute
        body = pj_src[pj_src.index(f"def {fn}("):][:900]
        assert '"contribute"' in body and '"manage"' not in body, fn
    assert 'may_manage=bool(roles & (MANAGERS | {"super-admin"}))' in pj_src
    assert 'may_plan=bool(roles & (PLANNERS | {"super-admin"}))' in pj_src


# ---------------------------------------------------------------- the screens
def test_the_screens_show_the_manager_what_they_may_do():
    p = (REPO / "services/web/src/Projects.jsx").read_text(encoding="utf-8")
    assert '"project-manager": "Project Manager"' in p
    for fn in ("PhaseDone", "StepList", "NotSignedOff"):
        body = p[p.index(f"function {fn}("):][:600]
        assert "p.may_manage" in body and "p.may_contribute" not in body, fn
    assert "p.may_manage && (p.may_plan ||" in p                              # recording a sign-off decision
    assert "<h3 style={{ margin: 0 }}>People</h3>{p.may_plan &&" in p
    assert "As the Project Manager you give or take away" in p
    plan = (REPO / "services/web/src/ProjectPlan.jsx").read_text(encoding="utf-8")
    assert "p.may_contribute" not in plan and plan.count("p.may_manage") == 3
    assert '"project-manager", "no-role"]' in (REPO / "services/web/src/ApiHarness.jsx").read_text(encoding="utf-8")


# ---------------------------------------------------------------- test users, self-test, scenarios, docs
def test_the_laptop_has_a_project_manager_on_the_sample_and_demo_projects():
    assert ("user_project_manager", "eax-user", {}) in perms.TEST_USERS
    assert ("user_project_manager", PM) in perms.PROJECT_TEST_ROLES
    assert {r for _u, r in perms.PROJECT_TEST_ROLES} == set(pj.ROLES)
    demo = (API / "eax/seed/sample_demo.py").read_text(encoding="utf-8")
    assert '("user_project_manager", "project-manager")' in demo and '("user_project_admin", "project-admin")' in demo
    for f in ("eax.ps1", "eax.sh", "eaxcli/info.py"):
        assert "user_project_manager" in (REPO / f).read_text(encoding="utf-8"), f


def test_the_self_test_runs_as_the_project_manager_too():
    from eax.testing import api_scenarios as a
    from eax.testing import fixtures, store
    assert PM in store.TEST_ROLES and store.TEST_ROLES[-1] == store.NO_ROLE and store.TEST_ROLES[0] == "super-admin"
    assert fixtures.PROJECT_TEST_ROLES[PM] == PM
    got = {s["id"]: s for s in a.catalogue({"sid": "abc", "model": "m", "other_model": "o", "project": "p"})}
    pos, neg = got["AS-140"], got["AS-141"]
    assert pos["kind"] == "positive" and neg["kind"] == "negative"
    assert all(s["who"] == PM for s in pos["steps"])
    assert {s["path"].rsplit("/", 1)[-1] for s in neg["steps"] if s.get("refused")} >= {"principles", "standards", "entities"}
    raise_me = [s for s in neg["steps"] if s["path"].endswith("/people")][0]
    assert raise_me["ok"] == {403} and raise_me["who"] == PM and raise_me["says"] == "A Project Manager"
    doc = (REPO / "docs/api-scenarios.md").read_text(encoding="utf-8")
    assert "| AS-140 |" in doc and "| AS-141 |" in doc


def test_the_website_has_a_page_for_the_manager_and_a_task():
    import sys
    sys.path.insert(0, str(REPO / "tools"))
    import build_website as W
    assert "project-manager" in W.ROLE_NAME
    assert (REPO / "docs/site/roles/project-manager.md").is_file()
    page = (REPO / "docs/site/how-do-i/run-a-project-as-its-project-manager.md").read_text(encoding="utf-8")
    assert "roles: project-manager" in page and "screen: #/projects/{p}/projectplan" in page
    from eax.testing import howdoi_check as H
    from eax.testing import ui_flows as F
    entry = H.PAGES["run-a-project-as-its-project-manager"]
    assert entry["how"] == "journey"
    journey = [j for j in F.JOURNEYS if j["name"] == entry["journey"]][0]
    assert journey["roles"] == [PM] and journey["refused"]["role"] == "report-viewer"   # the Stakeholder may not
