"""The tutorials' Excel files, made from EA Explorer's own sample data (D1127, phase 2).

    python tools/tutorial_files.py [--to ../EA-Explorer-Tutorials]     writes files/<id>/ in the tutorials repository

The tutorials (tools/tutorials.py) start from the Protea Insurance sample estate: the same invented insurer as the demo
model "Protea Insurance (demo estate)" (eax/seed/demo_estate.py), on the ArchiMate 4 metamodel (eax/seed/archimate4.py).
Making the files from that data, not by hand, keeps them loadable into a model made from the ArchiMate 4 template and
keeps every answer true to what the learner sees.

protea-starter.xlsx is the estate in EA Explorer's own load format (eax/sheets.py): a sheet per entity type, row 1 the
column names, row 2 the field codes, then the rows; a Relationships sheet; a Read me sheet (which a load skips). Every
entity has a provisional ID (NEW-<prefix>-<n>), so a parent or a relationship end names it before it is loaded (D197).
The types EA Explorer adds to ArchiMate 4 for its own views (risks, epics, data domains...) are left out: the
starter is ArchiMate 4 only. The question and answer files of the Foundation tutorials are worked out from the same
data. Needs openpyxl (in the API's image; pip install openpyxl to run it on the machine).
"""

from __future__ import annotations

import io
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services" / "api"))

from eax.seed import archimate4 as A  # the API's own seed data
from eax.seed import demo_estate as D

MODEL = "Protea Insurance (tutorials)"
FONT = "Arial"


# ---------------------------------------------------------------- the estate, as the starter holds it
def types() -> dict[str, dict]:
    """The ArchiMate 4 entity types: code -> name, prefix and the attributes that apply to it."""
    mapped = {t: [a for a, _m, _s in v] for t, v in A.MAP.items()}
    return {code: {"name": name, "prefix": prefix, "attrs": list(dict.fromkeys(mapped.get(code, [])))}
            for code, name, _domain, _aspect, prefix in A.ENTITY_TYPES}


def estate() -> tuple[list[dict], list[tuple[str, str, str]]]:
    """The entities (type, name, description, parent, values, provisional ID) and relationships of the starter."""
    t = types()
    attr_type = {code: dt for code, _n, dt, *_ in A.ATTRS}
    ents, seq = [], Counter()
    for code, name, desc, parent, values in D.E:
        if code not in t:
            continue
        seq[code] += 1
        keep = {a: v for a, v in values.items() if a in t[code]["attrs"]
                and not (attr_type[a] == "URL" and ("{entity:" in str(v) or str(v).startswith("#/")))}
        ents.append({"type": code, "name": name, "description": desc, "parent": parent, "values": keep,
                     "id": f"NEW-{t[code]['prefix']}-{seq[code]:04d}"})
    names = {e["name"] for e in ents}
    for e in ents:
        if e["parent"] and e["parent"] not in names:
            e["parent"] = ""
    rels = [(s, k, g) for s, k, g in D.R if s in names and g in names]
    return ents, rels


# ---------------------------------------------------------------- the workbooks
def _book():
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    return wb


def _style_header(ws, width: dict[int, int] | None = None) -> None:
    from openpyxl.styles import Alignment, Font, PatternFill
    for cell in ws[1]:
        cell.font = Font(name=FONT, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F5C99")
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name=FONT)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for col, w in (width or {}).items():
        ws.column_dimensions[ws.cell(1, col).column_letter].width = w
    ws.freeze_panes = "A3" if ws.max_row > 1 and ws.cell(2, 1).value == "guid" else "A2"


def _read_me(wb, lines: list[str]) -> None:
    from openpyxl.styles import Font
    ws = wb.create_sheet("Read me", 0)
    for i, line in enumerate(lines, 1):
        ws.cell(i, 1, line).font = Font(name=FONT, bold=i == 1, size=14 if i == 1 else 11)
    ws.column_dimensions["A"].width = 120


