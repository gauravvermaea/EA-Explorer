"""Canvases, operating models, documents and their versions, and documents from templates, checked for the right
answer through the API (D1219; owner, 17 Dec 2026, 07:15: "do 4"). The answers the checks expect are the product's
own rules worked out by hand; these tests hold them to the product's pure functions, so a check fails only when the
running product does something else."""

from __future__ import annotations

import copy
import inspect
import json
import re
import xml.etree.ElementTree as ET

from eax import canvases as cv
from eax import operating_models as om
from eax.testing import content_checks as C
from eax.testing import run as R


def _src(fn) -> str:
    return inspect.getsource(fn)


def test_the_canvas_comparison_expected_is_the_products_own():
    a = [{"id": "a1", "block": "value_propositions", "text": "Fast loans", "note": "", "lineage": "l1", "sort_order": 1},
         {"id": "a2", "block": "customer_segments", "text": "Home buyers", "note": "", "lineage": "l2", "sort_order": 1},
         {"id": "a3", "block": "key_partners", "text": "Credit bureau", "note": "two of them", "lineage": "l3", "sort_order": 1},
         {"id": "a4", "block": "channels", "text": "Branches", "note": "", "lineage": "l4", "sort_order": 1}]
    b = [dict(a[0], id="b1", text="Instant loans"), dict(a[1], id="b2"), dict(a[2], id="b3"),
         {"id": "b5", "block": "revenue_streams", "text": "Loan interest", "note": "", "lineage": "l5", "sort_order": 1}]
    d = cv.diff(a, b)
    got = sorted((k, r["state"], r["text"], r["was_text"] or "") for k, v in d.items() for r in v)
    assert got == sorted([("value_propositions", "changed", "Instant loans", "Fast loans"),
                          ("customer_segments", "same", "Home buyers", ""), ("key_partners", "same", "Credit bureau", ""),
                          ("channels", "removed", "Branches", ""), ("revenue_streams", "added", "Loan interest", "")])
    assert '"same": 2, "added": 1, "changed": 1, "removed": 1' in _src(C.canvases)


def test_the_drawio_shapes_are_read_as_the_check_reads_them():
    v = {"title": "a to b", "subtitle": "x", "blocks": {k: [] for k in cv.BLOCK_KEYS}}
    v["blocks"]["value_propositions"] = [{"state": "changed", "text": "Instant loans", "note": "", "was_text": "Fast loans"}]
    v["blocks"]["key_partners"] = [{"state": "same", "text": "Credit bureau", "note": "two of them", "was_text": ""}]
    v["blocks"]["channels"] = [{"state": "removed", "text": "Branches", "note": "", "was_text": ""}]
    v["blocks"]["revenue_streams"] = [{"state": "added", "text": "Loan interest", "note": "", "was_text": ""}]
    fills = {}
    for cell in ET.fromstring(cv._drawio(v).encode()).iter("mxCell"):
        parent, st = cell.get("parent") or "", cell.get("style") or ""
        if parent.startswith("b_") and "fillColor=#" in st:
            words = [w for w in re.split(r"<[^>]+>", cell.get("value") or "") if w.strip()]
            fills[(parent[2:], words[0])] = st.split("fillColor=#")[1][:6]
    assert fills == {("value_propositions", "Fast loans"): "FFF8C5", ("key_partners", "Credit bureau"): "FFFFFF",
                     ("channels", "Branches"): "FFEBE9", ("revenue_streams", "Loan interest"): "DAFBE1"}


def _states():
    cur = om._norm_content({
        "teams": [{"id": "t", "name": "Underwriting", "count": "5", "does": "Assess loans"}],
        "forums": [{"id": "f", "name": "Credit committee", "cadence": "weekly", "chair": "CRO"}],
        "measures": [{"id": "m", "name": "Approval time", "owner": "Ops", "current": "5 days", "target": "2 days", "cadence": "monthly"}],
        "lanes": [{"id": "ln", "name": "Intake", "owner": "Branch", "steps": [{"id": "s1", "text": "Receive"}, {"id": "s2", "text": "Check"}]}]})
    tgt = copy.deepcopy(cur)
    tgt["teams"][0]["count"] = "8"
    tgt["forums"] = []
    tgt["systems"] = [{"id": "y", "name": "Loan Origination"}]
    tgt["lanes"][0]["steps"].append({"id": "s3", "text": "Score"})
    return cur, tgt


