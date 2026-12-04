"""D1099: DR-01 (Dependencies of an entity) opens with one model and one of its entities chosen (owner, 4 Dec 2026, 16:31:
"I think its lack of data because I manually opened the report and no data was available"). Its Model filter was over the
dependencies, empty until an entity was chosen, so it offered nothing; and the entity list held every entity of every
model, which as the Super Admin kept the page from opening for over five minutes (the full tests of 3 and 4 Dec 2026)."""
from __future__ import annotations

from eax.setup import superset_reports as sr


def _filters() -> dict[str, dict]:
    report = next(r for r in sr.REPORTS if r["code"] == "DR-01")
    return {f["name"]: f for f in sr.dashboard_filters(report, sr.charts_for(report))}


def test_the_model_is_chosen_first_from_the_entities_models():
    f = _filters()["Model"]
    assert f["targets"][0]["column"]["name"] == "model_name"
    assert f["targets"][0]["datasetUuid"] == sr.uid("dataset", "dr_entity_choices")
    assert f["controlValues"]["defaultToFirstItem"] is True and f["controlValues"]["multiSelect"] is False


def test_the_entity_list_is_the_chosen_models_own_and_one_is_chosen():
    fs = _filters()
    entity = fs["Chosen entity"]
    assert entity["cascadeParentIds"] == [fs["Model"]["id"]]
    assert entity["controlValues"]["defaultToFirstItem"] is True and entity["controlValues"]["multiSelect"] is False


def test_only_one_model_filter():
    report = next(r for r in sr.REPORTS if r["code"] == "DR-01")
    names = [f["name"] for f in sr.dashboard_filters(report, sr.charts_for(report))]
    assert names.count("Model") == 1
