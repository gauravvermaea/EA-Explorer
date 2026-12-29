"""The demos suite (owner, 26 Dec 2026, 17:12: "Just have one more type of tests called demo test which run all the demos
thye work like other UI tests, but do not record one can watch them if people like. Please build this"; D1286).

Every demo of the videos (videos/demos.py: the Release 20 demos, D1272) played in the run's browser as it is filmed,
scene by scene, nothing filmed, spoken or kept: each scene's screen opened, its tabs and buttons followed ("tab", "open",
"follow", "pick", "compare": only what opens or shows, never what saves, D781), then looked at as make-demos.ps1 -Check
looks (a sample not found, a step not on the screen, a red message or banner, an error page, an empty screen or one
still loading). One result a demo: "demo: <number> <title>", passed, or failed with every scene that was wrong and a
picture of the first. Watchable from System admin > Self-test as the journeys are (the live view, R5.20: streamed only
while someone watches, slowed and paused only for a run started to be watched); never recorded.

The demos and the machinery that plays them (demos.py, make_demos.py, make_all.py, pilot.py, stories.py, howdoi_more.py)
live in the videos folder, which git ignores: eax test copies them into work/tests/demo-scripts (eaxcli/demo_scripts.py),
which the runner reads as /results/demo-scripts. Without them (an installation that has no videos folder) the suite is
one skipped result that says so; so it is without the sample data (Protea Insurance, its demo estate and projects),
which every demo shows.

The run's Super Admin plays them, signed in with the run's own token (?eaxselftest=, as every journey; D529): a demo's
screens are the standard screens, and nothing is changed on them."""

from __future__ import annotations

import contextlib
import os
import sys
import time
from collections.abc import Callable
from pathlib import Path

SUITE = "demos"
FOLDER = "demo-scripts"
ROLE = "super-admin"
FILES = ("demos.py", "make_demos.py", "make_all.py", "pilot.py", "stories.py", "howdoi_more.py")


def scripts() -> Path:
    """Where eax test put the demo scripts: work/tests/demo-scripts, /results/demo-scripts in the runner."""
    return Path(os.environ.get("EAX_TEST_RESULTS", "/results")) / FOLDER


def missing(folder: Path) -> list[str]:
    """The demo scripts not in the folder (none: every one there)."""
    return [f for f in FILES if not (folder / f).is_file()]


def load(folder: Path):
    """make_demos and make_all, read from the scripts' folder (make_demos.patch(): the demos' samples and addresses)."""
    where = str(folder)
    if where not in sys.path:
        sys.path.insert(0, where)
    for name in ("demos", "make_demos", "make_all", "pilot", "stories", "howdoi_more"):
        sys.modules.pop(name, None)                  # the copy of this run, never one read before
    import make_demos as MD
    MD.patch()
    return MD


def entry_url(base: str, ticket: str) -> str:
    """The address every scene is opened under: signed in as the run's Super Admin. make_all puts "/" and the screen
    after it, so it ends in a parameter of no meaning to the screens (eaxdemo=), never in the role or the ticket."""
    return f"{base}/?eaxrole={ROLE}&eaxselftest={ticket}&eaxdemo="


def scene(page, A, target: str, do: str, before: list[str] | None) -> list[str]:
    """One scene as make_all.check_scene looks at it, on the run's one page: what is wrong (empty when right)."""
    out: list[str] = []
    page.goto(target, wait_until="domcontentloaded", timeout=60000)
    if not A.settle(page, A.loading_for(target)):
        out.append(f"still loading after {A.loading_for(target)} s")
    if A.signed_out(page):
        return out + ["it opened on the sign-in page (the run's sign-in did not hold)"]
    out += [f"not found on the screen: {m}" for m in A.do_actions(page, do)]
    out += [f"not found on the screen: {label} (to get there)" for label in before or [] if not A.follow(page, label, False)]
    if (do or before) and not A.settle(page, 1):
        out.append(f"still loading after {A.LOADING} s (after its steps)")
    return out + A.screen_problems(page)


# what a screen shows because of how the run is signed in or what is outside it, never because the demo is wrong: kept as
# a note on the demo, not a problem (the full test of 27 Dec 2026; D1289). The run signs in with its own token, and
# Machine access is managed only by a person signed in (D530); GitHub refuses calls without a sign-in past its limit.
EXPECTED = ("Credentials are managed by a person signed in, not with a credential",
            "GitHub refused: its limit on calls without a sign-in is reached")


def expected(problem: str) -> bool:
    """Whether a problem is a message the screen is meant to show in the test (EXPECTED), not a fault of the demo."""
    return any(e in problem for e in EXPECTED)


def play(v: dict, page, MD, url: str, ids: dict[str, str], tick: Callable[[str], None],
         touch: Callable[[], None]) -> tuple[list[str], bytes | None]:
    """Every scene of one demo: its problems ("scene n (screen): what") and a picture of the first scene that had one."""
    A = MD.A
    problems: list[str] = []
    picture = None
    for i, sc in enumerate(v["scenes"], 1):
        if not sc["screen"]:                          # a card: words only, nothing on a screen
            continue
        where = sc["screen"]
        target = MD.address(url, where, ids)
        if not target:
            problems.append(f"scene {i} ({where}): the sample it shows was not found, so it would be a card")
            continue
        tick(f"{v['name']}: scene {i} of {len(v['scenes'])}, {where}")
        try:
            got = scene(page, A, target, sc["do"], sc.get("before"))
        except Exception as exc:  # noqa: BLE001 - a screen that does not open is a problem of its own
            got = [f"did not open: {str(exc).splitlines()[0][:200] if str(exc) else type(exc).__name__}"]
        if got and picture is None:
            with contextlib.suppress(Exception):  # noqa: BLE001 - the picture helps, never a problem of its own
                picture = page.screenshot(full_page=False, type="jpeg", quality=70)
        problems += [f"scene {i} ({where}): {p}" for p in got]
        touch()
    return problems, picture


