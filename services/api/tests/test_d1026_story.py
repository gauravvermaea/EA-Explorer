"""D1026: the story (owner, 30 Nov 2026, 17:57 to 18:34): one connected story through the screens, the admin, the model
admin, the project lead, the architect, the approver and the stakeholder taking turns in one browser, in the owner's
order; every screen of the web app opened at least once (or left out with why); admin screens only looked at; a part
that fails stops the story and the rest are skipped; part of the full test; the Story tab shows it and its captions and
pictures download as one zip (the material for a video of the whole app)."""
import io
import json
import re
import sys
import types
import zipfile
from pathlib import Path

import pytest

from eax.testing import fixtures, store, story, ui_flows

ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / "services" / "web" / "src"
IDS = {"sid": "abc123def456", "model": "11111111-1111-1111-1111-111111111111", "model_name": "self_test_abc123def456_1",
       "other_model": "22222222-2222-2222-2222-222222222222", "other_name": "self_test_abc123def456_2",
       "story_project": "44444444-4444-4444-4444-444444444444",
       "story_project_name": "self_test_abc123def456_4 Claims modernisation", "entity": "55555555-5555-5555-5555-555555555555"}


def _src(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


# ---------------------------------------------------------------- the story as the owner told it
def test_the_parts_are_in_the_owners_order():
    titles = [p["title"] for p in story.PARTS]
    assert titles == ["The admin sets up the team", "The model admin builds the current state",
                      "The project lead starts the transformation project", "The architect explores",
                      "The admin looks after the installation (looking only)", "The business picture",
                      "Documents, ADM phases and sign-off", "Northwind sets up its EA capability", "Wrap-up"]   # D1262


def test_everyone_is_in_it_and_each_is_a_test_account_of_the_run():
    who = {sc["who"] for _n, sc in story.scenes()}
    assert who == set(story.CAST)
    assert set(story.CAST) <= set(store.TEST_ROLES)
    assert story.LEAD == fixtures.STORY_LEAD


def test_many_scenes_each_with_a_caption_and_steps():
    sc = story.scenes()
    assert len(sc) >= 80
    for n, s in sc:
        assert s["caption"].strip() and s["steps"], (n, s["caption"])
        assert s["caption"][0].isupper(), s["caption"]


def test_every_step_is_a_kind_the_runner_knows():
    kinds = set(ui_flows.STEP_KINDS)
    for _n, sc in story.scenes():
        for s in sc["steps"]:
            assert next(iter(s)) in kinds, (sc["caption"], s)
            if "remember" in s:
                re.compile(s["url"])
            if "click_re" in s:
                re.compile(s["click_re"])


def test_what_a_scene_uses_was_remembered_by_an_earlier_scene():
    kept: set[str] = set()
    for _n, sc in story.scenes():
        for s in sc["steps"]:
            used = set(re.findall(r"\{\$([a-z_]+)\}", json.dumps(s)))
            assert used <= kept, (sc["caption"], used - kept)
            if "remember" in s:
                kept.add(s["remember"])


def test_the_connected_story_what_one_makes_another_finds():
    text = json.dumps(story.PARTS)
    # the canvas, the key question and the board meeting the team made are found by the stakeholder at the end
    for made in ("Northwind {sid} claims canvas", "Northwind {sid}: keep the policy ledger?", "Northwind {sid} board meeting"):
        assert text.count(made) >= 2, made
    # the approver is made the signer, rejects the first draft and approves the second; the architect may not approve
    sign = story.PARTS[6]["scenes"]
    flat = json.dumps(sign)
    assert '"click": "Reject"' in flat and '"click": "Approve"' in flat and '"absent": "Approve"' in flat
    assert [s["who"] for s in sign[:6]] == [story.ARCH, story.ARCH, story.ARCH, story.APPROVER, story.ARCH, story.APPROVER]
    team = next(sc for sc in story.PARTS[2]["scenes"] if sc["caption"].startswith("The team"))
    assert {"choose": "{user:history-viewer}", "checked": True} in team["steps"]


def test_the_model_is_backed_up_then_restored_and_the_mistake_is_gone():
    caps = [sc["caption"] for sc in story.PARTS[-1]["scenes"]]   # at the end of the work (D1031)
    b = caps.index("After the work, the model admin commits what is pending and backs the model up")
    m = caps.index("A mistake: an application added by accident")
    r = caps.index("The backup is put back over the model")
    g = caps.index("The mistake is gone and Northwind's applications are still there")
    assert b < m < r < g
    assert g == len(caps) - 1                                      # the very last scene of the story
    back = story.PARTS[-1]["scenes"][r]["steps"]
    assert {"open": "#/metamodel/{m}/backups", "expect_sel": "tr:has-text(\"over the model\") .status.ok", "reload": True,
            "timeout": 300000} in back                           # opened again until the restore says ok
    gone = story.PARTS[-1]["scenes"][g]["steps"]
    assert {"expect_not": "Northwind {sid} mistake", "timeout": 3000} in gone
    # the mistake is committed before the backup is put back (a change saved but not committed is the person's own and
    # stays shown after a restore: run 6, D1030); so is everything before the backup
    for scene in (b, m):
        steps = story.PARTS[-1]["scenes"][scene]["steps"]
        assert {"open": "#/metamodel/{m}/changes"} in steps and {"click": "Commit all", "optional": True, "wait": 3000} in steps


def test_no_backup_or_restore_before_the_work_is_done():
    """The backup, the mistake and the restore come last (owner, 1 Dec 2026, 06:43, D1031): no earlier part backs the
    model up or puts a backup back, and the last part ends with them."""
    for part in story.PARTS[:-1]:
        for sc in part["scenes"]:
            for st in sc["steps"]:
                assert st.get("click") not in ("Back up now", "Restore...", "Restore"), (part["title"], sc["caption"])
    last = [st.get("click") for sc in story.PARTS[-1]["scenes"][-4:] for st in sc["steps"]]
    assert "Back up now" in last and "Restore..." in last


def test_no_environment_change_on_an_admin_screen():
    assert story.changes_on_admin_screens() == []


def test_a_change_on_an_admin_screen_would_be_found(monkeypatch):
    bad = {"title": "x", "scenes": [story.S(story.ADMIN, "Bad", story.look("#/admin/banner"),
                                            {"fill": "Message", "value": "x"}, {"click": "Save the banner"})]}
    monkeypatch.setattr(story, "PARTS", story.PARTS + [bad])
    found = story.changes_on_admin_screens()
    assert len(found) == 2 and "fill Message" in found[0] and "click Save the banner" in found[1]


def test_a_search_or_a_download_on_an_admin_screen_is_allowed(monkeypatch):
    ok = {"title": "x", "scenes": [story.S(story.ADMIN, "Ok", story.look("#/admin/users"),
                                           {"fill": "Search name, user name or email", "value": "x"},
                                           {"download": "Download SVG"}, {"press": "Escape"})]}
    monkeypatch.setattr(story, "PARTS", [ok])
    assert story.changes_on_admin_screens() == []


# ---------------------------------------------------------------- every screen at least once
def _web_screens() -> set[str]:
    """Every screen of the web app, read from its sources: each "#/…" address, the project page's tabs and the model
    page's tabs."""
    src = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in WEB.rglob("*.js*") if "help" not in p.parts)
    out = {story._canon(m.group(1)) for m in re.finditer(r"[\"'`](#/[a-z][a-z0-9/_-]*)", src)}
    tabs = re.search(r"const TABS = \[(.*?)\];", (WEB / "Projects.jsx").read_text(encoding="utf-8"), re.S).group(1)
    out |= {"#/projects/{id}" if k == "home" else f"#/projects/{{id}}/{k}" for k in re.findall(r'\["([a-z]+)", "', tabs)}
    mm = (WEB / "Metamodel.jsx").read_text(encoding="utf-8")
    out |= {f"#/metamodel/{{id}}/{k}" for k in re.findall(r'\["([a-z-]+)", "', mm[mm.index("const tabs = ["):mm.index("const mayAdmin")])}
    return out


