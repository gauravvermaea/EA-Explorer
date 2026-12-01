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
    assert run.WHOLE_AGAIN == ("story",)
    src = (__import__("pathlib").Path(run.__file__)).read_text(encoding="utf-8")
    body = src[src.index("    def recorder(self, suite: str):"):src.index("        record.wants = ")]
    assert 'and not (outcome == "failed" and suite in WHOLE_AGAIN)' in body
