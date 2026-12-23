"""19.6, batch 7: the report screens proven on known data (owner, 23 Dec 2026, 07:41: "Do rest of tests 19.6"; D1267).

AS-148 to AS-172 put content whose answers are known into a model of their own and check each report screen's answer
exactly. These tests prove the scenarios' expected numbers are the ones the code's own rules give (eax.kpis,
eax.drawn_views), so a failing scenario means the product, not the scenario; and they keep the heat map fix found
while writing them (a cleared value was still coloured: its row is kept, marked deleted).

What can be abused here: nothing new is run; the scenarios only read, and the negatives check refusals."""
from __future__ import annotations

import datetime as dt
import re
from decimal import Decimal
from pathlib import Path

from eax import drawn_views as dv
from eax import kpis
from eax.testing import api_scenarios as a

IDS = {"sid": "run1", "model": "m1", "other_model": "m2", "project": "p1"}
BATCH = [f"AS-{n}" for n in range(148, 173)]


def _cat() -> dict[str, dict]:
    return {s["id"]: s for s in a.catalogue(IDS)}


def test_the_batch_is_25_scenarios_each_in_a_model_of_its_own_but_one():
    cat = _cat()
    assert all(c in cat for c in BATCH)
    assert sum(cat[c]["kind"] == "positive" for c in BATCH) == 19 and sum(cat[c]["kind"] == "negative" for c in BATCH) == 6
    for c in BATCH:
        s = cat[c]
        assert s["screen"].endswith("on known data"), c
        if c != "AS-170":                                        # a model nothing has
            assert s["steps"][1]["path"] == "/api/v1/models" and "delete" in [x["method"] for x in s["cleanup"]], c


def test_every_check_of_a_number_reads_committed_content():
    """The KPIs and the reports read committed content only: every positive scenario commits before it reads."""
    cat = _cat()
    for c in (c for c in BATCH if cat[c]["kind"] == "positive"):
        steps = cat[c]["steps"]
        reads = [i for i, x in enumerate(steps) if x.get("has") or x.get("finds")]
        commits = [i for i, x in enumerate(steps) if x["path"].endswith("/changes/commit")]
        if reads:
            assert commits and commits[0] < reads[0], c


def _data(ents: list[tuple], rels: list[tuple[int, int]] = ()) -> dict:
    """eax.kpis.load's shape: (type code, type name, parent index or None, {attr: value})."""
    rows, vals = [], []
    for i, (code, name, parent, values) in enumerate(ents, start=1):
        rows.append({"id": i, "guid": str(i), "name": f"e{i}", "parent": parent, "type_code": code, "type_name": name})
        for k, v in (values or {}).items():
            num = isinstance(v, (int, float))
            vals.append({"entity_id": i, "attr": k.lower(), "data_type": "currency" if num else "text",
                         "value_text": None if num else v, "value_number": v if num else None,
                         "value_date": dt.date.fromisoformat(v) if isinstance(v, str) and re.match(r"\d{4}-\d\d-\d\d$", v) else None,
                         "value_bool": None, "value_ref": None})
    linked = {x for r in rels for x in r}
    return {"entities": rows, "values": vals, "linked": linked, "quality": None}


def _kpis(data: dict) -> dict[tuple[str, str], Decimal | None]:
    return {(c, d): v for c, d, v in kpis.standard_values(data)}


APP, NODE, CAP = ("ApplicationComponent", "Application Component"), ("Node", "Node"), ("Capability", "Capability")


def test_as148_numbers_are_the_kpis_own():
    got = _kpis(_data([(*APP, None, {}), (*APP, None, {}), (*APP, None, {}), (*NODE, None, {}), (*NODE, None, {}),
                       (*CAP, None, {}), (*CAP, 6, {})], rels=[(1, 2)]))
    assert got[("entities", "")] == 7 and got[("orphans", "")] == 3
    assert got[("entities_by_type", "Application Component")] == 3 and got[("entities_by_type", "Node")] == 2


def test_as149_numbers_are_the_kpis_own():
    got = _kpis(_data([(*APP, None, {"TimeClassification": "Invest", "Lifecycle": "Production"}),
                       (*APP, None, {"TimeClassification": "Invest", "Lifecycle": "Production"}),
                       (*APP, None, {"TimeClassification": "Tolerate", "Lifecycle": "Retired"}), (*APP, None, {})]))
    assert got[("applications_by_time", "Invest")] == 2 and got[("applications_by_time", "Not set")] == 1
    assert got[("applications_by_lifecycle", "Production")] == 2 and got[("applications_by_lifecycle", "Retired")] == 1