def test_every_screen_of_the_web_app_is_in_the_story_or_left_out_with_why():
    screens = _web_screens()
    assert len(screens) > 150
    planned = set(story.planned_screens())
    left = {story._canon(k) for k in story.LEFT_OUT}
    missing = sorted(screens - planned - left)
    assert not missing, f"open these in the story, or say in LEFT_OUT why not: {missing}"


def test_what_is_left_out_is_a_real_screen_and_says_why():
    screens = _web_screens()
    for k, why in story.LEFT_OUT.items():
        assert story._canon(k) in screens, k
        assert len(why) > 15, k
    assert len(story.LEFT_OUT) <= 6


def test_the_project_and_model_tabs_are_all_opened():
    planned = set(story.planned_screens())
    for k in ("canvas", "journeys", "signoff", "phases", "planning", "scenarios", "montecarlo", "sheets", "projectplan"):
        assert f"#/projects/{{id}}/{k}" in planned, k
    for k in ("backups", "grid", "import", "diagram", "people", "merge-requests"):
        assert f"#/metamodel/{{id}}/{k}" in planned, k


# ---------------------------------------------------------------- filling in
def test_the_texts_are_filled_with_the_run_the_project_and_the_accounts():
    out = story.fill({"open": "#/projects/{sp}/about", "x": "{user:history-viewer} {sp_name} {sid} {m} {model_name}"},
                     IDS, story.LEAD)
    assert out["open"] == "#/projects/44444444-4444-4444-4444-444444444444/about"
    assert out["x"] == ("svc-self-test-abc123def456-history-viewer self_test_abc123def456_4 Claims modernisation "
                        "abc123def456 11111111-1111-1111-1111-111111111111 self_test_abc123def456_1")


