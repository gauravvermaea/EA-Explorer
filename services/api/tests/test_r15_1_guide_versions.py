"""R15.1 (D830): every guide has its own version number, and only the newest is kept (owner, 21 Nov 2026, 14:41: "As each
and every guide changes please put version number on it and remove old ones"). Each printed guide pushed on its own
(D1064). tools/guide_versions.py, tools/build_manuals.py, tools/build_website.py, eaxcli/site_cli.py."""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


V = _load("guide_versions", REPO / "tools/guide_versions.py")
M = _load("build_manuals", REPO / "tools/build_manuals.py")
W = sys.modules["build_website"]


# ---------------------------------------------------------------- the version goes up only when the content changed

def test_a_new_guide_starts_at_version_1_with_every_chapter():
    e, changed = V.next_entry(None, "fp1", {"A": "a1", "B": "b1"}, "14.10.1", date="2 Dec 2026")
    assert changed and e["version"] == 1 and e["date"] == "2 Dec 2026" and e["for"] == "14.10.1"
    assert e["changed"] == ["A", "B"] and e["fingerprint"] == "fp1"


def test_an_unchanged_guide_keeps_its_version_and_date():
    old = {"version": 3, "date": "21 Nov 2026", "for": "8.0.0", "fingerprint": "fp", "chapters": {"A": "a"}, "changed": ["A"]}
    e, changed = V.next_entry(old, "fp", {"A": "a"}, "14.10.1", date="2 Dec 2026")
    assert not changed and e == old


def test_a_changed_guide_goes_up_one_and_names_the_chapters_that_changed():
    old = {"version": 3, "date": "21 Nov 2026", "for": "8.0.0", "fingerprint": "fp", "chapters": {"A": "a", "B": "b"}}
    e, changed = V.next_entry(old, "fp2", {"A": "a", "B": "b2", "C": "c"}, "14.10.1", date="2 Dec 2026")
    assert changed and e["version"] == 4 and e["date"] == "2 Dec 2026" and e["for"] == "14.10.1"
    assert e["changed"] == ["B", "C"]


def test_a_website_guide_page_has_its_own_version():
    e, changed = V.page_entry(None, "words", "14.10.1", date="2 Dec 2026")
    assert changed and e["version"] == 1
    same, again = V.page_entry(e, "words", "15.0.0", date="9 Dec 2026")
    assert not again and same == e
    up, changed = V.page_entry(e, "words, changed", "15.0.0", date="9 Dec 2026")
    assert changed and up["version"] == 2 and up["for"] == "15.0.0"


def test_the_fingerprint_follows_the_words_and_the_pictures(tmp_path):
    pic = tmp_path / "a.png"
    pic.write_bytes(b"one")
    g = type("G", (), {})()
    g.spec = {"title": "T", "audience": "A", "purpose": "P"}
    g.chapters = [{"title": "Ch", "sections": [{"title": "S", "summary": "", "kind": "howdoi", "md": "x", "shots": [pic]}]}]
    first, chapters = V.guide_fingerprints(g)
    assert list(chapters) == ["Ch"]
    assert V.guide_fingerprints(g)[0] == first                    # the same content, the same fingerprint
    pic.write_bytes(b"two")
    assert V.guide_fingerprints(g)[0] != first                    # a picture taken again is a change
    pic.write_bytes(b"one")
    g.chapters[0]["sections"][0]["md"] = "y"
    assert V.guide_fingerprints(g)[0] != first                    # so are its words


def test_what_a_guide_says_of_its_version():
    e = {"version": 3, "date": "21 Nov 2026", "for": "8.0.0"}
    assert V.stamp(e) == "Version 3, 21 Nov 2026, for EA Explorer 8.0.0"
    assert V.file_name("09-architects", 3) == "EA-Explorer-09-architects-v3.pdf"


# ---------------------------------------------------------------- only the newest is kept

