"""R16.1, Release 15 (D1063): every picture taken again, none skipped or blank. `eax site shots` waits for the demo
model and project (or says plainly that they are not loaded, before it starts, and takes none), never keeps a picture
of a page still loading (22 Nov 2026: call-the-rest-api and try-the-api-in-the-browser showed only "LOADING"), and ends
with how many were taken, skipped and failed."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "services/api"))
sys.path.insert(0, str(REPO))

from eax.testing import site_shots as S  # noqa: E402

SRC = (REPO / "services/api/eax/testing/site_shots.py").read_text(encoding="utf-8")


# a page still loading

@pytest.mark.parametrize("line", ["Loading...", "LOADING", "Loading ...", "loading", "Reading the model…",
                                  "Fetching the backups...", "Please wait", "  Loading…  "])
def test_a_line_saying_it_is_still_loading_is_seen(line):
    assert S.still_loading(["Backups", line, "x"])


@pytest.mark.parametrize("line", ["Running", "Checking backups is done every night.", "Loading dock capacity",
                                  "Saved", "Open the model...x", "Starting point", ""])
def test_ordinary_words_are_not_taken_for_loading(line):
    """A job's status, a sentence of help or an element's name is drawn content, not a page still loading."""
    assert S.still_loading([line]) == ""


def test_no_lines_is_not_loading():
    assert S.still_loading([]) == ""


# the demo model and project

def test_which_samples_the_pictures_need():
    rows = [{"screen": "#/metamodel/{m}/grid"}, {"screen": "#/admin/backups"}]
    assert S.samples_needed(rows) == {"model"}
    assert S.samples_needed(rows + [{"screen": "#/projects/{p}/tasks"}]) == {"model", "project"}
    assert S.samples_needed([{"screen": "#/admin/backups"}]) == set()


def test_a_missing_sample_is_said_plainly_and_nothing_is_taken():
    words = S.samples_missing({"model", "project"}, {"model": "m1", "project": ""})
    assert S.PROJECT in words and S.MODEL not in words
    assert "No pictures were taken" in words and "--wait-samples" in words
    both = S.samples_missing({"model", "project"}, {})
    assert S.MODEL in both and S.PROJECT in both


def test_a_sample_found_or_not_needed_stops_nothing():
    assert S.samples_missing({"model", "project"}, {"model": "m1", "project": "p1"}) == ""
    assert S.samples_missing(set(), {}) == ""
    assert S.samples_missing({"model"}, {"model": "m1", "project": ""}) == ""


def test_the_samples_are_checked_before_the_first_picture():
    assert SRC.index("missing = samples_missing(need, ids)") < SRC.index("page.screenshot(path=str(folder")
    loop = SRC.index("        for r in rows:\n            address = fill(")
    assert SRC.index("return 1", SRC.index("missing = samples_missing(need, ids)")) < loop


def test_wait_samples_is_an_option_five_minutes_unless_given():
    assert S.args([])["wait_samples"] == 5
    assert S.args(["--wait-samples", "30"])["wait_samples"] == 30
    with pytest.raises(SystemExit):
        S.args(["--wait-samples"])
    with pytest.raises(SystemExit):
        S.args(["--wait", "3"])


# the summary

def test_the_summary_counts_taken_skipped_and_failed():
    line = S.summary(280, 1, 2, 0)
    assert "280 picture(s) taken, 1 skipped, 2 failed" in line
    assert "eax site build" not in line and "site-shots.log" in line


def test_a_clean_run_says_what_comes_next():
    line = S.summary(283, 0, 0, 0)
    assert "283 picture(s) taken, 0 skipped, 0 failed" in line and "eax site build" in line
    assert "before this run" not in line


def test_pictures_from_an_earlier_run_are_counted(tmp_path):
    old, new = tmp_path / "old.png", tmp_path / "new.png"
    old.write_bytes(b"x")
    new.write_bytes(b"x")
    past = time.time() - 3600
    os.utime(old, (past, past))
    since = time.time() - 60
    rows = [{"file": "old.png"}, {"file": "new.png"}, {"file": "gone.png"}]
    assert S.from_earlier(rows, tmp_path, since) == 2
    assert S.from_earlier([{"file": "new.png"}], tmp_path, since) == 0
    assert "2 other picture(s) in the list were taken before this run." in S.summary(1, 0, 0, 2)
    assert "build" not in S.summary(1, 0, 0, 2).split("Then:")[0]


def test_it_fails_unless_every_picture_asked_for_was_taken():
    assert "return 0 if taken == len(rows) else 1" in SRC
    assert "return 0 if taken else 1" not in SRC
    assert "the picture may show it" not in SRC          # it used to keep the picture anyway
    assert SRC.count("the picture is not kept (R16.1)") == 2


def test_still_only_opens_pages():
    """D777, D781: the fix added no click, no typing and no key press."""
    assert SRC.count(".click(") == 3 and SRC.count(".fill(") == 2 and SRC.count(".press(") == 1


# eax site shots

class _Site:
    def __init__(self, monkeypatch, tmp_path, shots_code):
        from eaxcli import site_cli
        self.cli, self.said, self.calls = site_cli, [], []
        monkeypatch.setattr(site_cli, "ROOT", tmp_path)

        def compose(args, no_throw=False, quiet=False):
            self.calls.append((args, no_throw))
            code = shots_code if "eax.testing.site_shots" in args else 0
            if code and not no_throw:
                raise site_cli.Failure("docker compose failed")
            return code
        monkeypatch.setattr(site_cli, "compose", compose)
        monkeypatch.setattr(site_cli, "say", lambda line, *a: self.said.append(line))
        monkeypatch.setattr(site_cli, "_builder", lambda: type("B", (), {"build": staticmethod(lambda write=True: [])})())


def test_site_shots_not_every_picture_ends_with_1_and_no_diagnostics(monkeypatch, tmp_path):
    site = _Site(monkeypatch, tmp_path, 1)
    assert site.cli.main(["shots", "--wait-samples", "10"]) == 1
    shots = [c for c in site.calls if "eax.testing.site_shots" in c[0]]
    assert shots and shots[0][1] is True and shots[0][0][-2:] == ["--wait-samples", "10"]
    assert any("Not every picture was taken" in s for s in site.said)


def test_site_shots_every_picture_ends_with_0(monkeypatch, tmp_path):
    site = _Site(monkeypatch, tmp_path, 0)
    assert site.cli.main(["shots"]) == 0
    assert not any("Not every picture was taken" in s for s in site.said)


def test_site_shots_refuses_an_option_it_does_not_know(monkeypatch, tmp_path):
    site = _Site(monkeypatch, tmp_path, 0)
    with pytest.raises(site.cli.Failure):
        site.cli.main(["shots", "--wait", "3"])


def test_the_help_names_the_new_option():
    text = (REPO / "eaxcli/help.txt").read_text(encoding="utf-8")
    assert "--wait-samples" in text and "$ {eax} site shots --wait-samples 30" in text


# in a real browser, where Chromium is (the test runner)

def _browser():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        pytest.skip("Playwright is not here (it is in the test runner)")
    pw = sync_playwright().start()
    try:
        return pw, pw.chromium.launch()
    except Exception as exc:  # noqa: BLE001
        pw.stop()
        pytest.skip(f"Chromium does not start here: {exc}")


@pytest.mark.parametrize("html,drawn", [
    ("<main><h1>Backups</h1><table><tr><td>Running</td></tr></table></main>", True),
    ("<main><div style='text-transform:uppercase'>loading</div></main>", False),
    ("<main><h1>Call the REST API</h1><iframe srcdoc='<p>Loading ...</p>'></iframe></main>", False),
    ("<body><p>Please wait</p></body>", False),
    ("<main><div class='loading'>Reading the model</div></main>", False),
    ("<main><p>Checking backups is done every night.</p><p>Loading dock</p></main>", True),
])
def test_settle_in_chromium(html, drawn):
    pw, browser = _browser()
    try:
        page = browser.new_page()
        page.set_content(html)
        page.wait_for_timeout(300)
        assert S.settle(page, 1) is drawn
    finally:
        browser.close()
        pw.stop()


# --only as PowerShell passes it (2 Dec 2026: an unquoted a,b arrived as "a b", and the run said "Nothing to take")

def test_only_takes_names_by_commas_or_spaces():
    assert S.args(["--only", "read-the-documentation,see-whats-new"])["only"] == {"read-the-documentation", "see-whats-new"}
    assert S.args(["--only", "read-the-documentation see-whats-new"])["only"] == {"read-the-documentation", "see-whats-new"}
    assert S.args(["--only", " a , b "])["only"] == {"a", "b"}


def test_a_name_that_is_no_page_is_said_not_passed_over():
    rows = [{"page": "back-up-now"}, {"page": "see-whats-new"}]
    assert S.unknown_pages(rows, {"back-up-now", "read-the-documentaton"}) == {"read-the-documentaton"}
    assert S.unknown_pages(rows, {"back-up-now"}) == set() and S.unknown_pages(rows, set()) == set()
    assert "No How do I page called" in SRC and "unknown = unknown_pages(every" in SRC
