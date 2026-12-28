"""Tutorials M-07 and M-08 done as their lessons say, through the calls the screens make (D1303; owner, 27 Dec 2026,
15:32: "Please make the said tutorials and make test cases for them").

  M-07  Enter data in the grid: a model of the run's own from ArchiMate 4 is given the lessons' type, Claims Channel,
        with Owner, Opened and Channel Kind (a pick list: Digital, Phone, Broker, In person) and WhatsApp and Mobile App
        (M-01, M-02). The rows of m-07-claims-channels.xlsx are saved through the grid's own call
        (POST /models/<m>/grids/entities/<type>), with WhatsApp's owner changed: every row is saved but Fax Line, whose
        channel kind is not in the list; it is put right (Phone) and saved; the eight channels are committed.
  M-08  Your own type on a drawing: Claims Channel is allowed to serve a Business Process (mapping.add, Serving); the
        process Lodge Claim is added; a drawn view of WhatsApp, Mobile App, Call Centre and Lodge Claim is made in the
        views service; the three Serving lines are drawn as the drawing makes them (drawn-views/change,
        relationship.create); the view's resync shows the three lines, committed. A Business Process may not serve a
        Claims Channel: that line is refused.

One result each, "tutorial: M-07 <what>" and "tutorial: M-08 <what>". Run by tutorials_check.run when the catalogue
lists the lesson. Standard library only."""

from __future__ import annotations

import io
import re
import time
import zipfile
from collections.abc import Callable

from .api_writes import call

TYPE = "Claims Channel"
KINDS = ["Digital", "Phone", "Broker", "In person"]
FILE = "m-07-claims-channels.xlsx"
WRONG, RIGHT = "Fax Line", "Phone"             # the row whose channel kind is outside the list, and what it is put right to
CHANNELS = ("WhatsApp", "Mobile App", "Call Centre")
PROCESS = "Lodge Claim"
VIEW = "How claims come in"
Rec = Callable[..., None]


def table_rows(content: bytes, sheet: str) -> list[list[str]]:
    """The rows of one sheet of a workbook, as text, the shared strings resolved (no openpyxl in the self-test)."""
    z = zipfile.ZipFile(io.BytesIO(content))
    names = z.namelist()
    book = z.read("xl/workbook.xml").decode("utf-8", "replace")
    rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8", "replace")
    el = next((e for e in re.findall(r"<sheet\b[^>]*>", book) if f'name="{sheet}"' in e), "")
    rid = re.search(r'\br:id="([^"]+)"', el)
    target = ""
    for r in re.findall(r"<Relationship\b[^>]*>", rels):
        if rid and re.search(rf'\bId="{re.escape(rid.group(1))}"', r):
            target = (re.search(r'\bTarget="([^"]+)"', r) or [None, ""])[1]
    path = "xl/" + target.lstrip("/").removeprefix("xl/")
    if not target or path not in names:
        raise ValueError(f"no sheet {sheet}")
    shared = []
    if "xl/sharedStrings.xml" in names:
        strings = z.read("xl/sharedStrings.xml").decode("utf-8", "replace")
        shared = [re.sub(r"<[^>]+>", "", s.split("</si>", 1)[0]) for s in strings.split("<si>")[1:]]
    xml = z.read(path).decode("utf-8", "replace")
    out = []
    for row in xml.split("<row")[1:]:
        cells = row.split("</row>", 1)[0]
        values = []
        for c in cells.split("<c ")[1:]:
            head, _, body = c.partition(">")
            body = body.split("</c>", 1)[0]
            v = body.split("<v>", 1)[1].split("</v>", 1)[0] if "<v>" in body else ""
            t = re.sub(r"<[^>]+>", "", body) if "<is>" in body else ""
            values.append(shared[int(v)] if 't="s"' in head and v.isdecimal() else (v or t))
        out.append(values)
    return out


def _result(answer) -> dict:
    return (answer.get("result") or {}) if isinstance(answer, dict) else {}


