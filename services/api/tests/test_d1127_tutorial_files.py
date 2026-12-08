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
    assert set(made) == {"files/F-03/protea-starter.xlsx"} | {f"files/{t}/{t.lower()}-{k}.xlsx" for t in q
                                                               for k in ("questions", "answers")}
    for name, data in made.items():
        assert sh.read(data, name)["sheets"], name
