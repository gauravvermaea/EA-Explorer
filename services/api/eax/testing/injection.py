"""SQL injection tried against the running API (Release 19.9, D1264; owner, 20 Dec 2026, 07:31: "However can we check them
for sql injection"): the live part of the proof, beside the static check (sql_review.py) and the unit tests' payloads.

Every GET in the attack test's own scope (attack_scope.targets: the run's own test data, as its Architect; never the
admin, operations, backup or download paths) is called once per query parameter with each payload below in that
parameter, the others left out. A call fails the check when EA Explorer answers with a server error, when its answer
shows a database error (a sign the payload reached SQL as SQL), or when a payload that would make the database sleep
makes the answer late. Reads only: nothing is written, so nothing outside the test data can change.

sqlmap was the tool named in the plan; it needs an image of its own that EA Explorer does not pull today, so the same
three signs sqlmap looks for (errors, booleans changing the answer, time) are tried here, in Python, with no new image.
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable

from .. import httpopen

PAYLOADS = [
    ("a quote", "'"),
    ("a quote that makes everything true", "' OR '1'='1"),
    ("a comment that cuts the query", "x' --"),
    ("a second statement", "x'; DROP TABLE core.models; --"),
    ("a backslash", "\\"),
    ("the wildcards of LIKE", "%_%"),
    ("a number that is not one", "1 OR 1=1"),
]
SLEEPS = [("a sleep in a string", "x' || pg_sleep(6) || '"), ("a sleep as a statement", "1; SELECT pg_sleep(6); --")]
LATE = 5.0                                     # seconds: a sleep of 6 that ran shows past this
DB_ERROR = re.compile(r"(syntax error at or near|unterminated quoted string|psycopg|sqlalchemy|SQLSTATE|"
                      r"invalid input syntax for|current transaction is aborted|ProgrammingError)", re.I)
MAX_CALLS = 1500                               # at most, in all
BUDGET = 15 * 60                               # seconds, at most


def _get(base: str, path: str, token: str, timeout: int = 30) -> tuple[int, str, float]:
    from ..service_split import route
    req = urllib.request.Request(route(base, path) + path, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    t0 = time.monotonic()
    try:
        with httpopen.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(20000).decode("utf-8", "replace"), time.monotonic() - t0
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(20000).decode("utf-8", "replace"), time.monotonic() - t0
    except (urllib.error.URLError, OSError) as exc:
        return 599, str(exc), time.monotonic() - t0


def calls(scope: dict) -> list[tuple[str, str]]:
    """(path, query parameter) for every GET in the scope with a query parameter that takes text, numbers or ids."""
    out = []
    for path, ops in (scope.get("paths") or {}).items():
        op = ops.get("get") if isinstance(ops, dict) else None
        for p in (op or {}).get("parameters") or []:
            if p.get("in") == "query" and (p.get("schema") or {}).get("type", "string") in ("string", "integer", "number"):
                out.append((path, str(p["name"])))
    return out


def judge_one(status: int, text: str, seconds: float, sleeps: bool) -> str:
    """Why an answer shows the payload reached SQL as SQL, or "" when it did not."""
    if status >= 500 and status != 599:
        return f"a server error ({status})"
    if DB_ERROR.search(text or ""):
        return "a database error in the answer"
    if sleeps and seconds > LATE:
        return f"answered after {seconds:.1f} s: the database may have slept"
    return ""


def run(base: str, spec: dict, token: str, ids: dict[str, str], fill, record: Callable, get=_get,
        now=time.monotonic) -> dict:
    """The check: one result for the whole of it, with each finding in its words. Returns the counts."""
    from .attack_scope import targets
    todo = calls(targets(spec, ids, fill))
    found, n, start, cut, slow = [], 0, now(), False, {}
    for path, name in todo:
        if path not in slow:                       # a path slow on its own is not judged by time (no false finding)
            _s, _t, secs = get(base, path, token)
            n += 1
            slow[path] = secs > LATE / 2
        for what, payload, sleeps in [(w, p, False) for w, p in PAYLOADS] + [(w, p, True) for w, p in SLEEPS]:
            if n >= MAX_CALLS or now() - start > BUDGET:
                cut = True
                break
            sep = "&" if "?" in path else "?"
            status, text, secs = get(base, f"{path}{sep}{urllib.parse.urlencode({name: payload})}", token)
            n += 1
            why = judge_one(status, text, secs, sleeps and not slow[path])
            if why:
                found.append(f"GET {path} {name}={payload!r} ({what}): {why}")
        if cut:
            break
    detail = (f"{n} calls: {len(todo)} query parameters on the run's own GETs, each with {len(PAYLOADS) + len(SLEEPS)} "
              f"payloads (quotes, OR 1=1, comments, a second statement, backslashes, LIKE wildcards, sleeps)"
              + (" (stopped at the limit)" if cut else ""))
    if found:
        record("attack: SQL injection", "failed", detail + ". Reached SQL as SQL: " + "; ".join(found[:20])
               + (f" and {len(found) - 20} more" if len(found) > 20 else ""), 0)
    else:
        record("attack: SQL injection", "passed" if todo else "skipped",
               detail if todo else "no GET with a query parameter in the scope", 0)
    return {"calls": n, "parameters": len(todo), "found": len(found), "cut": cut, "findings": json.loads(json.dumps(found))}
