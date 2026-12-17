"""The report queries on a fixed data set (D1218; owner, 17 Dec 2026, 06:21: "in report testing only test queries not
UI"; 07:01: "report test write all batches"): every report, 154, has its check."""

from __future__ import annotations

import inspect
import re
from datetime import date
from decimal import Decimal

from eax import report_defs
from eax.seed import archimate4 as A
from eax.seed import build as B
from eax.testing import report_queries as Q
from eax.testing import run as R

TODAY = date(2026, 12, 17)
BY_CODE = {r["code"]: r for r in report_defs.REPORTS}


def _all():
    return Q.checks(TODAY) + Q.quality_checks() + Q.kpi_checks(TODAY) + Q.gap_checks()


def test_every_report_has_a_check():
    codes = [c["code"] for c in _all()] + [a[0] for a in Q.audience_checks({})]
    assert sorted(codes) == sorted(BY_CODE) and len(codes) == len(set(codes)) == 154


def test_each_check_reads_its_reports_own_view_for_the_runs_model_only():
    for c in _all():
        r = BY_CODE[c["code"]]
        assert c["title"] == r["title"], c["code"]
        view = "rpt.f_dependencies" if r["view"] == "rpt.dr_dependencies" else r["view"]    # DR-01: its query (Superset)
        assert re.search(rf"FROM {re.escape(view)}\b", c["sql"]), c["code"]
        assert "model_id = :m" in c["sql"], c["code"]
        if not c["code"].startswith("VP-"):
            assert c["rows"], c["code"]


def test_most_views_show_some_of_the_fixed_data():
    shown = [c for c in Q.view_rows(TODAY) if c["rows"]]
    assert len(shown) >= 50


def test_an_audience_dashboard_is_right_when_every_report_it_shows_is():
    every = {c: True for c in BY_CODE}
    assert all(ok for _c, _t, ok, _d in Q.audience_checks(every))
    every["SR-01"] = False
    wrong = [a for a in Q.audience_checks(every) if not a[2]]
    cio = next(a for a in Q.audience_checks(every) if a[0] == "AU-cio")
    assert wrong and not cio[2] and "SR-01" in cio[3]
    assert len(Q.audience_checks(every)) == 29


def test_the_kpis_are_the_ones_the_kpi_code_works_out_from_the_same_data():
    from eax import kpis
    entities, rels = Q.data(TODAY)
    tn, an = Q.type_names(), Q.attribute_names()
    idx = {e["key"]: i + 1 for i, e in enumerate(entities)}
    ents = [{"id": idx[e["key"]], "guid": str(idx[e["key"]]), "name": e["name"], "type_code": e["type"],
             "type_name": tn[e["type"]], "parent": idx[e["parent"]] if e.get("parent") else None} for e in entities]
    vals = []
    for e in entities:
        for k, v in e["values"].items():
            dt = an[k][1].lower()
            row = {"entity_id": idx[e["key"]], "attr": k.lower(), "data_type": dt, "value_text": None, "value_number": None,
                   "value_date": None, "value_bool": None, "value_ref": None}
            if dt in ("integer", "currency"):
                row["value_number"] = Decimal(v)
            elif dt == "date":
                row["value_date"] = date.fromisoformat(v)
            else:
                row["value_text"] = v
            vals.append(row)
    linked = {idx[k] for s, _r, t, _l in rels for k in (s, t)}
    got = [x for x in kpis.standard_values({"entities": ents, "values": vals, "linked": linked, "quality": None}, TODAY)
           if x[0] != "quality_score"]
    ok, detail = Q.compare(got, Q.kpi_rows(TODAY))
    assert ok, detail


def test_the_matrices_ask_for_their_reports_two_roles():
    for c in Q.checks(TODAY):
        r = BY_CODE[c["code"]]
        if r["view"] == "rpt.sr_matrix":
            assert f"a_role = '{r['a']}'" in c["sql"] and f"b_role = '{r['b']}'" in c["sql"], c["code"]