def test_printing_a_guide_removes_its_older_files(tmp_path):
    for n in ("EA-Explorer-09-architects.pdf", "EA-Explorer-09-architects-v1.pdf", "EA-Explorer-09-architects-v2.pdf",
              "EA-Explorer-08-project-admin.pdf", "EA-Explorer-09-architects-extra.pdf"):
        (tmp_path / n).write_bytes(b"x")
    gone = V.remove_older(tmp_path, "09-architects", "EA-Explorer-09-architects-v2.pdf")
    assert sorted(gone) == ["EA-Explorer-09-architects-v1.pdf", "EA-Explorer-09-architects.pdf"]
    left = sorted(p.name for p in tmp_path.iterdir())
    assert left == ["EA-Explorer-08-project-admin.pdf", "EA-Explorer-09-architects-extra.pdf",
                    "EA-Explorer-09-architects-v2.pdf"]          # another guide, and another name, left alone


def test_two_files_of_one_guide_are_found(tmp_path):
    (tmp_path / "EA-Explorer-02-architecture-and-platform-developer-v1.pdf").write_bytes(b"x")
    (tmp_path / "EA-Explorer-02-architecture-and-platform-developer-v2.pdf").write_bytes(b"x")
    (tmp_path / "EA-Explorer-01-overview.pdf").write_bytes(b"x")
    assert V.two_versions(tmp_path) == {"02-architecture-and-platform-developer": [
        "EA-Explorer-02-architecture-and-platform-developer-v1.pdf",
        "EA-Explorer-02-architecture-and-platform-developer-v2.pdf"]}


def test_the_current_file_is_the_recorded_version_else_the_one_from_before(tmp_path):
    data = {"guides": {"09-architects": {"version": 2}}, "site-guides": {}}
    assert V.current_file("09-architects", data, tmp_path) == ""
    (tmp_path / "EA-Explorer-09-architects.pdf").write_bytes(b"x")
    assert V.current_file("09-architects", data, tmp_path) == "EA-Explorer-09-architects.pdf"
    (tmp_path / "EA-Explorer-09-architects-v2.pdf").write_bytes(b"x")
    assert V.current_file("09-architects", data, tmp_path) == "EA-Explorer-09-architects-v2.pdf"


def test_versions_are_kept_sorted_and_read_back(tmp_path):
    p = tmp_path / "versions.json"
    assert V.load(p) == {"guides": {}, "site-guides": {}}
    V.save({"guides": {"b": {"version": 1}, "a": {"version": 2}}, "site-guides": {}}, p)
    assert list(json.loads(p.read_text(encoding="utf-8"))["guides"]) == ["a", "b"]
    assert V.load(p)["guides"]["a"]["version"] == 2 and p.read_text(encoding="utf-8").endswith("\n")


# ---------------------------------------------------------------- the repository as it is

def test_no_guide_is_in_documents_twice():
    assert V.two_versions(REPO / "documents") == {}


def test_no_guide_changed_without_its_version():
    """A guide printed with a version, whose content has changed since, must be printed again (eax site pdfs): its
    version goes up then. A guide not printed with a version yet is left to its first printing."""
    data, names = V.load(), M.titles()
    stale = []
    for spec in M.specs_listed():
        e = data["guides"].get(spec["id"])
        if not e:
            continue
        fp, _chapters = V.guide_fingerprints(M.Guide(spec, names))
        if fp != e["fingerprint"]:
            stale.append(f"{spec['id']} (version {e['version']})")
        assert (REPO / "documents" / V.file_name(spec["id"], e["version"])).is_file(), spec["id"]
    assert not stale, "changed since printed, run eax site pdfs: " + ", ".join(stale)


def test_no_website_guide_changed_without_its_version():
    data = V.load()["site-guides"]
    stale = [stem for stem, e in data.items() if (REPO / "docs/site/guides" / f"{stem}.md").is_file()
             and V.digest((REPO / "docs/site/guides" / f"{stem}.md").read_text(encoding="utf-8")) != e["fingerprint"]]
    assert not stale, "changed since the website was built, run eax site build: " + ", ".join(stale)


