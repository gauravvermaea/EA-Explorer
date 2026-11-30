"""The risky tests and full site replication (owner, 29 Nov 2026, 15:56: "mark it one of the risky tests ... I dont see a
tab for risky tests and on the main run page ability to run risky tests ... Make 2 more entries and tabs: Risky test,
Full site replication tests"; D999)."""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

from eax.testing import replication as R

ROOT = Path(__file__).resolve().parents[3]


def _src(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_the_census_differences_name_what_changed():
    before = {"models": {"a": ["A", 3, 1], "b": ["B", 2, 0]}, "projects": ["p"], "people": ["x", "y"]}
    assert R._diff(before, {**before, "people": ["x", "y", "sync-sim-dr-1"]}) == []      # a person more is fine
    out = R._diff(before, {"models": {"a": ["A", 4, 1]}, "projects": [], "people": ["x"]})
    assert any("model A" in x for x in out) and any("model B" in x for x in out)
    assert any("projects gone" in x for x in out) and any("people gone: y" in x for x in out)


def test_a_batch_with_the_people_reads_as_site_2_reads_it():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("model.json", "{}")
    data = R.batch_of([({"kind": "model", "id": "m", "name": "M"}, buf.getvalue()),
                       ({"kind": "users", "id": "users", "name": "Users"}, json.dumps({"users": [{"username": "a"}]}).encode())],
                      kind="dr")
    ok, info = R.check_batch(data)
    assert ok and info["kind"] == "dr" and R.item_from(data, "users", "users")[0]["kind"] == "users"


def test_the_runner_runs_it_only_when_asked_and_only_where_it_may():
    run = _src("services/api/eax/testing/run.py")
    assert 'a.add_argument("--replication"' in run and "replication.run(r.recorder(\"replication\")" in run
    assert "(r.risky or getattr(args, \"replication\", False))" in run and "r.dog.allow(3600)" in run
    assert 'r.recorder("risky")' in run                       # the Risky tests tab finds the runs by this line
    ops = _src("services/ops/testruns.py")
    assert 'if "attack" in suites or risky or replication:' in ops and 'cmd.append("--replication")' in ops
    assert '"risky": bool(body.get("risky")), "replication": bool(body.get("replication"))' in ops
    assert 'f"EAX_RUNNER_NAME={name}"' in ops and '"risky_allowed": risky_ok' in ops
    api = _src("services/api/eax/api/platform_tests.py")
    assert '"/tests/suite-runs/<string:suite>"' in api and '"risky": risky, "replication": replication,' in api


def test_the_page_has_the_option_and_the_two_tabs():
    jsx = _src("services/web/src/TestRuns.jsx")
    assert '["risky", "Risky tests"], ["replication", "Full site replication"]' in jsx   # and the Story tab after them (D1026)
    assert "risky_allowed" in jsx and "/api/v1/admin/tests/suite-runs/" in jsx and "risky }), live_slow" in jsx
    assert '["risky", "Risky tests"], ["replication", "Full site replication"]' in _src("services/web/src/adminNav.js")
    assert "  replication  full site replication" in _src("eaxcli/help.txt")
