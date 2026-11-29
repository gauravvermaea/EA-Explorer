"""Negative tests for every endpoint (R3.9; owner, 13 Nov 2026: "I think we are not doing any negative test cases we need to
fix that"; "API testing and DB testing is must. This is not white box testing").

Black-box, through the API as a Super Admin (the role that gets furthest into each endpoint), in the run's own test data:

  bad JSON       every write is sent a body that is not JSON: answered 400 or 422 (or 401/403/404/405/409/415), never a
                 server error, never a success
  not an object  every write is sent a JSON array where an object is expected: the same
  unknown id     every read with an id in its path is called with an id that is not there (a well-formed guid, a number,
                 or self-test-nothing): 400, 403 or 404, never a server error, never someone else's data
  too long       every write that takes a name is sent one of 100,000 characters: refused or cut, never a server error
  SQL text       every write inside the test data that takes a name is sent one that is SQL: kept as text or refused,
                 never a server error (a server error is a sign the text reached the database as SQL)
  empty form     every write whose form has required fields is sent {}: refused before anything is done, its message
                 naming each required field as the screens do (D1007)
  wrong kind in the address   every read with a number or yes/no in its address is sent a word there: refused in words
                 (a 400 or 422 with no words fails every kind, D1007)

A write is only ever sent to an endpoint that declares a JSON body (one that might act without reading a body is never
called), with a body the API must refuse before doing anything, and only to paths in the run's own test data or with an
id that is never there; the long name only inside the run's own test data. Nothing real can change even when a check
finds a bug. One result per
endpoint and kind ("negative: bad JSON: POST /api/v1/..."), in the suite "api"; the counts by kind go to the report and
the coverage page (R3.10)."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from .. import httpopen
from .api_matrix import NOTHING, fill

KINDS = ("bad JSON", "not an object", "unknown id", "too long", "SQL text", "empty form", "wrong kind in the address")
# D1007 (owner, 29 Nov 2026, 18:52: "Please build as many tests as needed to check error messages"): an empty form sent
# where fields are required must be refused (its checks run before anything is done) naming each of them; a value of the
# wrong kind in the address of a read must be refused in words, never a server error. The words wanted, by (method, path)
WANT: dict[tuple[str, str], list[str]] = {}
WRONG = {"integer": "not-a-number", "number": "not-a-number", "boolean": "not-yes-or-no"}
SQL_TEXT = "x'); DROP TABLE core.models; --"
GOOD = {400, 401, 403, 404, 405, 409, 413, 415, 422}
UNKNOWN_GUID = "00000000-0000-4000-8000-00000000dead"
WRITES = ("post", "put", "patch")
# R4.13 (the full self-test of 14 Nov 2026: a bad body sent to /models/{m}/archive archived the run's model, and three
# journeys after it failed): writes that archive, delete, restore, purge or discard are never sent a bad body, even
# where it must be refused; their refusals are tested on their own (test_negative_api.py, test_archive.py)
# a long or SQL name is only sent where it makes a plain record in the run's own model (R4.16), never where a name
# changes what a model is (promote, framework-move); the fields such a record also needs, so the name itself is judged
NAME_ONLY_IN = re.compile(r"/content/(entities|relationships)(/\{[^}]+\})?$|/tags(/\{[^}]+\})?$")
NAME_WITH = {"/api/v1/models/{model_id}/content/entities": {"entity_type": "ApplicationComponent"}}
NEVER = re.compile(r"/(archive|delete|restore|purge|discard|reset|revoke|clean|cleanup|rollback)(/|$)")


def send(base: str, method: str, path: str, token: str, raw: bytes | None, timeout: int = 60,
         limit: int | None = 800) -> tuple[int, str]:
    """One call; the answer's first `limit` bytes (None: all of it; R4.16: the discovery checks read only 800 bytes of
    answers they parse as JSON, so three passed calls were judged failed)."""
    from ..service_split import route
    req = urllib.request.Request(route(base, path) + path, data=raw, method=method.upper(),
                                 headers={"Content-Type": "application/json", "Accept": "application/json",
                                          "Authorization": f"Bearer {token}"})
    try:
        with httpopen.urlopen(req, timeout=timeout) as r:
            return r.status, (r.read(limit) if limit else r.read()).decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, (exc.read(limit) if limit else exc.read()).decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            return exc.code, ""
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return 599, f"no answer: {exc}"


def plain(answer: str) -> bool:
    """A refusal a person can read (D1007): a JSON answer carries a message, and not only the HTTP status's own words.
    The API puts the message first, so it is there even in the answer's first bytes; an answer that is not JSON (a
    proxy's page) is not judged here."""
    a = (answer or "").lstrip()
    if not a.startswith("{"):
        return True
    m = re.search(r'"message"\s*:\s*"((?:[^"\\]|\\.)*)"', a)
    return bool(m and m.group(1).strip() and m.group(1).strip().upper() not in
                ("UNPROCESSABLE ENTITY", "BAD REQUEST", "VALIDATION ERROR", "INVALID INPUT TYPE."))


