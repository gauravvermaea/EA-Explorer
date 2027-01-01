"""The self-test's pop-up sweep (D1010; owner, 29 Nov 2026, 21:10: "lets do seperate screen journey for each popup";
21:11: "Please be as comprhensive as you can"): every pop-up of every screen the page sweep opened, opened in a real
browser and checked on its own, one result line each ("pop-up: <title> (<route>, <button>)").

Nothing can be saved: while the sweep runs, every write the browser sends to the API (anything but a read, the same
rule as auth.js isReadCall) is answered by the test itself with a refusal (422) naming the pop-up's first field. So
pressing a pop-up's main button with nothing filled in is safe, and it shows how the pop-up handles a refusal.

Each pop-up is checked:
  * it opens as a dialog with a title, and no script error;
  * every field in it has words a person (and the red pointer) can name it by: a label, an aria-label or a placeholder;
  * its main button (primary or danger): greyed, it says why under it in words (.ed-why), not a vague "not available";
    pressable with nothing filled in, pressing it either says what is missing on top (.ed-problem, from the form's own
    check or the refusal the test sends back) with a red pointer on the field named (.ed-pointer), or moves to the next
    step of a wizard, or closes (a pop-up that only reads or downloads);
  * the ? opens help for the pop-up;
  * Escape closes it, unsaved.

Which pop-ups exist: popups.json, every <Modal> of the screens (services/web/src) with its title as a pattern; kept in
step with the code by test_d1010_every_popup.py, so a pop-up added later is on the list the day it is added. The
sweep's last line says how many of them it opened, and lists the ones it did not (with why, when popups.json gives
one: a pop-up shown only inside draw.io or in the middle of another pop-up is opened by its journey instead)."""

from __future__ import annotations

import contextlib
import json
import re
import time
from collections.abc import Callable
from pathlib import Path

from . import browser_memory

Record = Callable[..., None]

MAX_POPUPS = 700
PER_PAGE = 40

# auth.js READ_POSTS: the POSTs that only read (kept the same by a test)
READ_POSTS = re.compile(r"/(search|query|explain|export|compare|compare/(download|detail|fields)|compare-profiles|"
                        r"duplicates/compare|entities/check|drawn-views/check|canvases/[^/]+/compare/[^/]+)$")

# a button that opens a pop-up: the app's own convention (text ending in an ellipsis, or starting with a plus), or one
# of the words the screens' pop-ups are opened by (popups.json "openers", from the code)
_ELLIPSIS = re.compile(r"(…|\.\.\.)\s*$")
_PLUS = re.compile(r"^\s*[+＋]\s*\S")
OPENER_WORDS = {
    "rename", "delete", "edit", "change", "replace", "versions", "history", "tag", "restore", "revoke", "decline",
    "comment", "icon", "log", "subscribe", "settings", "export", "the stencil", "heat map", "upload", "upload files",
    "add a link", "add documents", "insert a link", "task statuses", "repository tags", "add a document",
    "add a document class", "check in", "accept", "won't need", "what counts", "lock or unlock", "freeze", "unfreeze",
    "hand over", "propagate", "split", "extend", "merge", "promote", "move", "download", "apply", "resolve", "correct",
    "new gap analysis", "+ work package", "roll back", "repository and channels", "what's new", "library settings",
    "new service account", "make a pairing key", "pair with a site", "back up now", "first-run setup",
    "give a person access", "take a person's access away", "select existing models", "add a principle from the library",
    "set up the authenticator again", "new metamodel draft", "a new event", "new kind",
}
# never pressed: they leave the page or the session, or are the help and the menu
NEVER = re.compile(r"^(sign out|log ?out|help|\?|✕|close|menu|☰)$|break-glass", re.I)
# words of a step forward in a wizard: pressing them moves on rather than saves
STEP = re.compile(r"^(next|continue|go on|start|begin|choose|→)", re.I)
# a reason that says nothing (the same words the screens' test refuses, test_d1008)
VAGUE = re.compile(r"^(not available|disabled|unavailable|cannot|can't|not allowed|n/a|-)\.?$", re.I)

STOPPED = "Self-test: this save was stopped on purpose, so nothing changes."
POINT = "Self-test: the red pointer belongs here."