def test_the_fixed_data_uses_the_metamodels_types_attributes_and_allowed_relationships():
    entities, relationships = Q.data(TODAY)
    types = {t[0] for t in A.ENTITY_TYPES}
    attrs = {a[0] for a in A.ATTRS}
    keys = {e["key"]: e for e in entities}
    assert len(keys) == len(entities) and len({e["name"] for e in entities}) == len(entities)
    for e in entities:
        assert e["type"] in types, e
        assert set(e["values"]) <= {a for a, *_ in A.MAP[e["type"]]} <= attrs | set(), e
        if e.get("parent"):
            assert e["parent"] in keys and entities.index(keys[e["parent"]]) < entities.index(e)   # made first
    allowed = {(s, r, t) for s, r, t, _ in B.expand_allowed()}
    for s, rel, t, _ in relationships:
        assert (keys[s]["type"], rel, keys[t]["type"]) in allowed, (s, rel, t)
    # the required attributes of an application are always given
    for e in entities:
        if e["type"] == "ApplicationComponent":
            assert {"Owner", "Lifecycle"} <= set(e["values"])


def test_the_pick_list_values_are_ones_the_lists_hold():
    lists = {a[0]: a[3] for a in A.ATTRS if a[2] == "List"}
    entities, _ = Q.data(TODAY)
    for e in entities:
        for code, value in e["values"].items():
            if code in lists:
                assert value in A.LISTS[lists[code]], (e["name"], code, value)


def test_the_end_of_life_dates_fall_in_their_bands_on_any_day():
    for today in (date(2026, 1, 1), date(2026, 12, 31), date(2028, 2, 29)):
        d = Q.dates(today)
        assert date.fromisoformat(d["past"]) < today
        assert today < date.fromisoformat(d["soon"]) < date(today.year + 1, today.month, 1) + (date(2000, 3, 1) - date(2000, 1, 1))
        assert date.fromisoformat(d["later"]) > date.fromisoformat(d["soon"])


def test_values_are_compared_as_text():
    assert Q.norm(Decimal("500000.00")) == "500000" and Q.norm(5) == "5" and Q.norm(4.0) == "4"
    assert Q.norm(date(2026, 1, 2)) == "2026-01-02" and Q.norm("") is None and Q.norm(None) is None
    assert Q.norm(True) == "true" and Q.norm("3.2") == "3.2"


def test_rows_are_compared_as_multisets():
    ok, detail = Q.compare([("a", Decimal("1.0")), ("b", 2)], [("b", 2), ("a", 1)])
    assert ok and "2 row(s)" in detail
    ok, detail = Q.compare([("a", 1)], [("a", 1), ("a", 1)])           # a row twice must be there twice
    assert not ok and "missing 1" in detail
    ok, detail = Q.compare([("a", 1), ("z", 9)], [("a", 1)])
    assert not ok and "not expected 1" in detail and "'z'" in detail


def test_the_model_is_built_through_the_api_then_committed():
    calls = []

    def call(method, path, body=None, timeout=120):
        calls.append((method, path, body))
        if path == "/api/v1/models" and method == "get":
            return [{"id": "x", "kind": "project", "name": "ArchiMate 4"}, {"id": "root", "kind": "template", "name": "ArchiMate 4"}]
        if path == "/api/v1/models":
            return {"model": {"id": "mm"}}
        if path.endswith("/content/entities"):
            return {"id": f"e{len(calls)}"}
        return {}

    guid, name, ids = Q.build(call, "abc123", TODAY)
    assert guid == "mm" and name == "self_test_abc123 report data" and len(ids) == 33
    made = calls[1]
    assert made[2]["source"] == "root" and made[2]["copy"] == "metamodel" and made[2]["kind"] == "project"
    ents = [c for c in calls if c[1].endswith("/content/entities")]
    rels = [c for c in calls if c[1].endswith("/content/relationships")]
    entities, relationships = Q.data(TODAY)
    assert len(ents) == len(entities) and len(rels) == len(relationships)
    lap = next(c for c in ents if c[2]["name"] == "Loan Approval")
    lending = calls.index(next(c for c in ents if c[2]["name"] == "Lending"))
    assert lap[2]["parent"] == f"e{lending + 1}"                       # the id the API gave Lending
    assert calls[-1][1] == "/api/v1/models/mm/changes/commit"
    assert all(c[2]["source"].startswith("e") and c[2]["target"].startswith("e") for c in rels)


class _Res:
    def __init__(self, rows):
        self.rows = rows

    def all(self):
        return self.rows

    def scalar_one(self):
        return 7


class _Conn:
    def __init__(self, answers):
        self.answers, self.params = answers, []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def execute(self, sql, params):
        self.params.append(params)
        s = str(sql)
        if "core.models" in s:
            return _Res([])
        return _Res(self.answers(s))

    def rollback(self):
        pass


