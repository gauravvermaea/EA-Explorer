"""The self-test's browser journeys (phase 36.1, D367, D524, D529): the main journeys through the screens, in the run's
own fixtures, signed in as the run's test accounts.

Two ways, the same journeys (journeys()):
  * **headless on the server** (the default): Chromium in the test runner opens the installation's own screens through
    the front door (the proxy container, reached by its Docker name: the public host name is mapped to it inside the
    browser), each journey in its own context with a video; a failed one keeps a screenshot and its video;
  * **watched in the admin's own browser** (Self-test > Watch it in this browser): the Self-test page opens the same
    screens in a frame of its own and drives them (TestRuns.jsx), recording each journey with the browser's name and
    version; no extension is needed.
Either way the screens are opened with ?eaxselftest=<ticket>&eaxrole=<role>: the app then signs in with the run's own
token for that role (auth.js, D529) instead of Keycloak, so the admin's sign-in is never used and the journeys can only
see and change what the role may: the run's own fixtures (and read standard screens)."""

from __future__ import annotations

import contextlib
import os
import time
from collections.abc import Callable
from pathlib import Path

from . import browser_memory


def _csp(kind: str, text: str) -> bool:
    from .ui_pages import csp_blocked
    return csp_blocked(kind, text)

Record = Callable[..., None]

# Chromium started afresh every BROWSER_EVERY journeys and between the sweeps and the journeys (D1231; owner, 18 Dec
# 2026, 18:23: "Implement restarts"): over hours and a thousand pages it keeps memory it no longer needs (caches, pages
# long closed). Every journey has a context of its own and signs in again, so a fresh browser changes nothing a journey
# sees; never while a context is open. EAX_TEST_BROWSER_EVERY changes how often (0: never).
BROWSER_EVERY = 15       # 25 until D1278: the full test of 25 Dec 2026 peaked at 6.3 GB in the runner


def browser_every() -> int:
    """How many journeys (or tutorial chains) one Chromium runs before it is started afresh; 0: never."""
    try:
        return max(0, int(os.environ.get("EAX_TEST_BROWSER_EVERY") or BROWSER_EVERY))
    except ValueError:
        return BROWSER_EVERY


class Browser:
    """The run's Chromium, started afresh when asked and nothing is open in it (D1231)."""

    def __init__(self, launch):
        self._launch = launch
        self.it = launch()
        self.open: set = set()
        self.restarts = 0

    def new_context(self, **kw):
        """A browser context of this Chromium, kept track of until it closes (a fresh browser waits for none open)."""
        note = kw.pop("whats_new", False)              # True: the What's new note shows as for a person (D1348)
        ctx = self.it.new_context(**kw)
        if not note:
            from .ui_pages import quiet
            quiet(ctx)
        if hasattr(ctx, "on"):                        # a stand-in without events (the unit tests) is never tracked
            self.open.add(ctx)
            ctx.on("close", lambda c=ctx: self.open.discard(c))
        return ctx

    def fresh(self) -> bool:
        """A new Chromium in place of this one; False (kept) while a context is still open."""
        if self.open:
            return False
        with contextlib.suppress(Exception):  # noqa: BLE001 - already gone: started anew all the same
            self.it.close()
        self.it = self._launch()
        self.restarts += 1
        return True

    def close(self) -> None:
        """This Chromium closed, at the end of the journeys."""
        self.it.close()


def base_url() -> str:
    """The address the test's browser opens (EAX_TEST_BASE_URL, else the installation's)."""
    explicit = os.environ.get("EAX_TEST_BASE_URL", "").strip()
    if explicit:
        return explicit.rstrip("/")
    host, port = os.environ.get("EAX_HOSTNAME", "localhost"), os.environ.get("EAX_HTTPS_PORT", "443")
    return f"https://{host}" + ("" if port == "443" else f":{port}")