def is_read(method: str, path: str) -> bool:
    """A request that only reads (auth.js isReadCall): let through; anything else is answered by the test."""
    m = (method or "GET").upper()
    p = path.split("?")[0]
    return m in ("GET", "HEAD", "OPTIONS") or (m == "POST" and bool(READ_POSTS.search(p)))


def answer_for(method: str, url: str, field: dict) -> dict | None:
    """What the test answers a request of the pop-up sweep: None (a read: it goes to the API), else the refusal it sends
    back instead, {status, path, body}: a 422 in the API's own shape (message on top, the pop-up's first field named),
    so nothing is ever saved."""
    path = "/" + url.split("//", 1)[-1].split("/", 1)[-1] if "//" in url else url
    if is_read(method, path):
        return None
    fields = [{"field": field.get("field") or "self_test", "label": field["label"], "problem": POINT}] \
        if field.get("label") else []
    return {"status": 422, "path": path.split("?")[0],
            "body": {"code": 422, "status": "Unprocessable Entity", "message": STOPPED, "fields": fields, "errors": {}}}


def is_opener(text: str, extra: set[str] | None = None) -> bool:
    """A button that opens a pop-up, by its words."""
    t = re.sub(r"\s+", " ", (text or "").strip())
    if not t or len(t) > 70 or NEVER.search(t):
        return False
    low = re.sub(r"^[^\w+＋]+", "", t.lower()).strip()
    words = OPENER_WORDS | {w.lower() for w in (extra or set())}
    return bool(_ELLIPSIS.search(t) or _PLUS.match(t) or low in words or low.rstrip("…. ") in words)


def same_kind(text: str) -> str:
    """One opener per kind on a page: "Delete Model A" and "Delete Model B" are the same pop-up."""
    t = re.sub(r"\s+", " ", (text or "").strip().lower())
    t = re.sub(r"\d+", "#", t)
    return t.split(" ")[0] if t.split(" ")[0] in ("delete", "rename", "edit", "change", "replace", "restore", "revoke",
                                                 "versions", "history", "tag", "accept", "decline") else t


def title_pattern(title: str) -> re.Pattern:
    """A pop-up's title in the code (a template with ${…} parts, or a choice a ? b) as a pattern of what shows."""
    t = title.strip().strip("`\"'")
    t = re.sub(r"\$\{[^}]*\}", "\0", t)
    open_end = "${" in t                                   # a part with a template inside it: the words up to it only
    t = t.split("${")[0]
    rx = ".*".join(re.escape(p) for p in t.split("\0"))
    return re.compile(f"^{rx}{'.*' if open_end else ''}$" if rx.strip() else "^$", re.S)


def inventory(path: Path | None = None) -> list[dict]:
    """popups.json: [{file, title, alts: [titles], reach}] (reach: "" the sweep, else why it is opened elsewhere)."""
    p = path or Path(__file__).with_name("popups.json")
    try:
        return json.loads(p.read_text(encoding="utf-8"))["popups"]
    except (OSError, ValueError, KeyError):
        return []


def matches(item: dict, shown: str) -> bool:
    """A pop-up of the inventory is the one shown (by any of its titles)."""
    for t in [item.get("title", "")] + list(item.get("alts", [])):
        if t and title_pattern(t).match(shown.strip()):
            return True
    return False


