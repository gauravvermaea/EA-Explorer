"""Tutorials I-01 to I-04, the Industry packs path, done as their lessons say on the screens (D1327; owner, 28 Dec 2026:
"Make a tutorial out of this, how one can work with a library pack, read it upload the metamodel and work with it. Create
tests too", "This i think should be a new card", "make all sample data etc"; on the screens since D1341, owner, 21:33: "fix
them too please": done in the browser that does every tutorial, tutorials_film.PackScreens; never through the API when
the browser cannot be used). What the screens did is checked through the API.

  I-01  Find and read an industry pack: Model library, Check for packs lists the HR starter pack. Skipped,
        not failed, when GitHub cannot be reached or no source offers the pack. The self-test never installs a pack:
        that would change the library everyone uses (a pack's model is withdrawn, never deleted, D1119).
  I-02  Open the reference model: what the pack's model package holds, as ⬆ Upload a model package's dialog shows it
        under 1. The package: ten entity types, 228 entities, 168 relationships, no errors.
  I-03  Upload a model package: in the same dialog, 3. Name, With the data, a project model, Upload (where the dialog
        offers it); its grid has 84 capabilities and 16 applications.
  I-04  Make the reference model yours: Actions > Create a model from this on I-03's model (a project model, with the data,
        independent); its grid: Name and Description, + Row, the five rows of i-04-protea-people-capabilities.xlsx pasted,
        Save; committed on the Changes tab: 89 capabilities; Compare models (Baseline, Target, Compare with the defaults)
        shows exactly the five as new; the model it was copied from still has 84.

What can be abused: a pack installed by a test run into a real library (never installed here); a copy that writes back
into the model it came from (I-04 checks the source is unchanged). The models made are registered, so the end of the run
removes them. One result each, "I-0n <what>". Standard library only."""

from __future__ import annotations

import time
import zipfile
from collections.abc import Callable

from .api_writes import call, upload_parts  # noqa: F401 - kept for the tests that fake them
from .tutorials_lessons import _commit, _entities, _save, table_rows  # noqa: F401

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


def _no_screens(screens) -> str:
    """Why the lessons cannot be done on the screens, or "" (D1138: never done through the API instead)."""
    if screens is None or not hasattr(screens, "packs_check"):
        why = getattr(screens, "why", "") or "no browser was given to the lessons"
        return f"not done: the tutorials work on the screens and {why}"
    return ""


def find_pack(base: str, token: str, rec: Rec, screens=None) -> None:
    """I-01: Model library, Check for packs, on the screen."""
    t0 = time.time()
    what = "I-01 Check for packs lists the HR starter pack"
    no = _no_screens(screens)
    if no:
        rec(what, "failed", no, t0)
        return
    packs, problems, why = screens.packs_check()
    if why:
        rec(what, "failed", why, t0)
        return
    if not packs and problems:
        rec(what, "skipped", f"GitHub could not be read: {'; '.join(problems)[:300]}", t0)
        return
    hr = next((p for p in packs if str(p.get("name", "")).lower() == "hr starter pack"), None)
    if not hr:
        rec(what, "skipped", f"no source offers it ({len(packs)} packs: {', '.join(sorted(p.get('name', '') for p in packs))[:200]})", t0)
        return
    ok = hr.get("state") in ("New", "Update", "Installed", "Newer installed")
    rec(what, "passed" if ok else "failed",
        f"HR starter pack: {hr.get('state')} (the self-test never installs a pack)" if ok else f"its state reads {hr.get('state')!r}", t0)


