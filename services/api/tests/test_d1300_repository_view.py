"""D1300: the Repository view on Architecture work (owner, 27 Dec 2026: "Yes please build a repo view and add tests").

The projects you see, in the Architecture Landscape by the depth of their scope (Strategic, Segment, Capability, and
"Scope not set"), each with its models by role and its governance records by kind. The server counts
(org_repository.project_landscape, GET /api/v1/repository/project-landscape); the screen groups (Areas.jsx,
ProjectsByLevel). What can be abused: counts from a project you are not on. Every read is bound to the projects you
see, and a row for any other project is dropped, so nothing about it leaks, not even a number.
"""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from eax import org_repository as orp

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT.parent / "web" / "src"
API = (ROOT / "eax" / "api" / "projects.py").read_text(encoding="utf-8")
AREAS = (WEB / "Areas.jsx").read_text(encoding="utf-8")
CSS = (WEB / "styles.css").read_text(encoding="utf-8")


# ---------------------------------------------------------------- the server: landscape() from three reads
def test_each_project_gets_its_level_or_none_when_the_scope_is_not_set():
    out = orp.landscape([{"id": "a", "level": "strategic"}, {"id": "b", "level": "Segment "}, {"id": "c", "level": "capability"},
                         {"id": "d", "level": ""}, {"id": "e", "level": None}, {"id": "f", "level": "enterprise"}], [], [])
    level = {p["id"]: p["level"] for p in out["projects"]}
    assert level == {"a": "strategic", "b": "segment", "c": "capability", "d": "", "e": "", "f": ""}
    assert out["levels"] == ["strategic", "segment", "capability"]


def test_models_are_counted_by_role_and_governance_by_kind():
    out = orp.landscape([{"id": "a", "level": "segment"}],
                        [{"project_id": "a", "role": "current", "n": 1}, {"project_id": "a", "role": "target", "n": 2},
                         {"project_id": "a", "role": "transition", "n": 3}, {"project_id": "a", "role": None, "n": 9}],
                        [{"project_id": "a", "kind": "Decision", "n": 4}, {"project_id": "a", "kind": "Compliance assessment", "n": 1},
                         {"project_id": "a", "kind": "Capability assessment", "n": 2}, {"project_id": "a", "kind": "Risk", "n": 7}])
    p = out["projects"][0]
    assert p["roles"] == {"current": 1, "target": 2, "transition": 3}
    assert p["governance"] == {"decisions": 4, "compliance": 1, "capability": 2}     # a kind the view does not show is left out


def test_a_project_with_nothing_has_empty_counts_not_missing_keys():
    p = orp.landscape([{"id": "a", "level": "capability"}], [], [])["projects"][0]
    assert p == {"id": "a", "level": "capability", "roles": {}, "governance": {}}


def test_rows_for_a_project_you_do_not_see_are_dropped():
    """Abuse: counts from a project you are not on. Only the projects in the first read are counted."""
    out = orp.landscape([{"id": "mine", "level": "segment"}],
                        [{"project_id": "theirs", "role": "target", "n": 5}],
                        [{"project_id": "theirs", "kind": "Decision", "n": 3}])
    assert [p["id"] for p in out["projects"]] == ["mine"]
    assert out["projects"][0]["roles"] == {} and out["projects"][0]["governance"] == {}
    assert "theirs" not in json.dumps(out)


def test_no_project_means_no_read_at_all(monkeypatch):
    monkeypatch.setattr(orp, "_ids", lambda conn, user: ([], {}))
    monkeypatch.setattr(orp, "_rows", lambda *a, **k: pytest.fail("read with no project"))
    assert orp.project_landscape(None, object()) == {"levels": ["strategic", "segment", "capability"], "projects": []}


def test_every_read_is_bound_to_the_projects_you_see_and_returns_counts_only(monkeypatch):
    seen = []
    monkeypatch.setattr(orp, "_ids", lambda conn, user: (["g1", "g2"], {"g1": "One", "g2": "Two"}))

    def rows(conn, sql, **p):
        seen.append((sql, p))
        if "scope_depth" in sql:
            return [{"id": "g1", "level": "strategic"}, {"id": "g2", "level": ""}]
        if "project_models" in sql:
            return [{"project_id": "g1", "role": "target", "n": 1}]
        return [{"project_id": "g2", "kind": "Decision", "n": 2}]
    monkeypatch.setattr(orp, "_rows", rows)
    out = orp.project_landscape(None, object())
    assert len(seen) == 3
    for sql, p in seen:
        assert p["ids"] == ["g1", "g2"] and "ANY (CAST(:ids AS uuid[]))" in sql
    gov_sql, gov_p = seen[2]
    assert "count(*)" in gov_sql and "title" not in gov_sql and set(gov_p["kinds"]) == set(orp.GOV_KINDS.values())
    by = {p["id"]: p for p in out["projects"]}
    assert by["g1"]["level"] == "strategic" and by["g1"]["roles"] == {"target": 1}
    assert by["g2"]["level"] == "" and by["g2"]["governance"] == {"decisions": 2}


