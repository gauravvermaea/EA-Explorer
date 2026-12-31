"""The manual test pack (owner, 29 Nov 2026, 11:43: "make a manual test folder which we will check in ... Each having
it's test data and steps"; 11:45: "Test steps in excel"): manual-tests/manual-tests.xlsx and manual-tests/cases.json,
both made from manual-tests/cases.py, the one list of cases.

    python tools/manual_tests.py            write them
    python tools/manual_tests.py --check    say whether they are in step with cases.py (a test runs it)

The workbook: a How to use sheet, a Summary sheet that counts each sheet's results by itself, and one sheet per area
with each step's id, what to do, the test data, what should happen, and columns for the result (a drop-down: Pass,
Fail, Blocked, Not run), notes, who tested and when. Needs openpyxl (the api image has it).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "manual-tests"
RESULTS = ("Pass", "Fail", "Blocked", "Not run")
# each area's folder in manual-tests/: its STEPS.md (made here) and its test data, if it has any
FOLDERS = {"00": "00-setup", "01": "01-discovery", "02": "02-site-mirror", "03": "03-dr", "04": "04-monte-carlo",
           "05": "05-ai-mcp", "06": "06-scenario-planning", "07": "07-upgrade", "08": "08-cloud", "09": "09-deploy-page",
           "10": "10-website-and-search", "11": "11-other-manual-checks",
           "12": "12-workflows", "13": "13-how-do-i-by-hand", "14": "14-changes-for-everyone",
           "15": "15-offline-install-pack", "16": "16-linux-server", "17": "17-upgrading", "18": "18-backing-up",
           "19": "19-restoring", "20": "20-day-to-day-tutorials"}   # D1377


def cases() -> dict:
    """The manual test steps, read from manual-tests/cases.py (the one place they are written)."""
    spec = importlib.util.spec_from_file_location("manual_cases", PACK / "cases.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CASES


def as_json(c: dict) -> str:
    """cases.json (pure): every area and its steps with their ids (the area's number and the step's: 01-03)."""
    out = []
    for area, (about, steps) in c.items():
        num = area.split(" ", 1)[0]
        out.append({"area": area, "about": about, "steps": [
            {"id": f"{num}-{i:02d}", "do": do, "data": data, "expect": expect} for i, (do, data, expect) in enumerate(steps, 1)]})
    return json.dumps({"about": "Made by tools/manual_tests.py from manual-tests/cases.py: change it there.",
                       "results": list(RESULTS), "areas": out}, indent=1, ensure_ascii=False) + "\n"


def steps_md(area: str, about: str, steps: list) -> str:
    """An area's STEPS.md (pure): the same steps as its sheet in manual-tests.xlsx, to read beside its test data."""
    num = area.split(" ", 1)[0]
    lines = [f"# {area}", "", about, "", "Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx "
             "or on System admin > Self-test > Manual tests.", ""]
    for i, (do, data, expect) in enumerate(steps, 1):
        lines += [f"## {num}-{i:02d}", "", f"**Do:** {do}", ""]
        if data:
            lines += [f"**Test data:** {data}", ""]
        lines += [f"**Should happen:** {expect}", ""]
    return "\n".join(lines)


SITE_PAGE = ROOT / "docs" / "site" / "platform" / "manual-tests.md"


def site_md(c: dict) -> str:
    """The website's page of the manual tests (pure; D1200, owner, 15 Dec 2026, 11:35: "manual tests on site"): every
    area and step as on the sheets, with the platform pages' sections (a worked example, what can go wrong, read next)."""
    steps = sum(len(s) for _a, s in c.values())
    lines = ["---", "title: Manual tests", (f"summary: What the automated tests cannot do, by hand: {len(c)} areas, {steps} steps, "
              "each area with its own test data and its own clean-up."), "group: The code", "roles: platform-developer", "---", "",
             "## Why by hand", "",
             ("Some things need people, phones, other apps, two sites at once, a real cloud or your own AI over MCP. Those are "
             "tested by hand, from the manual test pack in the repository's manual-tests folder: one sheet per area in "
             "manual-tests.xlsx, and the same steps here."), "",
             "## How to run them", "",
             ("Do 00 Setup first, then any area in any order. Each area loads its own test data into a model or project of its "
             "own, named for the area, and its last step removes everything it made. Record each step's result (Pass, Fail, "
             "Blocked, Not run) on System Admin › Tools › Self-test › Manual tests, or in manual-tests.xlsx."), "",
             "## The areas", ""]
    for area, (about, st) in c.items():
        num = area.split(" ", 1)[0]
        lines += [f"### {area}", "", about, ""]
        for i, (do, data, expect) in enumerate(st, 1):
            lines.append(f"{i}. **{num}-{i:02d}** {do}" + (f" Test data: {data}." if data else "") + f" Should happen: {expect}")
        lines.append("")
    lines += ["## A worked example", "",
              ("Before a release: sign in (00 Setup), then 07 Upgrade's steps one by one. Step 07-09 runs eax test lifecycle; "
              "its report says each scenario passed. Record Pass on the Manual tests tab, then do its Clean up step."), "",
              "## If something goes wrong", "",
              ("Record Fail with what you saw in Notes, then do the area's Clean up step anyway, so the next area starts clean. "
              "A step that cannot be done (no second machine, no cloud account) is Blocked, with why."), "",
              "## Read next", "", "- [[test-it]]", "- [[run-the-self-test]]", "- [[run-the-lifecycle-test]]", ""]
    return "\n".join(lines)


