"""Tutorials M-07 and M-08 done as their lessons say, on the screens (D1303; owner, 27 Dec 2026, 15:32: "Please make the
said tutorials and make test cases for them"; since D1340, owner, 28 Dec 2026, 21:21: "why dont M07 and 8 use browser?",
21:22: "No fix it now": what the lessons do is done in the browser, tutorials_film.LessonScreens, as every other
tutorial's loads are, D1138; never through the API when the browser cannot be used). What the earlier lessons leave
(M-01 and M-02's type, N-02's process) is set up through the API, and what the screens did is checked through it.

  M-07  Enter data in the grid: a model of the run's own from ArchiMate 4 is given the lessons' type, Claims Channel,
        with Owner, Opened and Channel Kind (a pick list: Digital, Phone, Broker, In person) and WhatsApp and Mobile App
        (M-01, M-02). The rows of m-07-claims-channels.xlsx are saved through the grid's own call
        (POST /models/<m>/grids/entities/<type>), with WhatsApp's owner changed: every row is saved but Fax Line, whose
        channel kind is not in the list; it is put right (Phone) and saved; the eight channels are committed.
  M-08  Your own type on a drawing: Claims Channel is allowed to serve a Process (mapping.add, Serving); the
        process Lodge Claim is added; a drawn view of WhatsApp, Mobile App, Call Centre and Lodge Claim is made in the
        views service; the three Serving lines are drawn as the drawing makes them (drawn-views/change,
        relationship.create); the view's resync shows the three lines, committed. A Process may not serve a
        Claims Channel: that line is refused.

One result each, "tutorial: M-07 <what>" and "tutorial: M-08 <what>". Run by tutorials_check.run when the catalogue
lists the lesson. Standard library only."""

from __future__ import annotations

import io
import re
import time
import urllib.parse
import zipfile
from collections.abc import Callable

from .api_writes import call

TYPE = "Claims Channel"
# the type a Claims Channel serves: in ArchiMate 4 one Process for every layer (seed/archimate4.py), so the lesson names
# the Process type (D1400: the lesson named a type ArchiMate 4 does not have, and the test, following it, was refused)
SERVED = "Process"
KINDS = ["Digital", "Phone", "Broker", "In person"]
FILE = "m-07-claims-channels.xlsx"
WRONG, RIGHT = "Fax Line", "Phone"             # the row whose channel kind is outside the list, and what it is put right to
CHANNELS = ("WhatsApp", "Mobile App", "Call Centre")
PROCESS = "Lodge Claim"
VIEW = "How claims come in"
COLUMNS = ["Name", "Description", "Owner", "Channel Kind"]   # the grid's columns as the lesson sets them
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


def _grid(mid, type_name: str) -> str:
    """The grid's address of a type, its name encoded as a browser does (D1396): "Application Component" has a space,
    and a space in an address stopped the tutorials suite at I-03 (the server's full test of 1 Jan 2027: URL can't
    contain control characters)."""
    return f"/api/v1/models/{mid}/grids/entities/{urllib.parse.quote(type_name, safe='')}"


def _codes(base, token, mid, type_name: str) -> dict[str, str]:
    """The grid's columns of a type: attribute name -> code."""
    st, grid = call(base, "GET", _grid(mid, type_name), token)
    return {a["name"]: a["code"] for a in (grid.get("attributes") or [])} if st == 200 and isinstance(grid, dict) else {}


def _save(base, token, mid, type_name: str, rows: list[dict]) -> tuple[int, dict]:
    st, out = call(base, "POST", _grid(mid, type_name), token, {"rows": rows}, timeout=300)
    return st, (out if isinstance(out, dict) else {"error": str(out)})


def _entities(base, token, mid, type_name: str) -> dict[str, dict]:
    st, grid = call(base, "GET", _grid(mid, type_name), token)
    return {r["name"]: r for r in (grid.get("rows") or [])} if st == 200 and isinstance(grid, dict) else {}


def _commit(base, token, mid, message: str) -> tuple[int, object]:
    return call(base, "POST", f"/api/v1/models/{mid}/changes/commit", token, {"message": message}, timeout=600)


def _no_screens(screens) -> str:
    """Why the lessons cannot be done on the screens, or "" (D1138: never done through the API instead)."""
    if screens is None or not hasattr(screens, "grid_open"):
        why = getattr(screens, "why", "") or "no browser was given to the lessons"
        return f"not done: the tutorials work on the screens and {why}"
    return ""