def test_nothing_is_left_unfilled_but_what_is_remembered_on_the_way():
    for _n, sc in story.scenes():
        text = json.dumps(story.fill(sc["steps"], IDS, sc["who"]))
        left = set(re.findall(r"\{[a-z_:-]+\}", text))
        assert not left, (sc["caption"], left)


def test_everything_it_makes_outside_its_project_and_model_is_named_for_the_run():
    """What the end of the run removes by name: the survey; the rest is inside the run's model or the story's project."""
    text = json.dumps(story.PARTS)
    assert "self_test_{sid} Northwind current state check" in text
    assert fixtures.ours("self_test_abc123def456_4 Claims modernisation", "abc123def456")


# ---------------------------------------------------------------- running it (a fake browser)
class _Video:
    def path(self):
        return None


class _Page:
    video = None

    def __init__(self):
        self.handlers = {}
        self.went = []

    def on(self, kind, fn):
        self.handlers[kind] = fn

    def goto(self, url, **_kw):
        self.went.append(url)

    def screenshot(self, **_kw):
        return b"JPEG"

    def evaluate(self, script, *_a):
        return "#/projects/x" if "location.hash" in script else None

    def wait_for_timeout(self, _ms):
        pass


class _Ctx:
    def __init__(self):
        self.page = _Page()

    def grant_permissions(self, *_a, **_kw):
        pass

    def new_page(self):
        return self.page

    def close(self):
        pass


class _Browser:
    version = "1"

    def new_context(self, **_kw):
        return _Ctx()

    def close(self):
        pass


class _PW:
    def __init__(self):
        self.chromium = types.SimpleNamespace(launch=lambda **_kw: _Browser())

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False


@pytest.fixture
def fake_browser(monkeypatch):
    sync_api = types.ModuleType("playwright.sync_api")
    sync_api.sync_playwright = _PW
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", sync_api)
    monkeypatch.setattr(ui_flows, "DB_LOOK", None)


def _record():
    got = []
    return got, (lambda name, outcome, detail="", ms=0, **kw: got.append((name, outcome, detail, kw)))


def test_the_whole_story_passes_part_by_part(fake_browser, monkeypatch, tmp_path):
    monkeypatch.setattr(ui_flows, "step", lambda page, s, open_route, state=None: "")
    got, rec = _record()
    counts = story.run(IDS, "ticket", tmp_path, rec, log=lambda _m: None)
    parts = [g for g in got if g[0].startswith("story: part")]
    assert [g[1] for g in parts] == ["passed"] * len(story.PARTS)
    assert counts["passed"] == len(story.PARTS) and counts["scenes"] == len(story.scenes())
    data = json.loads((tmp_path / "story" / "story.json").read_text())
    assert data["title"] == story.TITLE and all(p["outcome"] == "passed" for p in data["parts"])
    assert (tmp_path / "story" / "001.jpg").read_bytes() == b"JPEG"
    assert "Part 1: The admin sets up the team" in (tmp_path / "story" / "captions.txt").read_text()
    assert got[-1][0] == "story: the screens it reached"


