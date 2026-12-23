"""Canvases, operating models, documents and their versions, and documents made from templates, checked for the
right answer (19.6 item 4; owner, 17 Dec 2026, 07:15: "do 4"; the reports' rule kept: "only test queries not UI").
Through the API only, in the run's own project, as its Super Admin. Each check builds something known and reads back
exactly what the product says it is: the marks of a working copy, a comparison item by item, the gaps between two
states of an operating model and the tasks made from them, the bytes of every version of a document. One result each,
"content: <what>", in the API scenarios suite. What it makes goes with the run's project at the end of the run (and is
removed here as it goes where it can be).

  canvases          a current state; a working copy with one item changed, one crossed out and one added (the marks
                    and the old text kept); the comparison of the two (2 the same, 1 changed, 1 removed, 1 added, in
                    their blocks); the clean target made from the copy (no marks, the crossed-out item gone); the
                    comparison exported for draw.io (one shape per item, coloured by what happened to it), as PDF and as
                    PowerPoint (the new text on the slide); an agreed canvas a draft again once changed
  operating models  a blank one with a team, a forum, a measure and a lane with two steps; the target a copy (no gaps);
                    the team grown, the forum gone, a system and a step added: exactly those four gaps, worded as the
                    picture words them; the team's gap made a task with its title; the comparison exported as PNG
                    (3200 x 2000), PDF and PowerPoint; agreed, then a draft again once changed
  documents         a document uploaded to a document class of the run's own: its bytes and your version 0.1; checked
                    out and checked in: version 2 (0.2), the versions newest first, each version's bytes as uploaded;
                    the same file again refused (nothing changed), the check-out undone
  templates         a document made from a library template: named <library>-<file>, origin template, version 1 the
                    template's own bytes; after a new version, version 1 is still the template"""

from __future__ import annotations

import io
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
from collections.abc import Callable

from defusedxml import ElementTree as ET

Record = Callable[..., None]
WAIT_S = 240          # the document class's folder in Documents is made by a job within a minute


class Api:
    """The API as the run's Super Admin: JSON, raw bytes and multipart."""

    def __init__(self, base: str, token: str, opener=None):
        self.base, self.token = base.rstrip("/"), token
        self.opener = opener

    def _open(self, req, timeout: int):
        from .. import httpopen
        return (self.opener or httpopen.urlopen)(req, timeout=timeout)

    def raw(self, method: str, path: str, body: bytes | None = None, ctype: str = "application/json",
            timeout: int = 120) -> tuple[int, bytes, str]:
        """One call: (HTTP status, the answer's bytes, its content type); a refusal is an answer, not an error."""
        req = urllib.request.Request(self.base + path, data=body, method=method.upper(),
                                     headers={"Authorization": f"Bearer {self.token}", "Content-Type": ctype})
        try:
            with self._open(req, timeout) as resp:
                return resp.status, resp.read(), resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read(), exc.headers.get("Content-Type", "") if exc.headers else ""

    def json(self, method: str, path: str, body=None, ok=(200, 201, 202, 204), timeout: int = 120):
        """One call with a JSON body and a JSON answer; any other status than ok raises ApiError with the API's words."""
        status, data, _ct = self.raw(method, path, json.dumps(body).encode() if body is not None else None, timeout=timeout)
        if status not in ok:
            raise ApiError(status, data.decode("utf-8", "replace")[:300], f"{method.upper()} {path}")
        return json.loads(data) if data else {}

    def form(self, path: str, fields: dict[str, str], file: tuple[str, bytes] | None = None, ok=(200, 201)):
        """A multipart POST: the fields and one file (name, bytes) as "file"."""
        b = uuid.uuid4().hex
        parts = []
        for k, v in fields.items():
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        if file:
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{file[0]}"\r\n'
                         f"Content-Type: application/octet-stream\r\n\r\n".encode() + file[1] + b"\r\n")
        parts.append(f"--{b}--\r\n".encode())
        status, data, _ct = self.raw("post", path, b"".join(parts), f"multipart/form-data; boundary={b}")
        if status not in ok:
            raise ApiError(status, data.decode("utf-8", "replace")[:300], f"POST {path}")
        return json.loads(data) if data else {}