def grid_lesson(base: str, token: str, mid: str, files: dict[str, bytes], rec: Rec, screens=None) -> bool:
    """M-07 on a model of the run's own (made from ArchiMate 4), on the screens; whether it got far enough for M-08."""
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
        f"{TYPE} with Owner, Opened and Channel Kind; WhatsApp and Mobile App (as M-01 and M-02 leave them)" if ok
        else f"answered {st}: {str(out)[:300]}", t0)
    if not ok:
        return False

    t1 = time.time()
    paste = f"M-07 pastes {FILE} into the grid"
    content = files.get(f"M-07/{FILE}")
    if content is None:
        rec(paste, "failed", "the file did not download", t1)
        return False
    try:
        table = table_rows(content, "Claims channels")
    except (ValueError, KeyError, zipfile.BadZipFile) as exc:
        rec(paste, "failed", f"the file does not read: {exc}", t1)
        return False
    if not table or table[0][:4] != COLUMNS or len(table) != 7:
        rec(paste, "failed", f"not the six rows under Name, Description, Owner, Channel Kind: {table[:2]}", t1)
        return False
    no = _no_screens(screens)
    if no:
        rec(paste, "failed", no, t1)
        return False
    # on the screens: the grid of Claims Channel with the lesson's four columns, + Row, the six rows pasted, WhatsApp's
    # owner changed in place, Save
    why = (screens.grid_open(mid, TYPE, COLUMNS) or screens.grid_paste([r[:4] for r in table[1:]])
           or screens.grid_set("WhatsApp", "Owner", "Digital Channels"))
    said = ""
    if not why:
        said, why = screens.grid_save()
    have = _entities(base, token, mid, TYPE)
    saved = [r[0] for r in table[1:] if r[0] in have]
    good = (not why and len(have) == 7 and WRONG not in have and len(saved) == 5
            and (have.get("WhatsApp") or {}).get("values", {}).get(owner) == "Digital Channels")
    rec(paste, "passed" if good else "failed",
        "six rows saved on the screen (five channels and WhatsApp's owner)" if good else
        (why or f"the grid said: {said}; the model has {sorted(have)}")[:500], t1)
    refused = "Fax" in said and "pick list" in said and WRONG not in have
    rec("M-07 refuses the channel kind outside the list", "passed" if refused else "failed",
        said[:300] if refused else (why or f"{WRONG} was saved, or the grid did not say why not: {said}")[:300], t1)
    if why:
        return False

    t2 = time.time()
    why = screens.grid_set(WRONG, "Channel Kind", RIGHT)
    said = ""
    if not why:
        said, why = screens.grid_save()
    have = _entities(base, token, mid, TYPE)
    ok = not why and (have.get(WRONG) or {}).get("values", {}).get(kind) == RIGHT
    rec("M-07 saves the row put right", "passed" if ok else "failed",
        f"{WRONG}: {RIGHT} ({said})"[:300] if ok else (why or f"the grid said: {said}")[:300], t2)

    t3 = time.time()                                   # the filter, as the lesson shows it
    names, why = screens.grid_filter(RIGHT)
    ok = not why and WRONG in names and "WhatsApp" not in names
    rec("M-07 filters the grid", "passed" if ok else "failed",
        f"{RIGHT}: {', '.join(names)}" if ok else (why or f"{RIGHT} shows {names}")[:300], t3)

    t4 = time.time()                                   # an undo, as the lesson shows it: a change taken back, never saved
    before = ""
    try:
        before = screens.grid_value("Mobile App", "Description")
    except Exception as exc:  # noqa: BLE001 - the step below says why
        why = str(exc)[:200]
    why = screens.grid_set("Mobile App", "Description", "changed, then undone") or screens.grid_undo()
    after = ""
    if not why:
        try:
            after = screens.grid_value("Mobile App", "Description")
        except Exception as exc:  # noqa: BLE001
            why = str(exc)[:200]
    ok = not why and after == before
    rec("M-07 undoes a change", "passed" if ok else "failed",
        "Ctrl+Z put Mobile App's description back" if ok else (why or f"after Ctrl+Z it shows {after!r}, not {before!r}")[:300], t4)

    t5 = time.time()
    why = screens.commit(mid, "M-07: claims channels from the grid")
    have = _entities(base, token, mid, TYPE)
    ok = (not why and len(have) == 8 and (have.get(WRONG) or {}).get("values", {}).get(kind) == RIGHT
          and (have.get("WhatsApp") or {}).get("values", {}).get(owner) == "Digital Channels")
    rec("M-07 commits eight claims channels", "passed" if ok else "failed",
        "eight, Fax Line as Phone, WhatsApp's owner Digital Channels" if ok else
        (why or f"{len(have)} channels: {sorted(have)}")[:500], t5)
    return ok


