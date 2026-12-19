// Sign-in through Keycloak (OpenID Connect, authorisation code with PKCE).
// Roles are given in Keycloak; the API maps them to EA Explorer's eight roles (phase 3.1) and
// /api/v1/me says which the signed-in person has, what they allow and which models are theirs.
// When Keycloak is down, the break-glass account signs in through the API instead (D80).
// EA Explorer Lite (D1078): one person on their own desktop, on localhost only, with no Keycloak and no sign-in: the
// screens take the token of Lite's one person from /api/v1/lite/session at start.
import { errorText, fields as errorFields } from "./errorText.js";
import Keycloak from "keycloak-js";
import { config } from "./config";

export const keycloak = new Keycloak({
  url: config.keycloakUrl,
  realm: config.realm,
  clientId: config.clientId,
});

const BG_KEY = "eax-break-glass";
let breakGlass = null;     // { token, until } when signed in with the break-glass account
let me = null;             // /api/v1/me: roles, permissions, models
let keycloakReachable = true;
export const isKeycloakReachable = () => keycloakReachable;   // read when shown (D804: no exported let)
// The self-test (phase 36.1, D529): screens opened with ?eaxselftest=<ticket>&eaxrole=<role> (the self-test's journeys,
// headless or watched in an admin's browser) sign in with the running self-test's own token for that role instead of
// Keycloak, kept in this page only, so the admin's own sign-in is never used.
const ST = (() => {
  const q = new URLSearchParams(window.location.search);
  const ticket = q.get("eaxselftest"), role = q.get("eaxrole");
  return ticket && role ? { ticket, role, token: null, username: "" } : null;
})();
export function isSelfTest() { return !!(ST && ST.token); }
let lite = null;            // { token, username, name } on EA Explorer Lite (D1078)
export const isLite = () => config.deployment === "lite";
function fixedToken() { return breakGlass?.token || ST?.token || lite?.token || null; }

function loadBreakGlass() {
  try {
    const raw = localStorage.getItem(BG_KEY);
    const bg = raw ? JSON.parse(raw) : null;
    if (bg && bg.token) return bg;   // no expiry (D100): until sign-out or a password change
    localStorage.removeItem(BG_KEY);
  } catch { /* storage blocked: break-glass lasts for this page only */ }
  return null;
}

const KEYCLOAK_WAIT = 15000;     // ms the screens wait for Keycloak before they say it is not reachable (D1243)

export async function initAuth() {
  if (ST) {
    try {
      const r = await fetch(`/api/v1/selftest/session?ticket=${encodeURIComponent(ST.ticket)}&role=${encodeURIComponent(ST.role)}`);
      const b = await r.json().catch(() => ({}));
      if (r.ok && b.token) { ST.token = b.token; ST.username = b.username; }
    } catch (err) { console.warn("The self-test session could not be read", err); }
    if (ST.token) {
      try { me = await apiFetch("/api/v1/me", { cache: "no-store" }); } catch (err) { console.warn("Could not read /api/v1/me", err); }
      return true;
    }
  }
  if (isLite()) {                       // EA Explorer Lite: no Keycloak, no sign-in (D1078)
    try {
      const r = await fetch("/api/v1/lite/session", { cache: "no-store" });
      const b = await r.json().catch(() => ({}));
      if (r.ok && b.token) lite = { token: b.token, username: b.username, name: b.name };
    } catch (err) { console.warn("EA Explorer Lite's session could not be read", err); }
    if (lite) {
      try { me = await apiFetch("/api/v1/me", { cache: "no-store" }); } catch (err) { console.warn("Could not read /api/v1/me", err); }
    }
    return signedIn();
  }
  breakGlass = loadBreakGlass();
  // The break-glass page is for when Keycloak is down, so it never waits for Keycloak; and nothing waits for it longer
  // than KEYCLOAK_WAIT: a Keycloak that is slow or hangs (rather than refusing) kept every screen blank, the
  // break-glass page with them (the full test of 19 Dec 2026, D1243)
  const onBreakGlassPage = (window.location.hash || "").startsWith("#/break-glass");
  if (!breakGlass && !onBreakGlassPage) {
    try {
      await Promise.race([
        keycloak.init({
          onLoad: "check-sso",
          pkceMethod: "S256",
          silentCheckSsoRedirectUri: `${window.location.origin}/silent-check-sso.html`,
          checkLoginIframe: false,
        }),
        new Promise((_ok, no) => setTimeout(() => no(new Error("Keycloak did not answer in time")), KEYCLOAK_WAIT)),
      ]);
    } catch (err) {
      keycloakReachable = false;
      console.warn("Keycloak is not reachable", err);
    }
  }
  if (signedIn()) {
    try { me = await apiFetch("/api/v1/me", { cache: "no-store" }); } catch (err) { console.warn("Could not read /api/v1/me", err); }
  }
  return signedIn();
}

