"""D1153 (Release 18; the full test of 11 Dec 2026, tutorials: "X-03 loads cmdb-export.xlsx: the preview: mapping: Map
the columns of the sheets EA Explorer does not know." and "A-08 loads protea-messy.xlsx: on the screen: Locator.wait_for:
Timeout 60000ms exceeded."): after "Use this mapping and preview" the screens' doer waits until the load has taken the
mapping (the click only sends it), and says what the screen said when it was not taken; a step that fails on the screen
says which step, where, what the screen said, and keeps a picture; Add is tried once more after a reload."""

from __future__ import annotations

from pathlib import Path

from eax.testing import tutorials_film as TF


class _Loc:
    def __init__(self, page, text=""):
        self.page, self.text = page, text

    @property
    def first(self):
        return self

    def inner_text(self, timeout=0):
        return self.text

    def wait_for(self, **kw):
        if self.page.fail_wait:
            self.page.fail_wait -= 1
            raise TimeoutError("Locator.wait_for: Timeout 60000ms exceeded.")

    def scroll_into_view_if_needed(self):
        pass

    def click(self):
        self.page.clicks += 1


class _Page:
    def __init__(self, fail_wait=0, status="", bad=""):
        self.url = "https://eax/?eaxselftest=t#/metamodel/m1/import/load/L1"
        self.fail_wait, self.status, self.bad, self.clicks, self.shots = fail_wait, status, bad, 0, []

    def locator(self, sel):
        return _Loc(self, self.bad if sel == "p.status.bad" else self.status)

    def get_by_role(self, role, name=None):
        return _Loc(self)

    def screenshot(self, path, full_page=False):
        self.shots.append(path)

    def reload(self, **kw):
        pass

    def wait_for_load_state(self, *a, **kw):
        pass

    def evaluate(self, js):
        return "#/x" if "location" in js else []


def _doer(tmp_path, page):
    d = TF.ScreenDoer.__new__(TF.ScreenDoer)
    d.api, d.token, d.pause, d.acted, d.mid = "http://api", "t", 0.0, [], "m1"
    d.out, d.page = Path(tmp_path), page
    return d


def test_the_mapping_is_waited_for_until_the_load_takes_it(tmp_path, monkeypatch):
    states = iter(["mapping", "mapping", "previewing"])
    monkeypatch.setattr(TF, "call", lambda *a, **k: (200, {"status": next(states)}))
    monkeypatch.setattr(TF.time, "sleep", lambda s: None)
    d = _doer(tmp_path, _Page())
    monkeypatch.setattr(TF, "CMDB_MAPPING", {})
    monkeypatch.setattr(d, "_click", lambda *a, **k: None, raising=False)
    monkeypatch.setattr(d, "_seen", lambda: ("", []), raising=False)
    d.page.get_by_text = lambda t: _Loc(d.page)
    assert d.map("L1") == ""


def test_a_mapping_never_taken_says_what_the_screen_said(tmp_path, monkeypatch):
    clock = iter(range(0, 10000, 30))
    monkeypatch.setattr(TF.time, "time", lambda: next(clock))
    monkeypatch.setattr(TF.time, "sleep", lambda s: None)
    monkeypatch.setattr(TF, "call", lambda *a, **k: (200, {"status": "mapping"}))
    monkeypatch.setattr(TF, "CMDB_MAPPING", {})
    d = _doer(tmp_path, _Page(bad="Hosting is not an attribute of Application Component"))
    monkeypatch.setattr(d, "_click", lambda *a, **k: None, raising=False)
    d.page.get_by_text = lambda t: _Loc(d.page)
    why = d.map("L1")
    assert "not taken" in why and "Hosting is not an attribute" in why


def test_add_is_tried_again_after_a_reload(tmp_path, monkeypatch):
    monkeypatch.setattr(TF.time, "sleep", lambda s: None)
    monkeypatch.setattr(TF, "call", lambda *a, **k: (200, {"status": "added"}))
    page = _Page(fail_wait=1)
    d = _doer(tmp_path, page)
    assert d.add("L1") == "" and page.clicks == 1


def test_a_failed_step_says_which_where_what_and_keeps_a_picture(tmp_path, monkeypatch):
    monkeypatch.setattr(TF.time, "sleep", lambda s: None)
    page = _Page(fail_wait=5, status="Working out what each row does...")
    d = _doer(tmp_path, page)
    why = d.add("L1")
    assert why.startswith("adding the rows on the screen: Locator.wait_for")
    assert "at #/metamodel/m1/import/load/L1" in why and "the screen said: Working out" in why
    assert "picture: tutorials/failed-L1.png" in why and page.shots