def test_a_failed_part_stops_the_story_and_the_rest_are_skipped(fake_browser, monkeypatch, tmp_path):
    def step(page, s, open_route, state=None):
        return "no button or link \"Settings, weights and rules\"" if s.get("click") == "Settings, weights and rules" else ""
    monkeypatch.setattr(ui_flows, "step", step)
    got, rec = _record()
    counts = story.run(IDS, "ticket", tmp_path, rec, log=lambda _m: None)
    parts = [g for g in got if g[0].startswith("story: part")]
    assert [g[1] for g in parts] == ["passed", "failed"] + ["skipped"] * (len(story.PARTS) - 2)
    assert "Quality: the scores" in parts[1][2] and "Settings, weights and rules" in parts[1][2]
    assert parts[1][3]["screenshot"] == b"JPEG"
    assert all(g[2] == "the story stopped at part 2" for g in parts[2:])
    assert counts == {"parts": len(story.PARTS), "passed": 1, "failed": 1, "skipped": len(story.PARTS) - 2,
                      "scenes": counts["scenes"]}
    data = json.loads((tmp_path / "story" / "story.json").read_text())
    scenes = [e for p in data["parts"] for e in p["scenes"]]
    assert len(scenes) == len(story.scenes())                     # every scene listed, run or not
    assert [e["n"] for e in scenes] == list(range(1, len(scenes) + 1))
    assert {e["outcome"] for e in data["parts"][1]["scenes"]} == {"passed", "failed", "skipped"}
    assert data["parts"][2]["outcome"] == "skipped"
    assert got[-1][1] == "skipped"                                 # the screens line: not judged when it stopped


def test_an_optional_step_that_fails_does_not_stop_it(fake_browser, monkeypatch, tmp_path):
    monkeypatch.setattr(ui_flows, "step", lambda page, s, open_route, state=None: "not there" if s.get("optional") else "")
    got, rec = _record()
    story.run(IDS, "ticket", tmp_path, rec, log=lambda _m: None)
    assert all(g[1] == "passed" for g in got if g[0].startswith("story: part"))


def test_a_server_error_on_the_page_fails_the_scene(fake_browser, monkeypatch, tmp_path):
    def step(page, s, open_route, state=None):
        if s.get("open") == "#/users":
            page.handlers["pageerror"](Exception("boom"))
        return ""
    monkeypatch.setattr(ui_flows, "step", step)
    got, rec = _record()
    story.run(IDS, "ticket", tmp_path, rec, log=lambda _m: None)
    first = next(g for g in got if g[0].startswith("story: part 1"))
    assert first[1] == "failed" and "boom" in first[2]


def test_the_roles_take_turns_through_the_address(fake_browser, monkeypatch, tmp_path):
    seen = []

    def step(page, s, open_route, state=None):
        if "open" in s:
            open_route(s["open"])
            seen.append(page.went[-1])
        return ""
    monkeypatch.setattr(ui_flows, "step", step)
    story.run(IDS, "tick", tmp_path, _record()[1], log=lambda _m: None)
    assert any("eaxselftest=tick&eaxrole=super-admin#/admin" in u for u in seen)
    assert any("eaxrole=history-viewer#/projects/44444444-4444-4444-4444-444444444444/signoff" in u for u in seen)
    assert any("eaxrole=model-creator#/projects/44444444-4444-4444-4444-444444444444/about" in u for u in seen)


def test_a_prompt_is_answered_with_the_scenes_answer(fake_browser, monkeypatch, tmp_path):
    answered = []

    class _Dialog:
        type = "prompt"

        def accept(self, text=None):
            answered.append(text)

    def step(page, s, open_route, state=None):
        if "answer" in s:
            state["answer"] = s["answer"]
        if s.get("click") == "Reject":
            page.handlers["dialog"](_Dialog())
        return ""
    monkeypatch.setattr(ui_flows, "step", step)
    story.run(IDS, "t", tmp_path, _record()[1], log=lambda _m: None)
    assert answered == ["Not yet: add the cost of the new claims portal"]


def test_without_its_project_or_a_browser_it_is_skipped_with_why(monkeypatch, tmp_path):
    got, rec = _record()
    story.run({k: v for k, v in IDS.items() if k != "story_project"}, "t", tmp_path, rec)
    assert [g[1] for g in got] == ["skipped"] * len(story.PARTS) and "story_project" in got[0][2]
    monkeypatch.setitem(sys.modules, "playwright", None)
    got, rec = _record()
    story.run(IDS, "t", tmp_path, rec)
    assert len(got) == len(story.PARTS) and "Playwright" in got[0][2]