export function signedIn() {
  return !!fixedToken() || keycloak.authenticated === true;
}

export function isBreakGlass() {
  return !!breakGlass;
}

export async function breakGlassSignIn(password) {
  const r = await fetch("/api/v1/break-glass/sign-in", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ password }),
  });
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(errorText(body, r.status, r.statusText));
  breakGlass = { token: body.access_token };
  try { localStorage.setItem(BG_KEY, JSON.stringify(breakGlass)); } catch { /* page only */ }
  window.location.hash = "#/";
  window.location.reload();
}

export function signOut() {
  if (lite) return;                     // nothing to sign out of on EA Explorer Lite (D1078)
  try { sessionStorage.removeItem("eax.signInCheck"); } catch { /* nothing kept */ }   // the next sign-in checks again (D215)
  if (breakGlass) {
    breakGlass = null;
    try { localStorage.removeItem(BG_KEY); } catch { /* nothing kept */ }
    window.location.hash = "#/";
    window.location.reload();
    return;
  }
  keycloak.logout({ redirectUri: config.publicUrl });
}

// The signed-in person as the API sees them
export function currentUser() {
  if (breakGlass) return { name: "Break-glass account", preferred_username: "break-glass" };
  if (ST?.token) return { name: `Self-test (${ST.role})`, preferred_username: ST.username };
  if (lite) return { name: lite.name || "You (EA Explorer Lite)", preferred_username: lite.username };
  return keycloak.tokenParsed || {};
}

// EA Explorer roles (mapped from Keycloak's), e.g. ["model-admin"]
// Who am I is never taken from the browser's cache (13 Nov 2026): a browser that once got a 301 from /api/v1/me to
// /api/v1/me/ (the personal service, before the front door's exact match) kept following it and showed "no role".
export function roles() {
  return me?.roles || [];
}

const ROLE_NAMES = { "super-admin": "Super Admin", "it-admin": "IT Admin", "user-admin": "User Admin", "keycloak-admin": "Keycloak Admin", auditor: "Auditor",
  "model-creator": "Model Creator", "library-admin": "Library Admin", user: "Architect",
  "model-admin": "Model Admin", architect: "Architect", "model-sub-admin": "Model Sub Admin", "report-viewer": "Report Viewer",
  committer: "Committer", "history-viewer": "History Viewer" };
export const MODEL_ROLES = ["model-admin", "model-sub-admin", "committer", "architect", "history-viewer", "report-viewer"];
export const roleName = (r) => ROLE_NAMES[r] || r;

// Why a greyed-out control cannot be used: the role it needs and who gives it, so people can ask for it.
// Global roles (Super Admin, Model Creator, Library Admin...) are given in Keycloak by a User Admin;
// roles on a model by that model's Model Admins on its People tab.
const GLOBAL_ROLE_CODES = ["super-admin", "it-admin", "user-admin", "keycloak-admin", "auditor", "model-creator", "library-admin"];

