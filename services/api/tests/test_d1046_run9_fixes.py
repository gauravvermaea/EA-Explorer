"""D1046: what run 9 (eax test failed 6, 1 Dec 2026) found. AS-02's second step, a field the New model form does not
take, is refused with 422 and the plain words "not something this form takes" (eax/friendly_errors.py), as a missing
name is: the scenario expected 400."""
from __future__ import annotations

from eax.testing import api_scenarios as A


def _sc(code: str) -> dict:
    return next(s for s in A.catalogue(A.DOC_IDS) if s["id"] == code)


def test_a_field_the_form_does_not_take_is_a_422_with_its_words():
    step = next(s for s in _sc("AS-02")["steps"] if s["what"] == "a field the form does not take")
    assert step["ok"] == {422} and step["says"] == "not something this form takes" and step["refusal"]


def test_the_other_refusals_of_as02_are_as_before():
    steps = {s["what"]: s for s in _sc("AS-02")["steps"]}
    assert steps["no name"]["ok"] == {422}
    assert "a Report Viewer makes a model" in steps and "the models list holds none of them" in steps


# ---------------------------------------------------------------- AS-102: the people list holds people, not the run's accounts
def test_the_people_list_is_checked_with_a_person_in_keycloak():
    step = _sc("AS-102")["steps"][0]
    assert step["path"] == f"/api/v1/people?search={A.FIRST_ADMIN}" and step["finds"] == {"username": A.FIRST_ADMIN}
    assert "svc-self-test" not in step["path"]


def test_the_first_administrator_comes_from_the_config_file(monkeypatch):
    import importlib
    monkeypatch.setenv("EAX_FIRST_ADMIN_USER", " Chief ")
    try:
        assert importlib.reload(A).FIRST_ADMIN == "chief"
    finally:
        monkeypatch.delenv("EAX_FIRST_ADMIN_USER")
        importlib.reload(A)
    assert A.FIRST_ADMIN == "eaadmin"


# ---------------------------------------------------------------- AS-107: Settings read back what was just saved
class _Conn:
    def __init__(self, rows):
        self.rows = rows

    def execute(self, *a, **k):
        rows = self.rows

        class R:
            def mappings(self):
                return self

            def all(self):
                return [{"key": k, "value": v} for k, v in rows.items()]
        return R()


def test_a_fresh_read_never_takes_another_moments_cache():
    from eax import settings as S
    S.forget()
    assert S.values(_Conn({"documents_ocr": False}))["documents_ocr"] is False       # cached: off
    assert S.values(_Conn({"documents_ocr": True}))["documents_ocr"] is False        # the cache, as before
    assert S.values(_Conn({"documents_ocr": True}), fresh=True)["documents_ocr"] is True
    S.forget()


def test_the_settings_screen_and_a_change_read_fresh():
    src = (__import__("pathlib").Path(A.__file__).resolve().parents[1] / "settings.py").read_text(encoding="utf-8")
    describe = src[src.index("def describe("):src.index("def ", src.index("def describe(") + 5)]
    assert "values(conn, fresh=True)" in describe
    assert "after = {**values(conn, fresh=True), **clean}" in src


# ---------------------------------------------------------------- the story: a document added means the pop-up closed
def test_a_document_is_added_only_when_its_pop_up_has_closed():
    from eax.testing import story
    for file, new in ((story.DOC1, True), (story.DOC2, False)):
        steps = story._doc(file, new)
        add = next(i for i, s in enumerate(steps) if s.get("click") == "Add it")
        after = steps[add + 1:]
        assert after[0] == {"expect_not": "Making the class's folder in Documents", "timeout": 600000}
        assert after[1] == {"expect_not": "Your version", "timeout": 600000}
        assert after[-1]["expect"] == story.CLASS


# ---------------------------------------------------------------- a repeat records a failure anywhere in the story
def test_a_repeat_records_the_storys_failures_whatever_was_repeated():
    from eax.testing import run
    assert run.WHOLE_AGAIN == ("story", "tutorials")   # the tutorials too: each load needs the one before (D1133)
    src = (__import__("pathlib").Path(run.__file__)).read_text(encoding="utf-8")
    body = src[src.index("    def recorder(self, suite: str):"):src.index("        record.wants = ")]
    assert 'and not (outcome == "failed" and suite in WHOLE_AGAIN)' in body