def _change(base, token, mid, op: str, **fields) -> tuple[int, dict]:
    st, out = call(base, "POST", f"/api/v1/models/{mid}/metamodel/changes", token, {"op": op, **fields})
    return st, (out if isinstance(out, dict) else {"error": str(out)})


def _codes(base, token, mid, type_name: str) -> dict[str, str]:
    """The grid's columns of a type: attribute name -> code."""
    st, grid = call(base, "GET", f"/api/v1/models/{mid}/grids/entities/{type_name}", token)
    return {a["name"]: a["code"] for a in (grid.get("attributes") or [])} if st == 200 and isinstance(grid, dict) else {}


def _save(base, token, mid, type_name: str, rows: list[dict]) -> tuple[int, dict]:
    st, out = call(base, "POST", f"/api/v1/models/{mid}/grids/entities/{type_name}", token, {"rows": rows}, timeout=300)
    return st, (out if isinstance(out, dict) else {"error": str(out)})


def _entities(base, token, mid, type_name: str) -> dict[str, dict]:
    st, grid = call(base, "GET", f"/api/v1/models/{mid}/grids/entities/{type_name}", token)
    return {r["name"]: r for r in (grid.get("rows") or [])} if st == 200 and isinstance(grid, dict) else {}


def _commit(base, token, mid, message: str) -> tuple[int, object]:
    return call(base, "POST", f"/api/v1/models/{mid}/changes/commit", token, {"message": message}, timeout=600)


def grid_lesson(base: str, token: str, mid: str, files: dict[str, bytes], rec: Rec) -> bool:
    """M-07 on a model of the run's own (made from ArchiMate 4); whether it got far enough for M-08."""
    t0 = time.time()
    st, made = _change(base, token, mid, "entity_type.create", name=TYPE, domain="Business",
                       description="A way a customer lodges a claim")
    if st not in (200, 201) or not _result(made).get("id"):
        rec("M-07 the type of M-01 and M-02", "failed", f"entity_type.create answered {st}: {str(made)[:300]}", t0)
        return False
    for fields in ({"name": "Owner", "data_type": "text"}, {"name": "Opened", "data_type": "date"},
                   {"name": "Channel Kind", "data_type": "list", "values": KINDS}):
        st, out = _change(base, token, mid, "attribute.create", entity_type=TYPE, **fields)
        if st not in (200, 201):
            rec("M-07 the type of M-01 and M-02", "failed", f"attribute {fields['name']} answered {st}: {str(out)[:300]}", t0)
            return False
    codes = _codes(base, token, mid, TYPE)
    owner, kind = codes.get("Owner"), codes.get("Channel Kind")
    if not owner or not kind:
        rec("M-07 the type of M-01 and M-02", "failed", f"the grid's columns: {sorted(codes)}", t0)
        return False
    st, out = _save(base, token, mid, TYPE, [{"name": n, "values": {kind: "Digital"}} for n in CHANNELS[:2]])
    ok = st == 200 and all(r.get("ok") for r in out.get("rows") or [])
    if ok:
        st, c = _commit(base, token, mid, "M-01 and M-02: WhatsApp and Mobile App")
        ok = st in (200, 201)
    rec("M-07 the type of M-01 and M-02", "passed" if ok else "failed",
        f"{TYPE} with Owner, Opened and Channel Kind; WhatsApp and Mobile App" if ok else f"answered {st}: {str(out)[:300]}", t0)
    if not ok:
        return False

    t1 = time.time()
    content = files.get(f"M-07/{FILE}")
    if content is None:
        rec(f"M-07 pastes {FILE} into the grid", "failed", "the file did not download", t1)
        return False
    try:
        table = table_rows(content, "Claims channels")
    except (ValueError, KeyError, zipfile.BadZipFile) as exc:
        rec(f"M-07 pastes {FILE} into the grid", "failed", f"the file does not read: {exc}", t1)
        return False
    if not table or table[0][:4] != ["Name", "Description", "Owner", "Channel Kind"] or len(table) != 7:
        rec(f"M-07 pastes {FILE} into the grid", "failed", f"not the six rows under Name, Description, Owner, Channel Kind: {table[:2]}", t1)
        return False
    have = _entities(base, token, mid, TYPE)
    whatsapp = have.get("WhatsApp") or {}
    rows = [{"name": r[0], "description": r[1], "values": {owner: r[2], kind: r[3]}} for r in table[1:]]
    rows.append({"id": whatsapp.get("id"), "row_version": whatsapp.get("row_version"), "values": {owner: "Digital Channels"}})
    st, out = _save(base, token, mid, TYPE, rows)
    outcome = out.get("rows") or []
    refused = [r for r in outcome if not r.get("ok")]
    names = [rows[r["row"] - 1].get("name") for r in refused             # the grid's rows are counted from 1
             if isinstance(r.get("row"), int) and 1 <= r["row"] <= len(rows)]
    good = st == 200 and len(outcome) == 7 and names == [WRONG]
    rec(f"M-07 pastes {FILE} into the grid", "passed" if good else "failed",
        "six rows saved (five channels and WhatsApp's owner)" if good else f"answered {st}; refused: {names or refused}", t1)
    why = str(refused[0].get("error") or "") if refused else ""
    rec("M-07 refuses the channel kind outside the list", "passed" if "Fax" in why and "pick list" in why else "failed",
        why[:300] or "Fax Line was saved: Fax is not in the list", t1)

    t2 = time.time()
    st, out = _save(base, token, mid, TYPE, [{"name": WRONG, "description": table[6][1], "values": {owner: table[6][2], kind: RIGHT}}])
    ok = st == 200 and all(r.get("ok") for r in out.get("rows") or [])
    rec("M-07 saves the row put right", "passed" if ok else "failed", f"{WRONG}: {RIGHT}" if ok else f"answered {st}: {str(out)[:300]}", t2)

    t3 = time.time()
    st, c = _commit(base, token, mid, "M-07: claims channels from the grid")
    have = _entities(base, token, mid, TYPE)
    ok = (st in (200, 201) and len(have) == 8 and (have.get(WRONG) or {}).get("values", {}).get(kind) == RIGHT
          and (have.get("WhatsApp") or {}).get("values", {}).get(owner) == "Digital Channels")
    rec("M-07 commits eight claims channels", "passed" if ok else "failed",
        "eight, Fax Line as Phone, WhatsApp's owner Digital Channels" if ok else
        f"the commit answered {st}; {len(have)} channels: {sorted(have)}", t3)
    return ok


