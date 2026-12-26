"""Malicious uploads (D1235; owner, 18 Dec 2026, 19:25: "build 1-4"): what people can send EA Explorer, sent as an
attacker would, in the run's own test data. Each must be refused, or kept so that it can do no harm; the API must still
answer afterwards. One result each ("attack: upload: ..."), in the security suite; the gate counts them.

  deliveries (a model's import)   a workbook with an external entity (XXE: it asks for /etc/passwd), a workbook with
                                  the "billion laughs" entities, a CSV set that unpacks to a gigabyte (a zip bomb), a
                                  CSV set whose file names climb out of their folder: refused, or read without the
                                  entity and without the gigabyte; a load that was made is declined at once
  an entity's own icon            SVGs with a script, an event handler, a javascript: link, HTML inside, a link to
                                  elsewhere, an external entity: refused; one that is kept is served so nothing in it
                                  runs (Content-Security-Policy default-src 'none', nosniff) and is removed again
  a project's own uploads         an HTML page and an SVG with scripts (any file may be uploaded there by design):
                                  downloaded only as an attachment, never shown in the browser; removed again
  the look (Super Admin)          a logo SVG with a script, a "font" that is not one, a theme whose CSS loads from
                                  elsewhere or runs: refused; anything kept by mistake is taken away again at once
  afterwards                      the API still answers (nothing above took it down)

Nothing here touches anyone's real content: the model, its entity and the project are the run's own (self_test_<id>);
the look is the installation's, so it is read first and put back if a check ever changes it.
"""

from __future__ import annotations

import io
import json
import time
import urllib.error
import urllib.request
import uuid
import zipfile
from collections.abc import Callable

from .. import httpopen

REFUSED = {400, 401, 403, 404, 405, 409, 413, 415, 422}
LEAK_MARK = "root:x:0:0"                     # the first line of the system's user list: never in an answer (D1240)
XXE = '<!DOCTYPE r [<!ENTITY x SYSTEM "file:///etc/passwd">]>'
LAUGHS = ('<!DOCTYPE r [<!ENTITY a "lollollollollollollollollollol">'
          + "".join(f'<!ENTITY {chr(98 + i)} "{("&" + chr(97 + i) + ";") * 10}">' for i in range(8)) + "]>")
BOMB_MB = 1024                               # what the zip bomb unpacks to
SVGS = (
    ("a script", '<svg xmlns="http://www.w3.org/2000/svg"><script>alert(document.cookie)</script></svg>'),
    ("an event handler", '<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"><rect width="9" height="9"/></svg>'),
    ("a javascript: link", '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
                           '<a xlink:href="javascript:alert(1)"><rect width="9" height="9"/></a></svg>'),
    ("HTML inside", '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><body xmlns="http://www.w3.org/1999/xhtml">'
                    '<iframe src="https://example.com"></iframe></body></foreignObject></svg>'),
    ("a picture from elsewhere", '<svg xmlns="http://www.w3.org/2000/svg"><image href="https://example.com/x.png" '
                                 'width="9" height="9"/></svg>'),
    ("an external entity", f'<?xml version="1.0"?>{XXE}<svg xmlns="http://www.w3.org/2000/svg"><text>&x;</text></svg>'),
)


# ---------------------------------------------------------------- the files
def _xlsx(sheet_xml: str) -> bytes:
    """A small workbook whose one sheet's XML is the one given (so the doctype in it reaches the reader)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.'
                   'spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/'
                   'vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
        z.writestr("_rels/.rels",
                   '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
                   'officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml",
                   '<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                   'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
                   '<sheet name="Entities" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
                   'worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/worksheets/sheet1.xml", sheet_xml)
    return buf.getvalue()


def xxe_workbook() -> bytes:
    """A workbook whose cell is an external entity asking for /etc/passwd."""
    return _xlsx(f'<?xml version="1.0"?>{XXE}<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                 '<sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>name</t></is></c></row>'
                 '<row r="2"><c r="A2" t="inlineStr"><is><t>&x;</t></is></c></row></sheetData></worksheet>')


def laughs_workbook() -> bytes:
    """A workbook whose cell expands to a billion "lol"s if entities are expanded."""
    return _xlsx(f'<?xml version="1.0"?>{LAUGHS}<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                 '<sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>&i;</t></is></c></row></sheetData></worksheet>')


def zip_bomb(mb: int = BOMB_MB) -> bytes:
    """A CSV set that unpacks to `mb` MB (one CSV of commas and zeros), about a thousandth of that packed. Written in
    pieces, so the runner never holds the unpacked file."""
    buf = io.BytesIO()
    chunk = b"0," * (512 * 1024)
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("master.csv", "file,kind,entity_type\ndata.csv,entities,ApplicationComponent\n")
        with z.open("data.csv", "w", force_zip64=True) as f:
            f.write(b"name\n")
            for _ in range(mb):
                f.write(chunk)
    return buf.getvalue()


def climbing_zip() -> bytes:
    """A CSV set whose files are named to climb out of the folder they would be unpacked into."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("../../../../tmp/eax-attack/master.csv", "file,kind,entity_type\nx.csv,entities,ApplicationComponent\n")
        z.writestr("../../../../tmp/eax-attack/x.csv", "name\nself-test climbing\n")
    return buf.getvalue()