# ---------------------------------------------------------------- D1048: a document is added once the repository is built
def test_a_document_is_added_once_the_projects_repository_is_built():
    """Run 12 (eax test story): the pop-up said "The project's repository is not built yet in Documents: try again in a
    minute" and stayed open; the story now waits for Repository: ready (opened again until it shows, up to 30 minutes)."""
    from eax.testing import story
    assert story.REPO_READY == 'span.small:has-text("Repository:") .rag.green'
    for file, new in ((story.DOC1, True), (story.DOC2, False)):
        first = story._doc(file, new)[0]
        assert first["expect_sel"] == story.REPO_READY and first["reload"] is True and first["timeout"] >= 20 * 60 * 1000


def test_the_header_draws_repository_ready_as_the_story_reads_it():
    from pathlib import Path
    jsx = (Path(__file__).resolve().parents[2] / "web/src/Projects.jsx").read_text(encoding="utf-8")
    assert 'ready: ["green", "ready"]' in jsx and "className={`rag ${tone}`}" in jsx
    assert '<span className="small">Repository: <RepoState' in jsx


# ---------------------------------------------------------------- D1049: Send for approval on the Sign-off tab says it was sent
def test_send_for_approval_says_sent_on_the_sign_off_tab_as_on_phases():
    """Run 13 (eax test story): on the Sign-off tab, Send for approval sent the request but its pop-up read "Link to this
    sign-off", without "Sent for approval" or that the signers are told; the Phases tab's said so. Both say it now."""
    from pathlib import Path
    jsx = (Path(__file__).resolve().parents[2] / "web/src/Projects.jsx").read_text(encoding="utf-8")
    assert "{link && <SignoffLink p={p} r={link} onClose={() => setLink(null)} sent />}" in jsx
    assert '<SignoffLink p={p} r={dlg.r} onClose={close} sent />' in jsx
    assert '<Modal title={sent ? "Sent for approval" : "Link to this sign-off"}' in jsx


# ---------------------------------------------------------------- D1052: the story's wait is not a stall
def test_the_story_may_wait_for_its_repository_without_being_called_stalled():
    """Run 14: the story waited for its project's repository (D1048); after 15 minutes the stall watch closed the browser,
    and closing it again raised, so the whole run broke. The watch now allows the story's wait, and a closed browser is
    closed quietly."""
    from pathlib import Path

    from eax.testing import run, story
    assert run.STORY_WAIT >= 30 * 60
    first = story._doc(story.DOC1, True)[0]
    assert first["timeout"] <= run.STORY_WAIT * 1000
    src = Path(run.__file__).read_text(encoding="utf-8")
    body = src[src.index("def story_tests("):src.index("def saved_cases(")]
    assert "with dog.allow(STORY_WAIT) if dog is not None else contextlib.nullcontext():" in body
    st = Path(story.__file__).read_text(encoding="utf-8")
    assert "for close in (ctx.close, browser.close):" in st and "path = None" in st


def test_the_stall_watch_allows_a_longer_step():
    import inspect

    from eax.testing import watchdog
    assert "def allow(self, seconds: int)" in inspect.getsource(watchdog)


# ---------------------------------------------------------------- D1054: the approver alone signs off the story's project
def test_the_approver_is_the_story_projects_only_signer():
    """Run 15: the approver approved, but the request said "needs 2 of 2, 1 so far, waiting for ...-super-admin": the
    project's maker signed off too. The lead now leaves only the approver ticked."""
    from eax.testing import story
    team = next(sc for part in story.PARTS for sc in part["scenes"] if sc["caption"].startswith("The team:"))
    steps = team["steps"]
    on = steps.index({"choose": "{user:history-viewer}", "checked": True})
    off = steps.index({"choose": "{user:super-admin}", "checked": False, "optional": True})
    save = next(i for i, s in enumerate(steps) if s.get("click") == "Save")
    assert on < off < save