def journeys(ids: dict[str, str], role: str = "") -> list[dict]:
    """[{name, role, steps: [{route, expect}]}]: each step opens a route and waits for its text (empty: the page settles).
    With a role, each journey runs as that role."""
    m, p = ids.get("model", ""), ids.get("project", "")
    out = [
        {"name": "sign in and the start page", "role": "architect", "steps": [{"route": "#/", "expect": "Start"}]},
        {"name": "a model: overview, grid and quality", "role": "model-admin",
         "steps": [{"route": f"#/metamodel/{m}", "expect": ids.get("model_name", "")}, {"route": f"#/metamodel/{m}/grid", "expect": ""},
                   {"route": f"#/metamodel/{m}/quality", "expect": "Quality"}]},
        {"name": "the models list", "role": "architect", "steps": [{"route": "#/metamodel", "expect": "Models"}]},
        {"name": "System admin: health and machine access", "role": "super-admin",
         "steps": [{"route": "#/admin/health", "expect": "Health"}, {"route": "#/admin/machine-access", "expect": "Machine access"}]},
    ]
    if p:
        out.insert(2, {"name": "a project and its tasks", "role": "super-admin",
                       "steps": [{"route": f"#/projects/{p}", "expect": ids.get("project_name", "")}, {"route": f"#/projects/{p}/tasks", "expect": ""}]})
    if not m:
        out = [j for j in out if "model:" not in j["name"]]
    if role:
        out = [{**j, "role": role} for j in out]
    return out


