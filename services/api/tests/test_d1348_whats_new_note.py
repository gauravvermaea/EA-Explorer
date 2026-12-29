"""D1348: the What's new note no longer covers the test browsers after an upgrade, and is checked on its own.

The upgrade test of 29 Dec 2026 (19.5.0 -> 19.6.0) failed 5 journeys after the upgrade: every page showed "What's new in
19.6.0 ... Got it" and every click timed out, since each test browser is new and had never pressed Got it."""

from __future__ import annotations

from pathlib import Path

from eax.testing import ui_journeys as J
from eax.testing import ui_pages as P

ROOT = Path(__file__).resolve().parents[3]


def test_the_note_is_read_as_seen_by_the_key_the_app_uses():
    jsx = (ROOT / "services" / "web" / "src" / "Updates.jsx").read_text(encoding="utf-8")
    assert "return `eax.whatsnew.${v}`" in jsx                    # the app's key: eax.whatsnew.<version>
    assert P.NOTE_KEY == "eax.whatsnew."
    assert 'startsWith("eax.whatsnew.") ? "1"' in P.NOTE_SEEN     # every version's note read as seen
    assert "Storage.prototype.getItem" in P.NOTE_SEEN             # never set on localStorage (it would be stored)


class Ctx:
    def __init__(self):
        self.scripts = []

    def add_init_script(self, s):
        self.scripts.append(s)


def test_quiet_adds_the_script_and_leaves_a_stand_in_alone():
    c = Ctx()
    assert P.quiet(c) is c and c.scripts == [P.NOTE_SEEN]
    bare = object()
    assert P.quiet(bare) is bare


def test_every_test_browser_reads_the_note_as_seen_but_the_notes_own_check():
    got = {}

    class It:
        def new_context(self, **kw):
            got.setdefault("kw", []).append(kw)
            return Ctx()
    b = J.Browser(lambda: It())
    plain = b.new_context(viewport={"width": 1})
    shown = b.new_context(viewport={"width": 1}, whats_new=True)
    assert plain.scripts == [P.NOTE_SEEN] and shown.scripts == []
    assert all("whats_new" not in kw for kw in got["kw"])         # never passed on to Playwright


def test_every_suite_that_opens_the_app_uses_it():
    here = ROOT / "services" / "api" / "eax" / "testing"
    for name in ("ui_journeys", "demos_check", "story", "tutorials_film", "site_shots"):
        assert "quiet(" in (here / f"{name}.py").read_text(encoding="utf-8"), name
    src = (here / "ui_journeys.py").read_text(encoding="utf-8")
    assert "whats_new=True" in src and "ui_pages.whats_new_note(" in src


class Loc:
    def __init__(self, page, sel):
        self.page, self.sel = page, sel

    @property
    def first(self):
        return self

    def wait_for(self, state, timeout):
        if "What's new" in self.sel:
            if state == "visible" and not self.page.open:
                raise TimeoutError("not shown")
            if state == "hidden" and self.page.open:
                raise TimeoutError("still shown")

    def inner_text(self):
        return "What's new in 19.6.0"

    def click(self, timeout):
        self.page.open = False

    def count(self):
        return 1 if self.page.open else 0


class Page:
    def __init__(self, note: bool, again: bool = False):
        self.open, self.again, self.urls = note, again, []

    def goto(self, url, **kw):
        self.urls.append(url)

    def wait_for_selector(self, sel, timeout):
        return None

    def locator(self, sel):
        return Loc(self, sel)

    def reload(self, **kw):
        self.open = self.again

    def wait_for_timeout(self, ms):
        return None


def _run(page):
    seen = []
    out = P.whats_new_note(page, "https://ea.test", "T1", lambda *a, **k: seen.append(a), wait_ms=1)
    return out, seen


def test_the_note_opens_once_and_got_it_closes_it():
    page = Page(note=True)
    out, seen = _run(page)
    assert out == "passed" and seen[0][0] == "page: the What's new note after an update"
    assert "Got it closed it" in seen[0][2]
    assert page.urls[0] == "https://ea.test/?eaxselftest=T1&eaxrole=super-admin#/"


def test_a_note_that_opens_again_fails():
    out, seen = _run(Page(note=True, again=True))
    assert out == "failed" and "opened again" in seen[0][2]


def test_no_update_lately_is_skipped_saying_so():
    out, seen = _run(Page(note=False))
    assert out == "skipped" and "last 14 days" in seen[0][2]