class ApiError(Exception):
    """The API refused a call: its HTTP status and its own words, for the check's detail."""

    def __init__(self, status: int, text: str, call: str):
        super().__init__(f"{call}: HTTP {status}: {text}")
        self.status, self.text = status, text


def _same(got, want) -> tuple[bool, str]:
    return (True, "") if got == want else (False, f"got {got!r}, expected {want!r}")


# ---------------------------------------------------------------- canvases
def canvases(api: Api, b: str, sid: str, check: Callable) -> None:
    """The canvas checks: a current state, its working copy with marks, the comparison, the clean target, the exports
    and an agreed canvas changed; the canvases are removed at the end."""
    name = f"self_test_{sid} lending canvas"
    cur = api.json("post", f"{b}/canvases", {"name": name, "kind": "current"})["id"]
    ids = {}
    for block, txt, note in (("value_propositions", "Fast loans", ""), ("customer_segments", "Home buyers", ""),
                             ("key_partners", "Credit bureau", "two of them"), ("channels", "Branches", "")):
        ids[block] = api.json("post", f"{b}/canvases/{cur}/items", {"block": block, "text": txt, "note": note})["id"]
    work = api.json("post", f"{b}/canvases/{cur}/copy", {"kind": "working", "name": f"{name} working"})["id"]
    wc = api.json("get", f"{b}/canvases/{work}")
    w_ids = {k: v[0]["id"] for k, v in wc["blocks"].items() if v}
    api.json("put", f"{b}/canvas-items/{w_ids['value_propositions']}", {"text": "Instant loans"})
    api.json("delete", f"{b}/canvas-items/{w_ids['channels']}")
    api.json("post", f"{b}/canvases/{work}/items", {"block": "revenue_streams", "text": "Loan interest"})
    wc = api.json("get", f"{b}/canvases/{work}")
    got = sorted((k, i["text"], i["mark"], i["was_text"] or "") for k, v in wc["blocks"].items() for i in v)
    check("content: a canvas's working copy keeps its marks: changed with the old text, crossed out, added",
          *_same(got, sorted([("value_propositions", "Instant loans", "changed", "Fast loans"),
                              ("customer_segments", "Home buyers", "", ""), ("key_partners", "Credit bureau", "", ""),
                              ("channels", "Branches", "removed", ""), ("revenue_streams", "Loan interest", "added", "")])))
    cmp = api.json("get", f"{b}/canvases/{cur}/compare/{work}")
    rows = sorted((k, r["state"], r["text"], r["was_text"] or "") for k, v in cmp["blocks"].items() for r in v)
    ok1, why1 = _same(cmp["counts"], {"same": 2, "added": 1, "changed": 1, "removed": 1})
    ok2, why2 = _same(rows, sorted([("value_propositions", "changed", "Instant loans", "Fast loans"),
                                    ("customer_segments", "same", "Home buyers", ""), ("key_partners", "same", "Credit bureau", ""),
                                    ("channels", "removed", "Branches", ""), ("revenue_streams", "added", "Loan interest", "")]))
    check("content: two canvases compared item by item: 2 the same, 1 changed, 1 removed, 1 added, each in its block",
          ok1 and ok2, why1 or why2)
    tgt = api.json("post", f"{b}/canvases/{work}/clean", {"name": f"{name} target", "kind": "target"})["id"]
    tc = api.json("get", f"{b}/canvases/{tgt}")
    got = sorted((k, i["text"], i["mark"]) for k, v in tc["blocks"].items() for i in v)
    check("content: the clean canvas made from the working copy: the crossed-out item gone, no marks, a target state",
          *_same((tc["kind"], got), ("target", sorted([("value_propositions", "Instant loans", ""),
                                                       ("customer_segments", "Home buyers", ""), ("key_partners", "Credit bureau", ""),
                                                       ("revenue_streams", "Loan interest", "")]))))
    status, data, _ct = api.raw("get", f"{b}/canvases/{cur}/export?format=drawio&compare={work}")
    fills = {}
    try:
        for cell in ET.fromstring(data).iter("mxCell"):
            parent, st = cell.get("parent") or "", cell.get("style") or ""
            if parent.startswith("b_") and "fillColor=#" in st:
                words = [w for w in re.split(r"<[^>]+>", cell.get("value") or "") if w.strip()]
                fills[(parent[2:], words[0] if words else "")] = st.split("fillColor=#")[1][:6]
        ok = status == 200 and fills == {("value_propositions", "Fast loans"): "FFF8C5", ("customer_segments", "Home buyers"): "FFFFFF",
                                          ("key_partners", "Credit bureau"): "FFFFFF", ("channels", "Branches"): "FFEBE9",
                                          ("revenue_streams", "Loan interest"): "DAFBE1"}
        why = "" if ok else f"HTTP {status}; the shapes: {fills}"
    except ET.ParseError as exc:
        ok, why = False, f"HTTP {status}; not draw.io XML: {exc}"
    check("content: the comparison for draw.io: one shape per item, amber changed (old text first), red removed, green added",
          ok, why)
    s_pdf, pdf, _ = api.raw("get", f"{b}/canvases/{tgt}/export?format=pdf")
    s_ppt, ppt, _ = api.raw("get", f"{b}/canvases/{tgt}/export?format=pptx")
    words = _pptx_text(ppt) if s_ppt == 200 else ""
    ok = s_pdf == 200 and pdf[:5] == b"%PDF-" and all(w in words for w in ("Instant loans", "Home buyers", "Credit bureau",
                                                                             "Loan interest")) and "Branches" not in words
    check("content: the clean canvas as PDF and PowerPoint: a PDF, and a slide with its four items and not the removed one",
          ok, "" if ok else f"PDF HTTP {s_pdf} {pdf[:5]!r}; PowerPoint HTTP {s_ppt}; slide text: {words[:300]!r}")
    api.json("put", f"{b}/canvases/{tgt}", {"status": "agreed"})
    agreed = api.json("get", f"{b}/canvases/{tgt}")["status"]
    api.json("post", f"{b}/canvases/{tgt}/items", {"block": "cost_structure", "text": "Funding cost"})
    after = api.json("get", f"{b}/canvases/{tgt}")["status"]
    check("content: an agreed canvas is a draft again once it is changed", *_same((agreed, after), ("agreed", "draft")))
    for c in (tgt, work, cur):
        api.json("delete", f"{b}/canvases/{c}")