def read_package(content: bytes, rec: Rec, screens) -> bool:
    """I-02: what the reference model holds, as the upload dialog shows it. Whether it showed the pack model's numbers."""
    t0 = time.time()
    what = "I-02 the reference model holds its 228 entities and 168 relationships"
    no = _no_screens(screens)
    if no:
        rec(what, "failed", no, t0)
        return False
    said, errors, why = screens.package_read(PACKAGE, content)
    want = f"{TYPES} entity types · {ENTITIES} entities · {RELATIONSHIPS} relationships"
    ok = not why and want in said and not errors
    rec(what, "passed" if ok else "failed",
        f"{TYPES} entity types, {ENTITIES} entities, {RELATIONSHIPS} relationships, no errors" if ok else
        (why or f"the dialog says: {said}" + ("; it shows errors" if errors else ""))[:500], t0)
    return ok


def placement(analysis: dict) -> dict[str, str]:
    """Where the upload dialog puts it: under the root metamodel it matches completely, else a root of its own."""
    for p in analysis.get("placements") or []:
        if p.get("code") == "root" and p.get("matches") and p.get("root_id"):
            return {"placement": "root", "root": str(p["root_id"])}
    return {"placement": "own_root"}


def upload_package(base: str, token: str, sid: str, rec: Rec, register: Register, screens) -> str | None:
    """I-03: the package uploaded in the open dialog as a project model of the run's own, with the data. Its id, or None."""
    t0 = time.time()
    name = f"self_test_{sid} I-03 Soetdoring HR (uploaded)"
    mid, why = screens.package_upload(name)
    if mid:
        register("model", mid, name)
    if why or not mid:
        rec("I-03 uploads the package as a model of your own", "failed", why or "no model opened", t0)
        return None
    # the package's data is loaded in the background after the model opens, as a model made from another is copied
    # (I-04): waited for, not read at once (D1400: "0 capabilities, 0 applications" the moment the model opened)
    caps = _wait_capabilities(base, token, mid, CAPABILITIES)
    apps = _entities(base, token, mid, "Application Component")
    ok = len(caps) == CAPABILITIES and len(apps) == APPLICATIONS
    rec("I-03 uploads the package as a model of your own", "passed" if ok else "failed",
        f"{name}: {len(caps)} capabilities, {len(apps)} applications", t0)
    return mid if ok else None


def _wait_capabilities(base: str, token: str, mid: str, want: int, seconds: int = 900) -> dict:
    """The capabilities of a model being copied in the background, once there are as many as wanted (or the time is up)."""
    end = time.time() + seconds
    while True:
        have = _entities(base, token, mid, "Capability")
        if len(have) >= want or time.time() > end:
            return have
        time.sleep(5)