def judge(seen: dict) -> tuple[str, str]:
    """The outcome of one pop-up from what the browser saw (also the unit tests'). seen: {opened, title, errors,
    unnamed: [fields with no words], primary: {text, disabled, why} | None, pressed: {wrote, problem, pointer, closed,
    stepped, named} | None, help, closed}."""
    if not seen.get("opened"):
        return "failed", "the button opened no pop-up" if not seen.get("why") else seen["why"]
    bad, warn, good = [], [], []
    if seen.get("errors"):
        bad.append("; ".join(seen["errors"][:3]))
    if not (seen.get("title") or "").strip():
        bad.append("no title")
    if seen.get("unnamed"):
        warn.append(f"{len(seen['unnamed'])} field(s) with no words to point at: {', '.join(seen['unnamed'][:3])}")
    pr = seen.get("primary")
    if pr:
        if pr.get("disabled"):
            why = (pr.get("why") or "").strip()
            if not why:
                bad.append(f"'{pr.get('text')}' is greyed and nothing says why")
            elif VAGUE.match(why):
                bad.append(f"'{pr.get('text')}' is greyed with a vague reason: {why}")
            else:
                good.append(f"greyed '{pr.get('text')}' says why: {why[:80]}")
        else:
            ps = seen.get("pressed") or {}
            if ps.get("problem"):
                if ps.get("named") and not ps.get("pointer"):
                    warn.append("the refusal shows on top but no red pointer on the field it names")
                else:
                    good.append("pressed empty: what is wrong shows on top" + (" with a red pointer" if ps.get("pointer") else ""))
            elif ps.get("stepped"):
                good.append("pressed: goes to the next step")
            elif ps.get("closed") and not ps.get("wrote"):
                good.append("pressed: closes (it reads or downloads)")
            elif ps.get("wrote"):
                bad.append(f"'{pr.get('text')}' was refused (the test's 422) and nothing showed on top")
            else:
                warn.append(f"'{pr.get('text')}' pressed with nothing filled in: nothing said")
    else:
        good.append("no main button (it only shows)")
    if seen.get("viewer_wrote"):
        warn.append("a role that may only read was offered a save: " + ", ".join(seen["viewer_wrote"][:2]))
    if seen.get("help") == "empty":
        warn.append("? opens no help for this pop-up")
    if not seen.get("closed"):
        bad.append("Escape and ✕ did not close it")
    if bad:
        return "failed", "; ".join(bad + warn)
    if warn:
        return "warning", "; ".join(warn + good)
    return "passed", "; ".join(good + ["closes unsaved"])


# the browser side: the visible openers in the page's own content (not in a pop-up)
OPENERS_JS = """() => {
  const main = document.querySelector('main') || document.body;
  const vis = (e) => e.offsetParent !== null && !e.closest('[role=dialog]') && !e.closest('.help-panel');
  return [...main.querySelectorAll('button, a[role=button], [aria-haspopup=dialog]')].filter(vis)
    .filter((b) => !b.disabled).map((b, i) => ({ i, text: (b.innerText || '').trim(),
      label: (b.getAttribute('aria-label') || b.getAttribute('title') || '').trim(),
      pop: b.getAttribute('aria-haspopup') === 'dialog' }));
}"""
CLICK_JS = """(n) => {
  const main = document.querySelector('main') || document.body;
  const vis = (e) => e.offsetParent !== null && !e.closest('[role=dialog]') && !e.closest('.help-panel');
  const b = [...main.querySelectorAll('button, a[role=button], [aria-haspopup=dialog]')].filter(vis).filter((x) => !x.disabled)[n];
  if (!b) return false; b.click(); return true;
}"""
# the open pop-up (the last dialog drawn): its title, its fields with no words, its main button
DIALOG_JS = """() => {
  const ds = [...document.querySelectorAll('[role=dialog]')].filter((d) => d.offsetParent !== null || d.getClientRects().length);
  const d = ds[ds.length - 1];
  if (!d) return null;
  const h = d.querySelector('h1, h2, h3');
  const title = (d.getAttribute('aria-label') || (h && h.innerText) || '').trim();
  const named = (c) => {
    if (c.getAttribute('aria-label') || c.getAttribute('placeholder') || c.getAttribute('title')) return true;
    if (c.id && d.querySelector(`label[for="${CSS.escape(c.id)}"]`)) return true;
    const l = c.closest('label'); if (l && (l.innerText || '').trim().length > 1) return true;
    return ['checkbox', 'radio', 'hidden', 'file', 'color', 'range'].includes((c.type || '').toLowerCase());
  };
  const label = (c) => { const l = c.closest('label');
    const s = l && [...l.childNodes].filter((n) => n.nodeType === 3 || n.nodeName === 'SPAN').map((n) => n.textContent).join(' ').trim();
    return (s || c.getAttribute('aria-label') || '').replace(/\\s*ⓘ.*/, '').trim(); };
  const ctls = [...d.querySelectorAll('input, select, textarea')].filter((c) => c.offsetParent !== null);
  const unnamed = ctls.filter((c) => !named(c)).map((c) => `${c.tagName.toLowerCase()}${c.name ? ' ' + c.name : ''}`);
  const first = ctls.find((c) => !['checkbox', 'radio', 'hidden', 'file'].includes((c.type || '').toLowerCase()) && label(c));
  const acts = d.querySelector('.ed-actions') || d;
  const btns = [...acts.querySelectorAll('button.primary, button.danger')].filter((b) => b.offsetParent !== null);
  const b = btns[btns.length - 1];
  const why = d.querySelector('.ed-why');
  return { title, unnamed, first: first ? label(first) : '', firstName: first ? (first.name || '') : '',
    primary: b ? { text: (b.innerText || '').trim(), disabled: !!b.disabled,
      why: (why && why.offsetParent !== null ? why.innerText : '') || (b.disabled ? b.getAttribute('title') || '' : '') } : null,
    problem: !![...d.querySelectorAll('.ed-problem')].find((p) => p.offsetParent !== null)
      || !!document.querySelector('main .page-problem'),
    pointer: !!d.querySelector('.ed-field.bad .ed-pointer, .bad-field .ed-pointer'),
    count: ds.length };
}"""
HELP_JS = """() => { const p = document.querySelector('.help-panel'); if (!p) return 'closed';
  return /No help for this (screen|pop-up) yet/i.test(p.innerText) ? 'empty' : 'ok'; }"""