def _pptx_text(data: bytes) -> str:
    """Every slide's text of a PowerPoint file."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            out = []
            for n in sorted(z.namelist()):
                if n.startswith("ppt/slides/slide") and n.endswith(".xml"):
                    out += [t.text or "" for t in ET.fromstring(z.read(n)).iter()
                            if t.tag.endswith("}t")]
            return " ".join(out)
    except zipfile.BadZipFile:
        return ""


# ---------------------------------------------------------------- operating models
def operating_models(api: Api, b: str, sid: str, check: Callable) -> None:
    """The operating model checks: a current state, its target as a copy, the gaps after four changes, a gap made a
    task, the exports and an agreed model changed; the operating model is removed at the end."""
    name = f"self_test_{sid} lending operations"
    made = api.json("post", f"{b}/operating-models", {"name": name, "template": "blank"})
    om, cur = made["id"], made["state"]
    team = api.json("post", f"{b}/operating-model-states/{cur}", {"area": "teams", "name": "Underwriting", "count": "5",
                                                                   "does": "Assess loans"})["id"]
    forum = api.json("post", f"{b}/operating-model-states/{cur}", {"area": "forums", "name": "Credit committee",
                                                                    "cadence": "weekly", "chair": "CRO"})["id"]
    api.json("post", f"{b}/operating-model-states/{cur}", {"area": "measures", "name": "Approval time", "owner": "Ops",
                                                           "current": "5 days", "target": "2 days", "cadence": "monthly"})
    lane = api.json("post", f"{b}/operating-model-states/{cur}", {"area": "lanes", "name": "Intake", "owner": "Branch"})["id"]
    for s in ("Receive", "Check"):
        api.json("post", f"{b}/operating-model-states/{cur}", {"area": "steps", "lane": lane, "text": s})
    tgt = api.json("post", f"{b}/operating-models/{om}/states", {"kind": "target", "from": cur})["id"]
    first = api.json("get", f"{b}/operating-models/{om}/gaps?from={cur}&to={tgt}")
    check("content: an operating model's target made as a copy of the current state: every item the same, no gaps",
          *_same(first["counts"], {"added": 0, "changed": 0, "removed": 0}))
    api.json("put", f"{b}/operating-model-states/{tgt}/teams/{team}", {"count": "8"})
    api.json("delete", f"{b}/operating-model-states/{tgt}/forums/{forum}")
    api.json("post", f"{b}/operating-model-states/{tgt}", {"area": "systems", "name": "Loan Origination"})
    api.json("post", f"{b}/operating-model-states/{tgt}", {"area": "steps", "lane": lane, "text": "Score"})
    gaps = api.json("get", f"{b}/operating-models/{om}/gaps?from={cur}&to={tgt}")
    got = sorted((g["area"], g["change"], g["text"], g["was"], g["lane"]) for g in gaps["gaps"])
    want = sorted([("teams", "changed", "Underwriting (8): Assess loans", "Underwriting (5): Assess loans", ""),
                   ("forums", "removed", "Credit committee · weekly · chair CRO", "", ""),
                   ("systems", "added", "Loan Origination", "", ""), ("steps", "added", "Score", "", "Intake")])
    ok1, why1 = _same(gaps["counts"], {"added": 2, "changed": 1, "removed": 1})
    ok2, why2 = _same(got, want)
    check("content: the gaps between two states: the team grown, the forum gone, a system and a step added, worded as the "
          "picture words them", ok1 and ok2, why1 or why2)
    api.json("post", f"{b}/operating-models/{om}/tasks", {"from": cur, "to": tgt, "keys": [f"teams:{team}"]})
    title = f"{name}: Change teams: Underwriting (8): Assess loans"
    tasks = json.dumps(api.json("get", f"{b}/tasks"))
    check("content: a gap made a task of the project, with its title", title in tasks,
          "" if title in tasks else f"no task called {title!r}")
    s_png, png, _ = api.raw("get", f"{b}/operating-models/{om}/export?format=png&state={tgt}&compare={cur}")
    size = (int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")) if png[:8] == b"\x89PNG\r\n\x1a\n" else None
    s_pdf, pdf, _ = api.raw("get", f"{b}/operating-models/{om}/export?format=pdf&state={tgt}&compare={cur}")
    s_ppt, ppt, _ = api.raw("get", f"{b}/operating-models/{om}/export?format=pptx&state={tgt}&compare={cur}")
    words = _pptx_text(ppt) if s_ppt == 200 else ""
    ok = (s_png == 200 and size == (3200, 2000) and s_pdf == 200 and pdf[:5] == b"%PDF-"
          and all(w in words for w in ("Underwriting (8)", "Loan Origination", "Score", "Credit committee")))
    check("content: the comparison exported: a PNG of 3200 x 2000, a PDF, and a slide with the changes and the removed forum",
          ok, "" if ok else f"PNG HTTP {s_png} size {size}; PDF HTTP {s_pdf} {pdf[:5]!r}; PowerPoint HTTP {s_ppt}: {words[:300]!r}")
    api.json("put", f"{b}/operating-models/{om}", {"status": "agreed"})
    agreed = api.json("get", f"{b}/operating-models/{om}")["status"]
    api.json("post", f"{b}/operating-model-states/{tgt}", {"area": "suppliers", "name": "Credit bureau"})
    after = api.json("get", f"{b}/operating-models/{om}")["status"]
    check("content: an agreed operating model is a draft again once it is changed", *_same((agreed, after), ("agreed", "draft")))
    api.json("delete", f"{b}/operating-models/{om}")


# ---------------------------------------------------------------- documents and their versions
def _with_folder(fn, seconds: int = WAIT_S, sleep=time.sleep):
    """fn(), tried again while the document class's folder is still being made in Documents (409, "not built yet")."""
    end = time.time() + seconds
    while True:
        try:
            return fn()
        except ApiError as exc:
            if exc.status != 409 or "not built yet" not in exc.text or time.time() > end:
                raise
        sleep(5)