def run(ids: dict[str, str], ticket: str, folder: Path, record: Record, role: str = "", only: list[str] | None = None) -> None:
    """The simple journeys: each opens its pages as its role, in a browser of its own."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        record("browser journeys", "skipped", "Playwright is not in this image (the test runner image has it)", 0)
        return
    base = base_url()
    host = base.split("//", 1)[1].split("/")[0].split(":")[0]
    proxy = os.environ.get("EAX_TEST_PROXY_HOST", "proxy")
    videos = folder / "videos"
    videos.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=[f"--host-resolver-rules=MAP {host} {proxy}, MAP *.{host} {proxy}", "--disable-dev-shm-usage"])
        version = f"Chromium {browser.version} (headless, on the server)"
        for j in journeys(ids, role):
            if only and j["name"] not in only:
                continue
            t0 = time.time()
            ctx = browser.new_context(ignore_https_errors=True, record_video_dir=str(videos), viewport={"width": 1400, "height": 900})
            from .ui_pages import quiet
            quiet(ctx)                                              # the What's new note read as seen (D1348)
            if hasattr(ctx, "grant_permissions"):                   # Copy buttons (run 14; run 6, D1015)
                ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
            page = ctx.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda e, errs=errors: errs.append(str(e)))
            page.on("console", lambda m, errs=errors: errs.append(f"blocked by the Content-Security-Policy: {m.text[:200]}")
                    if _csp(m.type, m.text) else None)   # R3.12, D672
            page.on("response", lambda r, errs=errors: errs.append(f"{r.request.method} {r.url.split('?')[0]}: {r.status}")
                    if "/api/" in r.url and r.status >= 500 else None)
            outcome, detail, shot = "passed", "", None
            try:
                for step in j["steps"]:
                    page.goto(f"{base}/?eaxselftest={ticket}&eaxrole={j['role']}{step['route']}", wait_until="domcontentloaded",
                              timeout=60000)
                    page.wait_for_selector("text=EA Explorer", timeout=60000)
                    if step["expect"]:
                        page.wait_for_selector(f"text={step['expect']}", timeout=30000)
                    page.wait_for_timeout(1500)
                if errors:
                    outcome, detail = "failed", "; ".join(errors[:20])
                else:
                    detail = f"{len(j['steps'])} page(s) as {j['role']}"
            except Exception as exc:  # noqa: BLE001 - a journey that breaks is a failed journey
                outcome = "failed"
                detail = str(exc).splitlines()[0][:500] + (f"; also: {'; '.join(errors[:5])}" if errors else "")
            if outcome == "failed":
                try:
                    shot = page.screenshot(full_page=False)
                except Exception:  # noqa: BLE001
                    shot = None
            video = page.video.path() if page.video else None
            ctx.close()
            kept = ""
            if video:
                v = Path(video)
                if outcome == "failed":
                    kept = f"{''.join(c if c.isalnum() else '-' for c in j['name'])[:60]}.webm"
                    v.rename(videos / kept)
                else:
                    v.unlink(missing_ok=True)
            record(f"journey: {j['name']}", outcome, detail, int((time.time() - t0) * 1000), screenshot=shot,
                   video=f"videos/{kept}" if kept else "", browser=version)
        browser.close()


def run_all(ids: dict[str, str], ticket: str, folder: Path, record: Record, role: str = "", smoke: bool = False,
            journeys: list[str] | None = None, pages_only: bool = False, routes: list[str] | None = None,
            names: set[str] | None = None, live: dict | None = None,
            extra: list[tuple[str, list[dict], dict]] | None = None, howdoi: str = "") -> dict[str, int]:
    """The browser suite (D575, D576): the page sweep (every page, group, tab and sub-tab, as Super Admin) and the journeys
    that click, type and save (each as the roles allowed, and refused to one that is not), headless. Returns the counts
    for the report's coverage summary. A repeat (R2.36) gives names (the "journey: …" results to run again) and routes
    (the pages to open again, no crawl): only those run. live (R5.20): {engine, run_id, slow, keep}: every page can be
    watched on Self-test > Watch > Live browser (streamed only while someone watches, screencast.py); slow: Playwright's
    slow motion and pause after each step; keep: every journey's video and Playwright trace kept, passed or not.
    extra (D1138): actions done on the screens before this suite, by the tutorials suite: (screen, the controls it
    showed, the step), counted in the screens' coverage as the journeys' own. howdoi (D1199): "with" runs the How do I
    pages' own steps after the journeys and records every page (howdoi_check); "only" (eax test howdoi) runs the
    journeys the pages name, then the pages' own steps, and nothing else."""
    repeat = names is not None
    from . import ui_flows, ui_pages
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        record("browser", "skipped", "Playwright is not in this image (the test runner image has it)", 0)
        return {}
    base = base_url()
    host = base.split("//", 1)[1].split("/")[0].split(":")[0]
    proxy = os.environ.get("EAX_TEST_PROXY_HOST", "proxy")
    videos = folder / "videos"
    videos.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    live = live or {}
    from . import screencast
    n_browser = [0]
    from . import screen_coverage
    # the screens' coverage (R14.5.1, D924): only in a whole browser suite, the page sweep and every journey
    whole = not repeat and not journeys and not pages_only and howdoi != "only"
    screens = screen_coverage.Collector() if whole else None
    with sync_playwright() as pw:
        browser = Browser(lambda: pw.chromium.launch(
            args=[f"--host-resolver-rules=MAP {host} {proxy}, MAP *.{host} {proxy}", "--disable-dev-shm-usage"],
            **({"slow_mo": screencast.SLOW_MS} if live.get("slow") else {})))
        version = f"Chromium {browser.it.version} (headless, on the server)"
        every = browser_every()
        made = [0]

        def context(as_role: str, video: bool = True, label: str = ""):
            ctx = browser.new_context(ignore_https_errors=True, viewport={"width": 1400, "height": 900},
                                      **({"record_video_dir": str(videos)} if video else {}))
            if hasattr(ctx, "grant_permissions"):                   # Copy buttons (run 14; run 6, D1015)
                ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
            page = ctx.new_page()
            # a window.prompt is answered with what the journey's "answer" step set (a folder's name, a new document's: the
            # full test of 17 Dec 2026 found them answered with nothing, D1222); every other dialog is accepted
            page.on("dialog", lambda d: d.accept(page._eax_answer) if d.type == "prompt" and getattr(page, "_eax_answer", "")
                    else d.accept())
            caster = None
            if live.get("engine") is not None:          # watchable live (R5.20): nothing is captured unless watched
                n_browser[0] += 1
                try:
                    caster = screencast.Caster(live["engine"], live["run_id"], f"{n_browser[0]:03d}",
                                               label or f"as {as_role}", page)
                    caster.hold = lambda: _hold(live, caster)
                except Exception:  # noqa: BLE001 - no live view: the run goes on as before
                    caster = None
            page._eax_caster = caster                    # ui_flows ticks it at each step
            page._eax_screens = screens                  # ui_flows notes each action's screen (R14.5.1)

            def open_route(route: str, r=as_role) -> None:
                if caster is not None:
                    caster.tick(f"open {route}")
                page.goto(f"{base}/?eaxselftest={ticket}&eaxrole={r}{route}", wait_until="domcontentloaded", timeout=60000)
            return ctx, page, open_route

        def rec(name, outcome, detail="", ms=0, **kw):
            record(name, outcome, detail, ms, browser=version, **kw)

        def sweeping(as_role: str, label: str):
            """A sweep's page, and renew(): its window closed and a new one in a Chromium started afresh, every `every`
            pages (D1231; owner, 18 Dec 2026, 18:37: "why cant we restart chrome every 20-30 windows in sweep?")."""
            cur: dict = {}
            cur["ctx"], cur["page"], cur["open"] = context(as_role, video=False, label=label)

            def renew():
                _close_caster(cur["page"])
                cur["ctx"].close()
                browser.fresh()
                cur["ctx"], cur["page"], cur["open"] = context(as_role, video=False, label=label)
                return cur["page"], cur["open"]

            def done() -> None:
                _close_caster(cur["page"])
                cur["ctx"].close()
            return cur["page"], cur["open"], renew, done

        if ((not repeat and not journeys) or (repeat and routes)) and howdoi != "only":   # the page sweep (or the failed pages again)
            page, open_route, renew, done = sweeping(role if role else "super-admin", "the page sweep")
            opened: list[str] = []
            counts.update({f"pages_{k}" if k != "pages" else k: v
                           for k, v in ui_pages.sweep(page, open_route, ids, rec, role=role or "super-admin",
                                                      routes=list(routes) if repeat else None, screens=screens,
                                                      visited=opened, renew=renew, every=every).items()})
            done()
            if not repeat and not smoke:           # every pop-up of every page that opened, one line each (D1010); not in a smoke test
                from . import ui_popups
                browser.fresh()                    # a fresh Chromium after the page sweep's thousand pages (D1231)
                page, open_route, renew, done = sweeping(role if role else "super-admin", "the pop-up sweep")
                counts.update(ui_popups.sweep(page, open_route, ui_popups.routes_for(opened, ids), rec,
                                              role=role or "super-admin", renew=renew, every=every))
                done()
                if not role:                       # again as a role that may only read: no save is offered (D1010)
                    browser.fresh()                # and after the pop-up sweep (D1231)
                    page, open_route, renew, done = sweeping("report-viewer", "the pop-up sweep, read only")
                    counts.update({f"viewer_{k}": v for k, v in ui_popups.sweep(
                        page, open_route, ui_popups.routes_for(opened, ids), rec, role="report-viewer",
                        coverage=False, read_only=True, renew=renew, every=every).items()})
                    done()
            if (not repeat or "#/break-glass" in (routes or [])) and howdoi != "only":   # in a browser of its own (R3.13)
                alone = browser.new_context(ignore_https_errors=True, viewport={"width": 1400, "height": 900})
                ui_pages.break_glass_page(alone.new_page(), base, rec)
                alone.close()
            if (not repeat or ui_pages.NOTE_CHECK in (names or set())) and howdoi != "only":
                note = browser.new_context(ignore_https_errors=True, viewport={"width": 1400, "height": 900}, whats_new=True)
                ui_pages.whats_new_note(note.new_page(), base, ticket, rec)     # the note itself (D1348)
                note.close()
        if repeat and names and any(n.startswith("pop-up: ") for n in names):   # failed pop-ups again (R2.36, D1010)
            from . import ui_popups
            ctx, page, open_route = context(role if role else "super-admin", video=False, label="the pop-ups again")
            from . import repeat as _repeat
            again = [x for x in (_repeat.fill(r, ids) for r in ui_popups.repeat_routes(names)) if x]
            counts.update(ui_popups.sweep(page, open_route, again, rec, role=role or "super-admin", coverage=False))
            _close_caster(page)
            ctx.close()
        if not pages_only and (not repeat or names):                      # the journeys
            browser.fresh()                                               # the sweeps' memory left behind (D1231)

            def factory(as_role: str, name: str = ""):
                if made[0] and ((every and made[0] % every == 0) or browser_memory.high()):
                    browser.fresh()      # every `every` journeys (D1231), or sooner when the runner holds too much (D1278)
                made[0] += 1
                ctx, page, open_route = context(as_role, label=f"journey: {name}" if name else "")
                if live.get("keep"):                     # a run started to be watched: its trace too (R5.20 (4))
                    with contextlib.suppress(Exception):  # noqa: BLE001
                        ctx.tracing.start(screenshots=True, snapshots=True)

                def close(outcome: str, c=ctx, p=page) -> str:
                    _close_caster(p)
                    stem = f"journey-{int(time.time() * 1000)}"
                    if live.get("keep"):
                        with contextlib.suppress(Exception):  # noqa: BLE001
                            c.tracing.stop(path=str(videos / f"{stem}.trace.zip"))
                    video = p.video.path() if p.video else None
                    c.close()
                    if not video:
                        return ""
                    v = Path(video)
                    if outcome == "failed" or live.get("keep"):   # kept: every journey of a watched run (R5.20)
                        kept = f"{stem}.webm"
                        v.rename(videos / kept)
                        return f"videos/{kept}"
                    v.unlink(missing_ok=True)
                    return ""
                return page, open_route, close
            from . import howdoi_check as H
            seen: list[tuple[str, str]] = []

            def keep(name, outcome, detail="", ms=0, **kw):     # each journey's outcome, for the How do I pages (D1199)
                seen.append((name, outcome))
                rec(name, outcome, detail, ms, **kw)
            only = journeys
            if howdoi == "only":                                 # the journeys the How do I pages name, once each
                only = sorted({e["journey"].split(":")[0] for e in H.PAGES.values() if e["how"] == "journey"})
            js = ui_flows.journeys(ids, role=role, only=only, smoke=smoke)
            if repeat:
                js = [j for j in js if f"journey: {j['name']}" in names]
            jc = ui_flows.run(factory, js, keep)
            counts.update({f"journeys_{k}" if k != "journeys" else k: v for k, v in jc.items()})
            if howdoi in ("with", "only") and not repeat and not role:   # every How do I page (D1199)
                browser.fresh()
                counts.update(howdoi_pages(factory, ids, seen, rec))
        counts["browser restarts"] = browser.restarts
        browser.close()
    if screens is not None:
        add_actions(screens, extra)
        counts.update(screens_result(screens, folder, rec, risky=bool(ids.get("risky"))))
    return counts


