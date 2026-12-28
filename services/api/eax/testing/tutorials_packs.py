"""Tutorials I-01 to I-04, the Industry packs path, done as their lessons say through the calls the screens make (D1327;
owner, 28 Dec 2026: "Make a tutorial out of this, how one can work with a library pack, read it upload the metamodel and
work with it. Create tests too", "This i think should be a new card", "make all sample data etc").

  I-01  Find and read an industry pack: Check for packs (POST /industry-packs/check) lists the HR starter pack. Skipped,
        not failed, when GitHub cannot be reached or no source offers the pack. The self-test never installs a pack:
        that would change the library everyone uses (a pack's model is withdrawn, never deleted, D1119).
  I-02  Open the reference model: what the pack's model package holds, read as the upload dialog reads it
        (POST /packages/analyse): ten entity types, 228 entities, 168 relationships, no errors.
  I-03  Upload a model package: i-03-soetdoring-hr.zip uploaded as a project model of the run's own (POST
        /packages/import, with the data), where the dialog offers it; its grid has 84 capabilities and 16 applications.
  I-04  Make the reference model yours: a model created from I-03's, with the data (POST /models, copy content); the five
        rows of i-04-protea-people-capabilities.xlsx saved through the grid's own call and committed: 89 capabilities;
        Compare models shows exactly the five as new; the model it was copied from still has 84.

What can be abused: a pack installed by a test run into a real library (never installed here); a copy that writes back
into the model it came from (I-04 checks the source is unchanged). The models made are registered, so the end of the run
removes them. One result each, "I-0n <what>". Standard library only."""

from __future__ import annotations

import time
import zipfile
from collections.abc import Callable

from .api_writes import call, upload_parts
from .tutorials_lessons import _commit, _entities, _save, table_rows

PACK = "hr-starter-pack"
PACKAGE = "i-03-soetdoring-hr.zip"
BOOK = "i-04-protea-people-capabilities.xlsx"
SHEET = "Capabilities"
TYPES, ENTITIES, RELATIONSHIPS = 10, 228, 168
CAPABILITIES, APPLICATIONS = 84, 16
Rec = Callable[..., None]
Register = Callable[[str, str, str], None]


def _model_id(answer) -> str | None:
    """The model an import or a create answered with (the answer itself, or its task's result)."""
    if not isinstance(answer, dict):
        return None
    for one in (answer, answer.get("result") or {}):
        m = one.get("model") if isinstance(one, dict) else None
        if isinstance(m, dict) and m.get("id"):
            return str(m["id"])
        if isinstance(m, (str, int)) and m:
            return str(m)
        if isinstance(one, dict) and one.get("id") and one.get("kind") in ("project", "library", "reference"):
            return str(one["id"])
    return None


def _result(answer) -> dict:
    if not isinstance(answer, dict):
        return {}
    return answer.get("result") if isinstance(answer.get("result"), dict) else answer


def find_pack(base: str, token: str, rec: Rec) -> None:
    """I-01: Check for packs, as the Model library's button does."""
    t0 = time.time()
    st, out = call(base, "POST", "/api/v1/industry-packs/check", token, {}, timeout=180)
    out = _result(out)
    packs = out.get("packs") or []
    if st == 599 or (st == 200 and not packs and out.get("problems")):
        why = "; ".join(str(p.get("error") or "")[:120] for p in out.get("problems") or []) or str(out)[:200]
        rec("I-01 Check for packs lists the HR starter pack", "skipped", f"GitHub could not be read: {why}", t0)
        return
    if st != 200:
        rec("I-01 Check for packs lists the HR starter pack", "failed", f"answered {st}: {str(out)[:300]}", t0)
        return
    hr = next((p for p in packs if p.get("id") == PACK), None)
    if not hr:
        rec("I-01 Check for packs lists the HR starter pack", "skipped",
            f"no source offers it ({len(packs)} packs: {', '.join(sorted(str(p.get('id')) for p in packs))[:200]})", t0)
        return
    ok = hr.get("state") in ("new", "update", "installed", "newer installed") and (hr.get("size") or 0) > 0
    rec("I-01 Check for packs lists the HR starter pack", "passed" if ok else "failed",
        f"{hr.get('name') or PACK} {hr.get('version') or ''}: {hr.get('state')}, {hr.get('size')} bytes from "
        f"{hr.get('source_name') or hr.get('source')} (the self-test never installs a pack)", t0)


def read_package(base: str, token: str, content: bytes, rec: Rec) -> dict:
    """I-02: what the reference model holds, read as the upload dialog reads a package. The analysis, or {}."""
    t0 = time.time()
    st, out = upload_parts(base, "/api/v1/packages/analyse?wait=true", token, {"file": (PACKAGE, content)}, {})
    a = _result(out)
    counts = a.get("counts") or {}
    got = (counts.get("entity_types"), counts.get("entities"), counts.get("relationships"), a.get("errors"))
    ok = st in (200, 201) and got == (TYPES, ENTITIES, RELATIONSHIPS, 0)
    rec("I-02 the reference model holds its 228 entities and 168 relationships", "passed" if ok else "failed",
        f"{TYPES} entity types, {ENTITIES} entities, {RELATIONSHIPS} relationships, no errors" if ok else
        f"answered {st}: types, entities, relationships, errors = {got}", t0)
    return a if ok else {}


def placement(analysis: dict) -> dict[str, str]:
    """Where the upload dialog would put it: under the root metamodel it matches completely, else a root of its own."""
    for p in analysis.get("placements") or []:
        if p.get("code") == "root" and p.get("matches") and p.get("root_id"):
            return {"placement": "root", "root": str(p["root_id"])}
    return {"placement": "own_root"}