def _stored(api: Api, path: str, want: bytes | None = None, seconds: int = WAIT_S, sleep=time.sleep) -> tuple[int, bytes]:
    """GET path until Documents has stored the file (D1221): it stores in the background, answering 409 ("still storing")
    or 404 (a version not there yet) meanwhile; with want, until those bytes come back. The last status and bytes."""
    end = time.time() + seconds
    while True:
        s, got, _ = api.raw("get", path)
        if (s == 200 and (want is None or got == want)) or (s not in (200, 404, 409)) or time.time() > end:
            return s, got
        sleep(5)


def _doc_row(api: Api, b: str, doc: str) -> dict:
    listed = api.json("get", f"{b}/documents")
    rows = listed.get("documents", listed) if isinstance(listed, dict) else listed
    return next((d for d in rows if str(d.get("id")) == doc), {})


def documents(api: Api, b: str, sid: str, check: Callable, sleep=time.sleep) -> None:
    """The document checks in a document class of the run's own: an upload, a check-out and check-in, every version's
    bytes, the same file refused; then a document from a template; the documents are deleted at the end."""
    item = api.json("post", f"{b}/items", {"name": f"self_test_{sid} lending papers"})["item"]
    one = f"self_test {sid}: the first version of the lending paper\n".encode()
    two = f"self_test {sid}: the second version, with the approval limits\n".encode()
    fname = f"self_test_{sid}_lending.txt"
    doc = _with_folder(lambda: api.form(f"{b}/items/{item}/documents", {"title": f"self_test_{sid} lending paper"},
                                        (fname, one)), sleep=sleep)["id"]
    s, got = _stored(api, f"{b}/documents/{doc}", sleep=sleep)
    row = _doc_row(api, b, doc)
    check("content: a document uploaded: the same bytes back, version 1, your version 0.1",
          s == 200 and got == one and row.get("versions") == 1 and row.get("user_version") == "0.1",
          "" if s == 200 and got == one and row.get("versions") == 1 and row.get("user_version") == "0.1"
          else f"HTTP {s}, {len(got)} bytes (sent {len(one)}); versions {row.get('versions')}, your version {row.get('user_version')}")
    api.json("post", f"{b}/documents/{doc}/checkout", {})
    api.form(f"{b}/documents/{doc}/checkin", {"comment": "the approval limits added"}, (fname, two))
    latest = _stored(api, f"{b}/documents/{doc}", two, sleep=sleep)      # version 2 stored before it is read or compared
    v2 = _stored(api, f"{b}/documents/{doc}/versions/2", sleep=sleep)
    v1 = _stored(api, f"{b}/documents/{doc}/versions/1", sleep=sleep)
    vs = api.json("get", f"{b}/documents/{doc}/versions")["versions"]
    got = ([v["version"] for v in vs], [v.get("user_version") for v in vs], v1[1] == one, v2[1] == two, latest[1] == two)
    check("content: checked out and in: version 2 (0.2), the versions newest first, each version's bytes as uploaded",
          *_same(got, ([2, 1], ["0.2", "0.1"], True, True, True)))
    api.json("post", f"{b}/documents/{doc}/checkout", {})
    try:
        api.form(f"{b}/documents/{doc}/checkin", {"comment": "nothing really"}, (fname, two))
        refused, why = False, "the same file was taken as version 3"
    except ApiError as exc:
        refused, why = exc.status == 409 and "same as version 2" in exc.text, f"HTTP {exc.status}: {exc.text}"
    try:
        api.json("post", f"{b}/documents/{doc}/undo-checkout", {})
        undone = ""
    except ApiError as exc:            # taken as a new version, the check-out ended with it: nothing to undo
        undone = f"; the check-out could not be undone (HTTP {exc.status}: {exc.text[:120]})"
    after = api.json("get", f"{b}/documents/{doc}/versions")["versions"]
    good = refused and len(after) == 2 and not undone
    check("content: the same file checked in again is refused (nothing changed); the check-out undone, still 2 versions",
          good, "" if good else f"{why}; versions now {len(after)}{undone}")
    templates(api, b, sid, item, check, sleep)
    api.json("post", f"{b}/documents/{doc}/delete", {})


