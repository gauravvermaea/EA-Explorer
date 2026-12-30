"""D1365: a "select" step within a pop-up finds the pop-up again each time it looks, as a "fill" step does (the server's
full test, 30 Dec 2026: the discovery journey's "select Target model" said "no drop-down" with Set up a discovery project
open: when the step began, the New model dialog, still creating its model, was the last pop-up; it then closed, and the
step kept looking in it). A test bug (D1199): the screen was right."""

from __future__ import annotations

from eax.testing import ui_flows as U


class Options:
    def __init__(self, texts):
        self.texts = texts

    def all_inner_texts(self):
        return self.texts


class Select:
    def __init__(self, texts):
        self.texts, self.chosen = texts, None

    def locator(self, what):
        return Options(self.texts)

    def select_option(self, label):
        self.chosen = label


class Page:
    def wait_for_timeout(self, ms):
        pass


def test_the_popup_is_found_again_while_the_step_waits(monkeypatch):
    new_model, discovery = object(), object()
    target = Select(["Choose a model", "self_test_x discovery target super-admin"])
    roots = [new_model, new_model, discovery]          # the New model dialog last, until it closes

    monkeypatch.setattr(U, "_root", lambda page, s: roots.pop(0) if roots else discovery)
    monkeypatch.setattr(U, "_field", lambda root, label, last=False: target if root is discovery else None)
    step = {"select": "Target model", "option": "self_test_x discovery target super-admin", "within": U.DIALOG,
            "timeout": 5000}
    assert U.step(Page(), step, lambda *a: None, {}) == ""
    assert target.chosen == "self_test_x discovery target super-admin"


def test_the_journey_still_chooses_its_own_target_model():
    j = next(f for f in U.JOURNEYS if f["name"].startswith("enterprise discovery: a discovery project set up"))
    sel = next(s for s in j["steps"] if s.get("select") == "Target model")
    assert sel["option"] == "self_test_{sid} discovery target {role}" and sel["within"] == U.DIALOG