# ---------------------------------------------------------------- the step kinds it added
class _Loc:
    def __init__(self, items):
        self.items = items

    def count(self):
        return len(self.items)

    def nth(self, i):
        return self.items[i]

    def filter(self, **_kw):
        return self

    def locator(self, _sel):
        return _Loc([])


class _Field:
    def __init__(self, name):
        self.name = name

    def is_visible(self):
        return True

    def evaluate(self, _js):
        return True


class _Form:
    def __init__(self, fields):
        self.fields = fields

    def get_by_label(self, _label, exact=False):
        return _Loc(self.fields if not exact else [])

    def get_by_placeholder(self, _label, exact=False):
        return _Loc([])

    def locator(self, _sel):
        return _Loc([])


def test_last_finds_the_row_just_added_not_the_first():
    form = _Form([_Field("lead"), _Field("admin"), _Field("new")])
    assert ui_flows._field(form, "Person's user name").name == "lead"
    assert ui_flows._field(form, "Person's user name", last=True).name == "new"


def test_absent_passes_when_not_offered_and_fails_when_offered(monkeypatch):
    page = _Page()
    monkeypatch.setattr(ui_flows, "_clickable", lambda root, text, exact=False, pattern="": None)
    assert ui_flows.step(page, {"absent": "Approve", "exact": True}, lambda *_a: None, {}) == ""
    monkeypatch.setattr(ui_flows, "_clickable", lambda root, text, exact=False, pattern="": _Field("Approve"))
    assert "is offered" in ui_flows.step(page, {"absent": "Approve", "exact": True}, lambda *_a: None, {})


def test_answer_keeps_the_text_for_the_next_prompt():
    state: dict = {}
    assert ui_flows.step(_Page(), {"answer": "Not yet"}, lambda *_a: None, state) == ""
    assert state["answer"] == "Not yet"


# ---------------------------------------------------------------- the story's project and its data going
def test_the_story_project_is_skipped_with_why_without_a_model():
    said = []
    assert fixtures.story_project({"id": 1, "run_guid": "abc123def456aaaa"}, {}, said.append) == {}
    assert "no model" in said[0]


def test_the_runs_model_backups_go_with_its_models(monkeypatch, tmp_path):
    from eax import backups as bk
    monkeypatch.setattr(bk, "app_dir", lambda: tmp_path)
    g = "11111111-1111-1111-1111-111111111111"
    (tmp_path / "models" / g).mkdir(parents=True)
    (tmp_path / "models" / g / "a.zip").write_bytes(b"x")
    (tmp_path / "models" / "keep").mkdir()
    notes: list = []
    assert fixtures.model_backups_gone([g, "../keep", "not-a-guid"], notes) == 1
    assert not (tmp_path / "models" / g).exists() and (tmp_path / "models" / "keep").exists()
    assert fixtures.model_backups_gone([g], notes) == 0 and notes == []


def test_the_purge_removes_the_runs_surveys_and_model_backups():
    src = _src("services/api/eax/testing/fixtures.py")
    assert "DELETE FROM core.surveys WHERE title LIKE :n OR title LIKE :u" in src
    assert 'counts["model_backups"] = model_backups_gone(' in src


# ---------------------------------------------------------------- part of the full test, and its tab
def test_the_story_is_a_suite_of_the_full_test_everywhere():
    from eax.testing import FULL_SUITES, SUITES, WEB_FULL_SUITES
    assert "story" in SUITES and "story" in FULL_SUITES and "story" in WEB_FULL_SUITES
    assert SUITES.index("story") == SUITES.index("ui") + 1
    assert '"ui", "story", "demos", "tutorials", "db"' in _src("services/ops/testruns.py")
    assert store.PHASE_NAMES["story"] == "The story" and store.estimate_minutes("detailed", ["story"])[1] >= 45
    assert '"ui", "story", "demos", "tutorials", "db"' in _src("services/web/src/selfTestDriver.js")
    assert '["story", "The story",' in _src("services/web/src/TestRuns.jsx")
    assert "story" in _src("eaxcli/commands.py") and "  story   only the story (part of full, D1026" in _src("eaxcli/help.txt")
    run = _src("services/api/eax/testing/run.py")
    assert run.count("story_tests(r, ids, ticket)") == 2           # the full test, and a repeat of what failed
    assert '"story": "The story"' in run


