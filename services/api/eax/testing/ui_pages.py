"""The self-test's page sweep (D575): every page, group, tab and sub-tab of EA Explorer opened in a real browser, each
checked three ways, so "pages opened N of N" stands on the report.

Where the pages come from: the top-level routes (SEEDS, kept in step with App.jsx by a test) on the run's own model and
project, every page the menu bar reaches (window.__eaxMenu, TopMenu.jsx: the menu as the person sees it, since R2.0),
then every tab the page shows: the navigation registry the page publishes (window.__eaxNav, PageNav.jsx: every
group's tabs, in any navigation style) and the tab bars on the page itself (sub-tabs). A tab added later is found the
day it is added. Only the run's own model(s) and project are opened, plus pages that name no model or project.

Each page is checked:
  * it renders: no script error, no answer of 500 or more from the API, and not the "not found" of a missing route;
  * a heading shows (the page has a title);
  * F1 opens the help panel, with help for that screen (not "No help for this screen yet").

The same sweep runs headless (here, Chromium in the runner) and watched in the admin's browser (TestRuns.jsx, the same
rules in JavaScript: SWEEP_JS below is the one source for the browser side)."""

from __future__ import annotations

import contextlib
import re
import time
from collections.abc import Callable

from . import browser_memory

Record = Callable[..., None]

# the top-level pages of App.jsx; {m} the run's model, {p} its project. test_selftest_coverage.py checks every route of
# App.jsx is here or in SKIP_ROUTES, so a new page cannot be missed.
SEEDS = [
    "#/", "#/work", "#/repository", "#/reference-library", "#/enterprise-library", "#/my-profile", "#/documentation",
    "#/merge-requests", "#/archive", "#/project-admin", "#/metamodel", "#/metamodel/{m}", "#/model-admin/{m}", "#/projects",
    "#/projects/{p}", "#/mcp", "#/library", "#/project-library", "#/principles", "#/compare", "#/compare/gaps", "#/compare/common", "#/change-log",
    "#/notifications", "#/surveys", "#/maturity", "#/change-documents", "#/admin", "#/search?q=self_test", "#/farm",
    "#/farm/connect", "#/more", "#/service-desk/ask", "#/service-desk/mine", "#/service-desk/queue",
    "#/governance", "#/discovery-projects",
]
# pages the sweep does not open, and why
SKIP_ROUTES = {
    "#/break-glass": "the emergency sign-in page (it signs the person out of the normal sign-in)",
}
# pages the sweep leaves out but that are opened on their own (R3.13: no page is skipped without being tested): the
# break-glass page in a browser of its own, signed in to nothing (break_glass_page)
TESTED_ALONE = {"#/break-glass"}
MAX_PAGES = 400
_UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
_LEAVE = re.compile(r"(?:^#/break-glass\b)|logout|sign-?out", re.I)


def seeds(ids: dict[str, str]) -> list[str]:
    """The pages the sweep starts from, with the run's ids filled in."""
    m, p = ids.get("model", ""), ids.get("project", "")
    out = []
    for s in SEEDS:
        if "{m}" in s and not m or "{p}" in s and not p:
            continue
        out.append(s.replace("{m}", m).replace("{p}", p))
    return out


def in_scope(route: str, ids: dict[str, str]) -> bool:
    """A page the sweep may open: a hash route of the app that names no model, project or entity other than the run's own."""
    if not route.startswith("#/") or _LEAVE.search(route):
        return False
    own = {v.lower() for k, v in ids.items() if v and k in ("model", "other_model", "project", "entity")}
    return all(u.lower() in own for u in _UUID.findall(route))


def norm(route: str) -> str:
    """A route in one form, to tell pages apart."""
    r = route.strip()
    r = re.sub(r"/+(\?|$)", r"\1", r)
    return r or "#/"


# the browser side of one page: what it found and its links (the registry plus the tab bars on the page)
PAGE_JS = """() => {
  const txt = (document.querySelector('main') || document.body).innerText || '';
  const head = [...document.querySelectorAll('main h1, main h2, main h3, main .nav-crumbs [aria-current]')]
    .some((h) => (h.innerText || '').trim().length > 1 && h.offsetParent !== null);
  const links = new Set();
  const nav = window.__eaxNav;
  if (nav && nav.groups) for (const g of nav.groups) for (const t of g.tabs) if (t.href) links.add(t.href);
  for (const h of (window.__eaxMenu || [])) links.add(h);   // every page the menu bar reaches (R2.0, D586; TopMenu.jsx)
  for (const a of document.querySelectorAll('[role=tablist] a[href^="#/"], .tabs a[href^="#/"], .nav-groups a[href^="#/"], '
      + '.nav-menu a[href^="#/"], nav.subnav a[href^="#/"], .subtabs a[href^="#/"], .seg a[href^="#/"]')) links.add(a.getAttribute('href'));
  return { head, notFound: /\\bno route\\b|^\\s*Not found\\s*$/im.test(txt), links: [...links] };
}"""