# ---------------------------------------------------------------- the API
def test_the_endpoint_is_signed_in_and_reads_through_org_repository():
    i = API.index('@blp.route("/repository/project-landscape")')
    block = API[i:API.index("@blp.route", i + 10)]
    assert "@require_auth()" in block and "def get(self)" in block and "orp.project_landscape(c, g.user)" in block
    assert "def post" not in block and "def put" not in block and "def delete" not in block      # read only
    assert "project-landscape" in API[:API.index('"""', 10) + 4000]                             # listed in the module's map


# ---------------------------------------------------------------- the screen
def test_the_placeholder_is_gone_and_the_view_reads_the_landscape():
    assert "Empty for now" not in AREAS and "repo-placeholder" not in AREAS
    assert 'view === "repo" ? <ProjectsByLevel projects={ps} Pin={Pin} />' in AREAS
    assert "/api/v1/repository/project-landscape" in AREAS


def test_the_view_has_the_three_levels_and_scope_not_set_and_each_card_opens_its_project():
    body = AREAS[AREAS.index("function ProjectsByLevel"):AREAS.index("function ProjectHierarchy")]
    for name in ('["strategic", "Strategic"]', '["segment", "Segment"]', '["capability", "Capability"]'):
        assert name in AREAS
    assert "Scope not set" in body and "Scope step" in body
    assert body.count("href={`#/projects/${p.id}`}") == 2                    # a card, and a name in Scope not set
    assert "No models yet" in body and "No project at this level." in body


def test_the_filters_above_apply_because_the_view_gets_the_filtered_projects():
    assert "<ProjectsByLevel projects={ps}" in AREAS and "const ps = (pd?.projects || []).filter(" in AREAS


def test_the_button_only_shows_when_the_repository_is_on_and_the_view_is_remembered_in_the_link():
    assert '{tab === "projects" && partOn("repository") && <button className={view === "repo"' in AREAS
    assert "view=(tiles|list|tree|levels|repo)/" in AREAS
    body = AREAS[AREAS.index("function ProjectsByLevel"):AREAS.index("function ProjectHierarchy")]
    assert 'useApi(on ? "/api/v1/repository/project-landscape" : null)' in body          # no read when it is off


def test_the_repository_links_go_to_pages_that_exist():
    repo = (WEB / "ArchitectureRepository.jsx").read_text(encoding="utf-8")
    for link in ("#/repository/decisions", "#/repository/compliance", "#/repository/capability", "#/repository/board"):
        assert link in AREAS
    gov = re.search(r"const GOV = \{(.*?)\};", repo).group(1)          # the governance pages the Repository opens
    assert all(k in gov for k in ("decisions:", "compliance:", "capability:"))
    assert 'sub === "board" ? <Board />' in repo


def test_the_styles_are_there():
    for rule in (".land-cols", ".land-col", ".land-card", ".land-role.role-current", ".land-role.role-target",
                 ".land-role.role-transition", ".land-unset"):
        assert rule in CSS, rule


def _helpers() -> str:
    """landscapeGroups and governanceText as they are in Areas.jsx (plain JavaScript, no JSX)."""
    def grab(name):
        i = AREAS.index(f"export function {name}(")
        depth, j = 0, AREAS.index("{", i)
        for k in range(j, len(AREAS)):
            depth += {"{": 1, "}": -1}.get(AREAS[k], 0)
            if depth == 0:
                return AREAS[i + len("export "):k + 1]
        raise AssertionError(name)
    labels = re.search(r"const GOV_LABELS = \[.*?\];", AREAS, re.S).group(0)
    return "\n".join((labels, grab("landscapeGroups"), grab("governanceText")))


@pytest.mark.skipif(not shutil.which("node"), reason="no Node here")
def test_the_screen_groups_and_words_the_counts(tmp_path):
    script = tmp_path / "t.mjs"
    script.write_text(_helpers() + """
const g = landscapeGroups([{id: "a"}, {id: "b"}, {id: "c"}, {id: "d"}],
  [{id: "a", level: "segment", roles: {target: 1}, governance: {}}, {id: "b", level: "odd", roles: {}, governance: {}},
   {id: "d", level: "strategic", roles: {}, governance: {decisions: 1}}, {id: "zz", level: "capability", roles: {}, governance: {}}]);
console.log(JSON.stringify(Object.fromEntries(Object.entries(g).map(([k, v]) => [k, v.map((x) => x.id)]))));
console.log(JSON.stringify([governanceText({decisions: 1, compliance: 2, capability: 3}, 2), governanceText({decisions: 2}, 1),
  governanceText({capability: 1}, 0), governanceText({}, 0), governanceText(undefined, 0)]));
""", encoding="utf-8")
    out = subprocess.run(["node", str(script)], capture_output=True, text=True, timeout=60, check=True).stdout.splitlines()
    assert json.loads(out[0]) == {"strategic": ["d"], "segment": ["a"], "capability": [], "": ["b", "c"]}   # zz is not in the list
    assert json.loads(out[1]) == ["1 decision · 2 compliance · 3 capability assessments · 2 sub-projects",
                                  "2 decisions · 1 sub-project", "1 capability assessment", "", ""]