def _dialog(page) -> dict | None:
    try:
        return page.evaluate(DIALOG_JS)
    except Exception:  # noqa: BLE001 - a page that cannot be read shows no pop-up
        return None


def _close(page, before: int) -> bool:
    """Escape, then the ✕, until no more pop-ups are open than before."""
    for how in ("Escape", "x", "Escape"):
        with contextlib.suppress(Exception):  # noqa: BLE001
            if how == "x":
                page.locator("[role=dialog] [aria-label=Close] >> visible=true").last.click(timeout=2000)
            else:
                page.keyboard.press("Escape")
        page.wait_for_timeout(300)
        d = _dialog(page)
        if not d or d.get("count", 0) <= before:
            return True
    return False


def one(page, n: int, text: str, state: dict, done: set | None = None) -> dict:
    """Opens the n-th opener of the page and checks the pop-up it opens; returns what was seen (judge's input)."""
    state["errors"].clear()
    state["wrote"].clear()
    page.evaluate(CLICK_JS, n)
    d = None
    for _ in range(12):
        page.wait_for_timeout(250)
        d = _dialog(page)
        if d:
            break
    if not d:
        return {"opened": False}
    if done is not None:                                 # the same pop-up from the same button on another page: once a run
        if (d["title"], text) in done:
            _close(page, max(0, d.get("count", 1) - 1))
            return {"opened": True, "duplicate": True}
        done.add((d["title"], text))
    seen = {"opened": True, "title": d["title"], "unnamed": d["unnamed"], "primary": d["primary"], "errors": []}
    state["field"] = {"label": d.get("first", ""), "field": d.get("firstName", "")}
    try:                                                    # the ? of the pop-up: its help
        page.locator("[role=dialog] .help-q >> visible=true").last.click(timeout=1500)
        page.wait_for_timeout(300)
        seen["help"] = page.evaluate(HELP_JS)
        page.evaluate("() => { const c = document.querySelector('.help-panel [aria-label=Close], .help-panel .close');"
                      " if (c) c.click(); }")
    except Exception:  # noqa: BLE001 - a pop-up with no ? (an older one): not counted against it
        seen["help"] = "none"
    pr = d.get("primary")
    state["wrote"].clear()                               # what the pop-up sent as it opened is not its main button's
    if pr and not pr.get("disabled"):
        with contextlib.suppress(Exception):  # noqa: BLE001
            page.locator("[role=dialog] .ed-actions button.primary, [role=dialog] .ed-actions button.danger, "
                         "[role=dialog] button.primary, [role=dialog] button.danger").filter(
                has_text=pr["text"][:40]).last.click(timeout=3000)
        page.wait_for_timeout(900)
        after = _dialog(page)
        seen["pressed"] = {"wrote": bool(state["wrote"]), "named": bool(state["field"]["label"]) and bool(state["wrote"]),
                           "problem": bool(after and after.get("problem")) or bool(_page_problem(page)),
                           "pointer": bool(after and after.get("pointer")),
                           "closed": after is None or after.get("title") != d["title"] and after.get("count", 0) < d["count"],
                           "stepped": bool(after and after.get("title") == d["title"] and STEP.match(pr["text"] or "")
                                           and not after.get("problem"))}
    seen["closed"] = _close(page, max(0, d.get("count", 1) - 1))
    seen["errors"] = list(state["errors"])
    return seen


