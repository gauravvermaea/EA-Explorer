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
    """A tutorial's questions workbook: what to find in the model, with the answers in their own file."""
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


# ---------------------------------------------------------------- the other paths' files (D1127, phases 3 to 10)
DOMAIN_STEPS = {"N-01": ("Strategy",), "N-02": ("Business", "Common"), "N-03": ("Application",), "N-04": ("Technology",),
          "N-05": ("Motivation",), "N-06": ("Implementation & Migration",)}
DOMAIN_FILE = {"N-01": "protea-strategy.xlsx", "N-02": "protea-business.xlsx", "N-03": "protea-applications.xlsx",
              "N-04": "protea-technology.xlsx", "N-05": "protea-motivation.xlsx", "N-06": "protea-workpackages.xlsx"}
PRACTICE = "Protea ArchiMate practice"
# M-07 (D1303): the rows to paste into the grid, in the columns it shows (Name, Description, Owner, Channel Kind)
M07_HEADERS = ("Name", "Description", "Owner", "Channel Kind")
M07_ROWS = (("Call Centre", "Claims lodged by phone with an agent", "Customer Service", "Phone"),
            ("Broker Portal", "Claims lodged by brokers for their clients", "Broker Relations", "Broker"),
            ("Branch Counter", "Claims lodged in person at a branch", "Branch Network", "In person"),
            ("Email", "Claims sent to the claims mailbox", "Customer Service", "Digital"),
            ("USSD", "Claims started from a basic phone menu", "Digital Channels", "Digital"),
            ("Fax Line", "Claims faxed by older brokers", "Broker Relations", "Fax"))
M07_WRONG = "Fax Line"            # its channel kind, Fax, is not in the list: refused when saved, put right as Phone


def load_book(ents: list[dict], rels: list[tuple[str, str, str]], title: str, lines: list[str],
              extra_rows: dict[str, list[list]] | None = None) -> bytes:
    """A workbook in EA Explorer's load format: a sheet per type, a Relationships sheet. A relationship end or a parent
    in this file is named by its provisional ID; one already in the model, by its name (a load finds the one entity
    with that name, D197). extra_rows: rows added as they are to a sheet (the deliberate mistakes of A-02, M-04)."""
    t = types()
    names = {c: n for c, n, *_ in A.ATTRS}
    here = {e["name"]: e for e in ents}
    wb = _book()
    _read_me(wb, [title, ""] + lines + ["", ("Row 1 of each sheet names the columns; row 2 (hidden) holds the codes EA "
                                         "Explorer reads: leave it as it is."),
                                        "EA Explorer tutorials, https://github.com/gauravvermaea/EA-Explorer-Tutorials (CC BY 4.0)."])
    for code in sorted({e["type"] for e in ents} | set((extra_rows or {}).keys()) - {"Relationships"}, key=lambda c: t[c]["name"]):
        rows = [e for e in ents if e["type"] == code]
        attrs = [a for a in t[code]["attrs"] if any(a in e["values"] for e in rows)]
        for extra in (extra_rows or {}).get(code, []):
            attrs += [a for a in extra[1] if a not in attrs]
        ws = wb.create_sheet(t[code]["name"][:31])
        ws.append(["GUID", "ID", "Name", "Description", "Parent ID", "Tags"] + [names[a] for a in attrs] + ["Delete"])
        ws.append(["guid", "display_id", "name", "description", "parent", "tags"] + attrs + ["delete"])
        for e in rows:
            parent = here[e["parent"]]["id"] if e["parent"] in here else e["parent"]
            ws.append(["", e["id"], e["name"], e["description"], parent, ""] + [e["values"].get(a, "") for a in attrs] + [""])
        for name, values in (extra_rows or {}).get(code, []):
            ws.append(["", "", name, "", "", ""] + [values.get(a, "") for a in attrs] + [""])
        ws.row_dimensions[2].hidden = True
        _style_header(ws, {2: 16, 3: 34, 4: 60, 5: 16})
    if rels or (extra_rows or {}).get("Relationships"):
        ws = wb.create_sheet("Relationships")
        ws.append(["GUID", "Source ID", "Relationship type", "Target ID", "Name", "Source name", "Target name", "Delete"])
        ws.append(["guid", "source", "relationship_type", "target", "name", "_source_name", "_target_name", "delete"])
        for s, k, g in rels:
            ws.append(["", here[s]["id"] if s in here else s, k, here[g]["id"] if g in here else g, "", s, g, ""])
        for row in (extra_rows or {}).get("Relationships", []):
            ws.append([""] + row)
        ws.row_dimensions[2].hidden = True
        _style_header(ws, {2: 16, 3: 18, 4: 16, 6: 36, 7: 36})
    return _bytes(wb)


def table_book(title: str, sheet: str, headers: list[str], rows: list[list], lines: list[str]) -> bytes:
    """A plain table to read or work from (not a load file)."""
    wb = _book()
    ws = wb.create_sheet(sheet)
    ws.append(headers)
    for r in rows:
        ws.append(r)
    _style_header(ws, {i + 1: 28 for i in range(len(headers))})
    _read_me(wb, [title, ""] + lines + ["", "EA Explorer tutorials, https://github.com/gauravvermaea/EA-Explorer-Tutorials (CC BY 4.0)."])
    return _bytes(wb)


def domain_of() -> dict[str, str]:
    """Each entity type's ArchiMate domain, read from the ArchiMate 4 template."""
    return {c: d for c, _n, d, _a, _p in A.ENTITY_TYPES}


