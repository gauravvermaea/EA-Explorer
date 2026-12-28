// The demo's Keycloak console (D1329): what "Change in Keycloak" opens on a real installation is Keycloak's own admin
// console, a product of its own. Here a page in its look shows a person's details, credentials (reset the password,
// remove the authenticator), realm role mapping and groups, and changes the demo's people, so EA Explorer's Users and
// roles shows the change. No password is kept or shown: the reset only marks it as set.
import * as S from "./api/store.js";

const KC_ROLES = ["eax-super-admin", "eax-it-admin", "eax-user-admin", "eax-keycloak-admin", "eax-auditor", "eax-model-creator", "eax-library-admin", "eax-user"];
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const CSS = `
#kc{position:fixed;inset:0;z-index:9999;background:#f0f0f0;font:14px/1.5 "Red Hat Text","Overpass",Arial,sans-serif;color:#151515;overflow:auto}
#kc header{background:#151515;color:#fff;height:56px;display:flex;align-items:center;padding:0 18px;gap:14px}#kc header b{font-size:18px;letter-spacing:.5px}
#kc header span{opacity:.7;font-size:13px}#kc header .grow{flex:1}#kc .wrap{display:grid;grid-template-columns:240px 1fr;min-height:calc(100vh - 56px)}
#kc nav{background:#212427;color:#d2d2d2;padding:12px 0}#kc nav div{padding:4px 20px;font-size:12px;text-transform:uppercase;color:#8a8d90;margin-top:10px}
#kc nav a{display:block;padding:8px 20px;color:#d2d2d2;text-decoration:none}#kc nav a.on{background:#4f5255;color:#fff;border-left:3px solid #73bcf7}
#kc main{padding:0}#kc .page{background:#fff;padding:18px 24px;border-bottom:1px solid #d2d2d2}#kc .crumb{font-size:12px;color:#6a6e73}#kc h1{font-size:24px;font-weight:400;margin:4px 0}
#kc .tabs{display:flex;gap:0;background:#fff;padding:0 24px;border-bottom:1px solid #d2d2d2}#kc .tabs a{padding:10px 16px;color:#6a6e73;text-decoration:none;border-bottom:3px solid transparent;cursor:pointer}
#kc .tabs a.on{color:#151515;border-color:#06c}#kc .body{padding:20px 24px}#kc .card{background:#fff;border:1px solid #d2d2d2;padding:18px 20px;max-width:820px}
#kc label{display:block;margin:10px 0 4px;font-weight:600;font-size:13px}#kc input[type=text],#kc input[type=email],#kc input[type=password]{width:100%;max-width:420px;padding:6px 8px;border:1px solid #8a8d90;border-bottom-color:#6a6e73}
#kc button{font:inherit;padding:6px 16px;border:1px solid #06c;background:#fff;color:#06c;border-radius:3px;cursor:pointer;margin:12px 8px 0 0}#kc button.primary{background:#06c;color:#fff}
#kc button.danger{border-color:#c9190b;color:#c9190b}#kc table{border-collapse:collapse;width:100%;max-width:820px;background:#fff}#kc td,#kc th{text-align:left;padding:9px 12px;border-bottom:1px solid #d2d2d2}
#kc th{font-size:13px}#kc .ok{background:#f3faf2;border-left:3px solid #3e8635;padding:10px 14px;margin-bottom:12px;max-width:790px}#kc .hint{color:#6a6e73;font-size:13px}
#kc .switch{display:inline-flex;align-items:center;gap:8px;margin-top:6px}#kc .user-list a{color:#06c;text-decoration:none}`;