HELP_JS = """() => {
  const p = document.querySelector('.help-panel');
  if (!p) return 'closed';
  return /No help for this screen yet/.test(p.innerText) ? 'empty' : 'ok';
}"""


# the operations helper answering 502, 503 or 504 while it runs this very test (R12.2: the full test of 19 Nov 2026
# failed the metamodel's Hierarchy page on "POST .../operations/deploys/questions: 503", the Deploy page's question
# timing out while the helper was busy with the run): a warning, as the deploy check itself has it (run.deploy_page)
HELPER_BUSY = re.compile(r"/api/v1/operations/\S*: (502|503|504)$")


def judge(found: dict, errors: list[str], help_state: str) -> tuple[str, str]:
    """The outcome of one page from what the browser saw (also used by the unit tests)."""
    busy = [e for e in errors if HELPER_BUSY.search(e)]
    errors = [e for e in errors if e not in busy]
    bad = []
    if errors:
        bad.append("; ".join(errors[:5]))
    if found.get("notFound"):
        bad.append("shows not found")
    if not found.get("head"):
        bad.append("no heading")
    if help_state != "ok":
        bad.append("F1 opened no help" if help_state == "closed" else "F1: no help for this screen")
    if busy:
        bad.append("the operations helper did not answer in time (it is running this test): " + "; ".join(busy[:3]))
    if not bad:
        return "passed", "renders, has a heading, F1 help"
    if errors or found.get("notFound"):
        return "failed", "; ".join(bad)
    return "warning", "; ".join(bad)


def _controls(page) -> list[dict]:
    """The controls on the page's own content (screen_coverage.CONTROLS_JS); none when the page cannot say."""
    from . import screen_coverage
    try:
        got = page.evaluate(screen_coverage.CONTROLS_JS)
    except Exception:  # noqa: BLE001 - a page that cannot be read has no controls counted; its result says why
        return []
    return got if isinstance(got, list) else []


# The What's new note (Updates.jsx UpdateNotice) opens on every page for 14 days after an update, in every browser that
# has not pressed Got it (it is remembered in that browser's localStorage, eax.whatsnew.<version>). The test browsers
# are new each journey, so after an upgrade it covered every page and every click timed out (the upgrade test of 29 Dec
# 2026, 19.5.0 -> 19.6.0: 5 journeys failed, "the open dialog: What's new in 19.6.0"; D1348). Every test browser now
# reads it as already seen (NOTE_SEEN, added by quiet()); whats_new_note() checks the note itself, in a browser of its own.
NOTE_KEY = "eax.whatsnew."
NOTE_SEEN = """(() => {
  try {
    // on the prototype: a property set on localStorage itself would only be stored as an item
    const get = Storage.prototype.getItem;
    Storage.prototype.getItem = function (k) { return String(k).startsWith("eax.whatsnew.") ? "1" : get.call(this, k); };
  } catch (e) { /* no storage: the note shows, as for a person in a private window */ }
})();"""


def quiet(ctx):
    """A test browser's context with the What's new note read as seen in it (D1348); ctx returned."""
    if hasattr(ctx, "add_init_script"):                 # a stand-in without it (the unit tests) is left as it is
        with contextlib.suppress(Exception):  # noqa: BLE001 - not added: the note shows, the page is still tested
            ctx.add_init_script(NOTE_SEEN)
    return ctx


NOTE_CHECK = "page: the What's new note after an update"     # its result's name; a repeat asks for it by this (D1351)