def drawing_lesson(base: str, token: str, mid: str, rec: Rec) -> None:
    """M-08 on the model M-07 left: the type allowed to serve a process, drawn with its lines, committed."""
    t0 = time.time()
    st, out = _change(base, token, mid, "mapping.add", relationship_type="Serving", source_type=TYPE,
                      target_type="Business Process")
    rec("M-08 allows Claims Channel to serve a Business Process", "passed" if st in (200, 201) else "failed",
        str((out or {}).get("note") or "")[:200] if st in (200, 201) else f"answered {st}: {str(out)[:300]}", t0)
    if st not in (200, 201):
        return
    st, setup = call(base, "GET", f"/api/v1/models/{mid}/drawn-views/setup", token)
    types = (setup.get("types") or {}) if isinstance(setup, dict) else {}
    code = next((k for k, v in types.items() if (v or {}).get("name") == TYPE), "")
    allowed = (setup.get("allowed") or []) if isinstance(setup, dict) else []
    ok = bool(code) and any(a[0] == code and a[2] for a in allowed if isinstance(a, list) and len(a) == 3)
    rec("M-08 the drawing offers the type and its line", "passed" if ok else "failed",
        f"{TYPE} ({code}) among the shapes, with Serving" if ok else f"answered {st}; {TYPE} in the shapes: {bool(code)}", t0)

    t1 = time.time()
    st, out = _save(base, token, mid, "Business Process", [{"name": PROCESS, "description": "A customer lodges a claim"}])
    if st == 200 and all(r.get("ok") for r in out.get("rows") or []):
        _commit(base, token, mid, "M-08: Lodge Claim (N-02 in the lesson)")
    ids = {n: (_entities(base, token, mid, TYPE).get(n) or {}).get("id") for n in CHANNELS}
    ids[PROCESS] = (_entities(base, token, mid, "Business Process").get(PROCESS) or {}).get("id")
    if not all(ids.values()):
        rec("M-08 places the channels and Lodge Claim", "failed", f"not found: {[n for n, i in ids.items() if not i]}", t1)
        return
    st, gen = call(base, "POST", f"/api/v1/models/{mid}/drawn-views/generate", token,
                   {"entities": [str(i) for i in ids.values()], "include_relationships": True})
    xml = gen.get("xml") if isinstance(gen, dict) else None
    view = None
    if st == 200 and xml:
        st, made = call(base, "POST", f"/api/views/v1/models/{mid}/drawn-views", token, {"name": VIEW, "xml": xml})
        view = (made or {}).get("id") if isinstance(made, dict) else None   # removed with the run's model
    marked = bool(xml) and all(f'ea_id="{i}"' in xml for i in ids.values())
    rec("M-08 places the channels and Lodge Claim", "passed" if view and marked else "failed",
        f"the drawn view {VIEW} with four objects" if view and marked else f"answered {st}: {str(gen if not view else made)[:300]}", t1)
    if not view:
        return

    t2 = time.time()
    made_lines, refused = [], []
    for n in CHANNELS:
        st, out = call(base, "POST", f"/api/v1/models/{mid}/drawn-views/change", token,
                       {"op": "relationship.create", "view_name": VIEW, "message": "M-08: claims channels serve Lodge Claim",
                        "args": {"data": {"source": ids[n], "target": ids[PROCESS], "relationship_type": "Serving"}}})
        (made_lines if st in (200, 201) else refused).append(f"{n}: {st} {str(out)[:150]}")
    rec("M-08 draws three Serving lines", "passed" if len(made_lines) == 3 else "failed",
        "WhatsApp, Mobile App and Call Centre serve Lodge Claim" if len(made_lines) == 3 else "; ".join(refused)[:500], t2)
    st, out = call(base, "POST", f"/api/v1/models/{mid}/drawn-views/change", token,
                   {"op": "relationship.create", "view_name": VIEW,
                    "args": {"data": {"source": ids[PROCESS], "target": ids["WhatsApp"], "relationship_type": "Serving"}}})
    rec("M-08 refuses a line the metamodel does not allow", "passed" if st >= 400 else "failed",
        f"Lodge Claim serving WhatsApp: {st} {str(out)[:200]}", t2)

    t3 = time.time()
    st, r = call(base, "POST", f"/api/v1/models/{mid}/drawn-views/resync", token, {"view": view})
    lines = [x for x in ((r or {}).get("relationships") or []) if isinstance(x, dict)] if isinstance(r, dict) else []
    to_process = [x for x in lines if str(x.get("target")) == str(ids[PROCESS])]
    ok = st == 200 and len(to_process) == 3 and all(x.get("committed") for x in to_process)
    rec("M-08 the drawing shows the three lines, committed", "passed" if ok else "failed",
        "three Serving lines to Lodge Claim, committed" if ok else f"answered {st}; lines to Lodge Claim: {to_process}"[:500], t3)


def run(base: str, token: str, mid: str, cat: dict, files: dict[str, bytes], rec: Rec) -> None:
    """M-07, then M-08 on what it left, each only when the catalogue lists it (mid: a model of the run's own, made from
    ArchiMate 4 and registered, so the end of the run removes it with its drawn view)."""
    listed = {t.get("id") for t in cat.get("tutorials", [])}
    if "M-07" not in listed:
        return
    if grid_lesson(base, token, mid, files, rec) and "M-08" in listed:
        drawing_lesson(base, token, mid, rec)
