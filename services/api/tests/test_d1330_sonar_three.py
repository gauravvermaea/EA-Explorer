"""D1330 Fix: the three issues SonarQube found in the full test of 28 Dec 2026 (14:51), which stopped it, and the four
tests the dev check of the next run (16:56) did not pass.

  tools/release_pages.py:162  python:S3516  main always returned 0: a stop on GitHub now returns 1 from main itself
  tools/github_log.py:163     python:S8786  the "(owner ...)" tail of a title: read without a backtracking pattern
  tools/github_log.py:211     python:S8786  a todo.md item: read without a backtracking pattern

The new readers are checked against the patterns they replace, on every line of docs/decisions.md and docs/todo.md and
on the edge cases (a bracket cut off, two owners, colons after it).

  a test run's page on the website had no search index, no YouTube link and a Print button the front door's
  Content-Security-Policy refuses (an onclick): now the site's footer, its scripts, and a button site.js answers
  two test faults on Windows: a test bench file read from a Windows checkout turned to CR CR LF (test_d1298); the large
  files' test without git walked logs/ (ignored by git), where a full test's backups keep release-pack images
  (test_documentation)
  a guide changed since printed (10-industry-expert, by the HR pack's rows): the owner prints it (eax site pdfs)

What can be abused: a long line made to backtrack
(the patterns are gone); a run that stopped half way reported as done (main returns 1)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools"))

import github_log as G  # noqa: E402
import release_pages as RP  # noqa: E402

OLD_TITLE = re.compile(r"\s*\((owner|the owner)[^)]*\)?\s*:?\s*$")
OLD_TODO = re.compile(r"^\s*- \[([ xX])\]\s+(.+)$")
EDGES = ["A thing (owner, 28 Dec 2026: \"x\")", "A thing (owner, 28 Dec", "A (the owner, 3 Nov): ", "No owner here (D12)",
         "X (owner, a) (owner, b)", "X (owner, a) tail", "X (owner b ::", "X (owner b) :", "X (owner b) ::", "(owner only)",
         "X(owner)", "X (owners list)", "X (the owner", ""]


@pytest.mark.parametrize("text", EDGES)
def test_the_owner_tail_goes_as_the_old_pattern_took_it(text):
    assert G._drop_owner_tail(text) == OLD_TITLE.sub("", text)


def test_every_decision_title_is_read_as_before():
    for line in (REPO / "docs" / "decisions.md").read_text(encoding="utf-8").splitlines():
        assert G._drop_owner_tail(line[:400]) == OLD_TITLE.sub("", line[:400]), line[:80]


@pytest.mark.parametrize("line", ["- [ ] a", "- [x] done", "  - [X]\tb", "- [ ]  ", "- [ ]", "- [y] c", "-  [ ] d", "- [ ]x", "text"])
def test_a_todo_line_is_read_as_before(line):
    m = OLD_TODO.match(line)
    assert G._todo_line(line) == ((m.group(1) != " ", m.group(2).strip()) if m else None)


def test_every_todo_line_is_read_as_before():
    for line in (REPO / "docs" / "todo.md").read_text(encoding="utf-8").splitlines():
        m = OLD_TODO.match(line)
        assert G._todo_line(line) == ((m.group(1) != " ", m.group(2).strip()) if m else None), line[:80]


def test_release_pages_returns_1_when_github_stops(tmp_path, monkeypatch):
    (tmp_path / "releases").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "decisions.md").write_text("", encoding="utf-8")
    (tmp_path / "docs" / "todo.md").write_text("", encoding="utf-8")
    (tmp_path / "releases" / "19.6.0.md").write_text("# EA Explorer 19.6.0\n\nRelease of 23 December 2026: x.\n", encoding="utf-8")
    monkeypatch.setattr(RP, "versions", lambda root: ["19.6.0"])
    monkeypatch.setattr(RP, "pages", lambda repo, run: [])
    monkeypatch.setattr(RP, "tags", lambda run, root: {"v19.6.0"})
    monkeypatch.setattr(RP.G, "posted", lambda repo, run: {})
    monkeypatch.setattr(RP, "apply", lambda *a: (_ for _ in ()).throw(RuntimeError("GitHub did not answer.")))
    said = []
    assert RP.main(["--post", "--repo", "o/r"], run=None, say=said.append, sleep=lambda s: None, root=tmp_path) == 1
    assert any(s.startswith("Stopped: GitHub did not answer.") for s in said)
    assert RP.main(["--repo", "o/r"], run=None, say=said.append, sleep=lambda s: None, root=tmp_path) == 0


def test_a_test_runs_page_is_a_page_of_the_site():
    sys.path.insert(0, str(REPO))
    sys.path.insert(0, str(REPO / "tools"))
    import build_website as W
    run = {"run": "20261228T061216Z", "version": "19.6.0", "build": {"number": 431, "commit": "abc1234"},
           "tests": {"total": ["Total", 10, 9, 1, 0]}, "pass_rate": 90.0, "verdict": "not passed"}
    page = W.run_html(run, set())
    assert "../../assets/search-index.js" in page and "../../assets/site.js" in page and W.YOUTUBE in page
    assert "onclick" not in page and '<button type="button" class="print">' in page
    assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", page)                   # no script in the page itself
