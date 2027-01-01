"""D1308: a report chart the browser cannot draw is caught, and SR-06 draws flows that go both ways.

The owner, 27 Dec 2026, 19:15, with a screenshot of SR-06's "Data flows between applications": "Data error ... Sankey is
a DAG, the original data has cycle!" - "Did this report pass? If so how do we know other reports dont have such issues?";
19:16: "Yes fix them all". The reports suite read only what Superset answered for each chart, so a chart whose data came
back but could not be drawn passed. (1) Each dashboard's page is now read for Superset's error boxes once its charts have
answered; (2) SR-06's flows are drawn as a network, which draws a loop; (3) the run's own data holds a flow each way and
one to itself, so every run draws a loop.
What can be abused: nothing new; test code reads its own pages, and the run's content is made in its own model.
"""
from __future__ import annotations

import inspect
import json
from pathlib import Path

from eax.setup import superset_reports as SR
from eax.testing import reports_check as R

ROOT = Path(__file__).resolve().parents[3]
SANKEY_ERROR = ("Data error An error occurred while rendering the visualization: Error: Sankey is a DAG, "
                "the original data has cycle!")


# ---------------------------------------------------------------- (1) what the browser could not draw
def test_the_sr06_error_is_caught_with_its_chart():
    got = R.drawing_errors([{"chart": "Data flows between applications", "text": SANKEY_ERROR}])
    assert len(got) == 1
    assert got[0].startswith("Data flows between applications: ") and "has cycle" in got[0]


def test_ordinary_notes_are_not_errors():
    assert R.drawing_errors([{"chart": "A list", "text": "No results were returned for this query"},
                             {"chart": "A list", "text": "No data"},
                             {"chart": "A list", "text": "Loading"},
                             {"chart": "A list", "text": ""}]) == []


def test_each_error_once_and_a_chart_without_a_title_still_said():
    found = [{"chart": "", "text": "Unexpected error"}, {"chart": "", "text": "Unexpected   error"}, "not a dict", None]
    assert R.drawing_errors(found) == ["a chart: Unexpected error"]


def test_other_kinds_of_drawing_error():
    for text in ("Error: something went wrong", "This visualization type is not supported.", "Could not load the chart",
                 "TypeError: Cannot read properties of undefined", "An exception was raised"):
        assert R.drawing_errors([{"chart": "c", "text": text}]), text


def test_the_page_script_reads_superset_error_boxes_and_their_chart_titles():
    js = R.DRAWN_JS
    assert "[role=\"alert\"]" in js and ".ant-alert-error" in js and "offsetParent" in js
    assert "dashboard-component-chart-holder" in js and "editable-title" in js


class _Page:
    def __init__(self, found=None, boom=False):
        self.found, self.boom, self.waited = found, boom, 0

    def wait_for_timeout(self, ms):
        self.waited += ms

    def evaluate(self, js):
        if self.boom:
            # a page that cannot be read; a browser closed under it ("Target closed") fails since D1367
            raise RuntimeError("Execution context was destroyed, most likely because of a navigation")
        assert js == R.DRAWN_JS
        return self.found


def _session(page):
    s = R.Session.__new__(R.Session)
    s.page = page
    return s


def test_a_session_reads_its_page_after_a_moment():
    page = _Page([{"chart": "Data flows between applications", "text": SANKEY_ERROR}])
    assert _session(page).drawn() == R.drawing_errors(page.found)
    assert page.waited == R.DRAWN_WAIT_MS > 0


def test_a_page_that_cannot_be_read_is_not_a_failed_chart():
    assert _session(_Page(boom=True)).drawn() == []


def test_a_drawing_error_fails_the_dashboard():
    outcome, detail = R.verdict(5000, R.drawing_errors([{"chart": "Data flows between applications", "text": SANKEY_ERROR}]), 3)
    assert outcome == "failed" and "Data flows between applications" in detail


def test_the_suite_adds_them_to_each_dashboards_errors():
    # each dashboard's answers and drawing read together (read_answers, D1381), before its verdict
    assert 'errors += s.drawn() if hasattr(s, "drawn") else []' in inspect.getsource(R.read_answers)
    src = inspect.getsource(R.run)
    assert src.index("errors, rows = read_answers(s, answers)") < src.index("outcome, detail = verdict(ms, errors, len(answers))")
    assert "every chart is drawn" in R.__doc__


