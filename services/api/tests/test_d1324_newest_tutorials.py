"""D1324: the newest tutorials first on the website's Tutorials page (owner, 28 Dec 2026, 11:35: "Tutorial is still at
capstone? Where are the latest tutorials? The count is 84 ... I would like to see latest tutorials"). A tutorial's
"added" date in catalogue.json (EA-Explorer-Tutorials) puts it in a "Newest tutorials" block above the paths, newest
first, eight at most; only a written lesson is named. What can be abused: nothing; text from the catalogue, escaped."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("tutorials_d1324", REPO / "tools" / "tutorials.py")
T = importlib.util.module_from_spec(spec)
sys.modules["tutorials_d1324"] = T
spec.loader.exec_module(T)


def _folder(tmp_path, tutorials):
    (tmp_path / "lessons").mkdir()
    cat = {"about": "", "phases": {}, "paths": [{"id": "model-admin", "letter": "M", "title": "Model administrator",
                                                 "for": "Model admins", "roles": [], "summary": "s", "phase": 8}],
           "tutorials": tutorials}
    (tmp_path / "catalogue.json").write_text(json.dumps(cat), encoding="utf-8")
    for t in tutorials:
        if t.get("written", True):
            (tmp_path / "lessons" / f"{t['slug']}.md").write_text(
                f"---\nid: {t['id']}\ntitle: {t['title']}\nsummary: About {t['title']} <b>\n---\nText.\n", encoding="utf-8")
    return tmp_path


def _t(n, added=None, written=True):
    t = {"id": f"M-0{n}", "path": "model-admin", "slug": f"m-0{n}-lesson-{n}", "title": f"Lesson {n}", "start": [],
         "answers": [], "produces": "p", "phase": 8, "written": written}
    if added:
        t["added"] = added
    return t


def _index(where):
    pages, problems = T.made_pages(where, "19.6.0", {}, set())
    return next(p for p in pages if p["out"] == T.INDEX), problems


def test_the_newest_come_first_above_the_paths(tmp_path):
    where = _folder(tmp_path, [_t(1), _t(7, "2026-12-27"), _t(8, "2026-12-27"), _t(6, "2026-12-20")])
    page, problems = _index(where)
    html = page["extra_html"]
    assert not [p for p in problems if "added" in p]
    assert html.index("Newest tutorials") < html.index("The paths")
    assert html.index("M-08  Lesson 8") < html.index("M-07  Lesson 7") < html.index("M-06  Lesson 6")
    assert "New on 27 Dec 2026, in Model administrator." in html and 'href="m-08-lesson-8.html"' in html
    assert "M-01  Lesson 1" not in html.split("The paths")[0]                 # no date: not among the newest
    assert "&lt;b&gt;" in html                                               # the summary escaped


def test_an_unwritten_lesson_is_not_named_and_eight_at_most(tmp_path):
    ts = [_t(n, f"2026-12-{10 + n:02d}") for n in range(1, 10)] + [_t(0, "2026-12-31", written=False)]
    for t in ts:
        t["id"], t["slug"] = f"M-{int(t['slug'][2:4]):02d}", t["slug"]
    page, _ = _index(_folder(tmp_path, ts))
    newest = page["extra_html"].split("The paths")[0]
    assert newest.count("<li>") == T.NEWEST and "Lesson 0" not in newest and "Lesson 1<" not in newest


def test_no_dates_no_block(tmp_path):
    page, _ = _index(_folder(tmp_path, [_t(1), _t(2)]))
    assert "Newest tutorials" not in page["extra_html"] and "The paths" in page["extra_html"]


def test_a_bad_date_is_a_problem(tmp_path):
    _, problems = _index(_folder(tmp_path, [_t(1, "27 Dec 2026")]))
    assert any("added date is YYYY-MM-DD" in p for p in problems)


def test_the_catalogue_dates_m07_and_m08_when_it_is_here():
    cat = REPO.parent / "EA-Explorer-Tutorials" / "catalogue.json"
    if not cat.is_file():
        return                                                  # the tutorials repository is not cloned next to this one
    got = {t["id"]: t.get("added") for t in json.loads(cat.read_text(encoding="utf-8"))["tutorials"]}
    assert got.get("M-07") == got.get("M-08") == "2026-12-27"