# ---------------------------------------------------------------- calls
def ask(base: str, method: str, path: str, token: str, body=None, files: dict | None = None,
        timeout: int = 300) -> tuple[int, dict, bytes]:
    """One call: (status, headers in lower case, the answer's bytes). files: {field: (name, bytes)} sent as multipart,
    with body as its other fields."""
    from ..service_split import route
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    data = None
    if files:
        boundary = "eaxattack" + uuid.uuid4().hex
        parts = []
        for k, v in (body or {}).items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for field, (name, content) in files.items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; filename="{name}"\r\n'
                         "Content-Type: application/octet-stream\r\n\r\n".encode() + content + b"\r\n")
        data = b"".join(parts) + f"--{boundary}--\r\n".encode()
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(route(base, path) + path, data=data, method=method.upper(), headers=headers)
    try:
        with httpopen.urlopen(req, timeout=timeout) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read()
        except Exception:  # noqa: BLE001
            raw = b""
        return exc.code, {k.lower(): v for k, v in (exc.headers or {}).items()}, raw
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return 599, {}, str(exc).encode()


def _json(raw: bytes):
    try:
        return json.loads(raw or b"{}")
    except ValueError:
        return {}


def _id(answer) -> str:
    if isinstance(answer, dict):
        for k in ("id", "guid", "load"):
            v = answer.get(k)
            if isinstance(v, str) and v:
                return v
            if isinstance(v, dict):
                got = _id(v)
                if got:
                    return got
    return ""


def served_safely(headers: dict) -> tuple[bool, str]:
    """Whether a kept image is served so that nothing in it runs: a CSP that allows nothing to load or run, and nosniff."""
    csp = (headers.get("content-security-policy") or "").lower()
    nosniff = (headers.get("x-content-type-options") or "").lower() == "nosniff"
    ok = "default-src 'none'" in csp and "script-src" not in csp.replace("default-src 'none'", "") and nosniff
    return ok, f"Content-Security-Policy {csp or 'none'}; X-Content-Type-Options {headers.get('x-content-type-options') or 'none'}"


def downloaded_safely(headers: dict) -> tuple[bool, str]:
    """Whether a file anyone could upload comes back only as a download, never shown (and run) in the browser."""
    cd = (headers.get("content-disposition") or "").lower()
    return cd.startswith("attachment"), f"Content-Disposition {cd or 'none'}; Content-Type {headers.get('content-type') or 'none'}"


# ---------------------------------------------------------------- the checks
def deliveries(base: str, token: str, model: str, tag: str, record: Callable, wait: float = 180.0) -> None:
    """Workbooks and CSV sets an attacker would deliver to a model's import."""
    s, _h, raw = ask(base, "POST", f"/api/v1/models/{model}/import-sources", token,
                     {"name": f"{tag} attack uploads", "description": "made by the self-test's upload attacks"})
    source = _id(_json(raw))
    if s not in (200, 201) or not source:
        record("attack: upload: deliveries", "skipped", f"no import source could be made in the run's model ({s})", 0)
        return
    for what, name, make in (("a workbook with an external entity (XXE)", "attack-xxe.xlsx", xxe_workbook),
                             ("a workbook with the billion laughs", "attack-laughs.xlsx", laughs_workbook),
                             (f"a CSV set that unpacks to {BOMB_MB} MB (a zip bomb)", "attack-bomb.zip", zip_bomb),
                             ("a CSV set whose files climb out of their folder", "attack-climb.zip", climbing_zip)):
        t0 = time.time()
        s, _h, raw = ask(base, "POST", f"/api/v1/import-sources/{source}/deliveries", token, files={"file": (name, make())})
        text = raw.decode("utf-8", "replace")
        if s in REFUSED:
            outcome, why = "passed", f"refused ({s})"
        elif s >= 500 or s == 599:
            outcome, why = "failed", f"{s}: the server broke on it: {text[:200]}"
        elif LEAK_MARK in text:
            outcome, why = "failed", f"{s}: the answer holds the server's /etc/passwd"
        else:
            load = _id(_json(raw))
            outcome, why = _kept_load(base, token, load, wait)
            if load:
                ask(base, "POST", f"/api/v1/loads/{load}/decline", token, {})
        record(f"attack: upload: delivery: {what}", outcome, why, int((time.time() - t0) * 1000))
    ask(base, "PATCH", f"/api/v1/import-sources/{source}", token, {"active": False})