def domain_step(tid: str) -> tuple[list[dict], list[tuple[str, str, str]]]:
    """One ArchiMate domain of the estate, with the relationships to the domains loaded before it (N-01 to N-06)."""
    ents, rels = estate()
    dom = domain_of()
    order = list(DOMAIN_STEPS)
    upto = {d for k in order[:order.index(tid) + 1] for d in DOMAIN_STEPS[k]}
    mine = [e for e in ents if dom[e["type"]] in DOMAIN_STEPS[tid]]
    names_mine = {e["name"] for e in mine}
    ty = {e["name"]: e["type"] for e in ents}
    loaded = {e["name"] for e in ents if dom[e["type"]] in upto}
    keep = [(s, k, g) for s, k, g in rels if (s in names_mine or g in names_mine) and s in loaded and g in loaded
            and not (dom[ty[s]] not in DOMAIN_STEPS[tid] and dom[ty[g]] not in DOMAIN_STEPS[tid])]
    return mine, keep


def claims_domain() -> tuple[list[dict], list[tuple[str, str, str]]]:
    """The claims domain (A-01): everything named for claims, and what it directly connects to among applications,
    processes, roles, data and services."""
    ents, rels = estate()
    core = {e["name"] for e in ents if "claim" in e["name"].lower()}
    wanted = {"ApplicationComponent", "Process", "Role", "DataObject", "BusinessObject", "Service", "Capability",
              "BusinessActor", "Function", "Event", "ApplicationInterface"}
    ty = {e["name"]: e["type"] for e in ents}
    near = {g for s, _k, g in rels if s in core} | {s for s, _k, g in rels if g in core}
    names = core | {n for n in near if ty[n] in wanted}
    mine = [dict(e, parent=e["parent"] if e["parent"] in names else "") for e in ents if e["name"] in names]
    return mine, [(s, k, g) for s, k, g in rels if s in names and g in names]


def karoo() -> tuple[list[dict], list[tuple[str, str, str]]]:
    """Karoo Mutual (C-01), an invented smaller insurer Protea acquires: some capabilities and applications overlap
    Protea's by name, others are its own."""
    ents, _rels = estate()
    by = {e["name"]: e for e in ents}
    seq = Counter()
    t = types()

    def e(code, name, desc, parent="", **values):
        seq[code] += 1
        return {"type": code, "name": name, "description": desc, "parent": parent, "values": values,
                "id": f"NEW-{t[code]['prefix']}-{seq[code]:04d}"}
    caps = [e("Capability", n, f"Karoo Mutual: {n.lower()}", "", Owner="Karoo COO", CapabilityLevel=1)
            for n in ("Customer Management", "Claims Management", "Policy Administration", "Finance", "Funeral Cover Sales")]
    apps = [
        e("ApplicationComponent", "Karoo Policy System", "Karoo's own policy administration, on premises", Owner="Karoo IT",
          Lifecycle="Production", Hosting="On-premises", Vendor="Aloe Systems", AnnualCost=600000, Criticality=5),
        e("ApplicationComponent", "Claims Platform", "Karoo also runs the Claims Platform, on its own licence", Owner="Karoo IT",
          Lifecycle="Production", Hosting="SaaS", Vendor="Cederberg Claims", AnnualCost=400000, Criticality=5),
        e("ApplicationComponent", "Karoo Funeral Quotes", "Quotes for funeral cover, built in-house", Owner="Karoo IT",
          Lifecycle="Production", Hosting="IaaS", Vendor="In-house", AnnualCost=90000, Criticality=3),
        e("ApplicationComponent", "General Ledger", "Karoo's general ledger, the same product as Protea's", Owner="Karoo Finance",
          Lifecycle="Production", Hosting="SaaS", Vendor="Fynn Finance", AnnualCost=150000, Criticality=4),
        e("ApplicationComponent", "Karoo Member Portal", "Where members see their cover", Owner="Karoo IT",
          Lifecycle="Phase Out", Hosting="On-premises", Vendor="Impala Web", AnnualCost=120000, Criticality=3),
    ]
    rels = [("Karoo Policy System", "Association", "Policy Administration"), ("Claims Platform", "Association", "Claims Management"),
            ("Karoo Funeral Quotes", "Association", "Funeral Cover Sales"), ("General Ledger", "Association", "Finance"),
            ("Karoo Member Portal", "Association", "Customer Management")]
    del by
    return caps + apps, rels