# ---------------------------------------------------------------- (2) SR-06 draws loops
def test_sr06_flows_are_a_network_changed_in_place():
    (chart,) = SR.EXTRA["SR-06"]()
    assert chart["viz_type"] == "graph_chart" and chart["params"]["viz_type"] == "graph_chart"
    assert chart["slice_name"] == "Data flows between applications"
    assert chart["uuid"] == SR.uid("chart", "SR-06/sankey")         # the chart already in Reports, changed in place
    p = chart["params"]
    assert (p["source"], p["target"]) == ("source_application", "target_application")
    assert (p["source_category"], p["target_category"]) == ("source_type", "target_type")
    cols = {n for n, _ in SR.VIEWS["sr06_interfaces"]}
    assert {"source_application", "target_application", "source_type", "target_type"} <= cols


def test_no_sankey_draws_one_kind_to_the_same_kind():
    # a Sankey of applications to applications (or any one kind to itself) meets a loop as soon as two talk both ways
    import re
    src = inspect.getsource(SR)
    for source, target in re.findall(r'sankey_chart\([^)]*?"[^"]+",\s*"[^"]+",\s*"[^"]+",\s*"([^"]+)",\s*"([^"]+)"', src):
        strip = lambda c: re.sub(r"^(source|target)_", "", c)  # noqa: E731
        assert strip(source) != strip(target), (source, target)


def test_the_report_page_says_a_network():
    page = (ROOT / "docs" / "site" / "reports" / "report-sr-06.md").read_text(encoding="utf-8")
    assert "**Data flows between applications**: a network, from source application to target application." in page


# ---------------------------------------------------------------- (3) the run's own data holds a loop
def test_the_loop_a_flow_each_way_and_one_to_itself():
    apps, flows = R.loop_flows("Self-test reports abc committed")
    assert apps == ["Self-test reports abc committed loop A", "Self-test reports abc committed loop B"]
    assert (0, 1) in {(s, t) for s, t, _ in flows} and (1, 0) in {(s, t) for s, t, _ in flows}
    assert any(s == t for s, t, _ in flows)
    assert all(w for _s, _t, w in flows)


def test_the_run_makes_the_loop_and_commits_it_with_the_element():
    sent = []

    def send(base, method, path, token, raw):
        body = json.loads(raw) if raw else {}
        sent.append((path, token, body))
        n = len(sent)
        return 201, json.dumps({"id": f"e{n}", "change": f"c{n}"})

    tokens = {"super-admin": "sa", "model-admin": "ma"}
    R._content("http://x", tokens, "m1", "Self-test reports s committed", "Self-test reports s uncommitted", send, print)
    entities = [b for p, t, b in sent if p.endswith("/content/entities") and t == "sa"]
    assert [e["name"] for e in entities] == ["Self-test reports s committed", "Self-test reports s committed loop A",
                                             "Self-test reports s committed loop B"]
    rels = [b for p, _t, b in sent if p.endswith("/content/relationships")]
    assert [(r["relationship_type"], r["source"], r["target"]) for r in rels] == \
        [("Flow", "e2", "e3"), ("Flow", "e3", "e2"), ("Flow", "e2", "e2")]
    commit = next(b for p, _t, b in sent if p.endswith("/changes/commit"))
    assert commit["changes"] == ["c1", "c2", "c3", "c4", "c5", "c6"]
    # the uncommitted element still comes after the commit, by the Model Admin
    last = sent[-1]
    assert last[1] == "ma" and last[2]["name"] == "Self-test reports s uncommitted"


def test_no_loop_when_its_applications_were_not_made():
    sent = []

    def send(base, method, path, token, raw):
        sent.append(path)
        return 500, "not json"

    R._content("http://x", {"super-admin": "sa"}, "m1", "c", "u", send, print)
    assert not [p for p in sent if p.endswith("/content/relationships")]
    assert sent[-1].endswith("/changes/commit")
