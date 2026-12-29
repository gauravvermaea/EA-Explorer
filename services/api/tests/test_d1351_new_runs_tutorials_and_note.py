"""D1351: eax test full --failed --new also runs the tutorials whole and the What's new note.

The owner, 29 Dec 2026, 16:17: "I want to test the failed tests and the new ones u have built around tutotrials and
stuff". --new found only the API scenarios and journeys this code has and the last run never had: the tutorials (their
lessons come from the tutorials' own site) and the note's check (D1348, a page check of its own) were left out."""

from __future__ import annotations

import contextlib
from pathlib import Path

from eax.testing import repeat, run, store, ui_pages

HERE = Path(run.__file__).parent


def test_new_adds_the_tutorials_whole_and_the_note():
    p = {"keys": {("api", "x")}, "suites": ["api"], "journeys": set()}
    got = repeat.add_always(p, ui_pages.NOTE_CHECK)
    assert ("ui", ui_pages.NOTE_CHECK) in got["keys"] and ui_pages.NOTE_CHECK in got["journeys"]
    assert {"api", "tutorials", "ui"} <= set(got["suites"]) and got["whole"] == {"tutorials"}
    assert ui_pages.NOTE_CHECK == "page: the What's new note after an update"


class Fake:
    def __init__(self):
        self.only, self.ids, self.whole, self.left_out, self.dog = {("ui", "journey: a")}, {}, {"tutorials"}, 0, None
        self.engine = self

    def stop_asked(self):
        return None

    @contextlib.contextmanager
    def begin(self):
        yield None


def test_a_suite_run_whole_has_every_result_recorded(monkeypatch):
    kept = []
    monkeypatch.setattr(store, "add_result", lambda conn, rid, suite, name, *a: kept.append((suite, name)))
    f = Fake()
    f.id = 1
    tut = run.Run.recorder(f, "tutorials")
    tut("tutorial: 01 the first lesson", "passed")
    ui = run.Run.recorder(f, "ui")
    ui("journey: b", "passed")                                   # not asked for: left out as before
    assert kept == [("tutorials", "tutorial: 01 the first lesson")] and f.left_out == 1
    assert tut.wants("tutorial: 02 anything") and not ui.wants("journey: b")


def test_the_note_runs_in_a_repeat_only_when_asked_for():
    src = (HERE / "ui_journeys.py").read_text(encoding="utf-8")
    assert "if (not repeat or ui_pages.NOTE_CHECK in (names or set())) and howdoi != \"only\":" in src
    rsrc = (HERE / "run.py").read_text(encoding="utf-8")
    assert "repeat.add_always(p, _pages.NOTE_CHECK)" in rsrc and 'r.whole = p["keys"], ids, set(p.get("whole") or ())' in rsrc
    assert '"tutorials" in p["suites"] and not role' in rsrc              # the repeat runs them when asked