def templates(api: Api, b: str, sid: str, item: str, check: Callable, sleep=time.sleep) -> None:
    """A document made from a library template."""
    libs = api.json("get", "/api/v1/projects/library").get("libraries") or []
    tpl, lib = None, None
    for lib in [x for x in libs if x.get("usable")]:
        listed = api.json("get", f"/api/v1/projects/library/libraries/{lib['id']}/templates")
        tpl = next((t for t in listed["templates"] if t["has_file"]), None)
        if tpl:
            break
    if not tpl:
        check("content: a document made from a template is the template's own file", False,
              "no template library offered to the Super Admin has a template with its file")
        return
    s, original, _ = api.raw("get", f"/api/v1/projects/library/templates/{tpl['id']}/file")
    made = api.json("post", f"{b}/items/{item}/documents/from-templates",
                    {"documents": [{"template": tpl["id"], "title": f"self_test_{sid} from a template"}]})["ids"][0]
    _stored(api, f"{b}/documents/{made}", sleep=sleep)
    row = _doc_row(api, b, made)
    v1 = _stored(api, f"{b}/documents/{made}/versions/1", sleep=sleep)
    vs = api.json("get", f"{b}/documents/{made}/versions")["versions"]
    want_name = f"{lib['name']}-{tpl['name']}"
    got = (row.get("file_name"), row.get("origin"), row.get("versions"), [v["version"] for v in vs], v1[1] == original)
    check("content: a document made from a template: named <library>-<file>, from the template, version 1 the template's "
          "own bytes", *_same(got, (want_name, "template", 1, [1], True)))
    api.json("post", f"{b}/documents/{made}/checkout", {})
    api.form(f"{b}/documents/{made}/checkin", {"comment": "filled in"}, (want_name, original + b"\n" if s == 200 else b"x"))
    _stored(api, f"{b}/documents/{made}/versions/2", sleep=sleep)
    first = _stored(api, f"{b}/documents/{made}/versions/1", sleep=sleep)
    check("content: after a new version, version 1 of a document made from a template is still the template",
          first[1] == original, "" if first[1] == original else f"version 1 is {len(first[1])} bytes, the template {len(original)}")
    api.json("post", f"{b}/documents/{made}/delete", {})


