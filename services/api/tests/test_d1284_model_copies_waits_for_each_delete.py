"""D1284 (full test, 26 Dec 2026, 16:26: "model copies ... step 46 (click Delete the model): "Delete the model" is
disabled"): a delete saves a package of the model first, then closes its dialog and refreshes every screen; the journey
went on at once, so that refresh could land on the next delete's dialog after its name was typed. Each delete is now
waited for. And a failure's whole detail is printed (it was cut at 160 characters, so what the page showed was lost).
What can be abused here: nothing, a test's wait and a longer log line."""

from __future__ import annotations

from pathlib import Path

from eax.testing import ui_flows as U

HERE = Path(__file__).resolve().parents[1] / "eax" / "testing"


def _steps() -> list[dict]:
    return next(j for j in U.JOURNEYS if j["name"].startswith("model copies"))["steps"]


def test_each_delete_is_waited_for():
    steps = _steps()
    deletes = [i for i, s in enumerate(steps) if s.get("click") == "Delete the model"]
    assert len(deletes) == 1          # the split; the copy lives on, removed with the run's test data (D1345)
    for i in deletes:
        nxt = steps[i + 1]
        assert nxt.get("expect_not") == "Type the model's name" and nxt["timeout"] >= 300000


def test_a_failure_is_printed_whole():
    assert "detail[:1500]" in (HERE / "run.py").read_text(encoding="utf-8")
    assert "x['detail'][:1500]" in (HERE / "cli.py").read_text(encoding="utf-8")


def test_the_ea_capability_questions_are_found_in_their_boxes():
    import json
    j = next(x for x in U.JOURNEYS if x["name"].startswith("EA capability project"))
    sels = [s["expect_sel"] for s in j["steps"] if "expect_sel" in s and "Question " in s["expect_sel"]]
    assert len(sels) == 4
    raw = json.loads((HERE.parent / "seed" / "project_templates.json").read_text(encoding="utf-8"))
    tpls = raw if isinstance(raw, list) else next(v for v in raw.values() if isinstance(v, list))
    qs = [q["question"] for q in next(t for t in tpls if t["code"] == "ea-capability")["key_questions"]]
    for sel in sels:                                  # each a beginning of one of the template's questions
        start = sel.split('[value^="', 1)[1].rstrip('"]')
        assert any(q.startswith(start) for q in qs), start
    kq = (HERE.parent.parent.parent / "web" / "src" / "KeyQuestions.jsx").read_text(encoding="utf-8")
    assert "aria-label={`Question ${i + 1}`}" in kq and "value={q.question}" in kq