# ---------------------------------------------------------------- what the guide and the site say

def test_the_cover_footer_and_about_say_the_version():
    spec = next(x for x in M.specs_listed() if x["id"] == "14-emergency")
    g = M.Guide(spec, M.titles(), {"version": 3, "date": "21 Nov 2026", "for": "8.0.0", "changed": [g_ch["title"] for g_ch in spec["chapters"][:1]]})
    assert "Version 3, 21 Nov 2026, for EA Explorer 8.0.0" in g.cover_html()
    body = g.body_html(None)
    assert "Version 3, 21 Nov 2026, for EA Explorer 8.0.0" in body and "Changed in this version: " in body
    assert "Version 3, 21 Nov 2026, for EA Explorer 8.0.0" in M.footer(spec["title"], g.entry)
    first = M.Guide(spec, M.titles(), {"version": 1, "date": "2 Dec 2026", "for": "14.10.1", "changed": []})
    assert "The first version of this guide." in first.body_html(None)


def test_the_readme_lists_each_guide_with_its_version(tmp_path):
    specs = M.specs_listed()[:2]
    gid = specs[0]["id"]
    (tmp_path / V.file_name(gid, 2)).write_bytes(b"x")
    data = {"guides": {gid: {"version": 2, "date": "2 Dec 2026"}}, "site-guides": {}}
    text = M.readme(specs, data, tmp_path)
    assert f"]({V.file_name(gid, 2)}) | 2 | 2 Dec 2026 |" in text
    assert "(not printed yet)" in text                              # the second has no file in that folder
    assert "| No. | Guide | Version | Date | For |" in text


def test_the_site_lists_each_guides_version_and_keeps_only_the_newest_copy():
    src = (REPO / "tools/build_website.py").read_text(encoding="utf-8")
    assert "OUT = SITE " in src and "shutil.rmtree(SITE)" in src     # one copy, made afresh (D1113; only the newest since R15.1)
    assert all("version" in g and "date" in g for g in W.printed_guides())
    assert 'class="edition quiet small"' in src


# ---------------------------------------------------------------- one guide pushed at a time (D1064)

def test_each_printed_guide_is_pushed_on_its_own():
    printed = [{"id": "09-architects", "title": "Architects' guide", "version": 3},
               {"id": "14-emergency", "title": "Emergency guide", "version": 1}]
    cmds = V.git_commands(printed, "14.10.1")
    assert cmds.count("git push origin main") == 3                  # each guide, then the rest
    assert cmds[0] == ('git add -A -- "documents/EA-Explorer-09-architects*.pdf" '
                       '"services/web/public/site/manuals/EA-Explorer-09-architects*.pdf"')
    assert "version 3" in cmds[1] and "14-emergency" in cmds[3]
    assert cmds[-3] == "git add -A"
    assert V.git_commands([], "14.10.1") == []


def test_eax_site_pdfs_ends_with_the_commands(tmp_path, monkeypatch):
    sys.path.insert(0, str(REPO))
    from eaxcli import site_cli
    (tmp_path / "tools").mkdir()
    shutil.copy(REPO / "tools/guide_versions.py", tmp_path / "tools/guide_versions.py")
    monkeypatch.setattr(site_cli, "ROOT", tmp_path)
    assert "nothing to push" in site_cli.push_commands("14.10.1")[0]
    (tmp_path / "work/manuals").mkdir(parents=True)
    (tmp_path / "work/manuals/printed.json").write_text(json.dumps([{"id": "09-architects", "title": "A", "version": 2}]),
                                                         encoding="utf-8")
    lines = site_cli.push_commands("14.10.1")
    assert lines[0].startswith("1 guide(s) printed. Look at each") and any("version 2" in x for x in lines)


def test_eax_site_pdfs_takes_all_and_refuses_what_it_does_not_know(monkeypatch):
    sys.path.insert(0, str(REPO))
    from eaxcli import site_cli
    with pytest.raises(site_cli.Failure):
        site_cli.main(["pdfs", "--every"])