def _page_problem(page) -> bool:
    try:
        return bool(page.evaluate("() => !![...document.querySelectorAll('.page-problem')].find((p) => p.offsetParent !== null)"))
    except Exception:  # noqa: BLE001
        return False


def key(b: dict) -> str:
    """What a button is known by: its words, or for a button of only an icon its aria-label or title."""
    t = (b.get("text") or "").strip()
    return t if len(re.sub(r"[^\w]", "", t)) >= 2 else (b.get("label") or t)


def wanted(b: dict, extra: set[str] | None = None) -> bool:
    """A button the sweep presses: one marked as opening a dialog, one whose words (or, for an icon, whose aria-label
    or title) are an opener's, or any other icon-only button with a name (it is pressed and kept only if a pop-up
    opens: nothing it sends is saved)."""
    if b.get("pop"):
        return True
    k = key(b)
    if is_opener(k, extra):
        return True
    icon = len(re.sub(r"[^\w]", "", b.get("text") or "")) < 2
    return icon and bool(b.get("label")) and not NEVER.search(b["label"]) and not NEVER.search(b.get("text") or "") \
        and not re.search(r"help|close|menu|copy|sort|expand|collapse|previous|next page|zoom|fit", b["label"], re.I)


def _shut(p) -> None:
    with contextlib.suppress(Exception):  # noqa: BLE001
        p.close()


# a pop-up another line already tests (D1387): its own line in this sweep (a wizard's or a card's own title) or a journey
# that opens it. It is not a test of its own: a second line for it was counted as skipped (the self-test of 1 Jan 2027:
# 30 of the 37 skipped screen checks). The last line still counts it, as opened by its journey.
ELSEWHERE = re.compile(r"its own line in the sweep|journey opens it|the merge journey|the trade-off journey|journeys open each")


def each_popup(items: list[dict], shown: list[str]) -> list[tuple[str, str, str, int]]:
    """A line for every pop-up of the code (R: a journey for each pop-up): opened here (passed, its own line above
    says how it did), opened elsewhere (skipped, with where: only what no automated line opens, such as Lite's or what is
    opened by hand), or not reached (warning: what it needs to show). One another line tests has no line here (D1387)."""
    out = []
    for it in items:
        if not (it["title"] and any(matches(it, s) for s in shown)) and ELSEWHERE.search(it.get("reach") or ""):
            continue
        name = f"pop-up in the code: {it['file']}: {it['title'] or '(its title is set by what opens it)'}"
        if it["title"] and any(matches(it, s) for s in shown):
            out.append((name, "passed", "opened by the pop-up sweep (its own line says how it did)", 0))
        elif it.get("reach"):
            out.append((name, "skipped", it["reach"], 0))
        else:
            out.append((name, "warning", "not reached: no button on the pages opened shows it, or it needs a row the "
                                         "run's test data does not have (a pending delivery, a draft to review, a "
                                         "conflict); give it a journey", 0))
    return out


# a page is open when EA Explorer's header shows, or, for a drawn view, its own full-screen page (D411: no header or menus;
# D1388: the sweep waited for the header there, so the drawn view's pop-ups were skipped as "the page did not open")
OPENED_JS = ("() => { const d = document.querySelector('.drawn-full');"
             " if (d) return !d.innerText.includes('Opening the drawn view');"          # its model read, its page drawn
             " return !!document.body && document.body.innerText.includes('EA Explorer'); }")


def opened_page(page, timeout: int = 60000) -> None:
    """Waits until the page opened shows EA Explorer's header or a drawn view's own page (D1388)."""
    page.wait_for_function(OPENED_JS, timeout=timeout)


# pages the page sweep does not open (they name an id other than the run's model and project) whose pop-ups are
# checked all the same: the run's drawn view (its toolbar: Export, Rename, Versions, The stencil, Heat map, …)
EXTRA_ROUTES = ["#/metamodel/{m}/drawn-views/{view}"]


def routes_for(opened: list[str], ids: dict[str, str]) -> list[str]:
    """The pages whose pop-ups are opened: every page the sweep opened, then EXTRA_ROUTES filled with the run's ids."""
    out = list(dict.fromkeys(opened))
    for r in EXTRA_ROUTES:
        names = re.findall(r"\{(\w+)\}", r)
        key = {"m": "model", "p": "project", "view": "view"}
        if all(ids.get(key.get(n, n)) for n in names):
            filled = r
            for n in names:
                filled = filled.replace("{" + n + "}", ids[key.get(n, n)])
            if filled not in out:
                out.append(filled)
    return out