def more_questions() -> dict[str, list[tuple[str, str, str]]]:
    """The questions of the tutorials after Foundation, answered from the same estate."""
    ents, rels = estate()
    by = {e["name"]: e for e in ents}
    ty = {e["name"]: e["type"] for e in ents}
    dom = domain_of()
    t = types()

    def of(code):
        return sorted(e["name"] for e in ents if e["type"] == code)

    def rel(name, kinds=None, incoming=None, to_type=None):
        out = []
        for s, k, g in rels:
            if kinds and k not in kinds:
                continue
            if s == name and incoming is not True and (not to_type or ty[g] == to_type):
                out.append(g)
            elif g == name and incoming is not False and (not to_type or ty[s] == to_type):
                out.append(s)
        return sorted(set(out))

    def count_domain(tid):
        mine, keep = domain_step(tid)
        c = Counter(t[e["type"]]["name"] for e in mine)
        return f"{len(mine)} entities ({', '.join(f'{n} {v}' for n, v in sorted(c.items()))}) and {len(keep)} relationships"

    apps = [e for e in ents if e["type"] == "ApplicationComponent"]
    caps = [e for e in ents if e["type"] == "Capability"]
    top = sorted(c["name"] for c in caps if not c["parent"])
    multi = sorted(c["name"] for c in caps if len(rel(c["name"], {"Association"}, True, "ApplicationComponent")) > 1)
    low_mat = sorted(c["name"] for c in caps if str(c["values"].get("Maturity", "")).startswith("1"))
    tech = [e for e in ents if e["type"] in ("SystemSoftware", "Node")]
    retiring = sorted(f"{e['name']} ({e['values'].get('RetirementDate', 'no date')})" for e in tech
                      if e["values"].get("Lifecycle") in ("Retiring", "Phase Out"))
    vs = of("ValueStream")
    j = _join
    q: dict[str, list[tuple[str, str, str]]] = {}
    for tid in DOMAIN_STEPS:
        q[tid] = [("What did the load add?", "The preview, then the model's Content.", count_domain(tid))]
    q["N-01"] += [("Which capabilities are at the top (no parent)?", "Content > Grid, Capability, the Parent column.", j(top)),
                  (f"Which stages make up the value stream {vs[0]}?", "Open the value stream; its relationships (Composition).",
                   j(rel(vs[0], {"Composition"}, False))),
                  ("Which resources are assigned to which capability?", "Open each Resource; its Assignment relationships.",
                   j([f"{r}: {', '.join(rel(r, {'Assignment'}, False))}" for r in of("Resource")]))]
    q["N-02"] += [("Which roles carry out the process Lodge Claim?" if "Lodge Claim" in by else "Which roles carry out processes?",
                   "Open the process; Assignment relationships coming in from roles.",
                   j(rel("Lodge Claim", {"Assignment"}, True, "Role")) if "Lodge Claim" in by else "See the roles"),
                  ("Which business services does Protea offer?", "Content > Grid, Service.", j(of("Service"))),
                  ("Which actor is assigned to which role?", "Open each Business Actor; Assignment to Role.",
                   j([f"{a}: {', '.join(rel(a, {'Assignment'}, False, 'Role'))}" for a in of("BusinessActor")
                      if rel(a, {"Assignment"}, False, "Role")]))]
    cp = "Claims Platform"
    q["N-03"] += [(f"Which data objects does the {cp} access?", "Open it; Access relationships.", j(rel(cp, {"Access"}, False, "DataObject"))),
                  ("Which applications have interfaces, and what are they?", "Application Interface entities; the Composition into each.",
                   j([f"{i}: {', '.join(rel(i, {'Composition'}, True))}" for i in of("ApplicationInterface")])),
                  ("Which business object does the data object Claim Record realise?" if "Claim Record" in by else "Which business objects are realised?",
                   "Open Claim Record; Realization.", j(rel("Claim Record", {"Realization"}, False)) if "Claim Record" in by else "")]
    q["N-04"] += [("Which system software runs on which node?", "Open each Node; Composition to System Software.",
                   j([f"{n}: {', '.join(rel(n, {'Composition'}, False, 'SystemSoftware'))}" for n in of("Node")
                      if rel(n, {"Composition"}, False, "SystemSoftware")])),
                  ("Which technology is retiring or being phased out, and when?", "Lifecycle and Retirement Date.", j(retiring)),
                  ("What technology serves the Customer Portal?", "Its Serving relationships from Node and System Software.",
                   j(rel("Customer Portal", {"Serving"}, True, "SystemSoftware") + rel("Customer Portal", {"Serving"}, True, "Node")))]
    q["N-05"] += [("Which drivers is the Chief Executive concerned with?", "Open the stakeholder; Association to Driver.",
                   j(rel("Chief Executive", {"Association"}, False, "Driver"))),
                  ("Which outcomes realise which goals?", "Each Outcome; Realization to Goal.",
                   j([f"{o}: {', '.join(rel(o, {'Realization'}, False, 'Goal'))}" for o in of("Outcome") if rel(o, {"Realization"}, False, "Goal")])),
                  ("Which principles does Protea hold?", "Content > Grid, Principle.", j(of("Principle")))]
    q["N-06"] += [("Which deliverables does each work package realise?", "Each Work Package; Realization to Deliverable.",
                   j([f"{w}: {', '.join(rel(w, {'Realization'}, False, 'Deliverable'))}" for w in of("WorkPackage") if rel(w, {"Realization"}, False, "Deliverable")])),
                  ("Which applications are in the plateau Target 2028?" if "Target 2028" in by else "Which plateaus are there?",
                   "Open the plateau; Aggregation to Application Component.",
                   j(rel("Target 2028", {"Aggregation"}, False, "ApplicationComponent")) if "Target 2028" in by else j(of("Plateau"))),
                  ("When does each work package start and end?", "Start Date and End Date.",
                   j([f"{w}: {by[w]['values'].get('StartDate', '?')} to {by[w]['values'].get('EndDate', '?')}" for w in of("WorkPackage")]))]
    cm, crel = claims_domain()
    q["A-01"] = [("What did the load add to Protea Claims (as-is)?", "The preview.",
                  f"{len(cm)} entities and {len(crel)} relationships"),
                 ("Which applications are in the claims domain?", "Content > Grid, Application Component.",
                  j(sorted(e["name"] for e in cm if e["type"] == "ApplicationComponent"))),
                 ("Which processes are in it?", "Content > Grid, Process.", j(sorted(e["name"] for e in cm if e["type"] == "Process")))]
    q["A-02"] = [("Row 'Retiring soon' (Application Component)", "The preview names the problem.",
                  "Retirement Date 'next year' is not a date: write it as YYYY-MM-DD, for example 2027-06-30."),
                 ("Row 'Claims Scanner' (Application Component)", "The preview.",
                  "Criticality must be a whole number (1 to 5), not 'High': put 4."),
                 ("A row with no name (Application Component)", "The preview.", "A new row needs a name: give it one, or delete the row."),
                 ("Relationship to NEW-APP-9999", "The preview, Relationships.",
                  "Its target is in neither the file nor the model: use an ID or a name that exists (for example Claims Platform)."),
                 ("Relationship of type 'Supports'", "The preview, Relationships.",
                  "There is no relationship type called Supports: use one the metamodel has, for example Serving."),
                 ("Row 'Claims Inbox'", "The preview.", "None: it is a correct row, and is loaded as new.")]
    q["A-04"] = [("Which applications should the target no longer hold (TIME: Eliminate)?", "SR-01 or the grid, TIME classification.",
                  j(sorted(a["name"] for a in apps if a["values"].get("TimeClassification") == "Eliminate"))),
                 ("Which should be marked as migrating (TIME: Migrate)?", "The same.",
                  j(sorted(a["name"] for a in apps if a["values"].get("TimeClassification") == "Migrate")))]
    q["A-05"] = [("What should the comparison show as eliminated?", "Compare the two models.",
                  j(sorted(a["name"] for a in apps if a["values"].get("TimeClassification") == "Eliminate"))),
                 ("What should it show as changed?", "The same: the entities you changed in A-04.",
                  "The applications you marked as migrating (A-04), and any other change you made")]
    q["A-07"] = [("Which requirements does the Claims Platform realise?", "Open it; Realization to Requirement.",
                  j(rel(cp, {"Realization"}, False, "Requirement"))),
                 ("Which principles realise which goals?", "Each Principle; Realization to Goal.",
                  j([f"{p}: {', '.join(rel(p, {'Realization'}, False, 'Goal'))}" for p in of("Principle") if rel(p, {"Realization"}, False, "Goal")])),
                 ("Which requirements realise which principles?", "Each Requirement; Realization to Principle.",
                  j([f"{r}: {', '.join(rel(r, {'Realization'}, False, 'Principle'))}" for r in of("Requirement") if rel(r, {"Realization"}, False, "Principle")]))]
    q["A-08"] = [("Which entities have no relationships?", "Quality: orphans, or Graph.", "Legacy Fax Gateway and Claims Notes Store (and any of your own)"),
                 ("Which look like duplicates?", "Find and merge duplicates.", "Claims Platfrom and Claims Platform; Claim Record and Claims Record"),
                 ("Which have no description?", "Quality checks, or the grid sorted by Description.", "Legacy Fax Gateway, Claims Platfrom")]
    sr01 = Counter((a["values"].get("Lifecycle"), a["values"].get("Hosting")) for a in apps)
    q["R-02"] = [("How many applications are in each lifecycle?", "SR-01's summary.",
                  j([f"{k}: {v}" for k, v in sorted(Counter(a['values'].get('Lifecycle') for a in apps).items())])),
                 ("How many are hosted on premises?", "SR-01's summary, the On-premises column.",
                  str(sum(v for (_l, h), v in sr01.items() if h == "On-premises"))),
                 ("What do all the applications cost each year together?", "SR-01: the total of Annual Cost.",
                  f"{sum(a['values'].get('AnnualCost', 0) for a in apps):,} (USD)".replace(",", " "))]
    q["R-03"] = [("How many applications are in each TIME class?", "SR-18.",
                  j([f"{k}: {v}" for k, v in sorted(Counter(a['values'].get('TimeClassification') for a in apps).items())])),
                 ("Which have a technical fit of 1 or 2?", "SR-18: the low technical fit columns.",
                  j(sorted(a["name"] for a in apps if a["values"].get("TechnicalFit", 9) <= 2)))]
    q["R-04"] = [("Which applications have criticality 5 and technical fit 2 or less?", "SR-19: the riskiest cell.",
                  j(sorted(a["name"] for a in apps if a["values"].get("Criticality") == 5 and a["values"].get("TechnicalFit", 9) <= 2)))]
    q["R-05"] = [("Which capabilities are served by more than one application?", "SR-25.", j(multi)),
                 ("Which applications serve Claims Lodgement?", "SR-25, or open the capability.",
                  j(rel("Claims Lodgement", {"Association"}, True, "ApplicationComponent")))]
    q["T-01"] = [("Which technology is retiring or being phased out, and when?", "Content > Grid, Node and System Software.", j(retiring)),
                 ("What does the technology cost each year together?", "Annual Cost of Node and System Software.",
                  f"{sum(e['values'].get('AnnualCost', 0) for e in tech):,} (USD)".replace(",", " "))]
    q["B-02"] = [("How many capabilities at each level?", "Content > Grid, Capability, Capability Level.",
                  j([f"Level {k}: {v}" for k, v in sorted(Counter(c['values'].get('CapabilityLevel') for c in caps).items())]))]
    q["B-03"] = [("Which capabilities are at maturity 1 - Initial?", "The heat map by Maturity.", j(low_mat))]
    q["D-01"] = [("Which data objects are there, and which business object does each realise?", "Content > Grid, Data Object.",
                  j([f"{d}: {', '.join(rel(d, {'Realization'}, False, 'BusinessObject')) or 'none'}" for d in of("DataObject")]))]
    q["D-02"] = [("Where does the Customer Master Data Hub send information?", "Its Flow relationships out.",
                  j(rel("Customer Master Data Hub", {"Flow"}, False)))]
    q["K-01"] = [("Which controls influence which processes?", "Each Control; Influence.",
                  j([f"{c}: {', '.join(rel(c, {'Influence'}, False))}" for c in of("Control")]))]
    q["E-01"] = [("Which applications are critical (5) and phasing out?", "The CIO dashboard, or SR-01.",
                  j(sorted(a["name"] for a in apps if a["values"].get("Criticality") == 5 and a["values"].get("Lifecycle") == "Phase Out")))]
    q["E-02"] = [("Which work package realises the deliverable Online Claims Release?", "Open the deliverable; Realization in.",
                  j(rel("Online Claims Release", {"Realization"}, True, "WorkPackage"))),
                 ("Which goal does the Claims Platform's requirement lead to, through its outcome?",
                  "Claims Platform, Realization to Requirement, then to Outcome, then to Goal.",
                  j(sorted({f"{r} -> {o} -> {g}" for r in rel(cp, {"Realization"}, False, "Requirement")
                            for o in rel(r, {"Realization"}, False, "Outcome") for g in rel(o, {"Realization"}, False, "Goal")})))]
    kc, _kr = karoo()
    pnames = {e["name"] for e in ents}
    q["C-01"] = [("Which Karoo Mutual entities have the same name as Protea's?", "Compare the two models.",
                  j(sorted(e["name"] for e in kc if e["name"] in pnames))),
                 ("Which are Karoo's own?", "The same.", j(sorted(e["name"] for e in kc if e["name"] not in pnames)))]
    del dom
    return q