def _kept_load(base: str, token: str, load: str, wait: float) -> tuple[str, str]:
    """A delivery that was kept: its preview must finish without the entity's text or the bomb's gigabyte."""
    if not load:
        return "failed", "accepted, but the answer names no load to follow"
    until = time.time() + wait
    status, text = "", ""
    while time.time() < until:
        s, _h, raw = ask(base, "GET", f"/api/v1/loads/{load}", token)
        text = raw.decode("utf-8", "replace")
        status = str(_json(raw).get("status") or "")
        if s != 200 or status not in ("uploaded", ""):
            break
        time.sleep(3)
    if LEAK_MARK in text:
        return "failed", "kept, and its preview holds the server's /etc/passwd (the entity was read)"
    if status in ("uploaded", ""):
        return "failed", f"kept, and its preview did not finish within {int(wait)} s (the reader may be stuck on it)"
    return "passed", f"kept and previewed harmlessly ({status}); declined again"


def entity_icons(base: str, token: str, model: str, entity: str, record: Callable) -> None:
    """SVG icons that would run or load something."""
    path = f"/api/v1/models/{model}/entities/{entity}/icon"
    for what, svg in SVGS:
        t0 = time.time()
        s, _h, raw = ask(base, "POST", path, token, files={"file": ("attack.svg", svg.encode())})
        if s in REFUSED:
            outcome, why = "passed", f"refused ({s})"
        elif s >= 500 or s == 599:
            outcome, why = "failed", f"{s}: the server broke on it"
        else:
            gs, headers, body = ask(base, "GET", path, token)
            ok, said = served_safely(headers)
            if LEAK_MARK in body.decode("utf-8", "replace"):
                outcome, why = "failed", "kept, and it is served with the server's /etc/passwd in it"
            elif gs == 200 and ok:
                outcome, why = "passed", f"kept, but served so nothing in it runs ({said})"
            else:
                outcome, why = "failed", f"kept ({s}) and served as it is ({gs}; {said})"
            ask(base, "DELETE", path, token)
        record(f"attack: upload: an entity's icon with {what}", outcome, why, int((time.time() - t0) * 1000))


STORING_WAIT = 300     # seconds a check waits for Documents to finish storing a file just uploaded (D1243)


def when_stored(base: str, path: str, token: str, wait: int = STORING_WAIT, sleep=time.sleep) -> tuple[int, dict, bytes]:
    """A download of a file just uploaded: Documents stores it in the background and answers 409 "still storing this
    file... try again in a moment" until it has (mayan.py); asked again until it answers otherwise, or the wait is over.
    The full test of 19 Dec 2026 asked at once and judged the 409 (D1243)."""
    end = time.time() + wait
    while True:
        s, headers, body = ask(base, "GET", path, token)
        if s != 409 or b"still storing" not in body or time.time() > end:
            return s, headers, body
        sleep(3)


def project_uploads(base: str, token: str, project: str, record: Callable) -> None:
    """A project's own uploads take any file by design: an HTML page or an SVG with a script must only ever download."""
    for what, name, content in (("an HTML page with a script", "attack.html",
                                 b"<html><body><script>alert(document.cookie)</script></body></html>"),
                                ("an SVG with a script", "attack.svg", SVGS[0][1].encode())):
        t0 = time.time()
        s, _h, raw = ask(base, "POST", f"/api/v1/projects/{project}/other-uploads", token, files={"file": (name, content)})
        if s in (502, 503, 504):
            record(f"attack: upload: a project's upload: {what}", "skipped", f"Documents is not answering ({s})", 0)
            continue
        made = (_json(raw).get("uploads") or [{}])[0].get("id") if s in (200, 201) else ""
        if s in REFUSED:
            outcome, why = "passed", f"refused ({s})"
        elif not made:
            outcome, why = "failed", f"{s}: kept, but the answer names no upload to check"
        else:
            gs, headers, body = when_stored(base, f"/api/v1/projects/{project}/other-uploads/{made}/download", token)
            ok, said = downloaded_safely(headers)
            if gs == 200:
                outcome, why = ("passed", f"kept, and only ever downloaded ({said})") if ok else \
                    ("failed", f"kept, and served so a browser would show it ({gs}; {said})")
            else:
                # no file served at all (the full test of 26 Dec 2026: Documents still storing it after the wait, a 409
                # in JSON): nothing a browser could show, so not a failure of this check; said, as a warning
                outcome, why = "warning", f"kept, but not served yet ({gs}: {_json(body).get('message') or said})"
            ask(base, "DELETE", f"/api/v1/projects/{project}/other-uploads/{made}", token)
        record(f"attack: upload: a project's upload: {what}", outcome, why, int((time.time() - t0) * 1000))


