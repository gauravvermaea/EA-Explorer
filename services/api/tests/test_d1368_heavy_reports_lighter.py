"""D1368: the report dashboards hold less in the browser (the server's full test, 30 Dec 2026: VP-16 Requirements
Realization held the runner at about 4 GB and DR-02's matrix froze the browser, both as the Super Admin, with every test
model in Reports): tables paged by Superset, matrices of names limited, and the viewpoints and DR-02 opening on one
model; then the Application architect dashboard froze it too (its headline matrices: SR-09, SR-12, TM-04, DR-02), so every
matrix of names is limited and the audience dashboards open on one model as well."""

from __future__ import annotations

from eax.setup import superset_reports as sr


def _report(code: str) -> dict:
    return next(r for r in sr.REPORTS if r["code"] == code)


def _charts(code: str) -> dict[str, dict]:
    return {c["slice_name"]: c for c in sr.charts_for(_report(code))}


def _filters(code: str) -> dict[str, dict]:
    r = _report(code)
    return {f["name"]: f for f in sr.dashboard_filters(r, sr.charts_for(r))}


def test_every_table_is_paged_by_superset():
    tables = [c for r in sr.REPORTS for c in sr.charts_for(r) if c["viz_type"] == "table"]
    assert tables and all(c["params"]["server_pagination"] is True and c["params"]["server_page_length"] == 50
                          for c in tables)


def test_matrices_of_names_are_limited_and_counts_by_type_are_not():
    vp = _charts("VP-16")
    assert vp["Heat map: elements coloured by an attribute"]["params"]["row_limit"] == sr.PIVOT_NAMES_LIMIT
    assert vp["Matrix: source against target"]["params"]["row_limit"] == sr.PIVOT_NAMES_LIMIT
    assert vp["Elements by domain and type"]["params"]["row_limit"] == 10000
    assert _charts("DR-02")["Row type against column type"]["params"]["row_limit"] == sr.PIVOT_NAMES_LIMIT
    assert sr.PIVOT_NAMES_LIMIT <= 2000


def test_every_matrix_of_names_is_limited_wherever_it_shows():
    pivots = [c for r in sr.REPORTS for c in sr.charts_for(r) if c["viz_type"] == "pivot_table_v2"]
    named = [c for c in pivots if any(sr.named(g) for g in c["params"]["groupbyRows"] + c["params"]["groupbyColumns"])]
    assert named and all(c["params"]["row_limit"] <= sr.PIVOT_NAMES_LIMIT for c in named)
    au = {c["slice_name"].split(" ")[0]: c for c in sr.charts_for(_report("AU-application_architect"))}
    for code in ("SR-09", "SR-12", "TM-04", "DR-02"):
        assert au[code]["params"]["row_limit"] <= sr.PIVOT_NAMES_LIMIT, code
    assert not sr.named("model_name") and sr.named("a_name") and sr.named("name") and not sr.named("entity_type")


def test_the_viewpoints_audiences_and_dr02_open_on_one_model_and_more_can_be_added():
    for code in ("VP-16", "VP-01", "DR-02", "AU-application_architect", "AU-cio"):
        m = _filters(code)["Model"]["controlValues"]
        assert m["enableEmptyFilter"] is True and m["defaultToFirstItem"] is True and m["multiSelect"] is True, code


def test_other_reports_still_open_on_every_model():
    for code in ("SR-01", "DR-03", "GR-01"):
        f = _filters(code).get("Model")
        if f is not None:
            assert f["controlValues"]["enableEmptyFilter"] is False, code