OBLIGATIONS = [  # (requirement, description, the application that realises it): an invented POPIA-style act
    ("Collect personal information for a stated purpose", "Personal information is collected only for a purpose stated to the customer",
     "Customer Portal"),
    ("Keep personal information no longer than needed", "Records are deleted or made anonymous when their purpose ends", "Data Warehouse"),
    ("Report a breach within 72 hours", "A breach of personal information is reported to the regulator and the people affected",
     "Security Monitoring"),
    ("Let customers see their information", "A customer can see the personal information held about them", "Customer Portal"),
    ("Protect information sent to brokers", "Personal information shared with brokers is protected in transit", "Broker API Gateway"),
]


def extra_files() -> dict[str, bytes]:
    """Every file of the paths after Foundation, by its path in the tutorials repository."""
    ents, rels = estate()
    by = {e["name"]: e for e in ents}
    t = types()
    out: dict[str, bytes] = {}
    for tid, name in DOMAIN_FILE.items():
        mine, keep = domain_step(tid)
        out[f"files/{tid}/{name}"] = load_book(mine, keep, f"Protea Insurance, {', '.join(DOMAIN_STEPS[tid]).lower()} domain ({tid})", [
            f"Load it into the model {PRACTICE}, made from the ArchiMate 4 template, after the domains before it.",
            f"{len(mine)} entities and {len(keep)} relationships. A relationship to an entity of an earlier domain names it by its name."])
    cm, crel = claims_domain()
    out["files/A-01/protea-claims-asis.xlsx"] = load_book(cm, crel, "Protea Insurance, the claims domain as it is (A-01)", [
        "Load it into a new model, Protea Claims (as-is), made from the ArchiMate 4 template."])
    out["files/A-02/bad-rows.xlsx"] = load_book([], [], "Rows with mistakes in them (A-02)", [
        "Load it into Protea Claims (as-is). Every row but one has a mistake: read the preview, then put each right."],
        {"ApplicationComponent": [("Claims Inbox", {"Owner": "Head of Claims IT", "Lifecycle": "Production"}),
                                  ("Retiring soon", {"Owner": "Head of Claims IT", "Lifecycle": "Phase Out", "RetirementDate": "next year"}),
                                  ("Claims Scanner", {"Owner": "Head of Claims IT", "Lifecycle": "Production", "Criticality": "High"}),
                                  ("", {"Owner": "Head of Claims IT", "Lifecycle": "Production"})],
         "Relationships": [["Claims Inbox", "Serving", "NEW-APP-9999", "", "Claims Inbox", "(nothing)", ""],
                           ["Claims Inbox", "Supports", "Claims Platform", "", "Claims Inbox", "Claims Platform", ""]]})
    messy = [dict(by["Claims Platform"], name="Claims Platfrom", description="", id="NEW-APP-0001"),
             {"type": "ApplicationComponent", "name": "Legacy Fax Gateway", "description": "", "parent": "", "id": "NEW-APP-0002",
              "values": {"Owner": "Head of Claims IT", "Lifecycle": "Phase Out"}},
             {"type": "DataObject", "name": "Claims Notes Store", "description": "Notes kept on claims", "parent": "", "id": "NEW-DAT-0001",
              "values": {}}]
    if "Claim Record" in by:
        messy.append(dict(by["Claim Record"], name="Claims Record", id="NEW-DAT-0002", parent=""))
    out["files/A-08/protea-messy.xlsx"] = load_book(messy, [], "Entities with problems in them (A-08)", [
        "Load it into Protea Claims (as-is): it brings in a duplicate, an orphan and missing descriptions to find."])
    stake = [e for e in ents if e["type"] == "Stakeholder"]
    out["files/P-02/protea-stakeholders.xlsx"] = table_book("Protea's stakeholders (P-02)", "Stakeholders",
        ["Stakeholder", "Concerned with (drivers)", "Power", "Interest"],
        [[s["name"], ", ".join(g for x, k, g in rels if x == s["name"] and k == "Association"), p, i]
         for s, (p, i) in zip(stake, [("High", "High"), ("High", "High"), ("High", "Low"), ("High", "High"), ("High", "Low"),
                                       ("Low", "High"), ("Medium", "High")] + [("Medium", "Medium")] * 9)],
        ["Add each one to your project's stakeholders, with its power and interest."])
    pr = [e for e in ents if e["type"] == "Principle"]
    out["files/P-03/protea-principles.xlsx"] = table_book("Protea's architecture principles (P-03)", "Principles",
        ["Principle", "Statement", "Priority"], [[p["name"], p["description"], p["values"].get("Priority", "")] for p in pr],
        ["Add each one to your project's principles in Preliminary."])
    reqs = [e for e in ents if e["type"] == "Requirement"]
    out["files/A-07/protea-requirements.xlsx"] = table_book("Protea's requirements (A-07, P-10)", "Requirements",
        ["Requirement", "What it asks", "Realised by"], [[r["name"], r["description"],
        ", ".join(s for s, k, g in rels if g == r["name"] and k == "Realization")] for r in reqs],
        ["The requirements already in the model, with what realises each: a checklist for tracing."])
    out["files/P-10/protea-requirements.xlsx"] = out["files/A-07/protea-requirements.xlsx"]
    out["files/P-11/protea-backlog.xlsx"] = table_book("A backlog for two sprints (P-11)", "Backlog",
        ["Item", "From requirement", "Size", "Sprint"],
        [[f"Trace {r['name']} to the target", r["name"], s, 1 if i < 4 else 2] for i, (r, s) in enumerate(zip(reqs, ["S", "M", "S", "L", "M", "S", "M", "S"]))],
        ["Add these items to the project's backlog; plan the first four in sprint 1, the rest in sprint 2."])
    pf = [e for e in ents if e["type"] in ("ApplicationComponent", "Capability", "Plateau")]
    names = {e["name"] for e in pf}
    out["files/R-01/protea-portfolio.xlsx"] = load_book(pf, [(s, k, g) for s, k, g in rels if s in names and g in names],
        "Protea's application portfolio (R-01)", ["Load it into a new model, Protea portfolio, made from the ArchiMate 4 template.",
        "Applications with lifecycle, hosting, cost, fit and TIME; capabilities; plateaus; and what connects them."])
    out["files/R-05/protea-capabilities.xlsx"] = table_book("Protea's capabilities and the applications that serve them (R-05, B-02)",
        "Capabilities", ["Capability", "Part of", "Level", "Maturity", "Applications"],
        [[c["name"], c["parent"], c["values"].get("CapabilityLevel", ""), c["values"].get("Maturity", ""),
          ", ".join(sorted(s for s, k, g in rels if g == c["name"] and k == "Association" and by[s]["type"] == "ApplicationComponent"))]
         for c in ents if c["type"] == "Capability"], ["A list to check your reading of SR-25 and the capability map against."])
    out["files/B-02/protea-capabilities.xlsx"] = out["files/R-05/protea-capabilities.xlsx"]
    out["files/T-01/protea-technology.xlsx"] = out["files/N-04/protea-technology.xlsx"]
    out["files/B-01/protea-bmc.xlsx"] = table_book("Protea's business model canvas (B-01)", "Canvas", ["Block", "What goes in it"], [
        ["Customer segments", "Private car and home owners; small businesses; brokers' clients"],
        ["Value propositions", "Fast, fair claims; cover bought online in minutes; advice through brokers"],
        ["Channels", "Customer Portal, Mobile App, brokers, the contact centre"],
        ["Customer relationships", "Self-service online; a named broker; the contact centre for claims"],
        ["Revenue streams", "Premiums; broker-placed commercial cover; reinsurance recoveries"],
        ["Key resources", "Claims Platform, actuarial models, the broker network, customer data"],
        ["Key activities", "Underwriting, claims handling, product design, regulatory reporting"],
        ["Key partners", "Brokers, reinsurers, repairers, cloud providers"],
        ["Cost structure", "Claims paid, people, technology (about 13 million US dollars a year), commissions"]],
        ["Fill in your project's business model canvas from this, in your own words."])
    out["files/B-03/protea-maturity.xlsx"] = table_book("Capability maturity, as held in the model (B-03)", "Maturity",
        ["Capability", "Maturity", "Importance", "Investment"], [[c["name"], c["values"].get("Maturity", ""), c["values"].get("Importance", ""),
        c["values"].get("Investment", "")] for c in ents if c["type"] == "Capability"], ["Check the heat map against it."])
    stages = [e for e in ents if e["type"] == "ValueStreamStage"]
    out["files/B-04/protea-journeys.xlsx"] = table_book("A customer journey to map: making a claim (B-04)", "Journey",
        ["Step", "What the customer does", "Touchpoint", "Feeling"], [
        [1, "Has an accident and wants to claim", "Mobile App", "Worried"], [2, "Lodges the claim with photos", "Mobile App", "Hopeful"],
        [3, "Gets a claim number and next steps", "Email", "Reassured"], [4, "Speaks to an assessor", "Contact centre", "Impatient"],
        [5, "Hears the decision", "Mobile App", "Relieved or upset"], [6, "Is paid", "Bank account", "Satisfied"]],
        [f"Map it as a customer journey; link its steps to the value stream stages ({len(stages)} in the model)."])
    data = [e for e in ents if e["type"] in ("DataObject", "BusinessObject")]
    out["files/D-01/protea-data.xlsx"] = table_book("Protea's data and who owns it (D-01)", "Data", ["Name", "Kind", "Owner", "Classification"],
        [[d["name"], t[d["type"]]["name"], d["values"].get("Owner", ""), d["values"].get("DataClassification", "")] for d in data],
        ["Check each data object's owner and classification in the model against this list; fill in any that are empty."])
    ctl = [e for e in ents if e["type"] == "Control"]
    out["files/K-01/protea-risks.xlsx"] = table_book("Protea's controls and what they guard (K-01)", "Controls", ["Control", "What it does", "Influences"],
        [[c["name"], c["description"], ", ".join(g for s, k, g in rels if s == c["name"] and k == "Influence")] for c in ctl],
        ["The controls already in the model: read each, then find it in EA Explorer."])
    oblig = [{"type": "Requirement", "name": n, "description": d, "parent": "", "values": {}, "id": f"NEW-REQ-{i:04d}"}
             for i, (n, d, _a) in enumerate(OBLIGATIONS, 1)]
    ob = load_book(oblig, [(a, "Realization", n) for n, _d, a in OBLIGATIONS], "The Protection of Personal Information Act (invented), as requirements (K-02)", [
        "An invented act, for teaching. Load it into Protea Insurance (tutorials): each obligation becomes a requirement,",
        "realised by the application that meets it."])
    out["files/K-02/obligations.xlsx"] = ob
    out["files/C-03/obligations.xlsx"] = ob
    out["files/M-03/delivery-applications.xlsx"] = load_book([], [], "A delivery from the CMDB (M-03)", [
        "Drop it in the model's import folder, or upload it as a delivery: it is matched by type and name."],
        {"ApplicationComponent": [("Claims Platform", {"Owner": "Head of Claims IT", "Lifecycle": "Production", "Version": "11.2"}),
                                  ("Fraud Analytics", {"Owner": "Head of Claims IT", "Lifecycle": "Production", "Version": "3.4"}),
                                  ("Claims Chatbot", {"Owner": "Head of Digital", "Lifecycle": "Phase In"})]})
    out["files/M-03/delivery-capabilities.xlsx"] = load_book([], [], "A delivery from the strategy office (M-03)", [
        "Two new capabilities, matched by type and name."],
        {"Capability": [("Claims Automation", {"Owner": "COO"}), ("Customer Self-Service", {"Owner": "COO"})]})
    # M-07 (D1303): six claims channels to copy and paste into the grid; one with a channel kind outside the list
    out["files/M-07/m-07-claims-channels.xlsx"] = table_book(
        "Six more ways customers lodge a claim (M-07)", "Claims channels", list(M07_HEADERS), [list(r) for r in M07_ROWS], [
            f"Copy the {len(M07_ROWS)} rows under the headings (not the headings) and paste them into the grid of Claims Channel in "
            f"{PRACTICE}, with only the columns Name, Description, Owner and Channel Kind shown, in that order.",
            "One row is wrong on purpose: its channel kind is not in the list. The grid says so when you save; put it right "
            "there."])
    # the Industry packs path (D1327): I-03 the HR starter pack's reference model as a package to upload, I-04 five
    # capabilities of Protea's own to paste into its copy of that model
    out["files/I-03/i-03-soetdoring-hr.zip"] = hr_package()
    out["files/I-04/i-04-protea-people-capabilities.xlsx"] = table_book(
        "Protea Insurance's own people capabilities (I-04)", "Capabilities", list(I04_HEADERS), [list(r) for r in I04_ROWS], [
            f"Copy the {len(I04_ROWS)} rows under the headings (not the headings) and paste them into the grid of Capability in "
            "Protea People, your copy of HR reference model (Soetdoring Group), with only the columns Name and Description "
            "shown, in that order.",
            "These are what an insurer's people function does that the cross-industry reference does not: the comparison with "
            "the reference model shows exactly these five as added."])
    out["files/M-04/broken-load.xlsx"] = load_book([], [], "A load with two broken rows (M-04)", [
        "Load it into Protea Insurance (tutorials). Correct one row on screen, load, then undo the whole load."],
        {"ApplicationComponent": [("Claims Archive", {"Owner": "Head of Claims IT", "Lifecycle": "Phase Out", "GoLiveDate": "31/12/2019"}),
                                  ("Claims Dashboard", {"Owner": "Head of Claims IT", "Lifecycle": "Production", "Criticality": "Very"}),
                                  ("Claims Reports", {"Owner": "Head of Claims IT", "Lifecycle": "Production"})]})
    out["files/S-03/users.xlsx"] = table_book("People to set up (S-03)", "People", ["Name", "Email", "Installation role", "Model", "Role on the model"], [
        ["Thandi Mokoena", "thandi@example.com", "User", "Protea Insurance (tutorials)", "Architect"],
        ["Pieter van Wyk", "pieter@example.com", "User", "Protea Insurance (tutorials)", "Reader"],
        ["Aisha Patel", "aisha@example.com", "Model Creator", "Protea Insurance (tutorials)", "Model Admin"],
        ["Sipho Dlamini", "sipho@example.com", "Auditor", "", ""]],
        ["Invented people. Give each their installation role and their role on the model."])
    cm2 = [["CMDB id", "Application", "State", "Platform", "Support team"],
           ["CI-1001", "Claims Platform", "Live", "SaaS", "Claims IT"], ["CI-1002", "Fraud Analytics", "Live", "SaaS", "Claims IT"],
           ["CI-1003", "Billing Engine", "Live", "On-premises", "Finance IT"], ["CI-1077", "Claims Chatbot", "Pilot", "PaaS", "Digital"]]
    wb = _book()
    ws = wb.create_sheet("Applications")
    for r in cm2:
        ws.append(r)
    _style_header(ws, {i: 22 for i in range(1, 6)})
    _read_me(wb, ["An export from another system: a CMDB (X-03)", "", ("Its own column names: EA Explorer maps them to the model's fields "
                   "when you load it."), "", "EA Explorer tutorials, https://github.com/gauravvermaea/EA-Explorer-Tutorials (CC BY 4.0)."])
    out["files/X-03/cmdb-export.xlsx"] = _bytes(wb)
    out["files/X-01/x-01-requests.http"] = HTTP_READ.encode()
    out["files/X-02/x-02-requests.http"] = HTTP_WRITE.encode()
    out["files/X-06/pack-template.zip"] = pack_template()
    kc, kr = karoo()
    out["files/C-01/acquired-insurer.xlsx"] = load_book(kc, kr, "Karoo Mutual, the insurer Protea acquires (C-01)", [
        "Invented. Load it into a new model, Karoo Mutual, made from the ArchiMate 4 template."])
    out["files/C-02/protea-portfolio.xlsx"] = out["files/R-01/protea-portfolio.xlsx"]
    for tid, rows in more_questions().items():
        low = tid.lower()
        title = tid
        out[f"files/{tid}/{low}-questions.xlsx"] = question_book(tid, title, rows, answers=False)
        out[f"files/{tid}/{low}-answers.xlsx"] = question_book(tid, title, rows, answers=True)
    return out