def names_fields(answer: str, required: list[str], detail: str = "") -> tuple[str, str]:
    """An empty form's refusal names each field it needs, the way the screens do (Name, Every (minutes)): D1007."""
    from ..friendly_errors import label
    if not (answer or "").lstrip().startswith("{"):
        return "passed", detail                     # not JSON (a proxy's page): not judged here, as plain() does
    m = re.search(r'"message"\s*:\s*"((?:[^"\\]|\\.)*)"', answer or "")
    said = (m.group(1) if m else "").lower()
    missing = [r for r in required if label([r]).lower() not in said]
    if missing:
        return "failed", f"refused, but the message does not name {', '.join(label([r]) for r in missing)}: {said[:160]!r}"
    return "passed", detail + f"; names {', '.join(label([r]) for r in required)}"


def judge(status: int, kind: str, answer: str = "") -> tuple[str, str]:
    """Judges a negative test's answer: refused passes, a server error or a success fails; a 400 or 422 must also say
    in plain words what was wrong (D1007)."""
    if status in (400, 422) and not plain(answer):
        return "failed", f"refused ({status}) without a message a person can read: {answer[:160]}"
    if kind == "wrong kind in the address" and 200 <= status < 300:
        return "warning", f"answered {status}: the value of the wrong kind was not checked (the API reference says its kind)"
    if status in GOOD:
        return "passed", f"refused: {status}"
    if status >= 500 and status != 599:
        return "failed", f"server error {status} for {kind}"
    if status == 599:
        return "warning", "no answer"
    if 200 <= status < 300 and kind == "SQL text":
        return "passed", f"kept as text ({status})"
    if 200 <= status < 300 and kind == "too long":
        return "warning", f"accepted a name of 100,000 characters ({status}): check it is cut"
    if 200 <= status < 300:
        return "failed", f"answered {status} to {kind}: it should be refused"
    return "warning", f"answered {status}"


def unknown_path(path: str, ids: dict[str, str]) -> str | None:
    """The path with its last parameter replaced by an id that is not there (the others from the test data)."""
    names = re.findall(r"\{([^}]+)\}", path)
    if not names:
        return None
    last = names[-1]
    kind = last.split(":")[0] if ":" in last else ""
    fake = "999999999" if kind == "int" else UNKNOWN_GUID if kind in ("", "uuid", "string") else NOTHING
    head = path[:path.rindex("{" + last + "}")] + fake + path[path.rindex("{" + last + "}") + len(last) + 2:]
    return fill(head, ids)


def _schema(spec: dict, body: dict) -> dict:
    """The JSON body's schema, its $ref followed (and an allOf's parts merged: R4.16)."""
    sch = ((body.get("content") or {}).get("application/json") or {}).get("schema") or {}
    for _ in range(5):
        ref = sch.get("$ref")
        if not ref:
            break
        node = spec
        for part in ref.lstrip("#/").split("/"):
            node = (node or {}).get(part) or {}
        sch = node
    for part in sch.get("allOf") or []:
        sub = _schema(spec, {"content": {"application/json": {"schema": part}}})
        sch = {**sch, "properties": {**(sch.get("properties") or {}), **(sub.get("properties") or {})}}
    return sch


