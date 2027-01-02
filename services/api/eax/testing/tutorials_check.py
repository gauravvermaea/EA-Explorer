"""The tutorials, run against the installation (owner, 8 Dec 2026, 21:13: "can you add tutorial tests that download files
from tutotrial site and run each and every test"; 21:15: "add the test to full test and add the results into a new tile";
D1131). In the self-test's API suites, so it runs in the full test, as the run's Super Admin; its own suite, "tutorials",
has a card of its own on the full test's summary page.

  download   the catalogue and every tutorial's every file from the EA-Explorer-Tutorials repository on GitHub, as a
             learner gets them: at the tag v<version> when the repository has it, else main. A file that does not
             download, or is empty, fails. No answer from GitHub at all (an installation with no way out): skipped.
  loads      every file a lesson loads, loaded as the lesson says, in its order, into models of the run's own (made from
             the ArchiMate 4 root, recorded as the run's test data, so the end of the run removes them):
               the starter (F-03), then the privacy act (K-02), the deliveries (M-03), the CMDB export with its columns
               mapped (X-03) and the broken load (M-04, not added);
               the six ArchiMate domains in order (N-01 to N-06);
               the claims domain (A-01), the rows with mistakes (A-02, not added) and the messy rows (A-08);
               the portfolio (R-01) and the insurer to acquire (C-01).
             Each preview must show no problem row, except where the lesson's point is the problems (A-02, M-04): there,
             exactly the rows it names, and the correct row new. Then the rows are added and committed, and the load
             must say added.
  answers    every answer file reads, with an answer on every row.
  lessons    M-07 (the grid) and M-08 (your own type on a drawing), done on the screens in the browser, as the loads
             are (tutorials_lessons.py, tutorials_film.LessonScreens; D1303, D1340), on a model of the run's own.

One result each, "tutorial: <id> <what>". Standard library only (urllib), as the other API suites.

Its own suite, "tutorials" (D1133): run in the full test, or alone from System admin > Self-test > Tutorials or
`eax test tutorials`. The loads are always done on the screens in a browser, as a learner does them (tutorials_film.py;
D1138, owner, 9 Dec 2026: "The tutorials should work via screens"), and in a full test they count in the screens'
coverage; what the screens did is checked through the API. Filmed only when asked (owner, 8 Dec 2026, 22:03: "I need a
tab to run these tests with or wothout folming"; "Fllming is not on by default command line or UI"): --film, or the
tab's "Film it" box, adds a video each chain."""

from __future__ import annotations

import io
import json
import time
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable

from .. import httpopen
from .api_writes import call, upload
from .creation_check import _id, _models, _wait_task, sources

REPO = "https://github.com/gauravvermaea/EA-Explorer-Tutorials"
Record = Callable[..., None]
Register = Callable[[str, str, str], None]

# (chain, tutorial, file, how): the loads, in the order the lessons make them
CHAINS: list[tuple[str, list[tuple[str, str, str]]]] = [
    ("starter", [("F-03", "protea-starter.xlsx", "load"), ("K-02", "obligations.xlsx", "load"),
                 ("M-03", "delivery-applications.xlsx", "load"), ("M-03", "delivery-capabilities.xlsx", "load"),
                 ("X-03", "cmdb-export.xlsx", "map"), ("M-04", "broken-load.xlsx", "problems")]),
    ("archimate", [(f"N-0{i}", f, "load") for i, f in enumerate(
        ("protea-strategy.xlsx", "protea-business.xlsx", "protea-applications.xlsx", "protea-technology.xlsx",
         "protea-motivation.xlsx", "protea-workpackages.xlsx"), 1)]),
    ("claims", [("A-01", "protea-claims-asis.xlsx", "load"), ("A-02", "bad-rows.xlsx", "problems"),
                ("A-08", "protea-messy.xlsx", "load")]),
    ("portfolio", [("R-01", "protea-portfolio.xlsx", "load")]),
    ("acquired", [("C-01", "acquired-insurer.xlsx", "load")]),
]
# the rows a lesson's point is: their names (an entity's name; a relationship by its type) must be the problem rows
PROBLEMS = {
    "A-02": {"Retiring soon", "Claims Scanner", "", "Serving", "Supports"},
    "M-04": {"Claims Archive", "Claims Dashboard"},
}
GOOD_ROW = {"A-02": "Claims Inbox", "M-04": "Claims Reports"}
# X-03: the CMDB's own columns mapped as the lesson says
CMDB_MAPPING = {"Applications": {"entity_type": "ApplicationComponent",
                                 "columns": {"CMDB id": "", "Application": "name", "State": "", "Platform": "Hosting",
                                             "Support team": ""}}}


