// D1028: the deploy page (deploy/repo/index.html, made into services/web/public/deploy/ by tools/deploy_repo.py --web) run
// with a small stand-in for the browser: every tile and every setup guide draws, the guides' values fill their commands
// (an optional one left empty takes its option with it), and the links to the guides are there.
// Run: node services/web/tests/deploy_page.test.mjs (the API's tests run it when node is there).
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const here = new URL("../public/deploy/", import.meta.url);
const script = readFileSync(new URL("deploy.js", here), "utf-8");

function page(store = {}, ua = "Mozilla/5.0 (Windows NT 10.0)") {
  const els = {};
  const el = (id) => (els[id] ||= { id, innerHTML: "", textContent: "", onclick: null, value: "", dataset: {},
    querySelectorAll: () => [], addEventListener() {} });
  const document = { querySelector: (s) => (s.startsWith("#") ? el(s.slice(1)) : null), querySelectorAll: () => [], getElementById: el,
    addEventListener() {}, createElement: () => ({ click() {} }) };
  const ctx = { document, navigator: { userAgent: ua, clipboard: null }, console,
    localStorage: { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = v; } },
    fetch: () => Promise.reject(new Error("offline")), setTimeout: () => 0, URL: { createObjectURL: () => "", revokeObjectURL() {} },
    Blob: class {}, scrollTo() {} };
  ctx.window = ctx; ctx.self = ctx; ctx.top = ctx;
  vm.createContext(ctx);
  vm.runInContext(script, ctx);
  return { ctx, main: () => el("main").innerHTML, run: (code) => vm.runInContext(code, ctx) };
}

test("the page has every setup guide, made from eaxcli/setup.py", () => {
  const p = page();
  const guides = p.run("SETUP_GUIDES");
  assert.ok(guides.length >= 19, `${guides.length} guides`);
  for (const id of ["laptop", "server", "forgotten", "certificates", "external-db", "switch-to-dr", "upgrades", "security"]) {
    assert.ok(guides.some((g) => g.id === id), id);
  }
  for (const g of guides) assert.ok(g.title && g.for && g.steps.length, g.id);
});

test("the front page shows a Setup guides tile and every tile draws", () => {
  const p = page();
  assert.match(p.main(), /Setup guides/);
  for (const id of p.run("TILES.map((t) => t.id)")) {
    p.run(`tile = ${JSON.stringify(id)}; { const t = TILES.find((x) => x.id === tile); tab = t.tabs.length === 1 ? TAB(t.tabs[0]) : null; } step = 0; guide = null; render();`);
    assert.ok(p.main().length > 100, id);
  }
});

test("every guide named on a tile is a setup guide or a written guide of the deploy repository", () => {
  const p = page();
  const bad = p.run(`TILES.flatMap((t) => (t.guides || []).filter((x) => !(x.endsWith(".md") ? DOCS[x] : SG(x))).map((x) => t.id + ": " + x))`);
  assert.deepEqual([...bad], []);
  const linked = new Set(p.run("TILES.flatMap((t) => t.guides || [])"));
  const unlinked = p.run("SETUP_GUIDES.map((g) => g.id)").filter((id) => !linked.has(id));
  assert.deepEqual(Array.from(unlinked), [], "every setup guide is linked from the kind of work it belongs to");
});

test("a tile's page links its guides", () => {
  const p = page();
  p.run(`tile = "commands"; tab = TAB("admin"); step = 0; render();`);
  assert.match(p.main(), /Guides: .*Passwords and sign-in.*A forgotten password or certificate/s);
  assert.match(p.main(), /blob\/main\/guides\/passwords\.md/);
});

test("the guides list, then a guide with its values filled into its commands", () => {
  const store = { "eax-setup-values": JSON.stringify({ HOSTNAME: "ea.example.org", CERT_FILE: "C:/c/ea.crt", KEY_FILE: "C:/c/ea.key" }) };
  const p = page(store);
  p.run(`tile = "guides"; tab = TAB("guides"); guide = null; render();`);
  assert.match(p.main(), /data-open="certificates"/);
  p.run(`guide = "certificates"; render();`);
  const html = p.main();
  assert.match(html, /Your values/);
  assert.match(html, /C:\/c\/ea\.crt/);
  assert.doesNotMatch(html, /--chain/, "the optional chain file left empty takes its option with it");
  assert.match(html, /\.\\eax /, "Windows commands for a Windows browser");
  assert.match(html, /guides\/setup\/certificates\.md/);
});

test("a value not given is marked where it goes", () => {
  const p = page({}, "Mozilla/5.0 (X11; Linux x86_64)");
  p.run(`tile = "guides"; tab = TAB("guides"); guide = "server"; render();`);
  assert.match(p.main(), /<b class="missing">&lt;HOSTNAME&gt;<\/b>/);
  assert.match(p.main(), /\.\/eax\.sh /, "Linux commands for a Linux browser");
});

test("every guide draws", () => {
  const p = page();
  for (const id of p.run("SETUP_GUIDES.map((g) => g.id)")) {
    p.run(`tile = "guides"; tab = TAB("guides"); guide = ${JSON.stringify(id)}; render();`);
    assert.match(p.main(), /← The setup guides/, id);
  }
});

test("gfill: an optional value left empty takes its option with it; a given one is put in", () => {
  const p = page();
  const c = "certs front install --cert <CERT_FILE> --key <KEY_FILE> --chain <CHAIN_FILE>";
  assert.equal(p.run(`gfill(${JSON.stringify(c)}, { CERT_FILE: "a", KEY_FILE: "b" }, ["CHAIN_FILE"], true)`),
    "certs front install --cert a --key b");
  assert.equal(p.run(`gfill(${JSON.stringify(c)}, { CERT_FILE: "a", KEY_FILE: "b", CHAIN_FILE: "c" }, ["CHAIN_FILE"], true)`),
    "certs front install --cert a --key b --chain c");
  assert.equal(p.run(`gfill("say <HOSTNAME>", {}, [], false)`), "say <HOSTNAME>");
});
