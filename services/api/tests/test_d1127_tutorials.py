"""The tutorials (D1127; owner, 8 Dec 2026, 20:11: "Build it on main website with content on tutorial website. This way
when someone downloads the repo everything doesnt come"): the lessons are in the EA-Explorer-Tutorials repository,
tools/tutorials.py makes the website's Tutorials section from it, and a build without it makes the same pages again from
the ones the last build kept (tutorials/pages.json)."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("tutorials", REPO / "tools" / "tutorials.py")
T = importlib.util.module_from_spec(spec)
sys.modules["tutorials"] = T
spec.loader.exec_module(T)
ROLES = {"user", "executive", "project-admin", "model-admin", "system-admin", "developer", "platform-developer",
         "industry-modeller"}
TITLES = {"load-data-from-excel": ("how-do-i", "Load data from Excel")}


def _repo(tmp: Path, lesson: bool = True) -> Path:
    where = tmp / "EA-Explorer-Tutorials"
    (where / "lessons").mkdir(parents=True)
    cat = {"paths": [{"id": "foundation", "letter": "F", "title": "Foundation", "for": "Everyone", "roles": ["user"],
                      "summary": "Start here.", "phase": 2}],
           "tutorials": [
               {"id": "F-01", "path": "foundation", "slug": "f-01-install-lite", "title": "Install Lite", "start": [],
                "answers": [], "produces": "A running Lite", "phase": 2},
               {"id": "F-02", "path": "foundation", "slug": "f-02-import-from-excel", "title": "Import from Excel",
                "start": ["protea-starter.xlsx"], "answers": [], "produces": "The model loaded", "phase": 2}]}
    (where / "catalogue.json").write_text(json.dumps(cat), encoding="utf-8")
    (where / "lessons" / "_finding-your-way.md").write_text("## Finding your way\n\nPress **/** to find anything.\n",
                                                           encoding="utf-8")
    if lesson:
        (where / "lessons" / "f-02-import-from-excel.md").write_text(
            "---\nid: F-02\ntitle: Import from Excel\nsummary: Load the starter model.\n---\n\n## Steps\n\n"
            "1. Open **Import and export**: [[load-data-from-excel]].\n", encoding="utf-8")
        (where / "files" / "F-02").mkdir(parents=True)
        (where / "files" / "F-02" / "protea-starter.xlsx").write_bytes(b"xlsx")
    return where


def _pages(where: Path, monkeypatch, tmp: Path):
    monkeypatch.setenv("EAX_TUTORIALS", str(where))
    return T.pages(REPO, tmp / "site", "17.1.0", TITLES, ROLES)


def test_a_path_lists_every_tutorial_and_links_only_the_written_ones(tmp_path, monkeypatch):
    rows, problems = _pages(_repo(tmp_path), monkeypatch, tmp_path)
    assert problems == []
    by = {r["out"]: r for r in rows}
    assert set(by) == {"tutorials/index.html", "tutorials/foundation.html", "tutorials/f-02-import-from-excel.html"}
    path = by["tutorials/foundation.html"]["extra_html"]
    assert "F-01  Install Lite" in path and 'href="f-01-install-lite.html"' not in path and "Being written" in path
    assert 'href="f-02-import-from-excel.html"' in path
    assert "1 of 2 tutorials ready" in by["tutorials/index.html"]["extra_html"]


def test_a_lesson_downloads_its_files_from_the_tutorials_repository_main_whatever_the_release(tmp_path, monkeypatch):
    """Its files on main, whatever release tags the tutorials repository has (D1172; owner, 13 Dec 2026, 11:55: "Please
    ensure pdf and excel etc files are proper and not dependent on version"; it was the release's tag, D1130)."""
    where = _repo(tmp_path)
    (where / ".git" / "refs" / "tags").mkdir(parents=True)
    (where / ".git" / "refs" / "tags" / "v17.1.0").write_text("0" * 40, encoding="utf-8")
    rows, _ = _pages(where, monkeypatch, tmp_path)
    page = next(r for r in rows if r["out"] == "tutorials/f-02-import-from-excel.html")
    assert f"{T.REPO_URL}/raw/main/files/F-02/protea-starter.xlsx" in page["extra_html"]
    assert "/v17.1.0/" not in page["extra_html"] and f"{T.REPO_URL}/tree/main/files/F-02" in page["extra_html"]
    assert "[Load data from Excel](../how-do-i/load-data-from-excel.html)" in page["body_md"]
    assert page["printable"] and page["section"] == "tutorials/index.html"


def test_a_lesson_with_no_files_links_no_folder(tmp_path, monkeypatch):
    """P-01 on the website pointed to files/P-01, which does not exist (owner, 13 Dec 2026, 11:55: "there is no file. Can
    we fix these links"; D1172): a lesson with no files says so and links no folder."""
    where = _repo(tmp_path)
    (where / "lessons" / "f-01-install-lite.md").write_text(
        "---\nid: F-01\ntitle: Install Lite\nsummary: Get it running.\n---\n\n## Steps\n\n1. Install it.\n", encoding="utf-8")
    rows, _ = _pages(where, monkeypatch, tmp_path)
    page = next(r for r in rows if r["out"] == "tutorials/f-01-install-lite.html")
    assert "None: it starts from what you already have." in page["extra_html"]
    assert "/tree/" not in page["extra_html"] and "files/F-01" not in page["extra_html"]


def test_every_lesson_starts_with_finding_your_way(tmp_path, monkeypatch):
    """Owner, 8 Dec 2026, 20:19: "Put in start things like how to search how to get to a screen if u cant find etc in
    each tutorial generic stuff": lessons/_finding-your-way.md opens every lesson, and is not a lesson itself."""
    rows, problems = _pages(_repo(tmp_path), monkeypatch, tmp_path)
    page = next(r for r in rows if r["out"] == "tutorials/f-02-import-from-excel.html")
    assert page["body_md"].startswith("## Finding your way") and page["body_md"].index("Finding") < page["body_md"].index("## Steps")
    assert problems == []


def test_what_is_wrong_is_named(tmp_path, monkeypatch):
    where = _repo(tmp_path)
    (where / "files" / "F-02" / "protea-starter.xlsx").unlink()
    (where / "lessons" / "z-99-stray.md").write_text("---\nid: Z-99\nsummary: x\n---\n", encoding="utf-8")
    (where / "lessons" / "f-02-import-from-excel.md").write_text(
        "---\nid: F-02\nsummary: s\n---\n\n[[no-such-page]]\n", encoding="utf-8")
    _rows, problems = _pages(where, monkeypatch, tmp_path)
    text = "\n".join(problems)
    assert "files/F-02/protea-starter.xlsx is missing" in text
    assert "lessons/z-99-stray.md is in no path" in text
    assert "[[no-such-page]] names no page" in text


def test_a_build_without_the_repository_makes_the_kept_pages_again(tmp_path, monkeypatch):
    rows, _ = _pages(_repo(tmp_path), monkeypatch, tmp_path)
    site = tmp_path / "site"
    (site / "tutorials").mkdir(parents=True)
    (site / T.SNAPSHOT).write_text(T.snapshot(rows), encoding="utf-8")
    monkeypatch.setenv("EAX_TUTORIALS", str(tmp_path / "nowhere"))
    again, problems = T.pages(tmp_path / "code", site, "17.1.0", TITLES, ROLES)
    assert problems == [] and T.snapshot(again) == T.snapshot(rows)


def test_with_neither_one_page_points_to_the_repository(tmp_path, monkeypatch):
    monkeypatch.setenv("EAX_TUTORIALS", str(tmp_path / "nowhere"))
    rows, _ = T.pages(tmp_path / "code", tmp_path / "site", "17.1.0", TITLES, ROLES)
    assert [r["out"] for r in rows] == ["tutorials/index.html"] and T.REPO_URL in rows[0]["body_md"]


def test_the_main_repository_points_to_the_tutorials():
    web = (REPO / "tools" / "build_website.py").read_text(encoding="utf-8")
    assert '("tutorials/index.html", "Tutorials")' in web
    assert "tutorials/index.html" in (REPO / "docs" / "site" / "index.md").read_text(encoding="utf-8")
    for doc in ("README.md", "CONTRIBUTING.md"):
        assert "github.com/gauravvermaea/EA-Explorer-Tutorials" in (REPO / doc).read_text(encoding="utf-8"), doc
    assert "EA-Explorer/tutorials/index.html" in (REPO / "deploy" / "repo" / "index.html").read_text(encoding="utf-8")


def test_each_written_path_has_a_workbook_starting_with_finding_your_way(tmp_path):
    specs = T.workbook_specs(_repo(tmp_path))
    assert [s["id"] for s in specs] == ["Tutorials-foundation"]
    assert [c["title"] for c in specs[0]["chapters"]] == ["Finding your way", "F-02 Import from Excel"]
    assert specs[0]["chapters"][1]["sources"][0].endswith("lessons/f-02-import-from-excel.md")


def test_the_catalogue_has_15_paths_and_88_tutorials_in_10_phases():
    where = T.folder(REPO)
    if where is None:
        pytest.skip("the EA-Explorer-Tutorials repository is not next to this one")
    cat = T.load(where)
    assert len(cat["paths"]) == 15 and len(cat["tutorials"]) == 90          # with the Industry packs path (D1327), S-09 and S-10 (D1377)
    assert {t["phase"] for t in cat["tutorials"]} == set(range(2, 11)) and set(cat["phases"]) == {str(n) for n in range(1, 11)}
    assert T.check(cat, where, ROLES) == []


def test_eax_site_pdfs_tutorials_prints_the_workbooks_alone(tmp_path, monkeypatch):
    """Owner, 8 Dec 2026, 20:38: "All we want to print is tutortials ... give command for tutorials only":
    eax site pdfs --tutorials runs the workbooks' print and the website, never the guides'."""
    sys.path.insert(0, str(REPO))
    from eaxcli import site_cli
    where = _repo(tmp_path)
    monkeypatch.setenv("EAX_TUTORIALS", str(where))
    ran: list[list[str]] = []
    monkeypatch.setattr(site_cli, "compose", lambda args, **_k: ran.append(args) or 0)
    monkeypatch.setattr(site_cli, "say", lambda *_a, **_k: None)

    class Builder:
        TUT = T

        @staticmethod
        def build(write=True):
            return []
    monkeypatch.setattr(site_cli, "_builder", lambda: Builder)
    assert site_cli.main(["pdfs", "--tutorials"]) == 0
    printed = [a for a in ran if "/repo/tools/build_manuals.py" in a]
    assert len(printed) == 1 and "--tutorials" in printed[0]
    assert not any("/repo/documents" in a for args in ran for a in args)