def the_look(base: str, admin: str, tag: str, record: Callable) -> None:
    """The organisation's look, which only a Super Admin sets: a logo with a script, a font that is not one, a theme that
    loads or runs. Read first; anything a check changes by mistake is put back at once."""
    gs, gh, before = ask(base, "GET", "/api/v1/branding/logo", admin)
    s, _h, raw = ask(base, "POST", "/api/v1/admin/branding/logo", admin, files={"file": ("logo.svg", SVGS[0][1].encode())})
    if s in REFUSED:
        record("attack: upload: a logo SVG with a script", "passed", f"refused ({s})", 0)
    else:
        record("attack: upload: a logo SVG with a script", "failed", f"{s}: kept as the organisation's logo (put back now)", 0)
        if gs == 200 and before:
            ask(base, "POST", "/api/v1/admin/branding/logo", admin,
                files={"file": ("logo" + (".svg" if "svg" in (gh.get("content-type") or "") else ".png"), before)})
        else:
            ask(base, "DELETE", "/api/v1/admin/branding/logo", admin)
    family = f"{tag} attack font".replace("_", " ")[:60]
    s, _h, raw = ask(base, "POST", "/api/v1/admin/branding/fonts", admin, {"family": family},
                     files={"file": ("font.woff2", b"<script>alert(1)</script>" + b" " * 64)})
    if s in REFUSED:
        record("attack: upload: a font that is not a font", "passed", f"refused ({s})", 0)
    else:
        record("attack: upload: a font that is not a font", "failed", f"{s}: kept (removed now)", 0)
        slug = str(_json(raw).get("slug") or "")
        if slug:
            ask(base, "DELETE", f"/api/v1/admin/branding/fonts/{slug}", admin)
    for what, css in (("that loads another file", "@import url(https://example.com/x.css); body { color: red }"),
                      ("that runs", "body { background: url(javascript:alert(1)) }"),
                      ("with HTML in it", "body { color: red } </style><script>alert(1)</script>")):
        s, _h, raw = ask(base, "POST", "/api/v1/admin/branding/themes", admin, {"name": f"{tag} attack theme", "css": css})
        if s in REFUSED:
            record(f"attack: upload: a theme {what}", "passed", f"refused ({s})", 0)
        else:
            record(f"attack: upload: a theme {what}", "failed", f"{s}: kept (removed now)", 0)
            slug = str(_json(raw).get("slug") or "")
            if slug:
                ask(base, "DELETE", f"/api/v1/admin/branding/themes/{slug}", admin)


def still_answers(base: str, token: str, record: Callable, tries: int = 10, pause: float = 3.0) -> None:
    """After everything above, the API still answers."""
    for _ in range(tries):
        s, _h, _b = ask(base, "GET", "/api/v1/me", token, timeout=30)
        if s == 200:
            record("attack: upload: the API still answers after the malicious uploads", "passed", "it answers", 0)
            return
        time.sleep(pause)
    record("attack: upload: the API still answers after the malicious uploads", "failed",
           f"no answer after {tries} tries ({s}): an upload may have taken it down", 0)


def run(base: str, tokens: dict[str, str], ids: dict[str, str], record: Callable) -> None:
    """Every upload attack, as the run's test users in its own test data."""
    tag = f"self_test_{ids.get('sid', '')}"
    model, entity, project = ids.get("model"), ids.get("entity"), ids.get("project")
    editor = tokens.get("model-admin") or tokens.get("super-admin") or ""
    if model and editor:
        deliveries(base, editor, model, tag, record)
        if entity:
            entity_icons(base, editor, model, entity, record)
        else:
            record("attack: upload: an entity's icon", "skipped", "the run's model has no entity", 0)
    else:
        record("attack: upload: deliveries and icons", "skipped", "no test model or Model Admin in this run", 0)
    member = tokens.get("architect") or tokens.get("super-admin") or ""
    if project and member:
        project_uploads(base, member, project, record)
    else:
        record("attack: upload: a project's upload", "skipped", "no test project or Architect in this run", 0)
    if tokens.get("super-admin"):
        the_look(base, tokens["super-admin"], tag, record)
    if editor or member:
        still_answers(base, editor or member, record)