def test_a_full_run_from_before_the_story_is_still_a_full_run():
    from eax.testing import SUITES
    old = [s for s in SUITES if s not in ("story", "performance", "attack", "restore")]
    line = store.command_line({"level": "detailed", "suites": old})
    assert "--suite" not in line
    line = store.command_line({"level": "detailed", "suites": ["story"]})
    assert "--suite story" in line


def test_the_story_tab_and_its_endpoint():
    jsx = _src("services/web/src/TestRuns.jsx")
    assert '["replication", "Full site replication"], ["story", "Story"], ["demos", "Demos"], ["tutorials", "Tutorials"], ["api-scenarios", "API scenarios"]]' in jsx
    assert '{tab === "story" && data && <StoryTab runs={data.runs} />}' in jsx
    assert '["replication", "Full site replication"], ["story", "Story"], ["demos", "Demos"], ["tutorials", "Tutorials"], ["api-scenarios", "API scenarios"]]' in _src("services/web/src/adminNav.js")
    tab = _src("services/web/src/StoryTab.jsx")
    assert "/api/v1/admin/tests/${id}/story?format=zip" in tab and "/api/v1/admin/tests/${runId}/files/${shot}" in tab
    assert "disabled" not in tab                                   # nothing greyed out without saying why
    api = _src("services/api/eax/api/platform_tests.py")
    assert '@blp.route("/tests/<int:run_id>/story")' in api and "GET  /api/v1/admin/tests/<run>/story?format=json|zip" in api
    cat = json.loads(_src("services/web/src/help/catalogue.json"))
    assert {"tab:Story", "popup:The story, played", "button:▶ Play the story"} <= set(cat)


def test_the_zip_holds_the_captions_the_pictures_in_order_and_nothing_else():
    from eax.api.platform_tests import story_zip
    data = {"title": story.TITLE, "parts": [{"n": 1, "title": "One", "scenes": [
        {"n": 1, "who_name": "the admin", "caption": "First", "outcome": "passed", "shot": "story/001.jpg"},
        {"n": 2, "who_name": "the admin", "caption": "Second", "outcome": "failed", "shot": "story/../run.log"},
        {"n": 3, "who_name": "the admin", "caption": "Third", "outcome": "skipped", "shot": ""}]}]}
    files = {"story/001.jpg": b"JPEG"}
    z = zipfile.ZipFile(io.BytesIO(story_zip(data, files.get)))
    assert sorted(z.namelist()) == ["001.jpg", "captions.txt", "story.json"]
    caps = z.read("captions.txt").decode()
    assert "Part 1: One" in caps and "001  the admin: First  [passed]  story/001.jpg" in caps and "Third  [skipped]" in caps


def test_the_database_takes_the_story_and_every_suite_since_0110():
    sql = (ROOT / "services/api/migrations/sql/0131_selftest_story_suite.sql").read_text(encoding="utf-8")
    runs, results = sql.split("test_results_suite_check", 1)
    for s in ("api-scenario", "story"):
        assert f"'{s}'" in runs and f"'{s}'" in results, s
    for s in ("risky", "replication", "smoke"):                    # what run.py records results under (D999)
        assert f"'{s}'" in results, s
    py = (ROOT / "services/api/migrations/versions/0131_selftest_story_suite.py").read_text(encoding="utf-8")
    assert 'down_revision = "0130_release_14_10_0"' in py and "0110_selftest_attack_suite.sql" in py


def test_docs_story_md_is_made_from_the_story():
    doc = (ROOT / "docs" / "story.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    assert doc == story.doc_markdown(), "run: cd services/api && python -m eax.testing.story"


def test_a_reloaded_open_waits_for_a_css_too():
    src = _src("services/api/eax/testing/ui_flows.py")
    assert 'if (s.get("expect") or s.get("expect_sel")) and s.get("reload"):' in src
    assert 'page.wait_for_selector(s["expect_sel"], timeout=8000)' in src


def test_sign_off_states_are_read_from_the_requests_own_row():
    assert story._state("a.txt", "red") == 'tr:has(b:text-is("a.txt")) .rag.red'
    text = json.dumps(story.PARTS)
    # the project's "Repository: ready" before each deliverable (D1048, D1052) is green too, and no sign-off state
    repo = json.dumps(story.REPO_READY)[1:-1]
    assert text.count(repo) >= 1
    assert text.count(".rag.green") - text.count(repo) == 2 and text.count(".rag.red") == 1
