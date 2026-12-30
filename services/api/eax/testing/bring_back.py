"""A self-test run brought back from its kept report, so `eax test failed` can repeat it after a clean restart (D1352).

The owner, 29 Dec 2026, 17:32: eax clean-restart-full-test --failed stopped at once with "No full test to go on from".
The clean restart's cleanup moves work/tests into the logs folder's backups (D1258) and wipes the databases, the
self-test's results with them, so neither the full test's summary nor the self-test run it names was there to go on
from. eax puts the full test's summary and the self-test's report back into work/tests; this puts the run back into the
results database from its report.xlsx (the Results sheet: every check's suite, name and outcome), with the test data's
id read from the names, and `eax test failed` repeats it as it would any run."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from sqlalchemy import text

from . import store

SHEET = "Results"
_SID = re.compile(r"self_test_([0-9a-f]{12})")
CLOSED = ("passed", "failed", "error", "stopped")


def read(folder: Path) -> dict[str, Any] | None:
    """The run's summary.json and the rows of its report.xlsx (pure but for reading); None when either is missing."""
    summary, book = folder / "summary.json", folder / "report.xlsx"
    if not summary.is_file() or not book.is_file():
        return None
    try:
        s = json.loads(summary.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    from openpyxl import load_workbook
    wb = load_workbook(book, read_only=True)
    try:
        if SHEET not in wb.sheetnames:
            return None
        rows = list(wb[SHEET].iter_rows(values_only=True))
    finally:
        wb.close()
    return {"summary": s if isinstance(s, dict) else {}, "rows": results(rows)}


def results(rows: list[tuple]) -> list[dict[str, str]]:
    """The checks in the Results sheet's rows (its first row names the columns) (pure)."""
    if not rows:
        return []
    head = [str(c or "").strip().lower() for c in rows[0]]
    try:
        si, ni, oi = head.index("suite"), head.index("check"), head.index("outcome")
    except ValueError:
        return []
    di = head.index("details") if "details" in head else None
    out = []
    for r in rows[1:]:
        if not r or len(r) <= max(si, ni, oi):
            continue
        outcome = str(r[oi] or "").strip().lower()
        if outcome not in store.OUTCOMES or not r[si] or not r[ni]:
            continue
        out.append({"suite": str(r[si]), "name": str(r[ni]), "outcome": outcome,
                    "detail": str(r[di] or "") if di is not None and len(r) > di else ""})
    return out


def sid_of(rows: list[dict[str, str]]) -> str:
    """The run's test data id, as its names carry it (self_test_<12 hex>_...) (pure); "" when none does."""
    for r in rows:
        m = _SID.search(r["name"])
        if m:
            return m.group(1)
    return ""


def into_db(conn, results_dir: Path, folder: str) -> int | None:
    """The run of work/tests/<folder> in the results database: the one already there, else brought back from its
    report (a new run, closed as it ended, its checks as they ended). None when there is nothing to bring back."""
    got = conn.execute(text("SELECT id FROM tests.test_runs WHERE folder = :f AND state = ANY(:closed) "
                            "ORDER BY id DESC LIMIT 1"), {"f": folder, "closed": list(CLOSED)}).scalar()
    if got:
        return int(got)
    rep = read(Path(results_dir) / folder)
    if not rep or not rep["rows"]:
        return None
    s = rep["summary"]
    suites = [x for x in (s.get("suites") or []) if x in store.SUITES] or list(store.SUITES)
    run_id = store.create_run(conn, "eax test full --failed", "eax", suites, folder, str(s.get("version") or ""),
                              "smoke" if s.get("level") == "smoke" else "detailed")
    for r in rep["rows"]:
        store.add_result(conn, run_id, r["suite"], r["name"], r["outcome"], r["detail"])
    sid = sid_of(rep["rows"])
    if sid:
        store.set_fixture_ids(conn, run_id, {"sid": sid})
    state = s.get("state") if s.get("state") in CLOSED else "failed"
    store.set_state(conn, run_id, state=state,
                    message=f"brought back from {folder}/report.xlsx after a clean restart (run {s.get('run', '?')} then)")
    return run_id