def _bytes(wb) -> bytes:
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def starter() -> bytes:
    """protea-starter.xlsx: the estate in EA Explorer's load format."""
    t = types()
    ents, rels = estate()
    by_name = {e["name"]: e for e in ents}
    wb = _book()
    _read_me(wb, [
        "Protea Insurance: the starter model for the EA Explorer tutorials",
        "",
        "An invented South African insurer, on ArchiMate 4: motivation, strategy, business, application, technology,",
        "implementation and migration. Any likeness to a real company, product or person is by chance.",
        "",
        (f"{len(ents)} entities on {len({e['type'] for e in ents})} sheets (one per entity type) and {len(rels)} "
         "relationships on the Relationships sheet."),
        "",
        "To load it (tutorial F-03): make a model from the ArchiMate 4 template, open it, Import and export, and upload",
        "this file. The preview shows every row as new; load it, then commit your changes.",
        "",
        "Row 1 of each sheet names the columns; row 2 holds the field codes EA Explorer reads (leave it as it is).",
        "The IDs that start with NEW- are provisional: EA Explorer gives each entity its own ID when it is loaded.",
        "",
        "EA Explorer tutorials, https://github.com/gauravvermaea/EA-Explorer-Tutorials (CC BY 4.0).",
    ])
    for code in sorted({e["type"] for e in ents}, key=lambda c: t[c]["name"]):
        rows = [e for e in ents if e["type"] == code]
        attrs = [a for a in t[code]["attrs"] if any(a in e["values"] for e in rows)]
        names = {c: n for c, n, *_ in A.ATTRS}
        ws = wb.create_sheet(t[code]["name"][:31])
        ws.append(["GUID", "ID", "Name", "Description", "Parent ID", "Tags"] + [names[a] for a in attrs] + ["Delete"])
        ws.append(["guid", "display_id", "name", "description", "parent", "tags"] + attrs + ["delete"])
        for e in rows:
            parent = by_name[e["parent"]]["id"] if e["parent"] else ""
            ws.append(["", e["id"], e["name"], e["description"], parent, ""] + [e["values"].get(a, "") for a in attrs] + [""])
        ws.row_dimensions[2].hidden = True
        _style_header(ws, {2: 16, 3: 34, 4: 60, 5: 16})
    ws = wb.create_sheet("Relationships")
    ws.append(["GUID", "Source ID", "Relationship type", "Target ID", "Name", "Source name", "Target name", "Delete"])
    ws.append(["guid", "source", "relationship_type", "target", "name", "_source_name", "_target_name", "delete"])
    for s, k, g in rels:
        ws.append(["", by_name[s]["id"], k, by_name[g]["id"], "", s, g, ""])
    ws.row_dimensions[2].hidden = True
    _style_header(ws, {2: 16, 3: 18, 4: 16, 6: 36, 7: 36})
    return _bytes(wb)


# ---------------------------------------------------------------- the Foundation questions, answered from the estate
def _apps(ents: list[dict]) -> list[dict]:
    return [e for e in ents if e["type"] == "ApplicationComponent"]


def _related(rels, name: str, kinds: set[str] | None = None, incoming: bool | None = None) -> list[str]:
    out = []
    for s, k, g in rels:
        if kinds and k not in kinds:
            continue
        if s == name and incoming is not True:
            out.append(f"{k} to {g}" if incoming is None else g)
        elif g == name and incoming is not False:
            out.append(f"{k} from {s}" if incoming is None else s)
    return sorted(out)


def _join(items: list[str]) -> str:
    return "; ".join(items) if items else "None"


