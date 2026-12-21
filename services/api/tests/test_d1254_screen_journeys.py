"""D1254 (the full test of 19 to 20 Dec 2026): the screen journeys that failed.

- metamodel, step 31: "Rule" has no option "Mandatory". The rule dialog's labels hold their drop-downs, so no label was
  exactly "Rule"; the first that merely held the word was Checks ("use the rule Has relationship" is one of its options),
  and its list was searched. A field is now found first by its label's own words.
- entity history, step 18, and commit review, step 41: filling Description timed out after 30 seconds on a field that
  stayed empty. The fill now goes in rounds, finding the field again in the pop-up as it is now, and says what the field
  was when it still cannot.
- model copies, step 18: the archive never showed the copy. The report said only the top bar's "EA Explorer"; it now says
  the screen's own heading and what its list held.

What can be abused here: nothing reaches the product; these are the test runner's own steps. A wrong field found by a
label would type a test value where it does not belong: the own-words match is exact, so it finds fewer fields, not
more.
"""

import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "services/api"))

from eax.testing import ui_flows as uf  # noqa: E402

SRC = (REPO / "services/api/eax/testing/ui_flows.py").read_text(encoding="utf-8")

# the rule dialog as MetamodelEditor.jsx draws it (Field: a label holding its span and its control)
RULE = """<div role=dialog class=ed-dialog><h2>New rule on Self-test type 1</h2>
<label class=ed-field for=f-target><span>Checks<span class=req>*</span></span><select id=f-target>
<option value="">Choose...</option><option>Name (built-in)</option><option>Description (built-in)</option>
<option>Relationships (use the rule Has relationship)</option><option>Self-test attribute 1</option></select></label>
<label class=ed-field for=f-rule_type><span>Rule<span class=req>*</span></span><select id=f-rule_type>
<option value="">Choose...</option><option>Mandatory: A value is required</option><option>Minimum: Number at least</option>
</select></label>
<label class=ed-field for=f-message><span>Message shown when it fails</span><input id=f-message></label></div>"""

# the entity edit dialog as DataEntry.jsx draws it: rules checked as you type (✓), an attribute with its ⓘ and weight
ENTITY = """<div role=dialog class=ed-dialog><h2>Edit APP-0021 Roll me</h2><div class=form-grid>
<label class=ed-field><span>Name <span class=req>*</span></span><input value="Roll me"><span class=live-ok>✓</span></label>
<label class=ed-field><span>Display ID</span><input value="APP-0021" disabled></label>
<label class="ed-field wide"><span>Description </span><textarea id=desc rows=2></textarea><span class=live-ok>✓</span></label>
</div><fieldset><legend>General</legend>
<div class=ed-field><label for=f-owner title="A description of who owns it">Owner<span class=req>*</span> <span class=tip>ⓘ</span>
<span class=q-weight>●●●</span></label><input id=f-owner></div></fieldset></div>"""


def _chrome():
    sync = pytest.importorskip("playwright.sync_api").sync_playwright
    path = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    return sync, path


@pytest.fixture
def page():
    sync, path = _chrome()
    with sync() as p:
        try:
            b = p.chromium.launch(executable_path=path, args=["--no-sandbox"]) if path else p.chromium.launch()
        except Exception as exc:  # noqa: BLE001 - no browser on this machine: the source checks below still run
            pytest.skip(f"no browser: {exc}")
        pg = b.new_page()
        yield pg
        b.close()


def _id(el):
    return el.evaluate("e => e.id || e.tagName") if el is not None else None


def test_the_rule_list_is_the_rule_dialogs_own_not_checks(page):
    page.set_content(RULE)
    root = page.locator("[role=dialog]").last
    assert _id(uf._field(root, "Rule")) == "f-rule_type"
    assert _id(uf._field(root, "Checks")) == "f-target"
    assert _id(uf._field(root, "Message shown when it fails")) == "f-message"


def test_the_select_step_chooses_mandatory_in_the_rule_dialog(page):
    page.set_content(RULE)
    out = uf.step(page, {"select": "Rule", "option": "Mandatory", "within": uf.DIALOG, "wait": 0}, lambda *_a: None)
    assert out == ""
    assert page.locator("#f-rule_type").input_value() != ""
    assert page.locator("#f-target").input_value() == ""


def test_description_is_the_text_box_with_its_check_mark_beside_it(page):
    page.set_content(ENTITY)
    root = page.locator("[role=dialog]").last
    assert _id(uf._field(root, "Description")) == "desc"
    assert _id(uf._field(root, "Owner")) == "f-owner"        # by its for=, the ⓘ and the weight dots left out


def test_a_label_that_only_holds_the_word_is_still_found_when_none_is_exact(page):
    page.set_content("<label>Commit message for the committers <input id=a></label>")
    assert _id(uf._field(page, "Commit message")) == "a"     # the older ways still follow


class _Field:
    def __init__(self, fails, name):
        self.fails, self.name, self.filled = fails, name, None

    def fill(self, value, timeout=None):
        if self.fails:
            raise TimeoutError(f"Locator.fill: Timeout {timeout}ms exceeded.\nCall log: ...")
        self.filled = value

    def evaluate(self, _js):
        return f"TEXTAREA {self.name} read only"


def test_a_fill_that_could_not_finds_the_field_again_and_types(monkeypatch):
    stale, fresh = _Field(True, "old"), _Field(False, "new")
    monkeypatch.setattr(uf, "_root", lambda page, s: "dialog")
    monkeypatch.setattr(uf, "_in_modal_first", lambda page, root, s, find: fresh)
    uf._fill(object(), {"fill": "Description", "value": "v", "within": uf.DIALOG}, stale, 10000)
    assert fresh.filled == "v"


def test_a_field_that_never_takes_the_value_fails_saying_what_it_was(monkeypatch):
    stuck = _Field(True, "desc")
    monkeypatch.setattr(uf, "_root", lambda page, s: "dialog")
    monkeypatch.setattr(uf, "_in_modal_first", lambda page, root, s, find: stuck)
    clock = iter(range(0, 1000, 4))
    monkeypatch.setattr(uf.time, "time", lambda: next(clock))
    with pytest.raises(RuntimeError) as err:
        uf._fill(object(), {"fill": "Description", "value": "v", "within": uf.DIALOG}, stuck, 10000)
    said = str(err.value)
    assert "Timeout" in said and "TEXTAREA desc read only" in said and "tries" in said
    assert "Call log" not in said                               # its first line only


def test_the_report_says_the_screens_own_heading_not_the_top_bars():
    assert 't("main h1").length ? t("main h1") : t("h1")' in SRC
    assert "if not said[\"status\"] and" in SRC


class _Loc:
    def __init__(self, texts):
        self.texts = texts

    def all_inner_texts(self):
        return self.texts


class _Page:
    def __init__(self, rows, quiet):
        self.rows, self.quiet = rows, quiet

    def locator(self, css):
        return _Loc(self.rows if "table" in css else self.quiet)


def test_a_row_that_never_came_says_what_the_list_held():
    said = uf._list_says(_Page([f"self_test_x copy {i}\tarchived" for i in range(7)], []))
    assert said.startswith("its list: 7 rows, the first: self_test_x copy 0 archived") and "and 2 more" in said
    assert uf._list_says(_Page([], ["Nothing in the archive."])) == "no list; it said: Nothing in the archive."
    assert uf._list_says(_Page([], [])) == "no list on the screen"


def test_the_reload_wait_gives_up_with_what_the_list_held():
    assert 'raise RuntimeError(f"{str(exc).splitlines()[0]} ({_list_says(page)})") from exc' in SRC
