"""The manual test pack (manual-tests/, owner, 29 Nov 2026, 11:43): manual-tests.xlsx and cases.json are made from
cases.py by tools/manual_tests.py and must be in step with it; every file a step names is in the pack; the test model
holds what 00 Setup says it holds."""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import re
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACK = REPO / "manual-tests"
_spec = importlib.util.spec_from_file_location("manual_tests", REPO / "tools" / "manual_tests.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def test_the_workbook_and_json_are_in_step_with_cases_py():
    assert (PACK / "cases.json").read_text(encoding="utf-8") == M.as_json(M.cases()), "run python tools/manual_tests.py"
    assert (PACK / "manual-tests.xlsx").is_file()
    from openpyxl import load_workbook
    wb = load_workbook(PACK / "manual-tests.xlsx")
    for area, (_about, steps) in M.cases().items():
        ws = wb[area[:31]]
        assert ws.max_row == 2 + len(steps), area


def test_every_file_a_step_names_is_in_the_pack():
    text = json.dumps(json.loads((PACK / "cases.json").read_text(encoding="utf-8")))
    for rel in set(re.findall(r"(\d\d-[a-z-]+\\\\[\w-]+(?:\.\w+)+|data\\\\[\w-]+(?:\.\w+)+)", text)):
        assert (PACK / rel.replace("\\\\", "/")).exists(), f"a step names {rel}, which is not in manual-tests/"


def test_the_test_model_holds_what_setup_says():
    z = zipfile.ZipFile(PACK / "data" / "protea-claims-model.zip")
    master = list(csv.DictReader(io.StringIO(z.read("master.csv").decode("utf-8"))))
    entities = sum(len(list(csv.DictReader(io.StringIO(z.read(m["file"]).decode("utf-8"))))) for m in master if m["kind"] == "entities")
    rels = sum(len(list(csv.DictReader(io.StringIO(z.read(m["file"]).decode("utf-8"))))) for m in master if m["kind"] == "relationships")
    setup = M.cases()["00 Setup"][1]
    said = " ".join(e for _d, _t, e in setup)
    assert f"{entities} entities" in said and f"{rels} relationships" in said, (entities, rels)
    names = {r["name"] for m in master if m["kind"] == "entities" for r in csv.DictReader(io.StringIO(z.read(m["file"]).decode("utf-8")))}
    for m in master:
        if m["kind"] == "relationships":
            for r in csv.DictReader(io.StringIO(z.read(m["file"]).decode("utf-8"))):
                assert r["source"] in names and r["target"] in names, r
