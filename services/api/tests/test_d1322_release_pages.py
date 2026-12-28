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
    todo, untagged = RP.plan(["16.0.0-rc.1", "17.0.1", "19.5.0", "19.6.0", "20.0.0"],
                             {"v16.0.0-rc.1", "v17.0.1", "v19.5.0", "v19.6.0"}, {"v17.0.1": {}, "v16.0.0-rc.1": {}})
    assert untagged == ["20.0.0"]
    assert todo == [("16.0.0-rc.1", "edit", True, False), ("17.0.1", "edit", False, False),
                    ("19.5.0", "create", False, False), ("19.6.0", "create", False, True)]


def test_a_page_for_a_tag_never_a_new_tag(tmp_path):
    seen = []
    RP.apply(REPO, "19.5.0", "create", False, False, tmp_path / "n.md",
             run=lambda cmd, **k: seen.append(cmd) or type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})())
    c = seen[0]
    assert c[:4] == ["gh", "release", "create", "v19.5.0"] and "--verify-tag" in c and "--latest=false" in c
    assert "--title" in c and c[c.index("--title") + 1] == "EA Explorer 19.5.0" and "--prerelease" not in c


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
        if cmd[:3] == ["gh", "release", "list"]:
            return _R(json.dumps([{"tagName": "v19.5.0", "name": "Relase 19.5"}]))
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


def test_nothing_changes_on_github_without_post(tmp_path):
    calls = []
    RP.main([], run=_fake(calls), say=lambda *a: None, sleep=lambda s: None, root=_root(tmp_path))
    assert not [c for c in calls if c[:3] in (["gh", "release", "edit"], ["gh", "release", "create"])]
    assert (tmp_path / "work" / "release-pages" / "19.6.0.md").is_file()


def test_post_edits_one_makes_one_leaves_the_untagged_and_latest_last(tmp_path):
    calls, said = [], []
    RP.main(["--post"], run=_fake(calls), say=said.append, sleep=lambda s: None, root=_root(tmp_path))
    done = [c[:4] for c in calls if c[:3] in (["gh", "release", "edit"], ["gh", "release", "create"])]
    assert done == [["gh", "release", "edit", "v19.5.0"], ["gh", "release", "create", "v19.6.0"]]
    assert any("19.7.0: no tag" in s for s in said) and any('was "Relase 19.5"' in s for s in said)
