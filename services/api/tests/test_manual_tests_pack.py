"""The manual test pack (manual-tests/, owner, 29 Nov 2026, 11:43): manual-tests.xlsx and cases.json are made from
cases.py by tools/manual_tests.py and must be in step with it. Each area stands on its own (14:41: "each manual test
should have its data with it including how to remove it in steps"): every file a step names is in that area's own
folder, every copy of the test model is the same and holds what the set-up steps say, and every area ends with a
Clean up step."""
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
_cs = importlib.util.spec_from_file_location("manual_cases", PACK / "cases.py")
C = importlib.util.module_from_spec(_cs)
_cs.loader.exec_module(C)


def test_the_workbook_and_json_are_in_step_with_cases_py():
    assert (PACK / "cases.json").read_text(encoding="utf-8") == M.as_json(M.cases()), "run python tools/manual_tests.py"
    assert (PACK / "manual-tests.xlsx").is_file()
    from openpyxl import load_workbook
    wb = load_workbook(PACK / "manual-tests.xlsx")
    for area, (_about, steps) in M.cases().items():
        ws = wb[area[:31]]
        assert ws.max_row == 2 + len(steps), area


def test_every_file_a_step_names_is_in_its_own_areas_folder():
    for area, (about, steps) in M.cases().items():
        own = M.FOLDERS[area.split(" ", 1)[0]]
        text = " ".join([about] + [f"{d} {t} {e}" for d, t, e in steps])
        for folder, name in set(re.findall(r"(\d\d-[a-z-]+)\\([\w-]+(?:\.\w+)+)", text)):
            assert folder == own, f"{area} names {folder}\\{name}: an area's test data is in its own folder ({own})"
            assert (PACK / folder / name).is_file(), f"{area} names {folder}\\{name}, which is not in manual-tests/"
        assert "data\\" not in text, f"{area} names the old shared data folder"


def test_every_area_ends_with_its_clean_up():
    for area, (_about, steps) in M.cases().items():
        assert steps[-1][0].startswith("Clean up"), f"{area}: its last step is not Clean up"
        assert sum(1 for d, _t, _e in steps if d.startswith("Clean up")) == 1, area


def _counts(path: Path) -> tuple[int, int, set, list]:
    z = zipfile.ZipFile(path)
    master = list(csv.DictReader(io.StringIO(z.read("master.csv").decode("utf-8"))))
    rows = {m["file"]: list(csv.DictReader(io.StringIO(z.read(m["file"]).decode("utf-8")))) for m in master}
    ents = [r for m in master if m["kind"] == "entities" for r in rows[m["file"]]]
    rels = [r for m in master if m["kind"] == "relationships" for r in rows[m["file"]]]
    return len(ents), len(rels), {r["name"] for r in ents}, rels


def test_every_copy_of_the_test_model_is_the_same_and_holds_what_the_steps_say():
    copies = sorted(PACK.glob(f"*/{C.MODEL_ZIP}"))
    assert len(copies) >= 5, copies
    assert len({p.read_bytes() for p in copies}) == 1, "the copies of the test model differ: copy one over the others"
    entities, rels, names, rel_rows = _counts(copies[0])
    assert C.COUNTS.startswith(f"{entities} entities") and C.COUNTS.endswith(f"{rels} relationships"), (entities, rels)
    for r in rel_rows:
        assert r["source"] in names and r["target"] in names, r
    for area, (_about, steps) in M.cases().items():
        for d, t, e in steps:
            if C.MODEL_ZIP in t:
                assert (PACK / t.replace("\\", "/")).is_file() and f"{entities} entities" in e, (area, d)