def make_it_yours(base: str, token: str, sid: str, source: str, files: dict[str, bytes], rec: Rec, register: Register,
                  screens=None, source_name: str = "") -> None:
    """I-04 on the screens: a model created from the reference with the data, five capabilities of Protea's own pasted
    into its grid, committed and compared."""
    t0 = time.time()
    name = f"self_test_{sid} I-04 Protea People"
    no = _no_screens(screens)
    if no:
        rec("I-04 creates a model from the reference, with the data", "failed", no, t0)
        return
    mid, why = screens.create_from(source, name)
    if mid:
        register("model", mid, name)
    have = _wait_capabilities(base, token, mid, CAPABILITIES) if mid else {}
    if why or not mid or len(have) != CAPABILITIES:
        rec("I-04 creates a model from the reference, with the data", "failed",
            (why or f"{len(have)} capabilities in the new model")[:500], t0)
        return
    rec("I-04 creates a model from the reference, with the data", "passed", f"{name}: {CAPABILITIES} capabilities", t0)

    t1 = time.time()
    paste = f"I-04 pastes {BOOK} into the grid"
    content = files.get(f"I-04/{BOOK}")
    try:
        table = table_rows(content, SHEET) if content is not None else []
    except (ValueError, KeyError, zipfile.BadZipFile) as exc:
        rec(paste, "failed", f"the file does not read: {exc}", t1)
        return
    if not table or table[0][:2] != ["Name", "Description"] or len(table) != 6:
        rec(paste, "failed", "the file did not download" if content is None else f"not five rows under Name, Description: {table[:2]}", t1)
        return
    mine = [r[0] for r in table[1:]]
    why = screens.grid_open(mid, "Capability", ["Name", "Description"]) or screens.grid_paste([r[:2] for r in table[1:]])
    said = ""
    if not why:
        said, why = screens.grid_save()
    have = _entities(base, token, mid, "Capability")
    ok = not why and said.startswith("Saved 5") and all(n in have for n in mine)
    rec(paste, "passed" if ok else "failed", f"five capabilities saved on the screen ({said})"[:300] if ok
        else (why or f"the grid said: {said}")[:500], t1)
    if not ok:
        return

    t2 = time.time()
    why = screens.commit(mid, "I-04: Protea's own people capabilities")
    have = _entities(base, token, mid, "Capability")
    ok = not why and len(have) == CAPABILITIES + 5 and all(n in have for n in mine)
    rec("I-04 commits 89 capabilities", "passed" if ok else "failed",
        f"{len(have)} capabilities" if ok else (why or f"{len(have)} capabilities")[:500], t2)

    t3 = time.time()
    totals, new, why = screens.compare(source_name or source, name)
    others = {k: v for k, v in totals.items() if k in ("changed", "eliminated") and v}
    ok = not why and sorted(new) == sorted(mine) and totals.get("new") == 5 and not others
    rec("I-04 Compare models shows the five as new, nothing else", "passed" if ok else "failed",
        ", ".join(sorted(new)) if ok else (why or f"new: {new}; totals: {totals}")[:500], t3)

    t4 = time.time()
    left = _entities(base, token, source, "Capability")
    ok = len(left) == CAPABILITIES and not any(n in left for n in mine)
    rec("I-04 the model it came from is unchanged", "passed" if ok else "failed",
        f"still {CAPABILITIES} capabilities" if ok else f"{len(left)} capabilities in the source", t4)


def run(base: str, token: str, sid: str, cat: dict, files: dict[str, bytes], rec: Rec, register: Register,
        screens=None) -> None:
    """I-01 to I-04, each only when the catalogue lists it; I-04 builds on I-03's model. screens: the browser that does
    them (tutorials_film.ScreenDoer); without one, every lesson fails and says why."""
    listed = {t.get("id") for t in cat.get("tutorials", [])}
    started = False
    if screens is not None and hasattr(screens, "start_chain") and listed & {"I-01", "I-02", "I-03", "I-04"}:
        try:
            screens.start_chain("industry-packs", "")
            started = True
        except Exception as exc:  # noqa: BLE001 - the lessons then fail with why
            screens = type("NoPage", (), {"why": f"its first screen did not open: {str(exc)[:200]}"})()
    try:
        _lessons(base, token, sid, listed, files, rec, register, screens)
    finally:
        if started:
            video = ""
            try:
                video = screens.end_chain("industry-packs")
            except Exception:  # noqa: BLE001 - no video, the results stand
                video = ""
            if getattr(screens, "filmed", False):
                rec("industry-packs: filmed", "passed" if video else "failed", video or "no video was kept", None, video)


def _lessons(base, token, sid, listed, files, rec, register, screens) -> None:
    if "I-01" in listed:
        find_pack(base, token, rec, screens)
    if "I-02" not in listed and "I-03" not in listed:
        return
    t0 = time.time()
    content = files.get(f"I-03/{PACKAGE}")
    if content is None:
        rec("I-02 the reference model holds its 228 entities and 168 relationships", "failed", f"{PACKAGE} did not download", t0)
        return
    if not read_package(content, rec, screens) or "I-03" not in listed:
        return
    mid = upload_package(base, token, sid, rec, register, screens)
    if mid and "I-04" in listed:
        make_it_yours(base, token, sid, mid, files, rec, register, screens, f"self_test_{sid} I-03 Soetdoring HR (uploaded)")