def fetch(url: str, timeout: int = 60) -> tuple[int, bytes]:
    """One download (redirects followed, as a browser does from the lesson's link); 0 with no answer at all."""
    try:
        with httpopen.urlopen(urllib.request.Request(url, headers={"User-Agent": "EA-Explorer-self-test"}),
                                    timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, b""


def raw(ref: str, path: str) -> str:
    """The address of a file of the tutorials repository at a tag or a branch, as a learner's link opens it."""
    return f"{REPO}/raw/{ref}/{path}"


def catalogue(version: str, get=fetch) -> tuple[str, dict | None, str]:
    """(the ref used, the catalogue, why not): the release's tag first, else main."""
    for ref in ([f"v{version}"] if version else []) + ["main"]:
        st, body = get(raw(ref, "catalogue.json"))
        if st == 0:
            return ref, None, "GitHub did not answer: this installation cannot reach it"
        if st == 200:
            try:
                return ref, json.loads(body.decode("utf-8")), ""
            except ValueError:
                return ref, None, "catalogue.json is not JSON"
    return "main", None, "catalogue.json was not found at the tag or on main"


def _between(text: str, start: str, end: str, at: int = 0) -> str | None:
    """What lies between the first start (from at) and the end after it, or None (D1143: no lazy patterns)."""
    a = text.find(start, at)
    if a < 0:
        return None
    b = text.find(end, a + len(start))
    return None if b < 0 else text[a + len(start):b]


def _text_of(cell: str) -> str | None:
    """The text of a cell's first <t ...>...</t>, or None."""
    p = cell.find("<t")
    while p >= 0:
        q = cell.find(">", p)
        if q < 0:
            return None
        end = cell.find("</t>", q + 1)
        if end >= 0:
            return cell[q + 1:end]
        p = cell.find("<t", p + 1)
    return None


def sheet_rows(xml: str) -> list[tuple[str, str]]:
    """Each <row ... r="n" ...>cells</row> of a sheet as (n, cells), read tag by tag (SonarQube python:S8786, D1143)."""
    out, p = [], xml.find("<row")
    while p >= 0:
        q = xml.find(">", p)
        if q < 0:
            break
        tag, number = xml[p:q], None
        k = tag.rfind('r="')
        while k >= 0 and number is None:
            m = k + 3
            while m < len(tag) and tag[m].isdecimal():
                m += 1
            if m > k + 3 and m < len(tag) and tag[m] == '"':
                number = tag[k + 3:m]
            k = tag.rfind('r="', 0, k)
        end = xml.find("</row>", q + 1) if number is not None else -1
        if end < 0:
            p = xml.find("<row", p + 1)
            continue
        out.append((number, xml[q + 1:end]))
        p = xml.find("<row", end + len("</row>"))
    return out


def cell_c(cells: str) -> tuple[str, str] | None:
    """A row's first cell in column C as (its attributes, its content), or None."""
    p = cells.find('<c r="C')
    while p >= 0:
        m = p + len('<c r="C')
        while m < len(cells) and cells[m].isdecimal():
            m += 1
        if m > p + len('<c r="C') and m < len(cells) and cells[m] == '"':
            q = cells.find(">", m)
            end = cells.find("</c>", q + 1) if q >= 0 else -1
            if end >= 0:
                return cells[m + 1:q], cells[q + 1:end]
        p = cells.find('<c r="C', p + 1)
    return None


def answers_ok(content: bytes) -> tuple[bool, str]:
    """An answer file: a workbook whose Answers sheet has an answer on every row (read without openpyxl: the cells of
    the sheet's XML, the shared strings resolved)."""
    try:
        z = zipfile.ZipFile(io.BytesIO(content))
    except zipfile.BadZipFile:
        return False, "not a workbook"
    names = z.namelist()
    if "xl/workbook.xml" not in names:
        return False, "not a workbook"
    book = z.read("xl/workbook.xml").decode("utf-8", "replace")
    rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8", "replace") if "xl/_rels/workbook.xml.rels" in names else ""
    import re
    el = next((e for e in re.findall(r"<sheet\b[^>]*>", book) if 'name="Answers"' in e), "")
    sheet = re.search(r'\br:id="([^"]+)"', el)
    target = ""
    for el in re.findall(r"<Relationship\b[^>]*>", rels):    # attributes in any order (openpyxl writes Target first)
        if sheet and re.search(rf'\bId="{re.escape(sheet.group(1))}"', el):
            target = (re.search(r'\bTarget="([^"]+)"', el) or [None, ""])[1]
    if not target:
        return False, "no Answers sheet"
    path = "xl/" + target.lstrip("/").removeprefix("xl/")
    if path not in names:
        return False, f"the Answers sheet is not in the workbook ({path})"
    shared = []
    if "xl/sharedStrings.xml" in names:
        strings = z.read("xl/sharedStrings.xml").decode("utf-8", "replace")
        # each <si>...</si> cut out by splitting, not a lazy regular expression (SonarQube python:S8786)
        shared = [re.sub(r"<[^>]+>", "", s.split("</si>", 1)[0]) for s in strings.split("<si>")[1:]]
    xml = z.read(path).decode("utf-8", "replace")
    rows = sheet_rows(xml)
    empty = []
    for n, cells in rows:
        if n == "1":
            continue
        c = cell_c(cells)
        value = ""
        if c:
            v, t = _between(c[1], "<v>", "</v>"), _text_of(c[1])
            value = (shared[int(v)] if 't="s"' in c[0] and v is not None else (v if v is not None else (t or "")))
        if not value.strip():
            empty.append(n)
    if len(rows) < 2:
        return False, "no answer in it"
    return (not empty), (f"rows with no answer: {', '.join(empty)}" if empty else f"{len(rows) - 1} answers")


def problems_match(tid: str, rows: list[dict]) -> tuple[bool, str]:
    """The preview's problem rows are exactly the ones the lesson names, and its correct row is new."""
    bad = [r for r in rows if r.get("action") == "problem"]
    names = {(r.get("name") or "") if r.get("kind") != "relationship" else str((r.get("data") or {}).get("relationship_type") or "")
             for r in bad}
    want = PROBLEMS[tid]
    good = [r for r in rows if r.get("name") == GOOD_ROW[tid] and r.get("kind") != "relationship"]
    ok = names == want and len(bad) == len(want) and all(r.get("action") == "new" for r in good) and bool(good)
    why = (f"problem rows {sorted(names)}, the lesson names {sorted(want)}; {GOOD_ROW[tid]}: "
           f"{good[0].get('action') if good else 'not in the preview'}")
    return ok, why


def _wait_load(base: str, token: str, load: str, seconds: int = 900) -> dict:
    end = time.time() + seconds
    got: dict = {}
    while time.time() < end:
        st, got = call(base, "GET", f"/api/v1/loads/{load}", token)
        if st != 200 or not isinstance(got, dict):
            return {"status": f"answered {st}"}
        if got.get("status") not in ("uploaded", "previewing", "queued", "new", "adding"):
            return got
        time.sleep(3)
    return {**(got if isinstance(got, dict) else {}), "status": "did not finish in time"}


class ApiDoer:
    """The loads done through the API: only for the unit tests and a caller with no browser of its own. The suite itself
    never uses it: run.tutorial_tests always passes the screens' doer (tutorials_film.ScreenDoer, D1138)."""
    filmed = False

    def __init__(self, base: str, token: str):
        self.base, self.token = base, token

    def start_chain(self, chain: str, mid: str) -> None:
        """Nothing to get ready: the API needs no browser for a chain."""
        pass

    def end_chain(self, chain: str) -> str:
        """No video when the loads are done through the API."""
        return ""

    def upload(self, mid: str, file: str, content: bytes) -> tuple[str, str]:
        """(the load's id, why not)."""
        st, up = upload(self.base, f"/api/v1/models/{mid}/loads", self.token, file, content)
        load = str(((up.get("load") or {}) if isinstance(up, dict) else {}).get("id") or "")
        return (load, "") if st in (200, 201, 202) and load else ("", f"the upload answered {st}: {str(up)[:300]}")

    def map(self, load: str) -> str:
        """The CMDB export's columns mapped as tutorial X-03 says; why not, or nothing when done."""
        st, m = call(self.base, "POST", f"/api/v1/loads/{load}/mapping", self.token, {"mapping": CMDB_MAPPING})
        if st not in (200, 202):
            return f"mapping its columns answered {st}: {str(m)[:300]}"
        _wait_task(self.base, self.token, m)
        return ""

    def forget(self, load: str) -> str:
        """A lesson about mistakes: its load forgotten once its mistakes are checked, so nothing is added."""
        st, got = call(self.base, "DELETE", f"/api/v1/loads/{load}", self.token)
        return "" if st in (200, 202, 204) else f"forgetting it answered {st}: {str(got)[:200]}"

    def add(self, load: str) -> str:
        """The previewed rows added to the run's uncommitted changes; why not, or nothing when done."""
        st, task = call(self.base, "POST", f"/api/v1/loads/{load}/add", self.token)
        done, why, _a = _wait_task(self.base, self.token, task) if st in (200, 202) else (False, f"answered {st}: {str(task)[:200]}", {})
        return "" if done else why or "not done"

    def commit(self, mid: str, message: str) -> str:
        """The model's uncommitted changes committed with the lesson's message; why not, or nothing."""
        st, c = call(self.base, "POST", f"/api/v1/models/{mid}/changes/commit", self.token, {"message": message}, timeout=600)
        return "" if st in (200, 201) else f"the commit answered {st}: {str(c)[:300]}"

    def close(self) -> None:
        """Nothing to close when the loads are done through the API."""
        pass


def pending(base: str, token: str, mid: str) -> int | None:
    """The run's own uncommitted changes left in a model (None: not known)."""
    st, page = call(base, "GET", f"/api/v1/models/{mid}/changes", token)
    return int(page.get("pending_count") or 0) if st == 200 and isinstance(page, dict) else None


def run(base: str, token: str, ids: dict[str, str], record: Record, register: Register, log=print,
        version: str = "", get=fetch, doer=None) -> dict[str, int]:
    """Every tutorial's files downloaded, its loads run as its lesson says, its answers read. doer: how the loads are
    done (the suite always passes tutorials_film.ScreenDoer, filmed or not, D1138; ApiDoer only when none is given)."""
    doer = doer or ApiDoer(base, token)
    try:
        return _run(base, token, ids, record, register, log, get, doer, version)
    finally:
        # the browser and Playwright closed however the suite ends: one left started (an early return, the catalogue
        # not reached) made the journeys' Playwright refuse to start ("inside the asyncio loop") and ended the whole
        # self-test there, its coverage and the suites after it never run (D1375; the server, 31 Dec 2026, 09:34)
        doer.close()


def _run(base: str, token: str, ids: dict[str, str], record: Record, register: Register, log, get, doer,
         version: str) -> dict[str, int]:
    """run's body: the doer is closed by run."""
    counts = {"passed": 0, "failed": 0, "skipped": 0}

    def rec(name: str, outcome: str, detail: str = "", t0: float | None = None, video: str = "") -> None:
        counts[outcome] = counts.get(outcome, 0) + 1
        ms = int((time.time() - (t0 or time.time())) * 1000)
        if video:
            record(f"tutorial: {name}", outcome, detail[:500], ms, video=video)
        else:
            record(f"tutorial: {name}", outcome, detail[:500], ms)
    t0 = time.time()
    ref, cat, why = catalogue(version, get)
    if cat is None:
        rec("the catalogue downloads", "skipped" if "cannot reach" in why else "failed", why, t0)
        return counts
    rec("the catalogue downloads", "passed", f"{len(cat.get('tutorials', []))} tutorials, from {ref}", t0)
    files: dict[str, bytes] = {}
    for t in cat.get("tutorials", []):
        for name in list(t.get("start", [])) + list(t.get("answers", [])):
            t1 = time.time()
            st, body = get(raw(ref, f"files/{t['id']}/{name}"))
            if st == 200 and body:
                files[f"{t['id']}/{name}"] = body
                rec(f"{t['id']} downloads {name}", "passed", f"{len(body)} bytes", t1)
            else:
                rec(f"{t['id']} downloads {name}", "failed", f"answered {st or 'nothing'}{', empty' if st == 200 else ''}", t1)
            if name.endswith("-answers.xlsx") and f"{t['id']}/{name}" in files:
                ok, detail = answers_ok(files[f"{t['id']}/{name}"])
                rec(f"{t['id']} answers {name}", "passed" if ok else "failed", detail, t1)
    st, answer = call(base, "GET", "/api/v1/models", token)
    root, _lib = sources(_models(answer)) if st == 200 else (None, None)
    if not root:
        rec("the loads", "skipped", "no ArchiMate 4 root metamodel to make the tutorials' models from")
        return counts
    sid = ids.get("sid") or "run"
    for chain, steps in CHAINS:
        t1 = time.time()
        name = f"self_test_{sid} tutorials {chain}"
        st, made = call(base, "POST", "/api/v1/models", token, {"kind": "project", "name": name, "source": str(root["id"]),
                                                                "copy": "metamodel", "wait": True, "icon": "building",
                                                                "description": "made by the self-test's tutorials suite"},
                        timeout=600)
        mid = _id(made)
        if mid:
            register("model", mid, name)
        if st not in (200, 201) or not mid:
            rec(f"{chain}: a model from ArchiMate 4", "failed", f"{st}: {str(made)[:300]}", t1)
            continue
        try:
            doer.start_chain(chain, mid)
        except Exception as exc:  # noqa: BLE001 - its screen did not open: the chain's loads are not done, the run goes on
            rec(f"{chain}: on the screens", "failed", f"its first screen did not open: {str(exc)[:300]}", t1)
            continue
        _steps(base, token, chain, mid, steps, files, doer, rec)
        video = ""
        try:
            video = doer.end_chain(chain)
        except Exception as exc:  # noqa: BLE001 - no video, the results stand
            log(f"tutorials: {chain}: no video ({exc})")
        if doer.filmed:
            rec(f"{chain}: filmed", "passed" if video else "failed", video or "no video was kept", t1, video)
    _lessons(base, token, sid, root, cat, files, rec, register, doer)   # M-07 and M-08 on the screens too (D1340)
    log(f"tutorials: {counts['passed']} passed, {counts['failed']} failed, {counts['skipped']} skipped (files from {ref})"
        + (", filmed" if doer.filmed else ""))
    return counts


def _lessons(base: str, token: str, sid: str, root: dict, cat: dict, files: dict[str, bytes], rec, register: Register,
             doer=None) -> None:
    """M-07 and M-08 (D1303), when the catalogue lists them: done on the screens by the run's browser (doer, D1340), on a
    model of the run's own made from ArchiMate 4 (tutorials_lessons.py). Then the Industry packs path, I-01 to I-04 (D1327,
    tutorials_packs.py), on models of the run's own made from its starting files."""
    from . import tutorials_lessons as tl
    from . import tutorials_packs as tp
    # a lesson that breaks is one failure with why, never the end of the run (D1396: a space in an address stopped the
    # whole self-test at I-03 on 1 Jan 2027, every suite after the tutorials not run)
    t1 = time.time()
    try:
        _grid_lessons(base, token, sid, root, cat, files, rec, register, tl, doer)
    except Exception as exc:  # noqa: BLE001 - kept as the lessons' failure, the run goes on
        rec("M-07 and M-08: the lessons", "failed", f"they stopped: {type(exc).__name__}: {str(exc)[:400]}", t1)
    t1 = time.time()
    try:
        tp.run(base, token, sid, cat, files, rec, register, doer)
    except Exception as exc:  # noqa: BLE001 - kept as the lessons' failure, the run goes on
        rec("I-01 to I-04: the lessons", "failed", f"they stopped: {type(exc).__name__}: {str(exc)[:400]}", t1)


def _grid_lessons(base: str, token: str, sid: str, root: dict, cat: dict, files: dict[str, bytes], rec, register: Register, tl,
                  doer=None) -> None:
    """M-07 and M-08 on a model of the run's own made from ArchiMate 4."""
    if "M-07" not in {t.get("id") for t in cat.get("tutorials", [])}:
        return
    t1 = time.time()
    name = f"self_test_{sid} tutorials grid and drawing"
    st, made = call(base, "POST", "/api/v1/models", token, {"kind": "project", "name": name, "source": str(root["id"]),
                                                            "copy": "metamodel", "wait": True, "icon": "building",
                                                            "description": "made by the self-test's tutorials suite (M-07, M-08)"},
                    timeout=600)
    mid = _id(made)
    if mid:
        register("model", mid, name)
    if st not in (200, 201) or not mid:
        rec("M-07 a model from ArchiMate 4", "failed", f"{st}: {str(made)[:300]}", t1)
        return
    tl.run(base, token, mid, cat, files, rec, doer)


def _steps(base: str, token: str, chain: str, mid: str, steps, files: dict[str, bytes], doer, rec) -> None:
    """One chain's loads, in the lessons' order: done by the doer, checked through the API."""
    for tid, file, how in steps:
        t2 = time.time()
        what = f"{tid} loads {file}"
        content = files.get(f"{tid}/{file}")
        if content is None:
            rec(what, "failed", "the file did not download", t2)
            continue
        load, why = doer.upload(mid, file, content)
        if not load:
            rec(what, "failed", why, t2)
            continue
        got = _wait_load(base, token, load)
        if how == "map":
            if not got.get("needs_mapping"):
                rec(what, "failed", f"it should ask for its columns to be mapped; {got.get('status')}: {got.get('message')}", t2)
                continue
            why = doer.map(load)
            if why:
                rec(what, "failed", why, t2)
                continue
            got = _wait_load(base, token, load)
        if got.get("status") != "previewed":
            rec(what, "failed", f"the preview: {got.get('status')}: {got.get('message') or ''}", t2)
            continue
        summary = got.get("summary") or {}
        if how == "problems":
            ok, detail = problems_match(tid, got.get("rows") or [])
            gone = doer.forget(load)
            rec(what, "passed" if ok and not gone else "failed", detail + (f"; {gone}" if gone else ""), t2)
            continue
        if summary.get("problem"):
            bad = [f"{r.get('sheet')} row {r.get('row')}: {'; '.join(r.get('problems') or [])}"
                   for r in got.get("rows") or [] if r.get("action") == "problem"][:3]
            rec(what, "failed", f"{summary.get('problem')} problem rows: {' | '.join(bad)}", t2)
            continue
        why = doer.add(load)
        if why:
            rec(what, "failed", f"adding the rows: {why}", t2)
            continue
        why = doer.commit(mid, f"Tutorial {tid}: {file}")
        if why:
            rec(what, "failed", why, t2)
            continue
        after = _wait_load(base, token, load, 60)
        left = pending(base, token, mid)
        ok = after.get("status") == "added" and not left
        rec(what, "passed" if ok else "failed",
            f"{summary.get('new', 0)} new, {summary.get('changed', 0)} changed, committed" if ok else
            f"the load says {after.get('status')}; uncommitted changes left: {left}", t2)
