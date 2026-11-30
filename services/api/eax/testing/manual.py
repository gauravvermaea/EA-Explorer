"""The manual tests on the Self-test page (owner, 29 Nov 2026, 11:46: "In the platform on test tab, add ability to
download these test and record results on the platform itself").

The cases are the repository's manual test pack (manual-tests/cases.json, made from manual-tests/cases.py by
tools/manual_tests.py), mounted read only at /data/manual-tests. Each result a person records is one row of
tests.manual_results (migration 0130): the case, Pass, Fail, Blocked or Not run, their notes, who and when, and the
release it was tested on; the newest row of a case is its result, the older ones its history. Rows only: who may
record is the API's (system.operate), what a result means is the person's.
"""

from __future__ import annotations

import io
import json
import os
import zipfile
from pathlib import Path

from sqlalchemy import text

PACK = Path(os.environ.get("EAX_MANUAL_TESTS_DIR", "/data/manual-tests"))
RESULTS = ("Pass", "Fail", "Blocked", "Not run")
MAX_NOTES = 4000


def pack_here() -> bool:
    """Whether the manual test pack is mounted (manual-tests/cases.json)."""
    return (PACK / "cases.json").is_file()


def cases() -> dict:
    """The pack's areas and steps (cases.json); empty when the pack is not mounted."""
    if not pack_here():
        return {"areas": [], "results": list(RESULTS)}
    return json.loads((PACK / "cases.json").read_text(encoding="utf-8"))


def _ids(c: dict) -> set[str]:
    """Every step's id in the pack."""
    return {s["id"] for a in c.get("areas", []) for s in a["steps"]}


def latest(conn) -> dict[str, dict]:
    """Each case's newest result, with how many were recorded before it."""
    rows = conn.execute(text("""
        SELECT DISTINCT ON (case_id) case_id, result, notes, tested_by, tested_at, version,
               count(*) OVER (PARTITION BY case_id) AS times
          FROM tests.manual_results ORDER BY case_id, tested_at DESC, id DESC""")).mappings().all()
    return {r["case_id"]: dict(r) for r in rows}


def history(conn, case_id: str, limit: int = 20) -> list[dict]:
    """One step's results, newest first."""
    return [dict(r) for r in conn.execute(text("""SELECT result, notes, tested_by, tested_at, version FROM tests.manual_results
                                                   WHERE case_id = :c ORDER BY tested_at DESC, id DESC LIMIT :n"""),
                                          {"c": case_id, "n": limit}).mappings().all()]


def listing(conn) -> dict:
    """The areas with their steps and each step's newest result, and the counts by result."""
    c = cases()
    last = latest(conn) if pack_here() else {}
    counts = dict.fromkeys(RESULTS, 0)
    counts["not filled in"] = 0
    for a in c.get("areas", []):
        for s in a["steps"]:
            s["last"] = last.get(s["id"])
            counts[s["last"]["result"] if s["last"] else "not filled in"] += 1
    return {"pack": pack_here(), "areas": c.get("areas", []), "results": list(RESULTS), "counts": counts}


def record(conn, case_id: str, result: str, notes: str, who: str, version: str) -> dict:
    """One result for one step (a new row: the history is kept)."""
    from ..metamodel_edit import EditError
    if not pack_here():
        raise EditError("The manual test pack is not here (manual-tests, mounted at /data/manual-tests).", 404)
    if case_id not in _ids(cases()):
        raise EditError(f"There is no manual test step {case_id}.", 404)
    if result not in RESULTS:
        raise EditError(f"The result is one of {', '.join(RESULTS)}.")
    notes = (notes or "").strip()
    if len(notes) > MAX_NOTES:
        raise EditError(f"Notes up to {MAX_NOTES} characters.")
    conn.execute(text("""INSERT INTO tests.manual_results (case_id, result, notes, tested_by, version)
                         VALUES (:c, :r, :n, :w, :v)"""), {"c": case_id, "r": result, "n": notes, "w": who[:200], "v": version[:40]})
    return {"case": case_id, "result": result, "last": latest(conn).get(case_id)}


def workbook(conn) -> bytes:
    """The steps as an Excel workbook with each step's newest result filled in (the same shape as manual-tests.xlsx)."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    data = listing(conn)
    fill, font, wrap = PatternFill("solid", fgColor="1F4E79"), Font(bold=True, color="FFFFFF"), Alignment(wrap_text=True, vertical="top")
    wb = Workbook()
    summ = wb.active
    summ.title = "Summary"
    summ.append(["Area", "Steps", *RESULTS, "Not filled in"])
    for c in summ[1]:
        c.fill, c.font = fill, font
    for area in data["areas"]:
        ws = wb.create_sheet(area["area"][:31])
        ws.append([area["about"]])
        ws.append(["Id", "What to do", "Test data", "What should happen", "Result", "Notes", "Tested by", "Date", "Release"])
        for c in ws[2]:
            c.fill, c.font = fill, font
        for s in area["steps"]:
            last = s.get("last") or {}
            ws.append([s["id"], s["do"], s["data"], s["expect"], last.get("result", ""), last.get("notes", ""),
                       last.get("tested_by", ""), str(last.get("tested_at") or "")[:16], last.get("version", "")])
            for c in ws[ws.max_row]:
                c.alignment = wrap
        for col, w in zip("ABCDEFGHI", (8, 60, 26, 55, 11, 40, 14, 17, 10), strict=True):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "B3"
        dv = DataValidation(type="list", formula1='"' + ",".join(RESULTS) + '"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"E3:E{2 + len(area['steps'])}")
        got = [(s.get("last") or {}).get("result") for s in area["steps"]]
        summ.append([area["area"], len(area["steps"]), *[got.count(r) for r in RESULTS], got.count(None)])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def pack_zip(conn) -> bytes:
    """The whole pack (its test data, prompts and steps) as one zip, the workbook with this site's results in it."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and f.name != "manual-tests.xlsx":
                z.write(f, f"manual-tests/{f.relative_to(PACK).as_posix()}")
        z.writestr("manual-tests/manual-tests.xlsx", workbook(conn))
    return buf.getvalue()
