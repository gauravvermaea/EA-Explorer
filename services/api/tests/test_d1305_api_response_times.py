"""D1305 (owner, 27 Dec 2026, 16:19: "do we know what is average response time for API's"; 16:26: "Yes add api response
time to card"): the API's response times from the times the API checks already record, on the full test's summary page
(a card and a line at its end) and on the published test reports (a card, and a column on Releases › Test reports).
What can be abused: a published card carrying more than figures. The public copy keeps figures and the API's own paths
only (as its public documentation names them); anything else in a slow endpoint's name is dropped."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from eaxcli import fullreport as F  # noqa: E402
from eaxcli import published_tests as P  # noqa: E402

from eax.testing import run_summary as R  # noqa: E402

ROLES = ("super-admin 200, it-admin 403, model-creator 403, library-admin 403, model-admin 403, model-sub-admin 403, committer 403, "
         "architect 403, history-viewer 403, report-viewer 403, project-manager 403, no-role 403")


def _rows():
    return [
        {"suite": "api", "name": "GET /api/v1/models: without a token", "outcome": "passed", "detail": "refused: 401", "duration_ms": 20},
        {"suite": "api", "name": "GET /api/v1/models: every test role", "outcome": "passed", "detail": ROLES, "duration_ms": 1200},
        {"suite": "api", "name": "GET /api/v1/admin/hosts: every test role", "outcome": "passed", "detail": ROLES, "duration_ms": 12000},
        {"suite": "api", "name": "POST /api/v1/models: as architect", "outcome": "passed", "detail": "201", "duration_ms": 300},
        {"suite": "api-scenario", "name": "PUT /api/v1/models/{id}: renamed", "outcome": "warning", "detail": "200", "duration_ms": 150},
        {"suite": "api", "name": "GET /api/v1/x: every test role", "outcome": "failed", "detail": ROLES, "duration_ms": 99999},
        {"suite": "ui", "name": "GET /api/v1/y: page", "outcome": "passed", "detail": "", "duration_ms": 5000},
        {"suite": "api", "name": "a check with no call", "outcome": "passed", "detail": "", "duration_ms": 7},
        {"suite": "api", "name": "DELETE /api/v1/models/{id}: refused without a global role", "outcome": "passed", "detail": "403",
         "duration_ms": 30},
    ]


def test_each_call_is_timed_once_and_refused_calls_are_kept_apart():
    a = R.api_times(_rows())
    # counted: models (12 calls of 100 ms), hosts (12 of 1000 ms), POST 300, PUT 150; refused: 20 and 30; failed, ui and
    # nameless checks left out
    assert a["checks"] == 6 and a["calls"] == 12 + 12 + 1 + 1 + 1 + 1 and a["endpoints"] == 4
    assert a["median_ms"] == 300 and a["mean_ms"] == round((100 + 1000 + 300 + 150) / 4) and a["max_ms"] == 1000
    assert a["by_method"] == {"GET": {"median_ms": 1000, "checks": 2}, "POST": {"median_ms": 300, "checks": 1},
                              "PUT": {"median_ms": 150, "checks": 1}}
    assert a["slowest"][0] == {"endpoint": "GET /api/v1/admin/hosts", "ms": 1000} and len(a["slowest"]) == 4
    assert a["refused_calls"] == 2 and a["refused_median_ms"] == 30


def test_no_api_check_means_no_figures():
    assert R.api_times([]) is None and R.api_times([{"suite": "ui", "name": "GET /x: y", "outcome": "passed", "duration_ms": 5}]) is None


def test_the_run_keeps_them_in_its_summary_read_from_its_api_checks_only():
    run = (REPO / "services/api/eax/testing/run.py").read_text(encoding="utf-8")
    assert "times = run_summary.api_times(run_summary.api_rows(conn, r.id))" in run
    assert 'run_summary.make(store.run_detail(conn, r.id, "none"), r.dir, times)' in run
    src = (REPO / "services/api/eax/testing/run_summary.py").read_text(encoding="utf-8")
    assert "WHERE run_id = :id AND suite IN ('api', 'api-scenario')" in src and '"api_times": times,' in src
    assert R.make({"run": {"id": 1}}, None, {"median_ms": 5})["api_times"] == {"median_ms": 5}
    assert R.make({"run": {"id": 1}}, None)["api_times"] is None


def _summary(times):
    return {"folder": "full-20270105T080000Z", "version": "20.0.0", "started_at": "2027-01-05T08:00:00Z", "steps": [],
            "selftest": {"api_times": times, "by_suite": {"smoke": {"passed": 1}}}}


def test_the_summary_page_has_the_card_and_the_console_its_line():
    a = R.api_times(_rows())
    page = "".join(F.cards(_summary(a)))
    assert "<h2>API response times</h2>" in page and "300 ms typical" in page and "95% under 1,000 ms" in page
    assert "GET /api/v1/admin/hosts" in page and "a guide, not a load test" in page and "refused before the work" in page
    lines = "\n".join(F.console(_summary(a)))
    assert "Set 4: API response times" in lines and "300 ms typical" in lines and "slow: GET /api/v1/admin/hosts 1,000 ms" in lines
    assert "API response times" not in "".join(F.cards(_summary(None)))


def test_the_published_copy_keeps_figures_and_api_paths_only():
    a = R.api_times(_rows())
    a["slowest"].append({"endpoint": "GET /api/v1/x token=abc C:\\Users\\gaura", "ms": 5})
    a["by_method"]["HACK"] = {"median_ms": 1}
    p = P.public(_summary(a))["api_times"]
    assert p["median_ms"] == 300 and p["p95_ms"] == 1000 and set(p["by_method"]) == {"GET", "POST", "PUT"}
    assert [x["endpoint"] for x in p["slowest"]] == [x["endpoint"] for x in a["slowest"][:4]]
    assert "token" not in json.dumps(p) and "gaura" not in json.dumps(p)
    assert P.public(_summary(None))["api_times"] is None


def _site():
    spec = importlib.util.spec_from_file_location("build_website_d1305", REPO / "tools/build_website.py")
    W = importlib.util.module_from_spec(spec)
    sys.modules["build_website_d1305"] = W
    spec.loader.exec_module(W)
    return W


def test_the_published_report_has_the_card_and_releases_the_column():
    W = _site()
    r = P.public(_summary(R.api_times(_rows())))
    page = W.run_html(r, set())
    assert "<h2>API response times</h2>" in page and "300 ms typical" in page and "GET /api/v1/admin/hosts" in page
    table = W.runs_table([r], "tests/")
    assert "<th>API typical</th>" in table and "<td>300 ms</td>" in table
    assert "<td>-</td>" in W.runs_table([dict(r, api_times=None)], "tests/")


def test_the_self_test_pages_summary_tab_shows_the_card_too():
    jsx = (REPO / "services/web/src/FullSummary.jsx").read_text(encoding="utf-8")
    assert "export function ApiTimes({ a })" in jsx and "<ApiTimes a={s.selftest?.api_times} />" in jsx
    assert "ms typical" in jsx and "The ten slowest endpoints (average per call)" in jsx and "a guide, not a load test" in jsx
