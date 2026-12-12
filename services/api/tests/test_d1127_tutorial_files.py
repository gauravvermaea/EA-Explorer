"""The tutorials' Excel files (D1127, phase 2): made by tools/tutorial_files.py from the Protea sample estate, in EA
Explorer's own load format, so the starter loads into a model made from the ArchiMate 4 template and every answer is
true to it."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from eax import sheets as sh
from eax.seed import archimate4 as A

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("tutorial_files", REPO / "tools" / "tutorial_files.py")
F = importlib.util.module_from_spec(spec)
sys.modules["tutorial_files"] = F
spec.loader.exec_module(F)


def test_the_starter_reads_as_our_own_load_format_one_sheet_per_archimate_type():
    book = sh.read(F.starter(), "protea-starter.xlsx")
    names = {n for _c, n, *_ in A.ENTITY_TYPES}
    entity_sheets = [s for s in book["sheets"] if s["name"] != "Relationships"]
    assert all(s["ours"] for s in book["sheets"])
    assert {s["name"] for s in entity_sheets} <= names
    ents, rels = F.estate()
    assert sum(len(s["rows"]) for s in entity_sheets) == len(ents) > 250
    rel = next(s for s in book["sheets"] if s["name"] == "Relationships")
    assert len(rel["rows"]) == len(rels) > 500


def test_every_value_column_relationship_and_parent_is_one_the_template_knows():
    t = F.types()
    kinds = {code for code, *_ in A.REL_TYPES}
    lists = {code: pick for code, _n, dt, pick, *_ in A.ATTRS if dt == "List"}
    ents, rels = F.estate()
    ids = {e["id"] for e in ents}
    names = {e["name"] for e in ents}
    for e in ents:
        assert e["id"].startswith("NEW-") and set(e["values"]) <= set(t[e["type"]]["attrs"]), e["name"]
        assert not e["parent"] or e["parent"] in names
        for a, v in e["values"].items():
            if a in lists:
                assert str(v) in [str(x) for x in A.LISTS[lists[a]]], (e["name"], a, v)
        for (code, attr, mandatory) in ((c, a, m) for c, v in A.MAP.items() for a, m, _s in v):
            if code == e["type"] and mandatory == "Y":
                assert attr in e["values"], (e["name"], attr)
    assert len(ids) == len(ents)
    assert all(k in kinds and s in names and g in names for s, k, g in rels)


def test_the_foundation_answers_come_from_the_same_estate():
    q = F.questions()
    assert set(q) == {"F-04", "F-05", "F-06", "F-07"}
    assert all(answer and answer != "None" for rows in q.values() for _q, _w, answer in rows[:3])
    assert q["F-04"][0][2] == "Head of Claims IT" and q["F-04"][2][2] == "28"
    made = F.files()
    assert {f"files/{t}/{t.lower()}-{k}.xlsx" for t in q for k in ("questions", "answers")} <= set(made)
    for name, data in made.items():
        if name.endswith(".xlsx"):
            assert sh.read(data, name)["sheets"], name


def test_the_six_archimate_domains_add_up_to_the_starter():
    """N-01 to N-06 (phase 3): each domain loads after the ones before it; together they are the whole starter, every
    relationship in exactly one domain, each with both ends loaded by then."""
    ents, rels = F.estate()
    seen_e, seen_r, loaded = [], [], set()
    for tid in F.DOMAIN_STEPS:
        mine, keep = F.domain_step(tid)
        loaded |= {e["name"] for e in mine}
        assert all(s in loaded and g in loaded for s, _k, g in keep), tid
        seen_e += [e["name"] for e in mine]
        seen_r += keep
    assert sorted(seen_e) == sorted(e["name"] for e in ents)
    assert sorted(seen_r) == sorted(rels)


def test_every_later_question_has_an_answer_from_the_estate():
    for tid, rows in F.more_questions().items():
        for question, where, answer in rows:
            assert question and where and answer and answer != "None", (tid, question)


def test_the_files_with_mistakes_carry_the_mistakes_their_lessons_name():
    made = F.files()
    bad = sh.read(made["files/A-02/bad-rows.xlsx"], "bad-rows.xlsx")
    apps = next(s for s in bad["sheets"] if s["name"] == "Application Component")["rows"]
    assert {r.get("name", "") for r in apps} == {"Claims Inbox", "Retiring soon", "Claims Scanner", ""}
    # the mistake is a date that is no date (D1137: a value not on a pick list is only a warning, so it never fails a row)
    lifecycle = {"Production", "Phase In", "Phase Out", "Retiring"}
    soon = [r for r in apps if r.get("name") == "Retiring soon"]
    assert soon and all(r.get("Lifecycle") in lifecycle for r in soon)
    assert any(str(r.get("RetirementDate") or "") == "next year" for r in soon)
    rel = next(s for s in bad["sheets"] if s["name"] == "Relationships")["rows"]
    assert {r["relationship_type"] for r in rel} == {"Serving", "Supports"}
    for name in ("files/A-01/protea-claims-asis.xlsx", "files/R-01/protea-portfolio.xlsx", "files/K-02/obligations.xlsx",
                 "files/C-01/acquired-insurer.xlsx", "files/M-03/delivery-applications.xlsx"):
        assert all(s["ours"] for s in sh.read(made[name], name)["sheets"]), name


def test_no_token_or_password_is_in_a_file():
    for name, data in F.files().items():
        if name.endswith((".http", ".zip")):
            text = data.decode("utf-8", "replace") if name.endswith(".http") else ""
            assert "eaxt_your_token_here" in text or not name.endswith(".http")
            assert "password" not in text.lower()