def howdoi_pages(factory, ids: dict[str, str], seen: list[tuple[str, str]], rec) -> dict[str, int]:
    """The How do I pages (D1199): those with their own steps, or to open, run as journeys ("how do i: <page>"); every
    other page recorded with how it is tested (a page a journey does takes that journey's result from this run); then
    the coverage line."""
    from . import howdoi_check as H
    from . import ui_flows
    mine = H.journeys(ids, ui_flows.fill_text)
    kinds = {j["name"]: H.PAGES[j["name"][len("how do i: "):]]["how"] for j in mine}
    ran = {"steps passed": 0, "view passed": 0, "failed": 0}

    def rec_page(name, outcome, detail="", ms=0, **kw):
        if outcome == "passed":
            ran[f"{kinds.get(name, 'steps')} passed"] += 1
        elif outcome == "failed":
            ran["failed"] += 1
        rec(name, outcome, detail, ms, **kw)
    ui_flows.run(factory, mine, _renamed(rec_page))
    tally = H.record_the_rest(H.journey_results(seen), rec)
    outcome, detail = H.coverage_line(tally, ran)
    rec("coverage: the How do I pages", outcome, detail, 0)
    return {"howdoi screens": tally.get("on the screens", 0) + ran["steps passed"], "howdoi opened": ran["view passed"],
            "howdoi not yet": tally.get("not yet", 0)}