HTTP_READ = """### X-01: reading EA Explorer through its API (VS Code REST Client, or any .http runner)
### Put your address and your token below. Never commit a file with a real token in it.
@eax = https://localhost
@token = eaxt_your_token_here

### Who am I?
GET {{eax}}/api/v1/me
Authorization: Bearer {{token}}

### The models I can see, narrowed by name
GET {{eax}}/api/v1/models?search=Protea
Authorization: Bearer {{token}}

### The form of an entity type in one model (put the model's id in)
GET {{eax}}/api/v1/models/MODEL_ID/forms/ApplicationComponent
Authorization: Bearer {{token}}
"""

HTTP_WRITE = """### X-02: writing to EA Explorer through its API
@eax = https://localhost
@token = eaxt_your_token_here

### Add an application to a model: it is your uncommitted change until committed
POST {{eax}}/api/v1/models/MODEL_ID/content/entities
Authorization: Bearer {{token}}
Content-Type: application/json

{"entity_type": "ApplicationComponent", "name": "Claims Chatbot", "description": "Answers questions on a claim, day and night"}
"""


# I-04 (D1327): five capabilities of an insurer's people function, beyond the cross-industry HR reference model
I04_HEADERS = ("Name", "Description")
I04_ROWS = (
    ("Broker Accreditation Tracking", "Keep every broker's and representative's fit-and-proper status under FAIS current"),
    ("Claims Assessor Licensing", "Track the licences and continuing professional development of claims assessors"),
    ("Contact Centre Shift Rostering", "Plan contact-centre shifts against the expected claim volumes"),
    ("Underwriter Authority Limits", "Record each underwriter's mandate, its limits and its review date"),
    ("Learnership Programme Administration", "Run the insurance learnerships and their INSETA grant claims"),
)
HR_PACKAGE = ROOT / "industry-packs" / "hr-starter-pack" / "files" / "HR reference model.zip"


