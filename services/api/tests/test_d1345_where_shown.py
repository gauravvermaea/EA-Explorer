"""D1345: a browser check that a text is gone says, when it still shows, where it shows.

The full test of 28 Dec 2026 ("model copies", step 51) said only that the copy's name "still shows", so a model still
listed could not be told from another model's row naming it. The report now names each visible element holding the
text (at most three) with its table row or nearest block.
"""

from eax.testing import ui_flows as uf


class _Loc:
    def __init__(self, found=None, boom=False):
        self.found, self.boom, self.asked = found or [], boom, None

    def locator(self, sel):
        self.asked = sel
        return self

    def evaluate_all(self, js):
        if self.boom:
            raise RuntimeError("page gone")
        assert "closest(" in js and "slice(0, 3)" in js
        return self.found


def test_names_where_the_text_still_shows():
    loc = _Loc(["td in tr: self_test_x copy super-admin 1.0 Project model"])
    got = uf._where_shown(loc, "self_test_x copy super-admin")
    assert got == " · it shows in: td in tr: self_test_x copy super-admin 1.0 Project model"
    assert loc.asked == "text=self_test_x copy super-admin >> visible=true"


def test_several_places_joined():
    got = uf._where_shown(_Loc(["a in tr: one", "span in p: two"]), "x")
    assert got == " · it shows in: a in tr: one | span in p: two"


def test_nothing_found_or_the_page_gone_adds_nothing():
    assert uf._where_shown(_Loc([]), "x") == ""
    assert uf._where_shown(_Loc(boom=True), "x") == ""


def test_the_failure_message_carries_it():
    src = open(uf.__file__, encoding="utf-8").read()
    assert 'still shows" + _where_shown(where, s["expect_not"])' in src


def test_model_copies_keeps_the_copy_and_checks_the_split_is_gone():
    # owner, 29 Dec 2026, 07:34: "Can we skip deleting them? Can they live?": the copy lives on (the run's test data at
    # the end removes it: its name is the run's own, fixtures.ours); the delete is still done and checked, on the split
    from eax.testing import fixtures
    j = next(x for x in uf.JOURNEYS if x["name"].startswith("model copies"))
    assert j["name"].endswith("split, the split deleted")
    steps = j["steps"]
    typed = [s["value"] for s in steps if s.get("fill") == "Type the model's name"]
    assert "self_test_{sid} split {role}" in typed and "self_test_{sid} copy {role}" in typed   # archived, not deleted
    assert sum(1 for s in steps if s.get("click") == "Delete the model") == 1
    assert steps[-3] == {"expect_not": "self_test_{sid} split {role}", "timeout": 120000}
    assert steps[-1] == {"expect": "self_test_{sid} copy {role}", "timeout": 60000}
    assert fixtures.ours("self_test_abc copy super-admin", "abc")
    from eax.testing import howdoi_check
    src = open(howdoi_check.__file__, encoding="utf-8").read()
    assert src.count("split, the split deleted") == 2 and "both deleted" not in src