def repeat_routes(names: set[str]) -> list[str]:
    """The pages of the pop-ups to run again (R2.36): "pop-up: <title> (<route>, '<button>')" gives its route."""
    out = []
    for n in names:
        at = n.rfind(" (#/") if n.startswith("pop-up: ") else -1   # the last "(#/": a title may have brackets of its own
        comma = n.find(", '", at)
        if at >= 0 and comma > at and n[at + 2:comma] not in out:
            out.append(n[at + 2:comma])
    return out


def sweep(page, open_route: Callable[[str], None], routes: list[str], record: Record, role: str = "super-admin",
          max_popups: int = MAX_POPUPS, coverage: bool = True, read_only: bool = False, renew=None,
          every: int = 0) -> dict[str, int]:
    """Every pop-up of these pages, one result each ("pop-up: …"), then (coverage) a line for every pop-up of the code
    and the count. read_only: the role may only read (report-viewer): a pop-up whose main button sends a save to it is
    a warning (the screens offered what the API will refuse). renew: a new (page, open_route) in a Chromium started
    afresh, asked for every `every` pages (D1231). Returns the counts."""
    state: dict = {"errors": [], "wrote": [], "field": {}, "asked": []}

    def answer(route) -> None:
        q = route.request
        got = answer_for(q.method, q.url, state.get("field") or {})
        if got is None:
            route.continue_()
            return
        state["wrote"].append(f"{q.method} {got['path']}")
        route.fulfill(status=got["status"], content_type="application/json", body=json.dumps(got["body"]))

    def watch(p) -> None:
        p.on("pageerror", lambda e: state["errors"].append(f"script error: {str(e)[:200]}"))
        # the browser's own confirm box: accepted by the context (ui_journeys), noted here; a new tab a button opens: closed
        p.on("dialog", lambda d: state["asked"].append(getattr(d, "message", "")))
        ctx = getattr(p, "context", None)
        if ctx is not None and hasattr(ctx, "on"):
            ctx.on("page", lambda q: _shut(q))
        p.route("**/api/**", answer)
    watch(page)
    opened = 0
    counts = {"popups": 0, "popups_passed": 0, "popups_failed": 0, "popups_warning": 0}
    shown: list[str] = []
    once: set = set()                                    # (title, button) already checked this run
    extra = {o for it in inventory() for o in it.get("openers", [])}
    for route in routes:
        if counts["popups"] >= max_popups:
            record("pop-up sweep", "warning", f"stopped at {max_popups} pop-ups", 0)
            break
        try:
            if renew is not None and opened and ((every and opened % every == 0) or browser_memory.high()):
                # Chromium afresh every `every` pages (D1231), or sooner when the runner holds too much (D1278)
                page, open_route = renew()
                watch(page)
            opened += 1
            page.goto("about:blank")
            open_route(route)
            opened_page(page)
            page.wait_for_timeout(1200)
            with contextlib.suppress(Exception):  # noqa: BLE001
                page.wait_for_load_state("networkidle", timeout=6000)
            buttons = page.evaluate(OPENERS_JS)
        except Exception as exc:  # noqa: BLE001 - the page sweep has already said what is wrong with the page
            record(f"pop-ups of {route}", "skipped", f"the page did not open: {str(exc).splitlines()[0][:150]}", 0)
            continue
        kinds: set[str] = set()
        todo = []
        for b in buttons:
            if wanted(b, extra) and same_kind(key(b)) not in kinds:
                kinds.add(same_kind(key(b)))
                todo.append(b)
        for b in todo[:PER_PAGE]:
            t0 = time.time()
            hash0 = page.evaluate("() => location.hash")
            try:
                # the buttons are counted afresh: a pop-up closed may have redrawn the page
                now = page.evaluate(OPENERS_JS)
                n = next((x["i"] for x in now if key(x) == key(b)), None)
                if n is None:
                    continue
                seen = one(page, n, key(b), state, once)
                if seen.get("duplicate"):
                    continue
                if read_only and state["wrote"]:
                    seen["viewer_wrote"] = list(state["wrote"])
            except Exception as exc:  # noqa: BLE001 - a pop-up that breaks the browser is a failed one
                seen = {"opened": False, "why": str(exc).splitlines()[0][:200]}
            if not seen.get("opened") and not seen.get("why"):
                continue                                    # the words looked like an opener but it was not one
            outcome, detail = judge(seen)
            counts["popups"] += 1
            counts[f"popups_{outcome}"] = counts.get(f"popups_{outcome}", 0) + 1
            shown.append(seen.get("title") or "")
            shot = None
            if outcome == "failed":
                try:
                    shot = page.screenshot(full_page=False)
                except Exception:  # noqa: BLE001
                    shot = None
            who = "" if role == "super-admin" else f" as {role}"
            record(f"pop-up: {seen.get('title') or key(b)} ({route}, '{key(b)[:40]}'){who}", outcome,
                   f"{detail} (as {role})", int((time.time() - t0) * 1000), screenshot=shot)
            if page.evaluate("() => location.hash") != hash0 or state["wrote"] or seen.get("errors"):
                page.goto("about:blank")                    # nothing carries over to the next pop-up
                open_route(route)
                opened_page(page)
                page.wait_for_timeout(800)
    with contextlib.suppress(Exception):  # noqa: BLE001
        page.unroute("**/api/**")
    if coverage:
        items = inventory()
        for line in each_popup(items, shown):
            record(*line)
        record(*coverage_line(items, shown))
    return counts