def checks(spec: dict, ids: dict[str, str]) -> list[tuple[str, str, str, bytes | None, str]]:
    """(kind, method, path, body, the endpoint as described) for every endpoint: only paths in the run's own test data,
    or with an id that is not there."""
    out = []
    for path, ops in (spec.get("paths") or {}).items():
        for method in ops:
            m = method.lower()
            if m in WRITES:
                if NEVER.search(path):
                    continue        # never sent anything: it could change something that cannot be undone
                body = ops[method].get("requestBody") or {}
                if "application/json" not in (body.get("content") or {}):
                    continue        # no JSON body declared: the endpoint may act without reading one, so nothing is sent
                p = fill(path, ids) or re.sub(r"\{([^}]+)\}", lambda x: fill("{" + x.group(1).split(":")[-1] + "}", ids) or NOTHING, path)
                out.append(("bad JSON", m, p, b"{this is not json", path))
                if _schema(spec, body).get("type") != "array":     # an endpoint that takes a list is not sent one
                    out.append(("not an object", m, p, b"[1, 2, 3]", path))
                # an empty form where fields are required: its checks refuse it before anything is done (D1007)
                required = [r for r in (_schema(spec, body).get("required") or []) if isinstance(r, str)]
                if required and _schema(spec, body).get("type", "object") == "object":
                    WANT[(m, p)] = required
                    out.append(("empty form", m, p, b"{}", path))
                # a long name could be accepted: only sent where the path is inside the run's own test data
                if "{" in path and fill(path, ids) and NAME_ONLY_IN.search(path) \
                        and "name" in (_schema(spec, body).get("properties") or {}):
                    extra = NAME_WITH.get(path, {})
                    out.append(("too long", m, p, json.dumps({**extra, "name": "x" * 100_000}).encode(), path))
                    out.append(("SQL text", m, p, json.dumps({**extra, "name": SQL_TEXT}).encode(), path))
            elif m == "get":
                u = unknown_path(path, ids)
                if u:
                    out.append(("unknown id", "get", u, None, path))
                # a value of the wrong kind in the address of a read (D1007): only reads, so nothing can change
                filled = fill(path, ids) if "{" in path else path
                for prm in ops[method].get("parameters") or []:
                    kind_of = (prm.get("schema") or {}).get("type")
                    if filled and prm.get("in") == "query" and kind_of in WRONG:
                        out.append(("wrong kind in the address", "get", f"{filled}?{prm['name']}={WRONG[kind_of]}", None,
                                    f"{path}?{prm['name']}"))
                        break
    return out


def run(base: str, spec: dict, token: str, ids: dict[str, str], record: Callable[..., None], workers: int = 6,
        sender=send) -> dict[str, dict[str, int]]:
    """Runs the checks; returns the counts by kind and outcome (for the report and R3.10's chart)."""
    counts = {k: {"passed": 0, "failed": 0, "warning": 0} for k in KINDS}
    jobs = checks(spec, ids)

    def go(job):
        kind, method, path, body, described = job
        t0 = time.time()
        status, answer = sender(base, method, path, token, body)
        outcome, detail = judge(status, kind, answer)
        if outcome == "passed" and kind == "empty form" and status in (400, 422):    # not a refusal by role
            outcome, detail = names_fields(answer, WANT.get((method, path), []), detail)
        return kind, method, path, described, outcome, detail, int((time.time() - t0) * 1000), status, answer

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for kind, method, path, described, outcome, detail, ms, status, answer in pool.map(go, jobs):
            counts[kind][outcome] = counts[kind].get(outcome, 0) + 1
            failed = outcome == "failed"
            record(f"negative: {kind}: {method.upper()} {described}", outcome, detail, ms,
                   request=f"{method.upper()} {path}  as super-admin ({kind})" if failed else "",
                   response=f"{status}\n{answer}" if failed else "")
    return counts