// The Auditor (R5.22): sees as a Super Admin; with no other role that changes anything, every change is refused by the
// API, so the screens say so before asking ("Auditor: view only").
export function viewOnly() { return !!me?.view_only; }
export function needsRole(roles, modelName) {
  const list = (Array.isArray(roles) ? roles : [roles]);
  const names = list.map((r) => roleName(r));
  const text = names.length > 1 ? `${names.slice(0, -1).join(", ")} or ${names[names.length - 1]}` : names[0];
  if (list.every((r) => GLOBAL_ROLE_CODES.includes(r))) {
    return `Needs the ${text} role. Ask a User Admin to give it to you (global roles are given in Keycloak).`;
  }
  return `Needs the ${text} role on ${modelName || "this model"}. Ask a Model Admin of ${modelName || "the model"} to give it to you on its People tab.`;
}

// Whether the signed-in person's global roles give a permission (see the API's eax/permissions.py)
export function can(permission) {
  return !!me?.permissions?.[permission];
}

// Whether they may do something on one model: their roles on it (or Super Admin)
export function canOn(model, permission) {
  if (can(permission)) return true;
  return !!me?.models?.find((x) => String(x.id) === String(model))?.permissions?.includes(permission);
}

// Their roles on a model (empty when none)
export function myRolesOn(model) {
  return me?.models?.find((x) => String(x.id) === String(model))?.roles || [];
}

// Whether a part of EA Explorer is switched on (System settings, D329): projects, repository, references
export function partOn(part) {
  return me?.parts?.[part] !== false;
}

// The enterprise library (System settings, D350): mode ours, link (the organisation's own, elsewhere) or off; service:
// whether the library service runs (project libraries need it too)
export function libraryInfo() {
  return me?.library || { mode: "ours", link: "", search_link: "", service: true };
}

export function myInfo() {
  return me;
}

async function authHeaders(extra = {}) {
  const headers = { ...extra };
  if (fixedToken()) {
    headers.Authorization = `Bearer ${fixedToken()}`;
  } else if (keycloak.authenticated) {
    await keycloak.updateToken(30).catch(() => keycloak.login());
    headers.Authorization = `Bearer ${keycloak.token}`;
  }
  return headers;
}

// Upload a form (multipart, for example a package file) and read the JSON answer (phase 4)
// A POST whose answer is a file, as a Blob (a package fetched from a git repository, Release 6.5)
export async function apiBlob(path, body) {
  const response = await fetch(path, { method: "POST", body: JSON.stringify(body || {}),
    headers: await authHeaders({ "Content-Type": "application/json" }) });
  if (!response.ok) {
    const b = await response.json().catch(() => ({}));
    throw new Error(errorText(b, response.status, response.statusText));
  }
  return response.blob();
}

export async function apiUpload(path, form) {
  const response = await fetch(path, { method: "POST", body: form, headers: await authHeaders() });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const err = new Error(errorText(body, response.status, response.statusText));
    err.status = response.status;
    err.body = body;   // for example the conflicts of a commit (phase 8)
    throw err;
  }
  return body;
}

// An image the API serves (for example a model's uploaded icon, D247) as an object URL an <img> can show
export async function apiBlobUrl(path) {
  const response = await fetch(path, { headers: await authHeaders() });
  if (!response.ok) throw new Error(errorText(await response.json().catch(() => ({})), response.status, response.statusText));
  return URL.createObjectURL(await response.blob());
}

// A text file the API serves (for example a theme's CSS, R5.7-B1)
export async function apiText(path) {
  const response = await fetch(path, { headers: await authHeaders() });
  if (!response.ok) throw new Error(errorText(await response.json().catch(() => ({})), response.status, response.statusText));
  return response.text();
}

// A binary file the API serves, as bytes (for example a font for the themes, D736)
export async function apiBytes(path) {
  const response = await fetch(path, { headers: await authHeaders() });
  if (!response.ok) throw new Error(errorText(await response.json().catch(() => ({})), response.status, response.statusText));
  return response.arrayBuffer();
}

// Download a file the API makes (for example a model package) and hand it to the browser to save (phase 4);
// with a body, the request is a POST (for example a comparison's Excel workbook, phase 8.3)
export async function apiDownload(path, fallbackName = "download", body = undefined) {
  const response = await fetch(path, body === undefined ? { headers: await authHeaders() }
    : { method: "POST", body: JSON.stringify(body), headers: await authHeaders({ "Content-Type": "application/json" }) });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(errorText(body, response.status, response.statusText));
  }
  const disposition = response.headers.get("Content-Disposition") || "";
  const name = (/filename\*?=(?:UTF-8'')?"?([^";]+)"?/i.exec(disposition) || [])[1];
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = name ? decodeURIComponent(name) : fallbackName;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}

