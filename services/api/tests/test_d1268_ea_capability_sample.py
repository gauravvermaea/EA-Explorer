"""The EA capability sample project's key questions are its template's own suggestions (owner, 23 Dec 2026, 08:07: "I had
asked for more videos espesiialy on new project code we wrote for Architecture project setup and tradeoff"; D1268).

"EA capability setup: Protea Insurance (sample)" gets the twelve questions "Establish or evolve the EA capability"
suggests (D1262), each keeping its suggestion's key as the wizard gives it, in every state: so its home shows the
warning with seven of the twelve not accepted, and the videos of the architecture project's set-up show a real one.

What can be abused here: nothing new: laptop sample data, made through key_questions' own functions (the same checks
as the screens: the answer points to what holds it, only a stakeholder accepts)."""
from __future__ import annotations

from eax import key_questions as kq
from eax.seed import sample_questions as sq

EA = sq.BY_TEMPLATE["ea-capability"]


def test_every_suggestion_of_the_template_is_there_once_with_its_key():
    keys = [q[7] for q in EA if len(q) == 8]
    assert sorted(keys) == sorted(k for k, s in sq.SUGGESTED.items() if k in keys) and len(keys) == len(set(keys)) == 12
    assert set(keys) <= set(sq.SUGGESTED)


def test_the_home_warns_about_seven_of_twelve():
    """open_suggestions on the states the seed leaves: accepted and recorded are accepted; the rest are not."""
    status = {"accepted": "accepted", "recorded": "accepted", "answered": "answered", "rejected": "open", "open": "open"}
    questions = [{"id": i, "question": q[0], "template_key": q[7], "status": status[q[4]]} for i, q in enumerate(EA) if len(q) == 8]
    suggested = [{"key": q[7], "question": q[0]} for q in EA if len(q) == 8]
    left = kq.open_suggestions(suggested, questions)
    assert len(left) == 7
    assert {x["state"] for x in left} == {"open", "answered"}


def test_every_answered_one_has_an_answer_and_every_state_is_one_the_seed_knows():
    for q in EA:
        assert q[4] in ("open", "answered", "accepted", "recorded", "rejected", "reopened")
        assert (q[4] == "open") == (not q[5]), q[0]


def test_the_wording_is_the_templates_own():
    """The seed takes the question, the asker and the approach from the template (project_templates.json)."""
    src = sq.__file__
    text = open(src, encoding="utf-8").read()
    assert 'question, asked_by, approach = (SUGGESTED[key[0]][k] for k in ("question", "asked_by", "approach"))' in text
    assert all(s["question"] and s["approach"] for s in sq.SUGGESTED.values())
