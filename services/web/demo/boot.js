// Runs before the screens (D1329): the installation's settings, and every /api call answered in the browser by the demo's
// API (api/*.js) instead of a server. Signed in as the EA Administrator (a Super Admin) by stubs/keycloak.js.
import { handle, ApiError } from "./api/server.js";
import "./api/core.js";
import "./api/content.js";
import "./api/changes.js";
import "./api/projects.js";
import "./api/people.js";
import "./keycloak.js";

window.EAX_CONFIG = { version: "19.6.1", deployment: "laptop", hostname: "demo.protea.example" };
const realFetch = window.fetch.bind(window);
const clone = (v) => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));
const reply = (status, body, type = "application/json") => {
  const r = new Response(type === "application/json" ? JSON.stringify(body === undefined ? {} : body) : body, { status, headers: { "Content-Type": type } });
  return r;
};
window.fetch = async (input, init = {}) => {
  const url = typeof input === "string" ? input : input.url;
  const u = new URL(url, window.location.href);
  if (u.pathname.endsWith("/ops-restore/active")) return reply(200, { active: false });          // no restore runs in the demo
  if (u.pathname.endsWith("/site/manuals/manuals.json")) return reply(200, []);
  if (!u.pathname.includes("/api/")) return realFetch(input, init);
  const path = u.pathname.slice(u.pathname.indexOf("/api/")).replace(/\/$/, "");
  const method = (init.method || (typeof input !== "string" && input.method) || "GET").toUpperCase();
  let body = init.body;
  if (typeof body === "string") { try { body = JSON.parse(body); } catch { /* text */ } }
  await new Promise((r) => setTimeout(r, 30));                // a network's moment, so loading states show as they do
  try {
    const out = handle(method, path, u.searchParams, body);
    if (out && out.__file) return reply(200, out.content, out.type);
    return reply(out && out.__status ? out.__status : 200, clone(out && out.__status ? out.body : out));
  } catch (e) {
    if (e instanceof ApiError) return reply(e.status, { message: e.message, code: e.status, ...(e.extra || {}) });
    console.error("demo API", method, path, e);
    return reply(500, { message: `The demo could not answer ${method} ${path}: ${e.message}` });
  }
};

// a link that opens in a new tab and stays inside the demo (Change in Keycloak) opens here instead: a new tab would start
// the demo again from its sample data, without what was just changed
document.addEventListener("click", (ev) => {
  const a = ev.target.closest && ev.target.closest("a[target=_blank]");
  const href = a && a.getAttribute("href");
  if (href && href.startsWith("#/")) { ev.preventDefault(); window.location.hash = href; }
}, true);