// fetch() with the access token, refreshed when it is about to expire.
// calls that send a body but only read: as the API's eax/permissions.py READ_POSTS (R5.22)
const READ_POSTS = /\/(search|query|explain|export|compare|compare\/(download|detail|fields)|compare-profiles|duplicates\/compare|entities\/check|drawn-views\/check|canvases\/[^/]+\/compare\/[^/]+)$/;
export function isReadCall(method, path) {
  const m = (method || "GET").toUpperCase();
  return ["GET", "HEAD", "OPTIONS"].includes(m) || (m === "POST" && READ_POSTS.test(String(path).split("?")[0]));
}

export async function apiFetch(path, options = {}) {
  if (viewOnly() && !isReadCall(options.method, path) && !String(path).startsWith("/api/v1/me/")) {
    const err = new Error("Auditor: view only. Your role lets you see everything but change nothing.");
    err.status = 403;
    throw err;
  }
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (fixedToken()) {
    headers.Authorization = `Bearer ${fixedToken()}`;
  } else if (keycloak.authenticated) {
    await keycloak.updateToken(30).catch(() => keycloak.login());
    headers.Authorization = `Bearer ${keycloak.token}`;
  }
  const write = !isReadCall(options.method, path);
  if (write) window.dispatchEvent(new CustomEvent("eax:api-call", { detail: { path } }));   // a pop-up's old message goes (D1007)
  const response = await fetch(path, { ...options, headers });
  if (breakGlass && response.status === 401) {   // the break-glass password was changed: the session is over
    signOut();
    throw new Error("The break-glass session has ended.");
  }
  const body = await response.json().catch(() => ({}));
  // anything that puts the maintenance page up asks first (the owner, 18 Nov 2026, 10:32: "Anything that will bring up
  // mantaiance page needs to show a warning and user to accept it"): the API refuses with 428 and says what happens;
  // on OK the same request goes again with the yes (eax/api/maintenance_gate.py)
  if (response.status === 428 && body.errors?.accept_maintenance && !options._askedMaintenance) {
    if (window.confirm(`${body.errors.accept_maintenance}\n\nOK puts the maintenance page up; Cancel changes nothing.`)) {
      let sent = {};
      try { sent = options.body ? JSON.parse(options.body) : {}; } catch { sent = {}; }
      return apiFetch(path, { ...options, _askedMaintenance: true, body: JSON.stringify({ ...sent, accept_maintenance: true }) });
    }
    const err = new Error("Nothing was done: the maintenance page was not accepted.");
    err.status = 428;
    err.cancelled = true;
    throw err;
  }
  if (!response.ok) {
    // Release 7.9 (D787): the error's code (EAX-AREA-NNN) shown with the message; what to do kept for the screens
    const code = body.error_code || response.headers.get("X-EAX-Error-Code") || "";
    // D1007: plain words, never a status alone ("422 UNPROCESSABLE ENTITY"): the API's message, else the same words made here
    const text = errorText(body, response.status, response.statusText);
    const err = new Error(code && !text.includes(code) ? `${text} (${code})` : text);
    err.status = response.status;
    err.code = code;
    err.toDo = body.to_do || "";
    err.fields = Array.isArray(body.fields) ? body.fields : (body.errors && typeof body.errors === "object" ? errorFields(body.errors) : []);
    err.body = body;   // for example the conflicts of a commit (phase 8): body.errors.conflicts
    // a refused save shows on top of the open pop-up, its fields marked red (D1007; ModelOps.jsx Modal and Field)
    if (write && response.status !== 428) window.dispatchEvent(new CustomEvent("eax:api-error", { detail: { message: err.message, fields: err.fields, toDo: err.toDo } }));
    throw err;
  }
  return body;
}