def test_the_operating_model_gaps_expected_are_the_products_own():
    cur, tgt = _states()
    assert om.diff(cur, copy.deepcopy(cur))["counts"] == {"added": 0, "changed": 0, "removed": 0}
    d = om.diff(cur, tgt)
    got = sorted((g["area"], g["change"], g["text"], g["was"], g["lane"]) for g in d["gaps"])
    src = _src(C.operating_models)
    for area, change, txt, was, lane in got:
        assert f'("{area}", "{change}", "{txt}", "{was}", "{lane}")' in src
    assert d["counts"] == {"added": 2, "changed": 1, "removed": 1}


def test_the_operating_model_exports_are_as_the_check_reads_them():
    cur, tgt = _states()
    d = om.diff(cur, tgt)
    removed = {k: [x for x in cur[k] if d["marks"].get(f"{k}:{x['id']}") == "removed"] for k in om.AREA_KEYS}
    removed["steps_by_lane"] = {ln["id"]: [] for ln in cur["lanes"]}
    v = {"title": "t", "subtitle": "s", "content": tgt, "marks": d["marks"], "removed": removed}
    png = om._png(v)
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and (int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")) == (3200, 2000)
    words = C._pptx_text(om._pptx(v))
    assert all(w in words for w in ("Underwriting (8)", "Loan Origination", "Score", "Credit committee"))


def test_a_task_from_a_gap_is_titled_as_the_check_expects():
    src = _src(om.gaps_to_tasks)
    assert 'title = f"{m[\'name\']}: {verb[g[\'change\']]} {where.lower()}: {g[\'text\']}"' in src
    assert '"changed": "Change"' in src
    assert 'f"{name}: Change teams: Underwriting (8): Assess loans"' in _src(C.operating_models)


class _Api:
    """Answers nothing: each part stops at its first call, said as one failure, and the next part still runs."""
    def json(self, *a, **k):
        raise C.ApiError(500, "boom", "GET x")

    def raw(self, *a, **k):
        return 500, b"", ""

    def form(self, *a, **k):
        raise C.ApiError(500, "boom", "POST x")


def test_a_part_that_cannot_go_on_is_one_failure_and_the_next_part_runs():
    got = []
    counts = C.run("http://api", {"super-admin": "t"}, {"project": "p", "sid": "abc"}, lambda *a, **k: got.append(a),
                   log=lambda *_: None, api=_Api())
    assert counts == {"passed": 0, "failed": 3}
    assert [g[0] for g in got] == [f"content: {w}: the checks could go no further"
                                   for w in ("canvases", "operating models", "documents and templates")]
    assert all("HTTP 500" in g[2] for g in got)


def test_no_project_or_no_super_admin_is_skipped():
    got = []
    C.run("http://api", {"super-admin": "t"}, {"sid": "abc"}, lambda *a, **k: got.append(a))
    C.run("http://api", {"architect": "t"}, {"project": "p", "sid": "abc"}, lambda *a, **k: got.append(a))
    assert [g[1] for g in got] == ["skipped", "skipped"]


def test_the_folder_is_waited_for_and_other_refusals_are_not():
    calls = []

    def fn():
        calls.append(1)
        if len(calls) < 3:
            raise C.ApiError(409, "The project's repository is not built yet in Documents: try again in a minute.", "POST x")
        return {"id": "d"}
    assert C._with_folder(fn, sleep=lambda s: None) == {"id": "d"} and len(calls) == 3

    def refused():
        raise C.ApiError(409, "Checked out by someone", "POST x")
    try:
        C._with_folder(refused, sleep=lambda s: None)
        raise AssertionError("not raised")
    except C.ApiError as exc:
        assert exc.status == 409


def test_a_multipart_post_carries_the_fields_and_the_file():
    seen = {}

    class Resp:
        status = 201
        headers = {"Content-Type": "application/json"}

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps({"id": "d"}).encode()

    def opener(req, timeout):
        seen["ctype"], seen["body"] = req.headers["Content-type"], req.data
        return Resp()
    api = C.Api("http://api", "tok", opener=opener)
    assert api.form("/x", {"title": "a paper"}, ("a.txt", b"hello")) == {"id": "d"}
    assert seen["ctype"].startswith("multipart/form-data; boundary=")
    assert b'name="title"\r\n\r\na paper' in seen["body"] and b'filename="a.txt"' in seen["body"] and b"hello" in seen["body"]


def test_the_api_scenarios_suite_runs_them_and_a_repeat_only_when_one_failed():
    src = _src(R.api_scenario_tests)
    assert "content_checks.run(" in src and 'n.startswith("content:")' in src