let msg = "";
function peopleRows() {
  return `<div class="page"><div class="crumb">eaexplorer › Users</div><h1>Users</h1><div class="hint">People who sign in to EA Explorer. Global roles come from realm roles and groups, mapped in EA Explorer.</div></div>
  <div class="body"><table class="user-list"><thead><tr><th>Username</th><th>Email</th><th>Last name</th><th>First name</th><th>Status</th></tr></thead><tbody>${S.people.map((p) => {
    const [first, ...rest] = p.name.split(" "); return `<tr><td><a href="#/keycloak/users/${esc(p.username)}">${esc(p.username)}</a></td><td>${esc(p.email)}</td><td>${esc(rest.join(" "))}</td><td>${esc(first)}</td>
    <td>${p.enabled === false ? "Disabled" : "Enabled"}</td></tr>`; }).join("")}</tbody></table></div>`;
}
function userPage(p, tab) {
  const [first, ...rest] = p.name.split(" ");
  const tabs = [["details", "Details"], ["credentials", "Credentials"], ["roles", "Role mapping"], ["groups", "Groups"]];
  const body = {
    details: () => `<div class="card"><label>ID</label><div class="hint">${esc(p.username)}-0d2c</div><label>Username</label><div>${esc(p.username)}</div>
      <label for="kc-email">Email</label><input id="kc-email" type="email" value="${esc(p.email)}"><label for="kc-first">First name</label><input id="kc-first" type="text" value="${esc(first)}">
      <label for="kc-last">Last name</label><input id="kc-last" type="text" value="${esc(rest.join(" "))}"><label>Enabled</label>
      <span class="switch"><input type="checkbox" id="kc-enabled" ${p.enabled === false ? "" : "checked"}> ${p.enabled === false ? "Off: they cannot sign in" : "On"}</span><br>
      <button class="primary" data-act="save">Save</button><button data-act="revert">Revert</button></div>`,
    credentials: () => `<table><thead><tr><th>Type</th><th>User label</th><th>Data</th><th></th></tr></thead><tbody>
      <tr><td>Password</td><td>My password</td><td class="hint">Set ${esc(p.password_set || "2026-11-02")}</td><td><button data-act="reset">Reset password</button></td></tr>
      ${p.mfa === true ? `<tr><td>OTP</td><td>${esc(first)}'s phone</td><td class="hint">Authenticator app</td><td><button class="danger" data-act="otp">Delete</button></td></tr>` : `<tr><td colspan="4" class="hint">No authenticator: they set one up at their next sign-in (Configure OTP).</td></tr>`}
      </tbody></table><div id="kc-reset"></div>`,
    roles: () => `<p class="hint">Realm roles assigned to ${esc(p.username)}. EA Explorer maps each to a global role (System Admin › Users and roles › Keycloak role mapping).</p>
      <table><thead><tr><th></th><th>Role</th><th>Description</th></tr></thead><tbody>${KC_ROLES.map((r) => `<tr><td><input type="checkbox" data-role="${r}" ${p.keycloak_roles.includes(r) ? "checked" : ""}></td><td>${r}</td>
      <td class="hint">EA Explorer ${r.replace("eax-", "").replace(/-/g, " ")}</td></tr>`).join("")}</tbody></table><button class="primary" data-act="roles">Save</button>`,
    groups: () => { const all = [...new Set(S.people.flatMap((x) => x.groups))].sort((x, y) => x.localeCompare(y));
      return `<p class="hint">Directory groups (from LDAP or Entra ID). A group mapped in EA Explorer gives its global role to everyone in it.</p>
      <table><thead><tr><th></th><th>Group</th></tr></thead><tbody>${all.map((g) => `<tr><td><input type="checkbox" data-group="${esc(g)}" ${p.groups.includes(g) ? "checked" : ""}></td><td>/${esc(g)}</td></tr>`).join("")}</tbody></table>
      <label for="kc-newgroup">Join another group</label><input id="kc-newgroup" type="text" placeholder="e.g. Business Analysts"><br><button class="primary" data-act="groups">Save</button>`; },
  }[tab] || (() => "");
  return `<div class="page"><div class="crumb"><a href="#/keycloak/users">Users</a> › User details</div><h1>${esc(p.username)}</h1></div>
    <div class="tabs">${tabs.map(([k, l]) => `<a class="${k === tab ? "on" : ""}" href="#/keycloak/users/${esc(p.username)}/${k}">${l}</a>`).join("")}</div>
    <div class="body">${msg ? `<div class="ok">${esc(msg)}</div>` : ""}${body()}</div>`;
}
function render() {
  const h = window.location.hash || "";
  let box = document.getElementById("kc");
  if (!h.startsWith("#/keycloak")) { if (box) box.remove(); return; }
  if (!document.getElementById("kc-css")) { const st = document.createElement("style"); st.id = "kc-css"; st.textContent = CSS; document.head.appendChild(st); }
  if (!box) { box = document.createElement("div"); box.id = "kc"; document.body.appendChild(box); }
  const [, , what, user, tab] = h.split("?")[0].split("/");
  const p = what === "users" && user && S.people.find((x) => x.username === decodeURIComponent(user));
  box.innerHTML = `<header><b>KEYCLOAK</b><span>eaexplorer realm · admin console</span><span class="grow"></span><span>admin</span>
    <a href="#/admin/users/people" style="color:#73bcf7">Back to EA Explorer</a></header>
    <div class="wrap"><nav><div>Manage</div><a>Clients</a><a>Client scopes</a><a href="#/keycloak/users/${p ? esc(p.username) : ""}/roles">Realm roles</a>
    <a class="on" href="#/keycloak/users">Users</a><a href="#/keycloak/users/${p ? esc(p.username) : ""}/groups">Groups</a><a>Sessions</a><a>Events</a><div>Configure</div><a>Realm settings</a><a>Authentication</a><a>Identity providers</a><a>User federation</a></nav>
    <main>${p ? userPage(p, tab || "details") : peopleRows()}</main></div>`;
  msg = "";
  box.onclick = (ev) => {
    const act = ev.target.getAttribute && ev.target.getAttribute("data-act"); if (!act || !p) return;
    const v = (id) => box.querySelector(id).value.trim();
    if (act === "save") { p.email = v("#kc-email"); p.name = `${v("#kc-first")} ${v("#kc-last")}`.trim(); p.enabled = box.querySelector("#kc-enabled").checked; msg = "The user has been saved."; }
    if (act === "revert") msg = "";
    if (act === "reset") {
      box.querySelector("#kc-reset").innerHTML = `<div class="card" style="margin-top:14px"><b>Reset password</b><label for="kc-pw">Password</label><input id="kc-pw" type="password" autocomplete="new-password">
        <label for="kc-pw2">Password confirmation</label><input id="kc-pw2" type="password" autocomplete="new-password">
        <label>Temporary</label><span class="switch"><input type="checkbox" id="kc-temp" checked> On: they choose a new one at their next sign-in</span><br>
        <button class="primary" data-act="reset-save">Save</button><button data-act="cancel">Cancel</button></div>`; return;
    }
    if (act === "reset-save") { const a = box.querySelector("#kc-pw").value, b = box.querySelector("#kc-pw2").value;
      if (!a || a !== b) { box.querySelector("#kc-reset .card").insertAdjacentHTML("afterbegin", '<div class="ok" style="border-color:#c9190b;background:#fdf2f2">The passwords do not match.</div>'); return; }
      p.password_set = new Date().toISOString().slice(0, 10); msg = box.querySelector("#kc-temp").checked ? "The password has been reset: it must be changed at the next sign-in." : "The password has been reset."; }
    if (act === "cancel") msg = "";
    if (act === "otp") { if (!window.confirm(`Delete ${p.username}'s authenticator? They set up a new one at their next sign-in.`)) return; p.mfa = "asked"; msg = "The credential has been deleted."; }
    if (act === "roles") { p.keycloak_roles = [...box.querySelectorAll("[data-role]")].filter((x) => x.checked).map((x) => x.getAttribute("data-role")); msg = "Role mapping updated."; }
    if (act === "groups") { p.groups = [...box.querySelectorAll("[data-group]")].filter((x) => x.checked).map((x) => x.getAttribute("data-group"));
      const n = v("#kc-newgroup"); if (n && !p.groups.includes(n)) p.groups.push(n); msg = "Group membership updated."; }
    render();
  };
}
window.addEventListener("hashchange", render);
window.addEventListener("DOMContentLoaded", render);
