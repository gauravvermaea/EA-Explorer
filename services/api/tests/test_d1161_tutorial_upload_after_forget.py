"""D1161 (Release 18; the full test of 11 Dec 2026, tutorials: "A-08 loads protea-messy.xlsx: uploading on the screen:
Locator.wait_for: Timeout 60000ms exceeded.; at #/metamodel/<model>/import/loads"): A-02 before it clicks Forget it, and
the screen goes on to Loads only once the load is removed; the upload had opened Download and upload by then and was
moved on under it. Forget it now waits until Loads is shown, and the upload opens its tab every time, once more when the
file box is not there."""

from __future__ import annotations

from pathlib import Path

from eax.testing import tutorials_film as TF


class _Loc:
    def __init__(self, page, kind=""):
        self.page, self.kind = page, kind

    @property
    def first(self):
        return self

    def wait_for(self, **kw):
        if self.kind == "file" and self.page.missing:
            self.page.missing -= 1
            raise TimeoutError("Locator.wait_for: Timeout 30000ms exceeded.")

    def set_input_files(self, files):
        self.page.files.append(files[0]["name"])

    def inner_text(self, timeout=0):
        return ""


class _Page:
    def __init__(self, missing=0):
        self.url = "https://eax/?eaxselftest=t#/metamodel/m1/import/load/L1"
        self.missing, self.files, self.opened, self.waited, self.shots = missing, [], [], [], []

    def locator(self, sel):
        return _Loc(self, "file" if sel == "input[type=file]" else "")

    def wait_for_url(self, pattern, timeout=0):
        self.waited.append(pattern.pattern)
        self.url = "https://eax/?eaxselftest=t#/metamodel/m1/import/load/L9"

    def reload(self, **kw):
        pass

    def wait_for_load_state(self, *a, **kw):
        pass

    def screenshot(self, path, full_page=False):
        self.shots.append(path)

    def evaluate(self, js):
        return "#/x" if "location" in js else []


def _doer(tmp_path, page, monkeypatch):
    d = TF.ScreenDoer.__new__(TF.ScreenDoer)
    d.api, d.token, d.pause, d.acted, d.mid = "http://api", "t", 0.0, [], "m1"
    d.out, d.page = Path(tmp_path), page
    monkeypatch.setattr(TF.time, "sleep", lambda s: None)
    monkeypatch.setattr(d, "open", lambda route: page.opened.append(route), raising=False)
    monkeypatch.setattr(d, "_click", lambda *a, **k: None, raising=False)
    monkeypatch.setattr(d, "_seen", lambda: ("", []), raising=False)
    monkeypatch.setattr(d, "_note", lambda *a, **k: None, raising=False)
    return d


def test_forget_it_waits_until_loads_is_shown(tmp_path, monkeypatch):
    page = _Page()
    d = _doer(tmp_path, page, monkeypatch)
    assert d.forget("L1") == ""
    assert page.waited and "/import/loads" in page.waited[0]


def test_the_upload_opens_its_tab_even_from_another_import_page(tmp_path, monkeypatch):
    page = _Page()
    page.url = "https://eax/?eaxselftest=t#/metamodel/m1/import/loads"
    d = _doer(tmp_path, page, monkeypatch)
    load, why = d.upload("m1", "protea-messy.xlsx", b"x")
    assert why == "" and load == "L9"
    assert page.opened == ["#/metamodel/m1/import"] and page.files == ["protea-messy.xlsx"]


def test_the_upload_opens_its_tab_once_more_when_the_page_moved_on(tmp_path, monkeypatch):
    page = _Page(missing=1)
    d = _doer(tmp_path, page, monkeypatch)
    load, why = d.upload("m1", "protea-messy.xlsx", b"x")
    assert why == "" and load == "L9" and page.opened == ["#/metamodel/m1/import"] * 2


def test_still_no_file_box_says_why_with_a_picture(tmp_path, monkeypatch):
    page = _Page(missing=2)
    d = _doer(tmp_path, page, monkeypatch)
    load, why = d.upload("m1", "protea-messy.xlsx", b"x")
    assert load == "" and why.startswith("uploading on the screen: Locator.wait_for") and page.shots
