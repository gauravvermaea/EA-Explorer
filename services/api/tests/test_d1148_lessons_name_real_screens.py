"""D1148 (17.2.0): every screen a tutorial's lesson sends the reader to (a bold menu path, **Content > Changes**) is
named in the screens' own code, each part of it, so a renamed menu or tab is caught before a reader is lost. The
lessons are in EA-Explorer-Tutorials, cloned next to this repository (tools/tutorials.py); where it is not there (the
test runner, a fresh clone) the check on the lessons themselves is skipped and the pure parts still run."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools"))
import tutorials as T  # noqa: E402

WHERE = T.folder(REPO)


def test_a_lesson_s_menu_paths_are_read_once_in_order():
    md = ("1. Open **Model Admin > Wizards** and choose **New model**.\n"
          "2. Then **Content > Changes**, press **Commit**; again **Model Admin > Wizards**.\n"
          "3. A file **protea.xlsx** and a broken **bold\n> across lines**.")
    assert T.screen_paths(md) == ["Model Admin > Wizards", "Content > Changes"]
    assert T.screen_paths("no bold at all") == [] and T.screen_paths("**unclosed > path") == []


def test_a_name_counts_only_as_a_label_of_its_own():
    code = 'const NAV = [{ label: "Content", items: ["Changes"] }]; <button>Commit</button>'
    assert T.named_in("Content", code) and T.named_in("Changes", code) and T.named_in("Commit", code)
    assert not T.named_in("Change", code) and not T.named_in("Cont", code)


def test_a_renamed_screen_is_caught(tmp_path):
    (tmp_path / "lessons").mkdir()
    (tmp_path / "lessons" / "x-01-a.md").write_text("Open **Content > Changes**, then **Users > Add user**.\n"
                                                     "Open **Content > History**.\n", encoding="utf-8")
    web = tmp_path / "web"
    web.mkdir()
    (web / "Nav.jsx").write_text('["Content", "Changes"]', encoding="utf-8")
    assert T.screen_problems(tmp_path, web) == ["tutorials: lessons/x-01-a.md: **Content > History**: no screen names History"]


@pytest.mark.skipif(WHERE is None, reason="EA-Explorer-Tutorials is not next to this repository")
def test_every_lesson_names_screens_as_they_are_called():
    assert T.screen_problems(WHERE, REPO / "services" / "web" / "src") == []