def questions() -> dict[str, list[tuple[str, str, str]]]:
    """Each Foundation tutorial's questions: (question, where to look, answer)."""
    ents, rels = estate()
    apps = _apps(ents)
    by = {e["name"]: e for e in ents}
    vendors = Counter(a["values"].get("Vendor") for a in apps if a["values"].get("Vendor") not in (None, "", "In-house"))
    shared = sorted(v for v, n in vendors.items() if n > 1)
    shared_apps = {v: sorted(a["name"] for a in apps if a["values"].get("Vendor") == v) for v in shared}
    caps = [e for e in ents if e["type"] == "Capability"]
    cap_parent = next((c for c in caps if c["parent"]), None)
    prod_saas = sorted(a["name"] for a in apps if a["values"].get("Lifecycle") == "Production" and a["values"].get("Hosting") == "SaaS")
    both2 = sorted(a["name"] for a in apps if a["values"].get("FunctionalFit") == 2 and a["values"].get("TechnicalFit") == 2)
    dearest = max(apps, key=lambda a: a["values"].get("AnnualCost", 0))
    finance = sorted(a["name"] for a in apps if a["values"].get("Owner") == "Head of Finance IT")
    phase_out = sorted(a["name"] for a in apps if a["values"].get("Lifecycle") == "Phase Out")
    linked = {s for s, _k, _g in rels} | {g for _s, _k, g in rels}
    alone = sorted(e["name"] for e in ents if e["name"] not in linked)
    eliminate = sorted(a["name"] for a in apps if a["values"].get("TimeClassification") == "Eliminate")
    cp = "Claims Platform"
    return {
        "F-04": [
            (f"Who owns the {cp}?", f"Search for {cp} (press /), open it, read Owner.", by[cp]["values"]["Owner"]),
            ("What is the lifecycle of the Policy Administration System?", "Open it; Lifecycle.",
             by["Policy Administration System"]["values"]["Lifecycle"]),
            ("How many application components does the model hold?", "The model's Content: filter the type Application Component.",
             str(len(apps))),
            ("Which vendor supplies more than one application, and which ones?",
             "Search everything for the vendor's name, or sort the application components by Vendor.",
             _join([f"{v}: {', '.join(shared_apps[v])}" for v in shared])),
            (f"What is {cap_parent['name']} part of?" if cap_parent else "Which capability has a parent?",
             "Open the capability; its Parent.", cap_parent["parent"] if cap_parent else "None"),
            (f"Which relationships does the {cp} have?", f"Right-click {cp}, open its relationships.",
             _join(_related(rels, cp))),
        ],
        "F-05": [
            (f"In the VP-11 Application Cooperation view, which applications send information to the {cp}?",
             "Views, Standard views, VP-11; look at the flows into it.",
             _join(_related(rels, cp, {"Flow"}, incoming=True))),
            (f"In the same view, where does the {cp} send information?", "The flows out of it.",
             _join(_related(rels, cp, {"Flow"}, incoming=False))),
            (f"In the VP-02 Application Structure view, which data does the {cp} use?", "Views, Standard views, VP-02.",
             _join(_related(rels, cp, {"Access"}, incoming=False))),
            (f"In the VP-08 Application Usage view, what does the {cp} serve?", "Views, Standard views, VP-08.",
             _join(_related(rels, cp, {"Serving"}, incoming=False))),
        ],
        "F-06": [
            ("In SR-01 Application portfolio inventory, which applications are in Production and hosted as SaaS?",
             "Reports, SR-01: the row Production, the column SaaS.", _join(prod_saas)),
            ("In SR-18 Application TIME quadrant, which applications have a functional fit of 2 and a technical fit of 2?",
             "Reports, SR-18: the cell where both are 2.", _join(both2)),
            ("Which applications are marked Eliminate?", "SR-01 or SR-18: the TIME classification.", _join(eliminate)),
            ("Which application costs the most each year, and how much?", "SR-01: sort by annual cost.",
             f"{dearest['name']}: {dearest['values']['AnnualCost']:,} (USD)".replace(",", " ")),
        ],
        "F-07": [
            ("Ask: Which applications does the Head of Finance IT own?", "Check the answer against the model.", _join(finance)),
            ("Ask: Which applications are being phased out?", "Lifecycle Phase Out.", _join(phase_out)),
            (f"Ask: What is the {cp} connected to?", "Its relationships.", _join(_related(rels, cp))),
            ("Ask: Which entities have no relationships at all?", "An AI answer worth checking: compare with this list.",
             _join(alone)),
        ],
    }


def question_book(tid: str, title: str, rows: list[tuple[str, str, str]], answers: bool) -> bytes:
    wb = _book()
    ws = wb.create_sheet("Answers" if answers else "Questions")
    if answers:
        ws.append(["No", "Question", "Answer", "Where to find it"])
        for i, (q, where, a) in enumerate(rows, 1):
            ws.append([i, q, a, where])
    else:
        ws.append(["No", "Question", "Where to look", "Your answer"])
        for i, (q, where, _a) in enumerate(rows, 1):
            ws.append([i, q, where, ""])
    _style_header(ws, {1: 6, 2: 60, 3: 60, 4: 50})
    _read_me(wb, [f"{tid} {title}: {'the answers' if answers else 'questions'}",
                  "",
                  f"Answered from the Protea Insurance starter model ({MODEL}) as loaded in tutorial F-03.",
                  "Write your answers first, then compare." if not answers else "Compare with what you wrote.",
                  "",
                  "EA Explorer tutorials, https://github.com/gauravvermaea/EA-Explorer-Tutorials (CC BY 4.0)."])
    return _bytes(wb)


TITLES = {"F-04": "Search and navigate a model", "F-05": "Read a view", "F-06": "Run your first reports",
          "F-07": "Ask the AI about a model"}


def files() -> dict[str, bytes]:
    """Every file this makes, by its path in the tutorials repository."""
    out = {"files/F-03/protea-starter.xlsx": starter()}
    for tid, rows in questions().items():
        low = tid.lower()
        out[f"files/{tid}/{low}-questions.xlsx"] = question_book(tid, TITLES[tid], rows, answers=False)
        out[f"files/{tid}/{low}-answers.xlsx"] = question_book(tid, TITLES[tid], rows, answers=True)
    return out


def main(argv: list[str]) -> int:
    to = Path(argv[argv.index("--to") + 1]) if "--to" in argv else ROOT.parent / "EA-Explorer-Tutorials"
    if not (to / "catalogue.json").is_file():
        print(f"No tutorials repository at {to} (no catalogue.json).")
        return 1
    made = files()
    for rel, data in made.items():
        (to / rel).parent.mkdir(parents=True, exist_ok=True)
        (to / rel).write_bytes(data)
    print(f"{len(made)} file(s) written in {to / 'files'}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
