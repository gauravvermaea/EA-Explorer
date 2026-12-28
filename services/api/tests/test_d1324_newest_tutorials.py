"""D1324: when each tutorial was last updated, under its card on the website (owner, 28 Dec 2026, 11:35: "Where are the
latest tutorials? ... I would like to see latest tutorials"; 11:43: "I dont like this newest tutorial on top, disturbs
flow for people, can we have a date under each card showing when it was last updated"). The date is the newest commit
of a tutorial's lesson or files in EA-Explorer-Tutorials (the catalogue's "added" date without git); a path's card shows
its most recently updated tutorial's date. No block above the paths. What can be abused: nothing; dates from git, and
git run with arguments only, never a shell."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("tutorials_d1324", REPO / "tools" / "tutorials.py")
T = importlib.util.module_from_spec(spec)
sys.modules["tutorials_d1324"] = T
spec.loader.exec_module(T)


def _t(n, added=None):
    t = {"id": f"M-0{n}", "path": "model-admin", "slug": f"m-0{n}-lesson-{n}", "title": f"Lesson {n}", "start": [],
         "answers": [], "produces": "p", "phase": 8}
    if added:
        t["added"] = added
    return t


def _folder(tmp_path, tutorials, written=None):
    (tmp_path / "lessons").mkdir()
    cat = {"about": "", "phases": {}, "paths": [{"id": "model-admin", "letter": "M", "title": "Model administrator",
                                                 "for": "Model admins", "roles": [], "summary": "s", "phase": 8}],
           "tutorials": tutorials}
    (tmp_path / "catalogue.json").write_text(json.dumps(cat), encoding="utf-8")
    for t in tutorials:
        if written is None or t["id"] in written:
            (tmp_path / "lessons" / f"{t['slug']}.md").write_text(
                f"---\nid: {t['id']}\ntitle: {t['title']}\nsummary: About {t['title']}\n---\nText.\n", encoding="utf-8")
    return tmp_path, cat


def _git_log(text):
    return lambda cmd, **k: type("R", (), {"returncode": 0, "stdout": text, "stderr": ""})()


def test_the_last_change_of_its_lesson_or_files_newest_first():
    cat = {"tutorials": [_t(6), _t(7), _t(8, "2026-12-01")]}
    log = ("@2026-12-28\nfiles/M-07/m-07-claims-channels.xlsx\n\n@2026-12-27\nlessons/m-07-lesson-7.md\n"
           "lessons/m-08-lesson-8.md\n\n@2026-12-02\nlessons/m-06-lesson-6.md\ncatalogue.json\n")
    got = T.updated(Path("."), cat, run=_git_log(log))
    assert got == {"M-06": "2026-12-02", "M-07": "2026-12-28", "M-08": "2026-12-27"}    # git before the catalogue's date


def test_without_git_the_catalogue_date_or_none():
    cat = {"tutorials": [_t(1), _t(2, "2026-12-27")]}
    assert T.updated(Path("."), cat, run=lambda *a, **k: (_ for _ in ()).throw(OSError())) == {"M-02": "2026-12-27"}
    bad = type("R", (), {"returncode": 128, "stdout": "", "stderr": "not a git repository"})()
    assert T.updated(Path("."), cat, run=lambda *a, **k: bad) == {"M-02": "2026-12-27"}


def test_a_real_repository(tmp_path):
    where, cat = _folder(tmp_path, [_t(1), _t(2)])
    env = {"GIT_AUTHOR_DATE": "2026-12-20T10:00:00", "GIT_COMMITTER_DATE": "2026-12-20T10:00:00",
           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "PATH": "/usr/bin:/bin"}
    try:
        for cmd in (["init", "-q"], ["add", "."], ["commit", "-qm", "a"]):
            subprocess.run(["git", "-C", str(where), *cmd], check=True, env=env, capture_output=True)
        (where / "lessons" / "m-02-lesson-2.md").write_text("---\nid: M-02\ntitle: Lesson 2\nsummary: s\n---\nNew.\n")
        env.update(GIT_AUTHOR_DATE="2026-12-27T10:00:00", GIT_COMMITTER_DATE="2026-12-27T10:00:00")
        subprocess.run(["git", "-C", str(where), "commit", "-qam", "b"], check=True, env=env, capture_output=True)
    except (OSError, subprocess.CalledProcessError):
        return                                                         # no git here: the other tests cover it
    assert T.updated(where, cat) == {"M-01": "2026-12-20", "M-02": "2026-12-27"}


def test_each_card_shows_its_date_and_a_path_its_newest(tmp_path, monkeypatch):
    where, cat = _folder(tmp_path, [_t(1), _t(7), _t(8)], written={"M-01", "M-07"})
    monkeypatch.setattr(T, "updated", lambda w, c: {"M-01": "2026-12-02", "M-07": "2026-12-27", "M-08": "2026-12-28"})
    pages, _ = T.made_pages(where, "19.6.0", {}, set())
    index = next(p for p in pages if p["out"] == T.INDEX)["extra_html"]
    assert "Last updated 27 Dec 2026" in index and "28 Dec" not in index           # M-08 is not written: not counted
    assert "Newest tutorials" not in index and index.startswith('<ul class="cards">')
    path = next(p for p in pages if p["out"] == "tutorials/model-admin.html")["extra_html"]
    assert path.index("Updated 2 Dec 2026") < path.index("Updated 27 Dec 2026")    # in the path's order, each its own
    assert path.count('class="updated"') == 2                                       # not on the one being written


def test_no_date_no_line(tmp_path, monkeypatch):
    where, _ = _folder(tmp_path, [_t(1)])
    monkeypatch.setattr(T, "updated", lambda w, c: {})
    pages, _ = T.made_pages(where, "19.6.0", {}, set())
    assert 'class="updated"' not in "".join(p["extra_html"] for p in pages)


def test_a_bad_added_date_is_a_problem(tmp_path):
    where, _ = _folder(tmp_path, [_t(1, "27 Dec 2026")])
    _, problems = T.made_pages(where, "19.6.0", {}, set())
    assert any("added date is YYYY-MM-DD" in p for p in problems)


def test_the_style_shows_it_quietly_under_the_card():
    css = (REPO / "docs" / "site" / "assets" / "site.css").read_text(encoding="utf-8")
    assert ".cards .updated, .tutorial-list .updated { display: block;" in css