class _Engine:
    def __init__(self, conn):
        self.conn = conn

    def connect(self):
        return self.conn


def _plain_sql(monkeypatch):
    import sqlalchemy
    monkeypatch.setattr(sqlalchemy, "text", lambda s: s, raising=False)   # the query as written, to answer it


def _phases(monkeypatch, gaps=None):
    monkeypatch.setattr(Q, "build", lambda call, sid, today: ("mm", "self_test_abc report data", {}))
    monkeypatch.setattr(Q, "measure_quality", lambda *a, **k: None)
    monkeypatch.setattr(Q, "tag_baseline", lambda call, guid: "tag1")
    monkeypatch.setattr(Q, "make_gaps", gaps or (lambda call, guid, tag, ids: None))


def test_a_run_records_one_result_a_report_and_deletes_the_model(monkeypatch):
    _plain_sql(monkeypatch)
    want = {c["sql"]: c["rows"] for c in _all()}
    conn = _Conn(lambda s: want[s])
    calls = []
    _phases(monkeypatch)
    monkeypatch.setattr(Q, "_call", lambda base, token, method, path, body=None, timeout=120: calls.append((method, path)))
    got = []
    counts = Q.run("http://api", "tok", "abc", _Engine(conn), lambda *a, **k: got.append(a), today=TODAY)
    assert counts == {"passed": 155, "failed": 0}
    assert got[0][0] == "reports: query: the fixed data entered and committed"
    named = [g[0] for g in got[1:]]
    assert named[:len(Q.checks(TODAY))] == [f"reports: query {c['code']} {c['title']}" for c in Q.checks(TODAY)]
    assert sorted(n.split()[2] for n in named) == sorted(BY_CODE)
    assert all(p == {"m": 7} for p in conn.params[1:])
    assert calls == [("delete", "/api/v1/models/mm?confirm=self_test_abc%20report%20data")]


def test_a_wrong_answer_fails_its_report_and_the_dashboards_showing_it(monkeypatch):
    _plain_sql(monkeypatch)
    want = {c["sql"]: c["rows"] for c in _all()}
    sr01 = next(c for c in Q.checks(TODAY) if c["code"] == "SR-01")["sql"]
    conn = _Conn(lambda s: [("Core Banking",)] if s == sr01 else want[s])
    _phases(monkeypatch)
    monkeypatch.setattr(Q, "_call", lambda *a, **k: None)
    got = []
    counts = Q.run("http://api", "tok", "abc", _Engine(conn), lambda *a, **k: got.append(a), today=TODAY)
    failed = sorted(g[0].split()[2] for g in got if g[1] == "failed")
    assert failed == ["AU-application_architect", "AU-application_owner", "AU-cio", "AU-portfolio_manager", "SR-01"]
    assert counts == {"passed": 150, "failed": 5}


def test_a_phase_that_cannot_run_fails_its_reports_only(monkeypatch):
    _plain_sql(monkeypatch)
    want = {c["sql"]: c["rows"] for c in _all()}

    def no_gaps(call, guid, tag, ids):
        raise RuntimeError("HTTP Error 409: Conflict")
    _phases(monkeypatch, no_gaps)
    monkeypatch.setattr(Q, "_call", lambda *a, **k: None)
    got = []
    Q.run("http://api", "tok", "abc", _Engine(_Conn(lambda s: want[s])), lambda *a, **k: got.append(a), today=TODAY)
    failed = {g[0].split()[2]: g[2] for g in got if g[1] == "failed"}
    assert {c for c in failed if c.startswith("GR-")} == {f"GR-0{n}" for n in range(1, 6)}
    assert "409" in failed["GR-01"]
    assert all(c.startswith(("GR-", "AU-")) for c in failed)


def test_no_fixed_data_is_one_failure_and_nothing_read(monkeypatch):
    def boom(call, sid, today):
        raise RuntimeError("HTTP Error 403: Forbidden")
    monkeypatch.setattr(Q, "build", boom)
    got = []
    counts = Q.run("http://api", "tok", "abc", _Engine(_Conn(lambda s: [])), lambda *a, **k: got.append(a), today=TODAY)
    assert counts == {"passed": 0, "failed": 1} and len(got) == 1 and "403" in got[0][2]


def test_the_reports_suite_runs_the_queries_first_without_reports_up():
    src = inspect.getsource(R._reports_suite)
    assert src.index("report_queries.run(") < src.index('get("reports", "up")')
    assert "r.repo" in src