def coverage_line(items: list[dict], shown: list[str]) -> tuple[str, str, str, int]:
    """The last line: how many of the screens' pop-ups the sweep opened; the others named (with why, when known)."""
    if not items:
        return "pop-ups opened", "warning", "popups.json is missing: the pop-ups opened cannot be counted", 0
    hit = [it for it in items if any(matches(it, s) for s in shown)]
    elsewhere = [it for it in items if it not in hit and it.get("reach")]
    missed = [it for it in items if it not in hit and not it.get("reach")]
    detail = (f"{len(hit)} of {len(items)} pop-ups opened here; {len(elsewhere)} opened by their journeys or inside "
              f"another pop-up")
    if missed:
        detail += f"; {len(missed)} not reached: " + "; ".join(f"{m['file']}: {m['title'][:50]}" for m in missed[:40])
    return "pop-ups opened", "passed" if not missed else "warning", detail, 0


# the pop-ups of the screens' code (services/web/src): every <Modal …> with its title (used by the test that keeps
# popups.json in step, and to make it)
_LIT = re.compile(r'"((?:[^"\\]|\\.)*)"|`((?:[^`\\]|\\.)*)`')


def _attr(tag: str, name: str) -> str:
    """The value of a JSX attribute (a "string" or a balanced {expression}), "" when it has none."""
    m = re.search(rf"\b{name}=", tag)
    if not m:
        return ""
    i = m.end()
    if i < len(tag) and tag[i] == '"':
        j = tag.find('"', i + 1)
        return tag[i:j + 1]
    if i < len(tag) and tag[i] == "{":
        depth, k = 0, i
        while k < len(tag):
            depth += {"{": 1, "}": -1}.get(tag[k], 0)
            if depth == 0:
                return tag[i + 1:k]
            k += 1
    return ""


def titles_of(expr: str) -> list[str]:
    """The titles a title expression can show: its string literals, the ones that are whole titles (not a word glued on)."""
    out = []
    expr = re.sub(r"[!=]==?\s*(\"[^\"]*\"|'[^']*')", "", expr)          # a comparison's word is not a title
    for a, b in _LIT.findall(expr):
        s = (a or b).strip()
        if len(re.sub(r"\$\{[^}]*\}", "", s).strip()) >= 3 and re.match(r"[\w$'\"(]", s):
            out.append(s)
    return out


def scan_web(src: Path) -> list[dict]:
    """[{file, title, alts}] for every <Modal> of the screens, in file order."""
    out = []
    for f in sorted(src.glob("*.jsx")):
        text = f.read_text(encoding="utf-8")
        for m in re.finditer(r"<Modal\b", text):
            head = text[m.start():m.start() + 1500]
            ts = titles_of(_attr(head, "title"))
            out.append({"file": f.name, "title": ts[0] if ts else "", "alts": ts[1:]})
    return out