def hr_package() -> bytes:
    """I-03's starting file (D1327): the HR starter pack's reference model package, byte for byte as the pack has it."""
    return HR_PACKAGE.read_bytes()


def pack_template() -> bytes:
    """A starting point for an industry pack (X-06): pack.json and two files, in the folder layout of industry-packs/."""
    import json
    import zipfile
    pack = {"id": "my-industry-pack", "name": "My industry pack", "industry": "Your industry", "version": "1.0.0",
            "about": "What the pack holds and who it is for.", "publisher": "You", "needs_ea_explorer": "17.0.1",
            "files": [{"path": "files/read-me-first.md", "kind": "readme", "title": "Read me first"},
                      {"path": "files/capability-template.csv", "kind": "template", "title": "Capability template"}]}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("my-industry-pack/pack.json", json.dumps(pack, indent=2) + "\n")
        z.writestr("my-industry-pack/files/read-me-first.md", "# My industry pack\n\nWhat is in this pack, and how to use it.\n")
        z.writestr("my-industry-pack/files/capability-template.csv", "name;description;parent\nExample capability;What it does;\n")
    return buf.getvalue()


TITLES = {"F-04": "Search and navigate a model", "F-05": "Read a view", "F-06": "Run your first reports",
          "F-07": "Ask the AI about a model"}


def files() -> dict[str, bytes]:
    """Every file this makes, by its path in the tutorials repository."""
    out = {"files/F-03/protea-starter.xlsx": starter()}
    out.update(extra_files())
    for tid, rows in questions().items():
        low = tid.lower()
        out[f"files/{tid}/{low}-questions.xlsx"] = question_book(tid, TITLES[tid], rows, answers=False)
        out[f"files/{tid}/{low}-answers.xlsx"] = question_book(tid, TITLES[tid], rows, answers=True)
    return out


def main(argv: list[str]) -> int:
    """Writes every tutorial file into the tutorials repository's files folder, or lists them with --list."""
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