def _renamed(rec):
    """ui_flows.run records "journey: <name>"; a How do I page's line is "how do i: <page>"."""
    def inner(name, outcome, detail="", ms=0, **kw):
        rec(name[len("journey: "):] if name.startswith("journey: how do i: ") else name, outcome, detail, ms, **kw)
    return inner


def add_actions(screens, extra) -> int:
    """Actions done on the screens outside the journeys (the tutorials suite, D1138) counted in the screens' coverage,
    as ui_flows.run_one counts a journey step: what the screen showed, then the action on it. How many were counted."""
    n = 0
    for here, seen, step in extra or []:
        if not here:
            continue
        screens.page(here, seen, True)
        screens.action(here, step)
        n += 1
    return n


def screens_result(screens, folder: Path, rec, risky: bool = False) -> dict[str, float]:
    """The screens' coverage (R14.5.1, D924): screens-coverage.json in the run's folder and one result line."""
    from . import screen_coverage
    t0 = time.time()
    got = screen_coverage.summarise(screens, risky=risky)
    try:
        screen_coverage.save(folder, got)
    except OSError:
        pass
    outcome, detail = screen_coverage.line(got)
    rec("coverage: the screens used by the journeys", outcome, detail, int((time.time() - t0) * 1000))
    return {"screens %": got["percent"]} if got.get("percent") is not None else {}


def _close_caster(page) -> None:
    caster = getattr(page, "_eax_caster", None)
    if caster is not None:
        with contextlib.suppress(Exception):  # noqa: BLE001
            caster.close()


def _hold(live: dict, caster) -> None:
    """After a step of a run started to be watched (R5.20 (3)): while someone watches and it is paused, wait for Step
    or Continue."""
    from . import screencast
    if not (live.get("slow") and caster.watched):
        return
    if screencast.controls(live["engine"], live["run_id"]).get("paused"):
        caster.tick("paused: Step or Continue on the Live browser panel")
        screencast.hold(live["engine"], live["run_id"])
