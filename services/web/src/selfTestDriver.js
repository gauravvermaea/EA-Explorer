// The self-test watched in the admin's own browser (D575, D576): the page sweep and the journeys, run in a same-origin
// frame of System admin › Self-test. The same rules as the headless runner (services/api/eax/testing/ui_pages.py and
// ui_flows.py): each page renders (no script error, no API answer of 500 or more, not "no route"), shows a heading and
// opens help on F1; each journey's steps (see ui_flows.py's docstring) are done the way a person would, with "as" to go
// on as another test role, "remember" to keep part of the address for later steps ({$name}), "within" a pop-up and "row"
// in a table row. The draw.io steps and "popup" (a new tab) are for the headless runner only (that canvas is another site). test_selftest_coverage.py
// checks both sides know the same step kinds.

export const STEP_KINDS = ["open", "click", "click_re", "choose", "fill", "select", "press", "expect", "expect_not", "expect_sel",
  "upload", "download", "as", "remember", "drawio_ready", "drawio_drop", "drawio", "popup", "type", "answer"];
const ROWS = "tr, li, fieldset, .chip";
const UUID = /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/gi;
const LEAVE = /(?:^#\/(break-glass|heartbeat|sql)\b)|logout|sign-?out/i;
const CLICKABLE = "button, a, [role=tab], [role=button], [role=option], summary, label";
const TABS = '[role=tablist] a[href^="#/"], .tabs a[href^="#/"], .nav-groups a[href^="#/"], .nav-menu a[href^="#/"], '
  + 'nav.subnav a[href^="#/"], .subtabs a[href^="#/"], .seg a[href^="#/"]';
export const MAX_PAGES = 400;

const pause = (ms) => new Promise((ok) => setTimeout(ok, ms));
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// the first run of / that is followed by ? or the end, taken off, as .replace(/\/+(\?|$)/, "$1") did (D804)
function slashesBeforeQuery(r) {
  let i = 0;
  while (i < r.length) {
    if (r[i] !== "/") { i += 1; continue; }
    let j = i;
    while (j < r.length && r[j] === "/") j += 1;
    if (j === r.length || r[j] === "?") return r.slice(0, i) + r.slice(j);
    i = j;
  }
  return r;
}

// "Not found" alone on its lines (only spaces and line breaks around it), any case, as /^\s*Not found\s*$/im found it (D804)
const LINE_ENDS = "\n\r\u2028\u2029";
export function notFoundAlone(t) {
  const re = /not found/gi;
  let m;
  while ((m = re.exec(t))) {
    let a = m.index, before = false;
    for (;;) {
      if (a === 0 || LINE_ENDS.includes(t[a - 1])) { before = true; break; }
      if (!/\s/.test(t[a - 1])) break;
      a -= 1;
    }
    let b = m.index + m[0].length, after = false;
    for (;;) {
      if (b === t.length || LINE_ENDS.includes(t[b])) { after = true; break; }
      if (!/\s/.test(t[b])) break;
      b += 1;
    }
    if (before && after) return true;
  }
  return false;
}

export function norm(route) {
  const r = slashesBeforeQuery(route.trim());
  return r || "#/";
}

export function inScope(route, scope) {
  if (!route.startsWith("#/") || LEAVE.test(route)) return false;
  const own = new Set(scope.map((s) => s.toLowerCase()));
  return (route.match(UUID) || []).every((u) => own.has(u.toLowerCase()));
}

export function judge(found, errors, help) {
  const bad = [];
  if (errors.length) bad.push(errors.slice(0, 5).join("; "));
  if (found.notFound) bad.push("shows not found");
  if (!found.head) bad.push("no heading");
  if (help !== "ok") bad.push(help === "closed" ? "F1 opened no help" : "F1: no help for this screen");
  if (!bad.length) return ["passed", "renders, has a heading, F1 help"];
  return [errors.length || found.notFound ? "failed" : "warning", bad.join("; ")];
}

// ---------------------------------------------------------------- the frame
export function makeFrame(frame, ticket, onError) {
  let role = null;
  const doc = () => frame.contentDocument;
  const text = () => (doc()?.querySelector("main") || doc()?.body)?.innerText || "";
  const waitFor = async (test, ms) => {
    const end = Date.now() + ms;
    while (Date.now() < end) {
      try { if (test()) return true; } catch { /* loading */ }
      await pause(250);
    }
    return false;
  };
  const watch = () => {
    try {
      const w = frame.contentWindow;
      if (w.__eaxSelfTestWatched) return;
      w.__eaxSelfTestWatched = true;
      w.addEventListener("error", (e) => onError(`script error: ${String(e.message || e).slice(0, 200)}`));
      const f = w.fetch.bind(w);
      w.fetch = async (...a) => {
        const r = await f(...a);
        const url = String(a[0]?.url || a[0]);
        if (url.includes("/api/") && r.status >= 500) onError(`${(a[1]?.method || "GET").toUpperCase()} ${url.split("?")[0]}: ${r.status}`);
        return r;
      };
    } catch { /* not ours */ }
  };
  const open = async (route, as, fresh) => {
    if (fresh || as !== role || !frame.contentWindow?.location?.href?.includes("eaxselftest")) {
      role = as;
      await new Promise((ok) => { frame.onload = ok; frame.src = `/?eaxselftest=${encodeURIComponent(ticket)}&eaxrole=${encodeURIComponent(as)}${route}`; setTimeout(ok, 15000); });
    } else {
      frame.contentWindow.location.hash = route.slice(1);
    }
    watch();
    const ok = await waitFor(() => doc().body.innerText.includes("EA Explorer"), 60000);
    if (!ok) throw new Error(`EA Explorer did not open ${route} within 60 s`);
    await pause(1200);
  };
  return { doc, text, waitFor, open, win: () => frame.contentWindow };
}

function visible(el) {
  return !!el && !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
}

function clickable(doc, label, exact, re) {
  const pat = re ? new RegExp(re) : new RegExp(exact ? `^\\s*${esc(label)}\\s*$` : `^\\s*${esc(label)}`, "i");
  return [...doc.querySelectorAll(CLICKABLE)].find((el) => visible(el) && pat.test(el.innerText || el.getAttribute("aria-label") || ""));
}

// where a step looks: the page, the last visible pop-up ("within") or the row holding a text ("row")
function rootOf(doc, s) {
  if (s.within) return [...doc.querySelectorAll(s.within)].filter(visible).pop() || null;
  if (s.row) return [...doc.querySelectorAll(ROWS)].find((el) => visible(el) && (el.innerText || "").includes(s.row)) || null;
  return doc;
}

// {$name} filled from what a "remember" step kept
export function withVars(o, vars) {
  if (typeof o === "string") return Object.entries(vars).reduce((x, [k, v]) => x.split(`{$${k}}`).join(v), o);
  if (Array.isArray(o)) return o.map((x) => withVars(x, vars));
  if (o && typeof o === "object") return Object.fromEntries(Object.entries(o).map(([k, v]) => [k, withVars(v, vars)]));
  return o;
}

const textIn = (el) => (el?.body || el)?.innerText || "";

function field(doc, label) {
  const low = label.toLowerCase();
  for (const l of doc.querySelectorAll("label")) {
    if (!(l.innerText || "").trim().toLowerCase().startsWith(low)) continue;
    const el = l.htmlFor ? (doc.ownerDocument || doc).getElementById(l.htmlFor) : l.querySelector("input, select, textarea");
    if (visible(el)) return el;
  }
  return [...doc.querySelectorAll("input, select, textarea")].find((el) => visible(el)
    && ((el.getAttribute("aria-label") || "").toLowerCase().startsWith(low) || (el.placeholder || "").toLowerCase().startsWith(low)));
}

function setValue(el, value) {
  // the way React sees a person typing: the element's own value setter, then input and change
  const proto = Object.getPrototypeOf(el);
  Object.getOwnPropertyDescriptor(proto, "value")?.set?.call(el, value);
  el.dispatchEvent(new Event("input", { bubbles: true }));
  el.dispatchEvent(new Event("change", { bubbles: true }));
}

function press(f, key) {
  const d = f.doc();
  const target = d.activeElement || d.body;
  for (const type of ["keydown", "keyup"]) target.dispatchEvent(new f.win().KeyboardEvent(type, { key, code: key, bubbles: true }));
}

// one step; "" when done, else why not (an optional step is then skipped). state: the role pages open as, what was kept
export async function step(f, s0, role, state = {}) {
  state.vars = state.vars || {};
  const s = withVars(s0, state.vars);
  if (/\{\$[a-z_]+\}/.test(JSON.stringify(s))) return "a {$name} no earlier step remembered";
  const ms = s.timeout || 20000;
  const d = f.doc();
  const root = rootOf(d, s);
  if (!root) return `nothing shows ${s.within || s.row}`;
  if ("as" in s) {
    state.role = s.as;
  } else if ("open" in s) {
    await f.open(s.open, state.role || role);
    if (s.expect && !(await f.waitFor(() => f.doc().body.innerText.includes(s.expect), ms))) return `"${s.expect}" did not show`;
  } else if ("click" in s || "click_re" in s) {
    const el = clickable(root, s.click || "", s.exact, s.click_re) || (s.optional_alt && clickable(root, s.optional_alt));
    if (!el) return `no button or link "${s.click || s.click_re}"`;
    if (el.disabled || el.getAttribute("aria-disabled") === "true") return `"${s.click || s.click_re}" is disabled`;
    el.click();
  } else if ("choose" in s) {
    const l = [...root.querySelectorAll("label")].find((x) => visible(x) && (x.innerText || "").includes(s.choose));
    if (!l) return `no choice "${s.choose}"`;
    l.click();
  } else if ("fill" in s) {
    const el = field(root, s.fill);
    if (!el) return `no field "${s.fill}"`;
    el.focus();
    setValue(el, s.value);
  } else if ("select" in s) {
    // "sel": a drop-down with no label to find it by, by a CSS selector (D1211)
    const el = s.sel ? [...root.querySelectorAll(s.sel)].find(visible) : field(root, s.select);
    if (!el) return `no drop-down "${s.select}"`;
    const o = s.option === "*" ? [...el.options].find((x) => x.value && !x.text.trim().startsWith("("))
      : [...el.options].find((x) => x.text.trim().toLowerCase().startsWith(s.option.toLowerCase()));
    if (!o) return `"${s.select}" has no option "${s.option}"`;
    setValue(el, o.value);
  } else if ("press" in s) {
    press(f, s.press);
  } else if ("expect" in s) {
    if (!(await f.waitFor(() => textIn(rootOf(f.doc(), s)).includes(s.expect), ms))) return `"${s.expect}" did not show`;
  } else if ("expect_not" in s) {
    await pause(500);
    if (!(await f.waitFor(() => !f.doc().body.innerText.includes(s.expect_not), s.timeout || 500))) return `"${s.expect_not}" still shows`;
  } else if ("expect_sel" in s) {
    if (!(await f.waitFor(() => f.doc().querySelector(s.expect_sel), ms))) return `nothing matches ${s.expect_sel}`;
  } else if ("answer" in s) {
    // the next window.prompt is answered with this text (D1215); the page's own prompt comes back after it
    const w = root.ownerDocument?.defaultView || window;
    const before = w.prompt;
    w.prompt = () => { w.prompt = before; return s.answer; };
  } else if ("upload" in s) {
    // a file downloaded earlier in the journey (D1212): the headless runner keeps it; this browser cannot
    if (s.kept) return "uploading a downloaded file runs headless only (a watched run cannot keep a download)";
    const el = root.querySelector(s.upload);
    if (!el) return `no file input ${s.upload}`;
    if (s.data && !s.b64) return `the test data file ${s.data} was not sent to this browser`;
    const bytes = s.b64 ? Uint8Array.from(atob(s.b64), (c) => c.charCodeAt(0)) : s.text;
    const dt = new (f.win().DataTransfer)();
    dt.items.add(new (f.win().File)([bytes], s.name || (s.data || "file").split("/").pop(), { type: "application/octet-stream" }));
    el.files = dt.files;
    el.dispatchEvent(new Event("change", { bubbles: true }));
  } else if ("download" in s) {
    // the browser saves the file itself: here, the click must not end in an error
    const el = clickable(root, s.download, s.exact);   // exact: the whole words, as a click's
    if (!el) return `no button or link "${s.download}"`;
    el.click();
    await pause(2000);
    const bad = [...f.doc().querySelectorAll(".status.bad")].find(visible);
    if (bad) return `"${s.download}": ${bad.innerText.slice(0, 200)}`;
  } else if ("remember" in s) {
    const re = new RegExp(s.url);
    if (!(await f.waitFor(() => re.test(f.win().location.href), ms))) return `the address never matched ${s.url}`;
    state.vars[s.remember] = f.win().location.href.match(re)[1];
  } else if ("type" in s) {
    // typed as a person types (D1206): into a grid's cell (a double click edits it, Enter keeps it), or what has focus
    if (s.cell) {
      const heads = [...(root.closest ? root.closest("table") : root).querySelectorAll("thead th")];
      const at = heads.findIndex((th) => (th.innerText || "").trim().startsWith(s.cell));
      if (at < 0) return `no column "${s.cell}"`;
      root.children[at].dispatchEvent(new (f.win().MouseEvent)("dblclick", { bubbles: true }));
      await pause(400);
    }
    if (s.into) {                       // a rich-text box (RichText.jsx, contentEditable): focused first
      const box = [...root.querySelectorAll(s.into)].find(visible);
      if (!box) return `nothing to type into: ${s.into}`;
      box.focus();
      box.innerText = String(s.type);
      box.dispatchEvent(new Event("input", { bubbles: true }));
      await pause(s.wait || 400);
      return "";
    }
    const el = f.doc().activeElement;
    if (!el || !/^(INPUT|TEXTAREA)$/.test(el.tagName)) return "nothing to type into";
    setValue(el, String(s.type));
    press(f, s.then || "Enter");
  } else if ("drawio_ready" in s || "drawio_drop" in s || "drawio" in s) {
    return "a draw.io step runs headless only (the canvas is another site)";
  } else if ("popup" in s) {
    return "following a new tab runs headless only (a watched run stays in its own frame)";
  }
  await pause(s.wait || 400);
  return "";
}

async function refusal(f, r, role) {
  await f.open(r.open, role);
  await pause(1500);
  const d = f.doc();
  if (r.select) {
    const el = field(d, r.select[0]);
    const o = el && [...el.options].find((x) => x.text.trim().toLowerCase().startsWith(r.select[1].toLowerCase()));
    if (o) { setValue(el, o.value); await pause(1200); }
  }
  if (r.click_first) {
    const el = clickable(f.doc(), r.click_first);
    if (el && !el.disabled) { el.click(); await pause(1500); }
  }
  const el = clickable(f.doc(), r.disabled_or_absent, r.exact);
  if (!el) return ["passed", `"${r.disabled_or_absent}" not offered to ${role}`];
  if (el.disabled) return ["passed", `"${r.disabled_or_absent}" disabled for ${role}`];
  return ["failed", `"${r.disabled_or_absent}" is offered to ${role}, who may not do it`];
}

export async function journey(f, j) {
  if (j.refusal) return refusal(f, j.refusal, j.role);
  let done = 0;
  const skipped = [];
  const state = { vars: {} };
  for (const s of j.steps) {
    let why;
    try { why = await step(f, s, j.role, state); } catch (e) { why = String(e.message || e).slice(0, 200); }
    if (why) {
      if (s.optional) { skipped.push(why); continue; }
      const k = Object.keys(s)[0];
      return ["failed", `step ${done + skipped.length + 1} (${k} ${s[k]}): ${why}`];
    }
    done += 1;
  }
  return ["passed", `${done} steps as ${j.role}${skipped.length ? `; ${skipped.length} optional skipped` : ""}`];
}

// ---------------------------------------------------------------- the page sweep
const pageFound = (f) => {
  const d = f.doc();
  const main = d.querySelector("main") || d.body;
  const head = [...d.querySelectorAll("main h1, main h2, main h3, main .nav-crumbs [aria-current]")]
    .some((h) => (h.innerText || "").trim().length > 1 && h.offsetParent !== null);
  const links = new Set();
  const nav = f.win().__eaxNav;
  if (nav?.groups) for (const g of nav.groups) for (const t of g.tabs) if (t.href) links.add(t.href);
  for (const a of d.querySelectorAll(TABS)) links.add(a.getAttribute("href"));
  return { head, notFound: /\bno route\b/i.test(main.innerText || "") || notFoundAlone(main.innerText || ""), links: [...links] };
};

const helpState = (f) => {
  const p = f.doc().querySelector(".help-panel");
  if (!p) return "closed";
  return /No help for this screen yet/.test(p.innerText) ? "empty" : "ok";
};

// opens every page from browser.pages through their tabs, in scope; report(name, outcome, detail, ms, shot) per page
export async function sweep(f, browser, errors, report, onPage) {
  for (const [route, why] of Object.entries(browser.pages_skip || {})) await report(`page: ${route}`, "skipped", why, 0);
  const queue = (browser.pages || []).map(norm);
  const seen = new Set(queue);
  let n = 0;
  while (queue.length && n < MAX_PAGES) {
    const route = queue.shift();
    onPage?.(route, n, n + queue.length + 1);
    const t0 = Date.now();
    errors.length = 0;
    let outcome, detail;
    try {
      await f.open(route, "super-admin", n % 25 === 0);
      const found = pageFound(f);
      press(f, "F1");
      await pause(300);
      const help = helpState(f);
      press(f, "Escape");
      [outcome, detail] = judge(found, errors, help);
      for (const l of found.links) {
        const r = norm(l);
        if (!seen.has(r) && inScope(r, browser.scope || [])) { seen.add(r); queue.push(r); }
      }
    } catch (e) { outcome = "failed"; detail = String(e.message || e).slice(0, 300); }
    n += 1;
    await report(`page: ${route}`, outcome, `${detail} (as super-admin)`, Date.now() - t0, outcome === "failed");
  }
  if (queue.length) await report("page sweep", "warning", `stopped at ${MAX_PAGES} pages; ${queue.length} more not opened`, 0);
  return n;
}

// ---------------------------------------------------------------- the same run from the command line (D578)
// The forms of the eax command (D331). commandLine mirrors store.command_line (services/api/eax/testing/store.py);
// test_selftest_coverage.py runs both on the same runs and compares them.
export const CLI_FORMS = [[".\\eax", "Windows"], ["./eax.sh", "Linux or Mac"], [".\\eaxpy", "eaxpy, Windows"], ["./eaxpy.sh", "eaxpy, Linux or Mac"]];
export const ALL_SUITES = ["api", "api-scenario", "ui", "story", "demos", "tutorials", "db", "jobs", "mcp", "security", "reports", "backup"];   // story (D1026); api-scenario (D1019); jobs (R5.46); reports (R4.1); backup: the last of a full test (R2.45)

export function commandLine(run, eax = ".\\eax") {
  const bits = [eax, "test"];
  const suites = run.suites || [];
  const journeys = run.journeys || [];
  if (run.repeat_of) return [...bits, "failed", String(run.repeat_of), ...(run.repeat_warnings ? ["--warnings"] : [])].join(" ");   // R2.36
  if (run.pages_only) bits.push("--pages-only");
  else if (journeys.length) for (const j of journeys) bits.push(j.includes(" ") ? `--journey "${j}"` : `--journey ${j}`);
  else if (run.level === "detailed") {
    bits.push("--detailed");
    const full = ALL_SUITES.filter((s) => !["api-scenario", "story", "demos", "tutorials"].includes(s) || suites.includes(s));   // a full run from before D1019 or D1026 too
    const all = suites.length === full.length && full.every((s) => suites.includes(s));
    if (suites.length && !all) for (const s of suites) bits.push(`--suite ${s}`);
  } else bits.push("--smoke");
  if (run.role) bits.push(`--role ${run.role}`);
  if (run.area) bits.push(`--area ${run.area}`);
  return bits.join(" ") + (run.watch ? "   (journeys watched in a browser: from the Self-test page only)" : "");
}