def whats_new_note(page, base: str, ticket: str, record: Record, wait_ms: int = 15000) -> str:
    """The What's new note in a browser of its own that has seen nothing (D1348): after an update in the last 14 days it
    opens, Got it closes it, and it does not open again in that browser; with no update that recently it is not shown
    (skipped, saying so)."""
    t0 = time.time()
    name = NOTE_CHECK
    try:
        page.goto(f"{base}/?eaxselftest={ticket}&eaxrole=super-admin#/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("text=EA Explorer", timeout=60000)
        note = page.locator("text=/What's new in /").first
        try:
            note.wait_for(state="visible", timeout=wait_ms)
        except Exception:  # noqa: BLE001 - no note: no update in the last 14 days
            record(name, "skipped", "not shown: no update here in the last 14 days", int((time.time() - t0) * 1000))
            return "skipped"
        title = (note.inner_text() or "").strip()[:80]
        page.locator("button:has-text('Got it') >> visible=true").first.click(timeout=30000)
        note.wait_for(state="hidden", timeout=15000)
        page.reload(wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("text=EA Explorer", timeout=60000)
        page.wait_for_timeout(3000)
        if page.locator("text=/What's new in /").count():
            record(name, "failed", f"{title}: Got it closed it, but it opened again in the same browser",
                   int((time.time() - t0) * 1000))
            return "failed"
        record(name, "passed", f"{title}: opened once, Got it closed it, not opened again in that browser",
               int((time.time() - t0) * 1000))
        return "passed"
    except Exception as exc:  # noqa: BLE001 - recorded as the check's failure
        record(name, "failed", str(exc).splitlines()[0][:200], int((time.time() - t0) * 1000))
        return "failed"


def break_glass_page(page, base: str, record: Record) -> str:
    """The break-glass sign-in page in a browser of its own, signed in to nothing (R3.13): it opens and says what it is
    (the form, or that break-glass is not set up here). Nothing is typed into it."""
    t0 = time.time()
    try:
        page.goto(f"{base}/#/break-glass", wait_until="domcontentloaded", timeout=60000)
        page.locator("text=Break-glass sign-in >> visible=true").first.wait_for(state="visible", timeout=30000)
        record("page: #/break-glass", "passed", "opens on its own, signed in to nothing (a browser of its own)",
               int((time.time() - t0) * 1000))
        return "passed"
    except Exception as exc:  # noqa: BLE001 - recorded as the check's failure
        record("page: #/break-glass", "failed", str(exc).splitlines()[0][:200], int((time.time() - t0) * 1000))
        return "failed"


def csp_blocked(kind: str, text: str) -> bool:
    """A console error saying the Content-Security-Policy blocked something (R3.12): the page is broken by it."""
    t = (text or "").lower()
    return kind == "error" and ("content security policy" in t or "content-security-policy" in t)


UNAVAILABLE = re.compile(r": 50[234]$")


def unavailable(errors: list[str]) -> bool:
    """The page failed because the API's front door said it was unavailable (502, 503, 504), and for nothing else."""
    calls = [e for e in errors if not e.startswith(("script error", "blocked by"))]
    return bool(calls) and all(UNAVAILABLE.search(e) for e in calls) and len(calls) == len(errors)


def wait_for_api(page, limit: int = 300) -> int:
    """Up to `limit` seconds until the API answers its heartbeat again; the seconds waited."""
    t0 = time.time()
    while time.time() - t0 < limit:
        try:
            status = page.evaluate("() => fetch('/api/health', {cache: 'no-store'}).then((r) => r.status, () => 0)")
        except Exception:  # noqa: BLE001 - the page itself may be changing: try again
            status = 0
        if status == 200:
            break
        page.wait_for_timeout(5000)
    return int(time.time() - t0)


def sweep(page, open_route: Callable[[str], None], ids: dict[str, str], record: Record, max_pages: int = MAX_PAGES,
          role: str = "super-admin", routes: list[str] | None = None, screens=None,
          visited: list[str] | None = None, renew=None, every: int = 0) -> dict[str, int]:
    """Opens every page reachable from the seeds through tab links, in scope; records one result per page
    ("page: <route>"). open_route(route) loads a route (the self-test's sign-in in the URL). Returns the counts.
    routes: these pages only, no links followed (a repeat of the failed pages, R2.36). screens: a
    screen_coverage.Collector given each page's controls (R14.5.1, D924). visited: given a list, the pages that opened
    are added to it (the pop-up sweep opens each one's pop-ups after, D1010). renew: gives a new (page, open_route) in a
    Chromium started afresh, asked for every `every` pages (D1231; owner, 18 Dec 2026, 18:37: "why cant we restart chrome
    every 20-30 windows in sweep?")."""
    errors: list[str] = []
    mine: set[int] = set()            # the requests this page made: a late answer to the page before is not this one's (R12.2)

    def watch(p) -> None:
        p.on("request", lambda q: mine.add(id(q)))
        p.on("pageerror", lambda e: errors.append(f"script error: {str(e)[:200]}"))
        p.on("console", lambda m: errors.append(f"blocked by the Content-Security-Policy: {m.text[:200]}")   # R3.12, D672
             if csp_blocked(m.type, m.text) else None)
        p.on("response", lambda r: errors.append(f"{r.request.method} {r.url.split('?')[0]}: {r.status}")
             if "/api/" in r.url and r.status >= 500 and id(r.request) in mine else None)
    watch(page)
    opened = 0
    only = routes is not None
    queue = [norm(s) for s in (routes if only else seeds(ids))]
    seen: set[str] = set(queue)
    counts = {"pages": 0, "passed": 0, "failed": 0, "warning": 0}
    for route, why in ({} if only else SKIP_ROUTES).items():
        if route not in TESTED_ALONE:
            record(f"page: {route}", "skipped", why, 0)
    loaded = 0
    again: dict[str, int] = {}                       # a page opened again once the API was back: how long it waited
    while queue and counts["pages"] < max_pages:
        route = queue.pop(0)
        t0 = time.time()
        errors.clear()
        mine.clear()
        try:
            if renew is not None and opened and ((every and opened % every == 0) or browser_memory.high()):
                # Chromium afresh every `every` pages (D1231), or sooner when the runner holds too much (D1278)
                page, open_route = renew()
                watch(page)
                loaded = 0
            opened += 1
            if loaded % 25 == 0:                                   # a fresh load now and then: nothing carries over
                # R4.16: a page whose app died (a script error) and then failed took the next eleven with it: opening
                # the same address with another #route is a move inside the page, never a load. A blank page first
                # makes it a real load.
                page.goto("about:blank")
                open_route(route)
            else:
                page.evaluate("r => { window.location.hash = r.slice(1); }", route)
            loaded += 1
            page.wait_for_selector("text=EA Explorer", timeout=60000)
            page.wait_for_timeout(1200)
            with contextlib.suppress(Exception):  # noqa: BLE001 - a page that keeps asking (a live status) is fine
                page.wait_for_load_state("networkidle", timeout=8000)
            found = page.evaluate(PAGE_JS)
            for _ in range(20):                            # a heading that comes with the page's data: up to 10 s more
                if found.get("head") or found.get("notFound"):
                    break
                page.wait_for_timeout(500)
                found = page.evaluate(PAGE_JS)
            page.keyboard.press("F1")
            page.wait_for_timeout(300)
            help_state = page.evaluate(HELP_JS)
            page.keyboard.press("Escape")
            outcome, detail = judge(found, list(errors), help_state)
            if screens is not None:                        # the page's controls, for the screens' coverage (R14.5.1)
                screens.page(route, _controls(page), outcome != "failed")
            for link in ([] if only else found["links"]):
                n = norm(link)
                if n not in seen and in_scope(n, ids):
                    seen.add(n)
                    queue.append(n)
        except Exception as exc:  # noqa: BLE001 - a page that breaks the browser is a failed page
            outcome, detail = "failed", str(exc).splitlines()[0][:300]
        if outcome == "failed" and route not in again and unavailable(errors):
            # every failure the API's front door answering 502, 503 or 504 (the maintenance page, the API restarting):
            # wait until it answers again and open the page once more, rather than fail page after page (D1015; run 6)
            again[route] = wait_for_api(page)
            queue.insert(0, route)
            loaded = 0
            continue
        if route in again:
            detail = f"{detail}; opened again after {again[route]} s with the API unavailable"
        counts["pages"] += 1
        counts[outcome] = counts.get(outcome, 0) + 1
        if visited is not None and outcome != "failed":
            visited.append(route)
        shot = None
        if outcome == "failed":
            try:
                shot = page.screenshot(full_page=False)
            except Exception:  # noqa: BLE001
                shot = None
        if outcome == "failed" or any(e.startswith("script error") for e in errors):
            loaded = 0                                             # the next page loads fresh (R4.16)
        record(f"page: {route}", outcome, f"{detail} (as {role})", int((time.time() - t0) * 1000), screenshot=shot)
    if queue:
        record("page sweep", "warning", f"stopped at {max_pages} pages; {len(queue)} more not opened", 0)
    return counts
