"""Making models and projects every way the screens offer, through the API (owner, 29 Nov 2026, 18:35: "Can you ensure
test cases from UI and api have 1. Model creation scratch derive from library 2. Same for project"; D1007).

As the run's Super Admin, each named self_test_<id> ... and recorded as the run's test data, so the end of the run
deletes it (fixtures.purge):

  model from scratch        a project model on the ArchiMate 4 root metamodel, its metamodel only
  model from the library    a project model copied, with its content, from a library model
  model derived             a child of the run's own model (it merges back later), with its content
  project from scratch      a project whose own new model starts empty on the ArchiMate 4 root
  project from the library  a project whose own new model is copied from a library model
  project derived           a project whose own model is derived from the run's own model

and the refusals a person meets, in plain words (D1007): a model with no name ("Name is needed"), a field the form does
not take ("not something this form takes"), a project with no name ("Give the project a name"). One result each,
"create: ...", in the suite "api"."""

from __future__ import annotations

import time
from collections.abc import Callable

from .api_writes import call

Record = Callable[..., None]
Register = Callable[[str, str, str], None]


def _models(answer) -> list[dict]:
    if isinstance(answer, list):
        return answer
    if isinstance(answer, dict):
        return answer.get("models") or answer.get("items") or []
    return []


def sources(models: list[dict]) -> tuple[dict | None, dict | None]:
    """The ArchiMate 4 root metamodel (else the first root) and the first library model with content (else any)."""
    roots = [m for m in models if m.get("kind") == "template"]
    root = next((m for m in roots if str(m.get("name", "")).startswith("ArchiMate 4")), roots[0] if roots else None)
    libs = [m for m in models if m.get("kind") == "reference" and not str(m.get("name", "")).startswith("self_test_")]
    lib = next((m for m in libs if (m.get("entity_count") or m.get("entities") or 0)), libs[0] if libs else None)
    return root, lib


def model_cases(sid: str, root: dict | None, lib: dict | None, own: str | None) -> list[dict]:
    """The three ways to make a model (the New model dialog's), each a POST /api/v1/models body. Unit tested."""
    tag = f"self_test_{sid}"
    out = []
    if root:
        out.append({"what": "model from scratch", "body": {"kind": "project", "name": f"{tag} model from scratch",
                    "source": str(root["id"]), "copy": "metamodel", "icon": "building", "wait": True,
                    "description": "made by the self-test"}, "parent": False})
    if lib:
        out.append({"what": "model from the library", "body": {"kind": "project", "name": f"{tag} model from the library",
                    "source": str(lib["id"]), "copy": "content", "icon": "bank", "wait": True,
                    "description": "made by the self-test"}, "parent": False})
    if own:
        out.append({"what": "model derived from the run's model", "body": {"kind": "project", "name": f"{tag} model derived",
                    "source": own, "parent": own, "copy": "content", "icon": "layers", "wait": True,
                    "description": "made by the self-test"}, "parent": True})
    return out


def project_cases(sid: str, root: dict | None, lib: dict | None, own: str | None) -> list[dict]:
    """The three ways a project's own model is made (the project wizard's), each a POST /api/v1/projects body."""
    tag = f"self_test_{sid}"

    def body(what: str, model: dict) -> dict:
        return {"name": f"{tag} project {what}", "purpose": "project", "description": "made by the self-test",
                "models": [{**model, "name": f"{tag} project {what} model", "role": "current", "home": True}],
                "members": [], "views": [], "items": []}
    out = []
    if root:
        out.append({"what": "project from scratch",
                    "body": body("from scratch", {"how": "created", "start": "empty", "from": str(root["id"])})})
    if lib:
        out.append({"what": "project from the library",
                    "body": body("from the library", {"how": "created", "start": "copy", "from": str(lib["id"]), "copy": "content"})})
    if own:
        out.append({"what": "project derived from the run's model",
                    "body": body("derived", {"how": "derived", "start": "child", "from": own, "copy": "content"})})
    return out


REFUSALS = [
    # (what, path, body, words the message must say)
    ("refused in plain words: a model with no name", "/api/v1/models", {"kind": "project"}, "Name is needed"),
    ("refused in plain words: a field the form does not take", "/api/v1/models",
     {"kind": "project", "name": "self_test_never_made", "no_such_field": 1}, "not something this form takes"),
    ("refused in plain words: a project with no name", "/api/v1/projects", {"purpose": "project"}, "Give the project a name"),
]


def _id(answer) -> str | None:
    if isinstance(answer, dict):
        m = answer.get("model") or answer.get("project") or {}
        if isinstance(m, dict) and m.get("id"):
            return str(m["id"])
        if isinstance(m, (str, int)) and m:
            return str(m)
        for k in ("id", "guid"):
            if answer.get(k):
                return str(answer[k])
    return None


def _wait_task(base: str, token: str, answer, seconds: int = 600) -> tuple[bool, str, dict]:
    """A write that went to the background (a project): followed to its end; (done, why, the task's answer)."""
    task = answer.get("task") if isinstance(answer, dict) else None
    tid = str(task.get("id")) if isinstance(task, dict) and task.get("id") else (str(task) if task else "")
    if not tid:
        return True, "", answer if isinstance(answer, dict) else {}
    end = time.time() + seconds
    while time.time() < end:
        st, a = call(base, "GET", f"/api/v1/tasks/{tid}", token)
        s = a.get("status") if isinstance(a, dict) else None
        if s == "done":
            return True, "", a
        if s in ("failed", "cancelled") or st >= 400:
            return False, f"the task {s or st}: {(a.get('message') or a.get('error') or '') if isinstance(a, dict) else a}", {}
        time.sleep(3)
    return False, "the task did not finish in time", {}


