"""The browser journeys the full tests of 16 and 17 Dec 2026 failed (D1222; owner, 19:48: "more tests have failed please
fix"): the journeys written right from the screens, and five screens put right."""

from __future__ import annotations

import json
from pathlib import Path

from eax.testing import ui_flows as F

WEB = Path(__file__).resolve().parents[3] / "services" / "web" / "src"


def _j(name: str) -> dict:
    return next(j for j in F.JOURNEYS if j["name"].startswith(name))


def _text(name: str) -> str:
    return json.dumps(_j(name)["steps"], ensure_ascii=False)


def test_every_wizard_is_opened_from_another_page_first():
    for j in F.JOURNEYS:
        st = j["steps"]
        for n, s in enumerate(st):
            if str(s.get("open", "")).startswith("#/model-admin/wizards?wizard="):
                assert n and st[n - 1] == F._FRESH, (j["name"], n)


def test_the_run_s_models_are_shown_before_they_are_picked():
    for name in ("metamodel draft", "gap analysis between models", "blank project", "archive:"):
        assert _j(name)["steps"][:2] == F._show_self_test(), name
    st = _j("finding things")["steps"]
    at = st.index(F._show_self_test()[0])
    assert st[at + 1] == F._SHOW_SELF_TEST and st[at + 2]["open"] == "#/work?tab=projects"


def test_the_journeys_read_the_screens_as_they_are():
    assert '"^Relations \\\\(\\\\d+\\\\)$"' in _text("relationships:")
    for name in ("metamodel: a type", "link attribute and extend"):
        assert '"Only types with entities", "checked": false' in _text(name), name
    assert "QT-{sid}" in _text("quality: measured")
    assert '"Entity tree"' in _text("hierarchy and every model") and "/hierarchy" not in _text("hierarchy and every model")
    assert "Application: Application Component" in _text("report designer")
    assert 'Remove st{sid}' in _text("task statuses")
    assert '"popup": "Create and open"' in _text("own drawn view")
    assert '"sel": "select"' in _text("model family")


def test_the_model_admin_wizards_are_not_refused_on_their_page():
    for name in ("data quality wizard", "model copies"):
        j = _j(name)
        assert "refused" not in j and "first step says who may run it" in j["why_no_refusal"], name


def test_commit_all_stays_commit_all_when_more_changes_arrive():
    src = (WEB / "Changes.jsx").read_text(encoding="utf-8")
    assert "function useChosen(changes)" in src and src.count("useChosen(s.changes)") == 2
    assert "useState(() => new Set(s.changes.map" not in src


def test_a_wizard_asked_for_again_opens():
    src = (WEB / "ModelAdmin.jsx").read_text(encoding="utf-8")
    assert 'window.addEventListener("hashchange", on)' in src.split("function WizardsHome")[1].split("function PickModel")[0]


def test_the_archive_card_moves_to_the_archive():
    src = (WEB / "ModelAdmin.jsx").read_text(encoding="utf-8")
    assert 'void act(m.lifecycle === "archived" ? "reactivate" : "archive")' not in src
    assert 'else setOpen("archive-db")' in src


def test_a_measure_is_drawn_only_from_its_own_answer():
    src = (WEB / "ArchitectureRepository.jsx").read_text(encoding="utf-8")
    assert "data.what !== tab" in src and "(r.empty || []).join" in src


def test_an_empty_new_grid_row_is_not_a_change():
    src = (WEB / "Grid.jsx").read_text(encoding="utf-8")
    assert "const blankNew = (it) =>" in src and "!blankNew(it) && (" in src


def test_a_prompt_is_answered_with_the_journey_s_answer():
    import inspect

    from eax.testing import ui_journeys
    src = inspect.getsource(ui_journeys)
    assert 'd.accept(page._eax_answer) if d.type == "prompt"' in src
    assert '"3. Name"' in _text("model package round trip")
