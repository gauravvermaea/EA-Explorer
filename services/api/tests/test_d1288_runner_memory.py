"""D1288: the test runner keeps less (owner, 26 Dec 2026, 21:31: "is there anything we can do to reduce the test tunner?";
21:32: "I never want test runner to stop"; "do 1 and 2 now"). (1) The tutorials and the demos start their browser
afresh when the runner holds more than EAX_TEST_BROWSER_MB (D1278), as the journeys and the reports do; the story is one
film in one context, so it is not. (2) The reports suite kept every chart's rows of every dashboard to the end (the
runner held 5.8 GB until it ended, 2 hours later); it keeps only the models and names they show. No memory cap: the
runner is never stopped for its memory. What can be abused here: nothing, a test's browser and what it keeps."""

from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "eax" / "testing"


def _src(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8")


def test_the_tutorials_and_the_demos_give_chromiums_memory_back():
    tut = _src("tutorials_film.py")
    assert "browser_memory.high()" in tut and "self.ctx is None" in tut
    dem = _src("demos_check.py")
    assert "if n > 1 and browser_memory.high():" in dem and "ctx, page, caster = fresh()" in dem


def test_the_reports_keep_only_what_they_check():
    src = _src("reports_check.py")
    assert "viewer_rows" not in src
    assert "seen_models |= models_in(rows)" in src and "found |= names_in(rows)" in src and "s.answers = []" in src


def test_never_a_memory_cap_on_the_runner():
    root = Path(__file__).resolve().parents[3]
    ops = (root / "services" / "ops" / "testruns.py").read_text(encoding="utf-8")
    assert '"--memory"' not in ops and "--memory=" not in ops