def upload_package(base: str, token: str, sid: str, content: bytes, analysis: dict, rec: Rec, register: Register) -> str | None:
    """I-03: the package uploaded as a project model of the run's own, with the data. Its id, or None."""
    t0 = time.time()
    name = f"self_test_{sid} I-03 Soetdoring HR (uploaded)"
    fields = {**placement(analysis), "as_kind": "project", "content": "content", "name": name}
    st, out = upload_parts(base, "/api/v1/packages/import?wait=true", token, {"file": (PACKAGE, content)}, fields, timeout=900)
    mid = _model_id(out)
    if mid:
        register("model", mid, name)
    if st not in (200, 201) or not mid:
        rec("I-03 uploads the package as a model of your own", "failed", f"answered {st}: {str(out)[:300]}", t0)
        return None
    caps, apps = _entities(base, token, mid, "Capability"), _entities(base, token, mid, "Application Component")
    ok = len(caps) == CAPABILITIES and len(apps) == APPLICATIONS
    rec("I-03 uploads the package as a model of your own", "passed" if ok else "failed",
        f"{name}: {len(caps)} capabilities, {len(apps)} applications ({fields['placement']})", t0)
    return mid if ok else None


def make_it_yours(base: str, token: str, sid: str, source: str, files: dict[str, bytes], rec: Rec, register: Register) -> None:
    """I-04: a model created from the reference with the data, five capabilities of Protea's own pasted, committed and
    compared."""
    t0 = time.time()
    name = f"self_test_{sid} I-04 Protea People"
    st, made = call(base, "POST", "/api/v1/models", token, {"kind": "project", "source": source, "name": name, "copy": "content",
                                                             "wait": True, "description": "made by the self-test's tutorials suite (I-04)"},
                    timeout=900)
    mid = _model_id(made)
    if mid:
        register("model", mid, name)
    have = _entities(base, token, mid, "Capability") if mid else {}
    if st not in (200, 201) or not mid or len(have) != CAPABILITIES:
        rec("I-04 creates a model from the reference, with the data", "failed",
            f"answered {st}; {len(have)} capabilities: {str(made)[:300]}", t0)
        return
    rec("I-04 creates a model from the reference, with the data", "passed", f"{name}: {CAPABILITIES} capabilities", t0)

    t1 = time.time()
    content = files.get(f"I-04/{BOOK}")
    try:
        table = table_rows(content, SHEET) if content is not None else []
    except (ValueError, KeyError, zipfile.BadZipFile) as exc:
        rec(f"I-04 pastes {BOOK} into the grid", "failed", f"the file does not read: {exc}", t1)
        return
    if not table or table[0][:2] != ["Name", "Description"] or len(table) != 6:
        rec(f"I-04 pastes {BOOK} into the grid", "failed",
            "the file did not download" if content is None else f"not five rows under Name, Description: {table[:2]}", t1)
        return
    mine = [r[0] for r in table[1:]]
    st, out = _save(base, token, mid, "Capability", [{"name": r[0], "description": r[1]} for r in table[1:]])
    saved = out.get("rows") or []
    ok = st == 200 and len(saved) == 5 and all(r.get("ok") for r in saved)
    rec(f"I-04 pastes {BOOK} into the grid", "passed" if ok else "failed",
        "five capabilities saved" if ok else f"answered {st}: {str(out)[:300]}", t1)
    if not ok:
        return

    t2 = time.time()
    st, _ = _commit(base, token, mid, "I-04: Protea's own people capabilities")
    have = _entities(base, token, mid, "Capability")
    ok = st in (200, 201) and len(have) == CAPABILITIES + 5 and all(n in have for n in mine)
    rec("I-04 commits 89 capabilities", "passed" if ok else "failed",
        f"{len(have)} capabilities" if ok else f"the commit answered {st}; {len(have)} capabilities", t2)

    t3 = time.time()
    st, out = call(base, "POST", "/api/v1/compare?wait=true", token,
                   {"left": {"kind": "model", "id": source}, "right": {"kind": "model", "id": mid}}, timeout=600)
    c = _result(out)
    new = sorted(i.get("name") for i in c.get("items") or [] if i.get("status") == "new")
    others = {k: v for k, v in (c.get("totals") or {}).items() if k in ("changed", "eliminated") and v}
    ok = st == 200 and new == sorted(mine) and not others
    rec("I-04 Compare models shows the five as new, nothing else", "passed" if ok else "failed",
        ", ".join(new) if ok else f"answered {st}; new: {new}; changed or eliminated: {others}", t3)

    t4 = time.time()
    left = _entities(base, token, source, "Capability")
    ok = len(left) == CAPABILITIES and not any(n in left for n in mine)
    rec("I-04 the model it came from is unchanged", "passed" if ok else "failed",
        f"still {CAPABILITIES} capabilities" if ok else f"{len(left)} capabilities in the source", t4)


def run(base: str, token: str, sid: str, cat: dict, files: dict[str, bytes], rec: Rec, register: Register) -> None:
    """I-01 to I-04, each only when the catalogue lists it; I-04 builds on I-03's model."""
    listed = {t.get("id") for t in cat.get("tutorials", [])}
    if "I-01" in listed:
        find_pack(base, token, rec)
    if "I-02" not in listed and "I-03" not in listed:
        return
    t0 = time.time()
    content = files.get(f"I-03/{PACKAGE}")
    if content is None:
        rec("I-02 the reference model holds its 228 entities and 168 relationships", "failed", f"{PACKAGE} did not download", t0)
        return
    analysis = read_package(base, token, content, rec)
    if not analysis or "I-03" not in listed:
        return
    mid = upload_package(base, token, sid, content, analysis, rec, register)
    if mid and "I-04" in listed:
        make_it_yours(base, token, sid, mid, files, rec, register)