# ---------------------------------------------------------------- the run
def run(base: str, tokens: dict[str, str], ids: dict[str, str], record: Record, log=print, sleep=time.sleep,
        api: Api | None = None) -> dict[str, int]:
    """All the content checks in the run's project as its Super Admin, one result each; a part that cannot go on is one
    failure and the next part runs. Skipped without a project or a Super Admin. The counts passed and failed."""
    counts = {"passed": 0, "failed": 0}
    if not ids.get("project"):
        record("content: canvases, operating models and documents", "skipped", "the run has no project of its own", 0)
        return counts
    if api is None and not tokens.get("super-admin"):
        record("content: canvases, operating models and documents", "skipped", "run as one role: these run as the Super Admin", 0)
        return counts
    api = api or Api(base, tokens["super-admin"])
    b = f"/api/v1/projects/{ids['project']}"
    sid = ids.get("sid", "")

    def check(name: str, ok: bool, detail: str = "") -> None:
        record(name, "passed" if ok else "failed", detail or "as worked out", 0)
        counts["passed" if ok else "failed"] += 1

    for what, fn in (("canvases", lambda: canvases(api, b, sid, check)),
                     ("operating models", lambda: operating_models(api, b, sid, check)),
                     ("documents and templates", lambda: documents(api, b, sid, check, sleep))):
        log(f"content: {what}")
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - one failure for the part that could not go on; the next part runs
            check(f"content: {what}: the checks could go no further", False, str(exc).splitlines()[0][:400])
    return counts