def run(base: str, token: str, ids: dict[str, str], record: Record, register: Register, log=print) -> dict[str, int]:
    """Models and projects made every way the API offers (scratch, library, derived), checked and recorded; what was made is registered for removal at the end of the run."""
    counts = {"passed": 0, "failed": 0, "skipped": 0}

    def rec(what: str, outcome: str, detail: str, t0: float, req: str = "", ans: str = "") -> None:
        counts[outcome if outcome in counts else "failed"] = counts.get(outcome, 0) + 1
        record(f"create: {what}", outcome, detail, int((time.time() - t0) * 1000),
               request=req if outcome == "failed" else "", response=ans if outcome == "failed" else "")
    sid = ids.get("sid") or "run"
    t0 = time.time()
    st, answer = call(base, "GET", "/api/v1/models", token)
    root, lib = sources(_models(answer)) if st == 200 else (None, None)
    own = ids.get("model")
    for what, have in (("model from scratch", root), ("model from the library", lib), ("model derived from the run's model", own)):
        if not have:
            rec(what, "skipped", "no root metamodel" if what.endswith("scratch") else "no library model" if "library" in what
                else "no model of the run's own", t0)
    for case in model_cases(sid, root, lib, own):
        t0 = time.time()
        st, answer = call(base, "POST", "/api/v1/models", token, case["body"], timeout=600)
        mid = _id(answer)
        if mid:
            register("model", mid, case["body"]["name"])
        if st not in (200, 201) or not mid:
            rec(case["what"], "failed", f"{st}: {str(answer)[:300]}", t0, f"POST /api/v1/models {case['body']}", f"{st}\n{str(answer)[:1500]}")
            continue
        st2, got = call(base, "GET", f"/api/v1/models/{mid}", token)
        name_ok = isinstance(got, dict) and (got.get("name") or (got.get("model") or {}).get("name")) == case["body"]["name"]
        if st2 != 200 or not name_ok:
            rec(case["what"], "failed", f"made, but reading it back answered {st2}", t0, f"GET /api/v1/models/{mid}", f"{st2}\n{str(got)[:1500]}")
            continue
        m = got.get("model") if isinstance(got.get("model"), dict) else got
        src = str(m.get("source_model_id") or "")
        if src and src != str(case["body"]["source"]):
            rec(case["what"], "failed", f"made, but from {m.get('source_model_name') or src}, not the model asked for", t0,
                f"GET /api/v1/models/{mid}", str(got)[:1500])
            continue
        if case["parent"]:
            parent = m.get("parent_model_id")
            if str(parent or "") != str(case["body"]["parent"]):
                rec(case["what"], "failed", "made, but it does not name its parent: it would not merge back", t0,
                    f"GET /api/v1/models/{mid}", str(got)[:1500])
                continue
        rec(case["what"], "passed", f"{st}: {case['body']['name']}", t0)
    for case in project_cases(sid, root, lib, own):
        t0 = time.time()
        st, answer = call(base, "POST", "/api/v1/projects", token, case["body"], timeout=600)
        if st not in (200, 201, 202):
            rec(case["what"], "failed", f"{st}: {str(answer)[:300]}", t0, f"POST /api/v1/projects {case['body']}", f"{st}\n{str(answer)[:1500]}")
            continue
        done, why, _task = _wait_task(base, token, answer)
        st3, plist = call(base, "GET", "/api/v1/projects?test_data=1", token)
        found = next((p for p in (plist.get("projects") or [] if isinstance(plist, dict) else [])
                      if p.get("name") == case["body"]["name"]), None)
        pid = str(found.get("guid") or found.get("id")) if found else _id(answer)
        if pid:
            register("project", pid, case["body"]["name"])
            st4, pr = call(base, "GET", f"/api/v1/projects/{pid}", token)
            for m in (pr.get("models") or [] if isinstance(pr, dict) else []):
                if str(m.get("name", "")).startswith(f"self_test_{sid}"):
                    register("model", str(m.get("id")), m.get("name"))
            model_made = any(m.get("name") == case["body"]["models"][0]["name"] for m in (pr.get("models") or [] if isinstance(pr, dict) else []))
        else:
            model_made = False
        if not done or not found:
            rec(case["what"], "failed", why or "the project is not in the project list after it was made", t0,
                f"POST /api/v1/projects {case['body']}", f"{st}\n{str(answer)[:1500]}")
        elif not model_made:
            rec(case["what"], "failed", "the project was made without its own model", t0, f"GET /api/v1/projects/{pid}", "")
        else:
            rec(case["what"], "passed", f"{case['body']['name']}, with its model", t0)
    for what, path, body, words in REFUSALS:
        t0 = time.time()
        st, answer = call(base, "POST", path, token, body)
        msg = answer.get("message", "") if isinstance(answer, dict) else str(answer)
        if st >= 500 or st < 400:
            rec(what, "failed", f"answered {st}: it should be refused", t0, f"POST {path} {body}", f"{st}\n{str(answer)[:1500]}")
        elif words.lower() not in msg.lower():
            rec(what, "failed", f"refused ({st}) but the message does not say {words!r}: {msg[:200]!r}", t0,
                f"POST {path} {body}", f"{st}\n{str(answer)[:1500]}")
        else:
            rec(what, "passed", f"{st}: {msg[:160]}", t0)
    log(f"create: {counts['passed']} passed, {counts['failed']} failed, {counts['skipped']} skipped")
    return counts