def workbook(c: dict):
    """The manual test pack as an Excel workbook: one row per step, with a result column to choose from and the notes."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    head_fill, head_font = PatternFill("solid", fgColor="1F4E79"), Font(bold=True, color="FFFFFF")
    wrap = Alignment(wrap_text=True, vertical="top")
    wb = Workbook()
    how = wb.active
    how.title = "How to use"
    for line in ["EA Explorer: manual tests", "",
                 "Each sheet is one area. Do 00 Setup first (sign in, connect your AI), then any area, its steps in order.",
                 "Each area stands on its own: its test data is in its own folder (manual-tests\\NN-name, named in the sheet's first line),",
                 "its first steps (Set up) load that data into a model or project of its own, and its last step (Clean up) removes what it made.",
                 "For each step pick a Result (Pass, Fail, Blocked, Not run), write what you saw in Notes, your name and the date.",
                 "The Summary sheet counts the results by itself. Commit the workbook with your results, or send it back.",
                 "Made by tools/manual_tests.py from manual-tests/cases.py: new cases go there, then run it again."]:
        how.append([line])
    how["A1"].font = Font(bold=True, size=14)
    how.column_dimensions["A"].width = 120
    summ = wb.create_sheet("Summary")
    summ.append(["Area", "Steps", *RESULTS, "Not filled in"])
    for cell in summ[1]:
        cell.fill, cell.font = head_fill, head_font
    dv_list = '"' + ",".join(RESULTS) + '"'
    for area, (about, steps) in c.items():
        num = area.split(" ", 1)[0]
        ws = wb.create_sheet(area[:31])
        ws.append([about])
        ws["A1"].font = Font(italic=True)
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=9)
        ws["A1"].alignment = wrap
        ws.row_dimensions[1].height = 45
        ws.append(["Id", "What to do", "Test data", "What should happen", "Result", "Notes", "Tested by", "Date"])
        for cell in ws[2]:
            cell.fill, cell.font = head_fill, head_font
        for i, (do, data, expect) in enumerate(steps, 1):
            ws.append([f"{num}-{i:02d}", do, data, expect, "", "", "", ""])
            for cell in ws[ws.max_row]:
                cell.alignment = wrap
        for col, w in zip("ABCDEFGH", (8, 60, 26, 55, 11, 40, 14, 12)):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "B3"
        dv = DataValidation(type="list", formula1=dv_list, allow_blank=True)
        ws.add_data_validation(dv)
        last = 2 + len(steps)
        dv.add(f"E3:E{last}")
        ref = f"'{ws.title}'!E3:E{last}"
        summ.append([area, len(steps), *[f'=COUNTIF({ref},"{r}")' for r in RESULTS], f'=COUNTBLANK({ref})'])
    n = summ.max_row
    summ.append(["Total", f"=SUM(B2:B{n})", *[f"=SUM({c}2:{c}{n})" for c in "CDEF"], f"=SUM(G2:G{n})"])
    summ[summ.max_row][0].font = Font(bold=True)
    for col, w in zip("ABCDEFG", (30, 8, 8, 8, 9, 9, 14)):
        summ.column_dimensions[col].width = w
    return wb


def main(argv: list[str]) -> int:
    """Makes manual-tests/cases.json and the workbook from cases.py, or with --check says whether they are in step; the exit code."""
    c = cases()
    js = as_json(c)
    if "--check" in argv:
        now = (PACK / "cases.json").read_text(encoding="utf-8") if (PACK / "cases.json").exists() else ""
        ok = now == js and (PACK / "manual-tests.xlsx").exists() and all(
            (PACK / FOLDERS[a.split(" ", 1)[0]] / "STEPS.md").is_file()
            and (PACK / FOLDERS[a.split(" ", 1)[0]] / "STEPS.md").read_text(encoding="utf-8") == steps_md(a, ab, st)
            for a, (ab, st) in c.items()) and SITE_PAGE.is_file() and SITE_PAGE.read_text(encoding="utf-8") == site_md(c)
        print("The manual test pack is in step with cases.py." if ok else "Out of step: run python tools/manual_tests.py")
        return 0 if ok else 1
    (PACK / "cases.json").write_text(js, encoding="utf-8", newline="\n")
    workbook(c).save(PACK / "manual-tests.xlsx")
    for area, (about, steps) in c.items():
        d = PACK / FOLDERS[area.split(" ", 1)[0]]
        d.mkdir(exist_ok=True)
        (d / "STEPS.md").write_text(steps_md(area, about, steps), encoding="utf-8", newline="\n")
    SITE_PAGE.write_text(site_md(c), encoding="utf-8", newline="\n")
    steps = sum(len(s) for _a, s in c.values())
    print(f"Wrote manual-tests/manual-tests.xlsx, cases.json and the website's page: {len(c)} areas, {steps} steps.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