def drawing_lesson(base: str, token: str, mid: str, rec: Rec, screens=None) -> None:
    """M-08 on the model M-07 left, on the screens: the type allowed to serve a process (+ Mapping), a new drawn view, the
    channels and Lodge Claim placed from Find in the model, three Serving lines drawn and one refused, saved."""
    t0 = time.time()
    no = _no_screens(screens)
    if no:
        rec("M-08 allows Claims Channel to serve a Process", "failed", no, t0)
        return
    why = screens.add_mapping(mid, TYPE, "Serving", SERVED)
    st, setup = call(base, "GET", f"/api/v1/models/{mid}/drawn-views/setup", token)
    types = (setup.get("types") or {}) if isinstance(setup, dict) else {}
    code = next((k for k, v in types.items() if (v or {}).get("name") == TYPE), "")
    allowed = (setup.get("allowed") or []) if isinstance(setup, dict) else []
    ok = not why and bool(code) and any(a[0] == code and a[2] for a in allowed if isinstance(a, list) and len(a) == 3)
    rec("M-08 allows Claims Channel to serve a Process", "passed" if ok else "failed",
        "+ Mapping: Claims Channel serves Process, saved" if ok else (why or f"the metamodel does not allow it: {allowed}")[:300], t0)
    if why:
        return
    rec("M-08 the drawing offers the type and its line", "passed" if ok else "failed",
        f"{TYPE} ({code}) among the shapes, with Serving" if ok else f"answered {st}; {TYPE} in the shapes: {bool(code)}", t0)

    t1 = time.time()                                   # Lodge Claim, as N-02 leaves it
    st, out = _save(base, token, mid, SERVED, [{"name": PROCESS, "description": "A customer lodges a claim"}])
    if st == 200 and all(r.get("ok") for r in out.get("rows") or []):
        _commit(base, token, mid, "M-08: Lodge Claim (N-02 in the lesson)")
    ids = {n: (_entities(base, token, mid, TYPE).get(n) or {}).get("id") for n in CHANNELS}
    ids[PROCESS] = (_entities(base, token, mid, SERVED).get(PROCESS) or {}).get("id")
    if not all(ids.values()):
        rec("M-08 places the channels and Lodge Claim", "failed", f"not found: {[n for n, i in ids.items() if not i]}", t1)
        return
    why = screens.new_view(mid, VIEW) or screens.place([(n, str(i)) for n, i in ids.items()])
    rec("M-08 places the channels and Lodge Claim", "passed" if not why else "failed",
        f"the drawn view {VIEW}, four objects placed from Find in the model" if not why else why[:500], t1)
    if why:
        screens.back()                                 # back to the chain's page
        return

    t2 = time.time()
    drawn = {n: screens.draw_line(str(ids[n]), str(ids[PROCESS])) for n in CHANNELS}
    bad = {n: w for n, w in drawn.items() if w}
    rec("M-08 draws three Serving lines", "passed" if not bad else "failed",
        "WhatsApp, Mobile App and Call Centre serve Lodge Claim" if not bad else "; ".join(f"{n}: {w}" for n, w in bad.items())[:500], t2)
    why = screens.draw_line(str(ids[PROCESS]), str(ids["WhatsApp"]), refused=True)
    rec("M-08 refuses a line the metamodel does not allow", "passed" if not why else "failed",
        "Lodge Claim serving WhatsApp: the screen says the metamodel allows none" if not why else why[:300], t2)

    t3 = time.time()
    why = screens.save_view()
    st, views = call(base, "GET", f"/api/views/v1/models/{mid}/drawn-views", token)
    view = next((v.get("id") for v in ((views or {}).get("views") or []) if isinstance(views, dict) and v.get("name") == VIEW), None)
    st, r = call(base, "POST", f"/api/v1/models/{mid}/drawn-views/resync", token, {"view": view}) if view else (0, {})
    lines = [x for x in ((r or {}).get("relationships") or []) if isinstance(x, dict)] if isinstance(r, dict) else []
    to_process = [x for x in lines if str(x.get("target")) == str(ids[PROCESS])]
    ok = not why and st == 200 and len(to_process) == 3 and all(x.get("committed") for x in to_process)
    rec("M-08 the drawing shows the three lines, committed", "passed" if ok else "failed",
        "saved; three Serving lines to Lodge Claim, committed" if ok else (why or f"answered {st}; lines to Lodge Claim: {to_process}")[:500], t3)


def run(base: str, token: str, mid: str, cat: dict, files: dict[str, bytes], rec: Rec, screens=None) -> None:
    """M-07, then M-08 on what it left, each only when the catalogue lists it (mid: a model of the run's own, made from
    ArchiMate 4 and registered, so the end of the run removes it with its drawn view). screens: the browser that does
    them (tutorials_film.ScreenDoer); without one, every step fails and says why."""
    listed = {t.get("id") for t in cat.get("tutorials", [])}
    if "M-07" not in listed:
        return
    started = False
    try:
        if screens is not None and hasattr(screens, "start_chain"):
            screens.start_chain("grid-and-drawing", mid)
            started = True
    except Exception as exc:  # noqa: BLE001 - the lessons then fail with why
        screens = type("NoPage", (), {"why": f"its first screen did not open: {str(exc)[:200]}"})()
    try:
        if grid_lesson(base, token, mid, files, rec, screens) and "M-08" in listed:
            drawing_lesson(base, token, mid, rec, screens)
    finally:
        if started:
            video = ""
            try:
                video = screens.end_chain("grid-and-drawing")
            except Exception:  # noqa: BLE001 - no video, the results stand
                video = ""
            if getattr(screens, "filmed", False):
                rec("grid-and-drawing: filmed", "passed" if video else "failed", video or "no video was kept", None, video)
