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
               the six ArchiMate layers in order (N-01 to N-06);
               the claims domain (A-01), the rows with mistakes (A-02, not added) and the messy rows (A-08);
               the portfolio (R-01) and the insurer to acquire (C-01).
             Each preview must show no problem row, except where the lesson's point is the problems (A-02, M-04): there,
             exactly the rows it names, and the correct row new. Then the rows are added and committed, and the load
             must say added.
  answers    every answer file reads, with an answer on every row.

One result each, "tutorial: <id> <what>". Standard library only (urllib), as the other API suites."""

from __future__ import annotations

import io
import json
import time
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable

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
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "EA-Explorer-self-test"}),
                                    timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, b""


def raw(ref: str, path: str) -> str:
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
        shared = [re.sub(r"<[^>]+>", "", s) for s in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode("utf-8", "replace"), re.S)]
    xml = z.read(path).decode("utf-8", "replace")
    rows = re.findall(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', xml, re.S)
    empty = []
    for n, cells in rows:
        if n == "1":
            continue
        c = re.search(r'<c r="C\d+"([^>]*)>(.*?)</c>', cells, re.S)
        value = ""
        if c:
            v = re.search(r"<v>(.*?)</v>", c.group(2), re.S)
            t = re.search(r"<t[^>]*>(.*?)</t>", c.group(2), re.S)
            value = (shared[int(v.group(1))] if 't="s"' in c.group(1) and v else (v.group(1) if v else (t.group(1) if t else "")))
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


def run(base: str, token: str, ids: dict[str, str], record: Record, register: Register, log=print,
        version: str = "", get=fetch) -> dict[str, int]:
    """Every tutorial's files downloaded, its loads run as its lesson says, its answers read."""
    counts = {"passed": 0, "failed": 0, "skipped": 0}

    def rec(name: str, outcome: str, detail: str = "", t0: float | None = None) -> None:
        counts[outcome] = counts.get(outcome, 0) + 1
        record(f"tutorial: {name}", outcome, detail[:500], int((time.time() - (t0 or time.time())) * 1000))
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
        for tid, file, how in steps:
            t2 = time.time()
            what = f"{tid} loads {file}"
            content = files.get(f"{tid}/{file}")
            if content is None:
                rec(what, "failed", "the file did not download", t2)
                continue
            st, up = upload(base, f"/api/v1/models/{mid}/loads", token, file, content)
            load = str(((up.get("load") or {}) if isinstance(up, dict) else {}).get("id") or "")
            if st not in (200, 201, 202) or not load:
                rec(what, "failed", f"the upload answered {st}: {str(up)[:300]}", t2)
                continue
            got = _wait_load(base, token, load)
            if how == "map":
                if not got.get("needs_mapping"):
                    rec(what, "failed", f"it should ask for its columns to be mapped; {got.get('status')}: {got.get('message')}", t2)
                    continue
                st, m = call(base, "POST", f"/api/v1/loads/{load}/mapping", token, {"mapping": CMDB_MAPPING})
                if st not in (200, 202):
                    rec(what, "failed", f"mapping its columns answered {st}: {str(m)[:300]}", t2)
                    continue
                _wait_task(base, token, m)
                got = _wait_load(base, token, load)
            if got.get("status") != "previewed":
                rec(what, "failed", f"the preview: {got.get('status')}: {got.get('message') or ''}", t2)
                continue
            summary = got.get("summary") or {}
            if how == "problems":
                ok, detail = problems_match(tid, got.get("rows") or [])
                rec(what, "passed" if ok else "failed", detail, t2)
                call(base, "DELETE", f"/api/v1/loads/{load}", token)
                continue
            if summary.get("problem"):
                bad = [f"{r.get('sheet')} row {r.get('row')}: {'; '.join(r.get('problems') or [])}"
                       for r in got.get("rows") or [] if r.get("action") == "problem"][:3]
                rec(what, "failed", f"{summary.get('problem')} problem rows: {' | '.join(bad)}", t2)
                continue
            st, task = call(base, "POST", f"/api/v1/loads/{load}/add", token)
            done, why, _a = _wait_task(base, token, task) if st in (200, 202) else (False, f"answered {st}: {str(task)[:200]}", {})
            if not done:
                rec(what, "failed", f"adding the rows: {why}", t2)
                continue
            st, c = call(base, "POST", f"/api/v1/models/{mid}/changes/commit", token, {"message": f"Tutorial {tid}: {file}"},
                         timeout=600)
            if st not in (200, 201):
                rec(what, "failed", f"the commit answered {st}: {str(c)[:300]}", t2)
                continue
            after = _wait_load(base, token, load, 60)
            ok = after.get("status") == "added"
            rec(what, "passed" if ok else "failed",
                f"{summary.get('new', 0)} new, {summary.get('changed', 0)} changed, committed" if ok else f"the load says {after.get('status')}", t2)
    log(f"tutorials: {counts['passed']} passed, {counts['failed']} failed, {counts['skipped']} skipped (files from {ref})")
    return counts
