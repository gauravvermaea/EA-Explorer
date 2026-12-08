"""The tutorials suite (D1131): every tutorial file downloaded from the tutorials repository, every lesson's loads run
in models of the run's own, every answer file read; a card of its own on the full test's summary page.
These tests check its parts with fakes: no network, no running installation."""

from __future__ import annotations

import importlib.util
import io
import json
import sys
from pathlib import Path

import openpyxl

from eax.testing import run_summary
from eax.testing import tutorials_check as T

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("tutorial_files", REPO / "tools" / "tutorial_files.py")
F = importlib.util.module_from_spec(spec)
sys.modules["tutorial_files"] = F
spec.loader.exec_module(F)


def _book(rows, sheet="Answers") -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet
    for r in rows:
        ws.append(list(r))
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_the_raw_address_is_the_tutorials_repository_at_a_ref():
    assert T.raw("v17.1.0", "files/F-03/protea-starter.xlsx") == (
        "https://github.com/gauravvermaea/EA-Explorer-Tutorials/raw/v17.1.0/files/F-03/protea-starter.xlsx")


def test_the_catalogue_is_read_from_the_release_tag_first_then_main():
    asked = []

    def get(url):
        asked.append(url)
        return (404, b"") if "/v17.1.0/" in url else (200, json.dumps({"tutorials": [{"id": "F-01"}]}).encode())
    ref, cat, _why = T.catalogue("17.1.0", get)
    assert ref == "main" and cat["tutorials"][0]["id"] == "F-01"
    assert "/v17.1.0/" in asked[0] and "/main/" in asked[1]


def test_no_answer_from_github_is_a_skip_not_a_failure():
    _ref, cat, why = T.catalogue("17.1.0", lambda url: (0, b""))
    assert cat is None and "cannot reach" in why
    seen = []
    counts = T.run("http://x", "t", {}, lambda *a: seen.append(a), lambda *a: None, version="17.1.0",
                   get=lambda url: (0, b""))
    assert counts["skipped"] == 1 and counts["failed"] == 0 and seen[0][1] == "skipped"


def test_an_answer_file_needs_an_answer_on_every_row():
    good = _book([("#", "Question", "Answer"), (1, "Which?", "Claims Lodgement"), (2, "How many?", 7)])
    assert T.answers_ok(good)[0]
    gap = _book([("#", "Question", "Answer"), (1, "Which?", "Claims Lodgement"), (2, "How many?", None)])
    ok, detail = T.answers_ok(gap)
    assert not ok and "3" in detail
    assert T.answers_ok(_book([("a",)], sheet="Questions")) == (False, "no Answers sheet")
    assert T.answers_ok(b"not a zip")[0] is False


def test_every_answer_file_the_tutorials_ship_has_every_answer():
    made = {p: b for p, b in F.files().items() if p.endswith("-answers.xlsx")}
    assert len(made) >= 10
    for path, content in made.items():
        ok, detail = T.answers_ok(content)
        assert ok, f"{path}: {detail}"


def test_every_file_a_chain_loads_is_one_the_tutorials_ship():
    made = set(F.files())
    for _chain, steps in T.CHAINS:
        for tid, file, how in steps:
            assert f"files/{tid}/{file}" in made, f"{tid}/{file}"
            assert how in ("load", "map", "problems")
            assert (how == "problems") == (tid in T.PROBLEMS)


def test_the_lessons_about_mistakes_show_exactly_their_mistakes():
    rows = [{"name": n, "kind": "entity", "action": "problem"} for n in ("Claims Archive", "Claims Dashboard")]
    rows.append({"name": "Claims Reports", "kind": "entity", "action": "new"})
    assert T.problems_match("M-04", rows)[0]
    assert not T.problems_match("M-04", rows[:1] + rows[2:])[0]
    assert not T.problems_match("M-04", rows[:2])[0]


def test_a_chain_is_loaded_added_and_committed_in_a_model_of_the_runs_own(monkeypatch):
    starter = _book([("x",)], sheet="Application Component")
    cat = {"tutorials": [{"id": "R-01", "start": ["protea-portfolio.xlsx"], "answers": []}]}

    def get(url):
        return (200, json.dumps(cat).encode()) if url.endswith("catalogue.json") else (200, starter)
    calls = []

    def call(base, method, path, token, body=None, timeout=60):
        calls.append((method, path))
        if path == "/api/v1/models" and method == "GET":
            return 200, {"models": [{"id": 1, "kind": "template", "name": "ArchiMate 4"}]}
        if path == "/api/v1/models":
            return 201, {"model": {"id": 9}}
        if path.startswith("/api/v1/loads/") and method == "GET":
            return 200, {"status": "added" if ("POST", "/api/v1/loads/5/add") in calls else "previewed",
                         "summary": {"new": 3, "problem": 0}, "rows": []}
        return 200, {}
    monkeypatch.setattr(T, "CHAINS", [("portfolio", [("R-01", "protea-portfolio.xlsx", "load")])])
    monkeypatch.setattr(T, "call", call)
    monkeypatch.setattr(T, "upload", lambda *a: (201, {"load": {"id": 5}}))
    monkeypatch.setattr(T, "_wait_task", lambda *a, **k: (True, "", {}))
    registered, seen = [], []
    counts = T.run("http://x", "t", {"sid": "ab"}, lambda *a: seen.append(a), lambda *a: registered.append(a),
                   version="17.1.0", get=get)
    assert counts == {"passed": 3, "failed": 0, "skipped": 0}, seen
    assert registered == [("model", "9", "self_test_ab tutorials portfolio")]
    assert ("POST", "/api/v1/models/9/changes/commit") in calls


def test_the_summary_gives_the_tutorials_a_card_of_their_own():
    results = [{"suite": "tutorials", "name": "tutorial: F-03 loads protea-starter.xlsx", "outcome": "passed"},
               {"suite": "tutorials", "name": "tutorial: M-04 loads broken-load.xlsx", "outcome": "failed", "detail": "x"},
               {"suite": "mcp", "name": "a tool", "outcome": "passed"}]
    card = run_summary.tutorials(results)
    assert card["passed"] == 1 and card["failed"] == 1 and len(card["checks"]) == 2
    assert card["checks"][0]["name"] == "F-03 loads protea-starter.xlsx"
    assert run_summary.tutorials([]) is None


def test_the_full_test_page_shows_a_tutorials_card_and_the_run_has_the_suite():
    text = (REPO / "eaxcli" / "fullreport.py").read_text(encoding="utf-8")
    assert "Tutorials {_state(not bad)}" in text and 'run.get("tutorials")' in text
    run = (REPO / "services" / "api" / "eax" / "testing" / "run.py").read_text(encoding="utf-8")
    assert "tutorial_tests(r, tokens, ids, film=" in run and '"tutorials": "Tutorials"' in run
