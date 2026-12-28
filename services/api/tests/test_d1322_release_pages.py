"""D1322: the GitHub release pages made from the release notes (owner, 28 Dec 2026, 11:08: "the release notes for each
release are not the best please make a script to fix this").
What can be abused: text on a public page; only what is public already, never open security work, never a tag made."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

import github_log as G  # noqa: E402
import release_pages as RP  # noqa: E402

REPO = "o/r"


def E(key, kind, release, done=True, title=None):
    return G.Entry(key, kind, title or f"{key}: something", "", release, done)


def test_links_made_whole_for_a_page_outside_the_repository():
    s = RP.whole_links("see [d](../docs/x.md#a), [n](14.9.0.md), [w](https://x.y/z) and [top](#h)", REPO)
    assert "[d](https://github.com/o/r/blob/main/docs/x.md#a)" in s
    assert "[n](https://github.com/o/r/blob/main/releases/14.9.0.md)" in s
    assert "[w](https://x.y/z)" in s and "[top](#h)" in s


def test_the_page_is_the_notes_then_what_github_logged():
    notes = "# EA Explorer 19.6.0\n\nRelease of 23 December 2026: **trade-offs**.\n"
    entries = [E("D1", "bug", "19.6.0"), E("D2", "feature", "19.6.0"), E("D3", "bug", "19.5.0"),
               E("todo-x", "bug", "next", done=False), E("security-1", "security", "19.6.0", done=False)]
    b = RP.body("19.6.0", notes, entries, {"D1": (563, "CLOSED")}, REPO)
    assert not b.startswith("# ")                                  # the title is the page's own
    assert b.index("trade-offs") < b.index("## Logged for 19.6.0")
    assert "- D1: something (#563)" in b and "- D2: something" in b and "D3" not in b and "todo-x" not in b
    assert "security-1" not in b and "1 bug(s) fixed and 1 feature(s)" in b
    assert "milestone%3A%2219.6.0%22" in b and "blob/main/releases/19.6.0.md" in b


def test_a_long_list_is_cut_with_a_link_to_all():
    entries = [E(f"D{i}", "feature", "1.0.0") for i in range(RP.LIST_MAX + 5)]
    b = RP.body("1.0.0", "x", entries, {}, REPO)
    assert "- and 5 more" in b and len(b) <= RP.BODY_LIMIT


def test_pages_only_for_tags_that_are_there_and_one_latest():
    todo, untagged, copies = RP.plan(["16.0.0-rc.1", "17.0.1", "19.5.0", "19.6.0", "20.0.0"],
                                     {"v16.0.0-rc.1", "v17.0.1", "v19.5.0", "v19.6.0"},
                                     [{"id": 1, "tag": "v17.0.1", "draft": False}, {"id": 2, "tag": "v16.0.0-rc.1", "draft": False}])
    assert untagged == ["20.0.0"] and copies == []
    assert todo == [("16.0.0-rc.1", "edit", 2, True, False), ("17.0.1", "edit", 1, False, False),
                    ("19.5.0", "create", None, False, False), ("19.6.0", "create", None, False, True)]


def test_a_draft_alone_is_published_and_a_draft_copy_is_found():
    # the owner's GitHub, 28 Dec 2026: "Release 18" and "Release 17.0.2" drafts beside their published pages; 16.5.0 a draft only
    existing = [{"id": 10, "tag": "v18.0.0", "name": "EA Explorer 18.0.0", "draft": False},
                {"id": 11, "tag": "v18.0.0", "name": "Release 18", "draft": True},
                {"id": 12, "tag": "v17.0.2", "name": "EA Explorer 17.0.2", "draft": False},
                {"id": 13, "tag": "v17.0.2", "name": "Release 17.0.2", "draft": True},
                {"id": 14, "tag": "v16.5.0", "name": "EA Explorer 16.5.0", "draft": True}]
    todo, _, copies = RP.plan(["16.5.0", "17.0.2", "18.0.0"], {"v16.5.0", "v17.0.2", "v18.0.0"}, existing)
    assert todo == [("16.5.0", "publish", 14, False, False), ("17.0.2", "edit", 12, False, False), ("18.0.0", "edit", 10, False, True)]
    assert sorted(p["id"] for p in copies) == [11, 13]


def _seen():
    seen = []
    return seen, lambda cmd, **k: seen.append(cmd) or type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()


def test_a_page_is_written_by_its_id_and_published_and_never_makes_a_tag(tmp_path):
    seen, run = _seen()
    RP.apply(REPO, "19.5.0", "create", None, False, False, tmp_path / "n.md", run=run)
    RP.apply(REPO, "16.5.0", "publish", 14, False, True, tmp_path / "m.md", run=run)
    made, published = seen
    assert made[:5] == ["gh", "api", "-X", "POST", "repos/o/r/releases"] and "tag_name=v19.5.0" in made
    assert published[:5] == ["gh", "api", "-X", "PATCH", "repos/o/r/releases/14"]
    for c in (made, published):
        assert "name=EA Explorer " + ("19.5.0" if c is made else "16.5.0") in c and "draft=false" in c
    assert f"body=@{tmp_path / 'm.md'}" in published and "make_latest=true" in published and "make_latest=false" in made


def test_only_a_draft_is_ever_deleted_and_by_its_own_id():
    import pytest
    seen, run = _seen()
    RP.delete_copy(REPO, {"id": 11, "tag": "v18.0.0", "name": "Release 18", "draft": True}, run=run)
    assert seen == [["gh", "api", "-X", "DELETE", "repos/o/r/releases/11"]]
    with pytest.raises(RuntimeError):
        RP.delete_copy(REPO, {"id": 10, "tag": "v18.0.0", "name": "EA Explorer 18.0.0", "draft": False}, run=run)


class _R:
    def __init__(self, out=""):
        self.stdout, self.returncode, self.stderr = out, 0, ""


def _fake(calls):
    def run(cmd, **k):
        calls.append(cmd)
        if "ls-remote" in cmd:
            return _R("a\trefs/tags/v19.5.0\nb\trefs/tags/v19.6.0\nb\trefs/tags/v19.6.0^{}\n")
        if cmd[:2] == ["git", "-C"]:
            return _R("https://github.com/o/r.git\n")
        if cmd[:2] == ["gh", "api"] and cmd[2].startswith("repos/o/r/releases?"):
            return _R(json.dumps({"id": 5, "tag": "v19.5.0", "name": "Relase 19.5", "draft": False}) + "\n"
                      + json.dumps({"id": 6, "tag": "v19.5.0", "name": "Release 19.5", "draft": True}) + "\n")
        if cmd[:3] == ["gh", "issue", "list"]:
            return _R("[]")
        return _R()
    return run


def _root(tmp_path):
    (tmp_path / "releases").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "decisions.md").write_text("| D1 | **A fix** | 15 Dec 2026 |\n", encoding="utf-8")
    (tmp_path / "docs" / "todo.md").write_text("", encoding="utf-8")
    for v, d in (("19.5.0", "15 December 2026"), ("19.6.0", "23 December 2026"), ("19.7.0", "30 December 2026")):
        (tmp_path / "releases" / f"{v}.md").write_text(f"# EA Explorer {v}\n\nRelease of {d}: x.\n", encoding="utf-8")
    return tmp_path


def _writes(calls):
    return [c for c in calls if c[:3] == ["gh", "api", "-X"]]


def test_nothing_changes_on_github_without_post(tmp_path):
    calls = []
    RP.main([], run=_fake(calls), say=lambda *a: None, sleep=lambda s: None, root=_root(tmp_path))
    assert not _writes(calls) and (tmp_path / "work" / "release-pages" / "19.6.0.md").is_file()


def test_post_edits_one_makes_one_leaves_the_untagged_and_the_copy_unless_asked(tmp_path):
    calls, said = [], []
    RP.main(["--post"], run=_fake(calls), say=said.append, sleep=lambda s: None, root=_root(tmp_path))
    assert [c[3:5] for c in _writes(calls)] == [["PATCH", "repos/o/r/releases/5"], ["POST", "repos/o/r/releases"]]
    assert any("19.7.0: no tag" in s for s in said) and any('was "Relase 19.5"' in s for s in said)
    assert any('draft "Release 19.5" (v19.5.0): a copy' in s for s in said)
    calls = []
    RP.main(["--post", "--delete-copies"], run=_fake(calls), say=lambda *a: None, sleep=lambda s: None, root=tmp_path)
    assert _writes(calls)[-1] == ["gh", "api", "-X", "DELETE", "repos/o/r/releases/6"]