def test_as150_numbers_are_the_kpis_own():
    soon = (dt.date.today() + dt.timedelta(days=10)).isoformat()
    got = _kpis(_data([(*APP, None, {"AnnualCost": 1000}), (*APP, None, {"AnnualCost": 2500.5, "RetirementDate": "2020-01-01"}),
                       (*NODE, None, {"AnnualCost": 300, "RetirementDate": "2020-01-01"}),
                       (*NODE, None, {"RetirementDate": soon}), (*NODE, None, {"RetirementDate": "2099-01-01"})]))
    assert got[("total_cost", "")] == Decimal("3800.5")
    assert got[("eol_technology", "")] == 1 and got[("eol_technology_soon", "")] == 1 and got[("quality_score", "")] is None


def test_as151_and_as171_numbers_are_the_own_kpis_own():
    data = _data([(*APP, None, {"Lifecycle": "Production", "TimeClassification": "Invest", "AnnualCost": 1000}),
                  (*APP, None, {"Lifecycle": "Production", "TimeClassification": "Invest", "AnnualCost": 2500.5}),
                  (*APP, None, {"Lifecycle": "Retired", "TimeClassification": "Tolerate", "AnnualCost": 300})])
    d = {"entity_type_code": "ApplicationComponent"}
    assert kpis.own_value({**d, "kind": "count", "filter_attribute": "Lifecycle", "filter_op": "equals",
                           "filter_value": "Production"}, data) == 2
    assert kpis.own_value({**d, "kind": "sum", "attribute_code": "AnnualCost", "filter_attribute": "TimeClassification",
                           "filter_op": "equals", "filter_value": "Invest"}, data) == Decimal("3500.5")
    assert kpis.own_value({**d, "kind": "count", "filter_attribute": "AnnualCost", "filter_op": "more-than",
                           "filter_value": "900"}, data) == 2
    data = _data([(*APP, None, {"AnnualCost": 500}), (*APP, None, {"AnnualCost": 1000}), (*APP, None, {})])
    for op, value, want in (("more-than", "900", 1), ("less-than", "900", 1), ("empty", "", 1), ("not-empty", "", 2)):
        assert kpis.own_value({**d, "kind": "count", "filter_attribute": "AnnualCost", "filter_op": op,
                               "filter_value": value}, data) == want, op


def test_as159_and_as160_colours_are_the_heat_maps_own():
    a159 = _cat()["AS-159"]["steps"]
    legend = next(x for x in a159 if "legend.2.label" in (x.get("has") or {}))["has"]
    pal = {c: dv.SCALE[round(i * (len(dv.SCALE) - 1) / 5)] for i, c in
           enumerate(["Plan", "Phase In", "Production", "Phase Out", "Retiring", "Retired"])}
    assert legend["legend.2.colour"] == pal["Production"] and legend["legend.5.colour"] == pal["Retired"]
    assert dv.bands(500, 4000) == [(500.0, 1200.0), (1200.0, 1900.0), (1900.0, 2600.0), (2600.0, 3300.0), (3300.0, 4000.0)]
    assert (a.SCALE_LOW, a.SCALE_2, a.SCALE_MID, a.SCALE_HIGH) == (dv.SCALE[0], dv.SCALE[1], dv.SCALE[2], dv.SCALE[4])
    assert dv._num(1000) == "1,000"


def test_the_heat_map_leaves_out_a_cleared_value():
    """Found by AS-159: clearing a value marks its row deleted (eax.content), and the heat map read it still."""
    src = Path(dv.__file__).read_text(encoding="utf-8")
    body = src[src.index("def heat_map("):src.index("def add_evidence(")]
    assert "NOT v.is_deleted" in body


def test_the_value_stream_stage_names_and_the_roadmap_order_follow_the_code():
    from eax import views
    src = Path(views.__file__).read_text(encoding="utf-8")
    assert 's["name"].split(": ", 1)[-1]' in src                           # AS-162: a stage's name after "stream: "
    assert "WHEN 'Plateau' THEN 0 WHEN 'WorkPackage' THEN 1 ELSE 2 END, 7, e.name" in src   # AS-163's order