def skipped_all(record: Callable[..., None], why: str, names: list[str] | None = None) -> dict[str, int]:
    """Every demo recorded as skipped, with why (one result when the demos themselves could not be read)."""
    for name in names or ["demo: the demos"]:
        record(name, "skipped", why, 0)
    n = len(names or [1])
    return {"demos": n, "skipped": n}


def run(ids: dict[str, str], ticket: str, folder: Path, record: Callable[..., None], log: Callable[[str], None] = print,
        touch: Callable[[], None] = lambda: None, live: dict | None = None) -> dict[str, int]:
    """Every demo played in one headless browser, watchable live; returns the counts."""
    del ids, folder                                    # the demos show the sample data, not the run's own
    src = scripts()
    gone = missing(src)
    if gone:
        return skipped_all(record, "the demo scripts are not on this installation (the videos folder beside eax.ps1, "
                                   f"copied in by eax test to work/tests/{FOLDER}): {', '.join(gone)} missing")
    try:
        MD = load(src)
        vids = MD.demo_videos()
    except Exception as exc:  # noqa: BLE001 - scripts that do not load are a failure of their own
        record("demo: the demo scripts", "failed", f"could not be read: {exc}", 0)
        return {"demos": 0, "failed": 1}
    names = [f"demo: {v['number']} {v['title']}" for v in vids]
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return skipped_all(record, "Playwright is not in this image (the test runner image has it)", names)
    from . import screencast
    from .ui_journeys import base_url
    live = live or {}
    base = base_url()
    host = base.split("//", 1)[1].split("/")[0].split(":")[0]
    proxy = os.environ.get("EAX_TEST_PROXY_HOST", "proxy")
    url = entry_url(base, ticket)
    counts = {"demos": len(vids), "passed": 0, "failed": 0, "skipped": 0, "scenes": 0}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=[f"--host-resolver-rules=MAP {host} {proxy}, MAP *.{host} {proxy}",
                                           "--disable-dev-shm-usage"],
                                     **({"slow_mo": screencast.SLOW_MS} if live.get("slow") else {}))
        version = f"Chromium {browser.version} (headless, on the server)"
        P = MD.A.P
        def fresh():
            """A context and its page (and the live view's caster on it): never recording, nothing confirmed."""
            c = browser.new_context(ignore_https_errors=True, viewport={"width": P.W, "height": P.H},
                                    color_scheme="light", locale="en-GB")    # never record_video_dir: nothing filmed
            from .ui_pages import quiet
            quiet(c)                                  # the What's new note read as seen (D1348)
            with contextlib.suppress(Exception):  # noqa: BLE001 - the pages' own look for the films; not needed to test
                c.add_init_script(P.PAGE_SCRIPT)
            p = c.new_page()
            p.on("dialog", lambda d: d.dismiss())    # nothing is ever confirmed
            cast = None
            if live.get("engine") is not None:        # watchable live (R5.20): nothing captured unless watched
                with contextlib.suppress(Exception):  # noqa: BLE001 - no live view: the demos still run
                    cast = screencast.Caster(live["engine"], live["run_id"], "demos", "the demos, as the run's Super Admin", p)
            return c, p, cast

        def close(c, cast) -> None:
            for f in ([cast.close] if cast is not None else []) + [c.close]:
                with contextlib.suppress(Exception):  # noqa: BLE001 - already closed: nothing kept
                    f()

        from . import browser_memory
        ctx, page, caster = fresh()

        def tick(step: str) -> None:
            if caster is not None:
                with contextlib.suppress(Exception):  # noqa: BLE001 - the live view never stops a demo
                    caster.tick(step)
                    if live.get("slow"):
                        from .ui_journeys import _hold
                        _hold(live, caster)

        try:
            log("demos: the sample data's model and projects, found by name")
            samples = MD.find_samples(page, url)
            if not samples.get("model") and not samples.get("project"):
                why = (f"the sample data is not on this installation: neither {MD.A.MODEL} nor {MD.A.PROJECT} was found "
                       "(every demo shows it)")
                skipped_all(record, why, names)
                counts.update(skipped=len(vids))
                return counts
            for n, (v, name) in enumerate(zip(vids, names, strict=True), 1):
                if n > 1 and browser_memory.high():   # the runner holds too much: Chromium's memory given back (D1288)
                    close(ctx, caster)
                    ctx, page, caster = fresh()
                shown = sum(1 for sc in v["scenes"] if sc["screen"])
                log(f"demos [{n}/{len(vids)}] {v['name']}: {shown} screens")
                t0 = time.time()
                problems, picture = play(v, page, MD, url, samples, tick, touch)
                counts["scenes"] += shown
                ms = int((time.time() - t0) * 1000)
                notes = [p for p in problems if expected(p)]
                problems = [p for p in problems if not expected(p)]
                note = (f"; {len(notes)} screen(s) showed what the run's own sign-in or GitHub's limit allows: "
                        + "; ".join(notes)) if notes else ""
                if problems:
                    counts["failed"] += 1
                    record(name, "failed", f"{len(problems)} problem(s): " + "; ".join(problems) + note, ms, screenshot=picture,
                           browser=version)
                else:
                    counts["passed"] += 1
                    record(name, "passed", f"{shown} screens looked at, {len(v['scenes']) - shown} cards" + note, ms,
                           browser=version)
        finally:
            close(ctx, caster)
            with contextlib.suppress(Exception):  # noqa: BLE001 - already closed (the stall watch): results are kept
                browser.close()
    return counts
