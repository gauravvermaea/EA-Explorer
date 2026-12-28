// People and access (D1329): Users and roles, the Keycloak role mapping, authenticators and roles on models, in the
// shapes of access.py. Global roles come from Keycloak: given to a person there, or through a Keycloak role or a
// directory group mapped here. "Change in Keycloak" opens the demo's Keycloak page (keycloak.js).
import { on, fail, model, person, S } from "./server.js";
import { projects } from "./projects.js";

export const ROLES = [
  ["super-admin", "Super Admin", "global", "Everything, everywhere: settings, people, every project and model"],
  ["it-admin", "IT Admin", "global", "Health, logs, jobs, backups, services and the estate; not the architecture content"],
  ["user-admin", "User Admin", "global", "Users and roles: who has which role, the Keycloak role mapping, authenticators"],
  ["keycloak-admin", "Keycloak Admin", "global", "The Keycloak console: people, passwords and authenticators"],
  ["auditor", "Auditor", "global", "Sees everything as a Super Admin does; changes nothing"],
  ["architecture-board", "Architecture Board", "global", "The organisation's Governance Log: decisions, dispensations, compliance"],
  ["discovery-admin", "Discovery Admin", "global", "Discovery projects and their sources"],
  ["model-creator", "Model Creator", "global", "Makes models and becomes their Model Admin; copies library models"],
  ["library-admin", "Library Admin", "global", "The model library: publishes library models and installs industry packs"],
  ["user", "Architect", "global", "Works on the projects and models they are given a role on; starts projects"],
  ["model-admin", "Model Admin", "model", "Changes the model and its metamodel; gives people roles on it"],
  ["model-sub-admin", "Model Sub Admin", "model", "Changes the model's content, not its metamodel; commits"],
  ["committer", "Committer", "model", "Changes content and commits it"],
  ["architect", "Architect", "model", "Changes content; asks a committer to commit"],
  ["history-viewer", "History Viewer", "model", "Reads the model and everyone's commits"],
  ["report-viewer", "Report Viewer", "model", "Reads the model and its reports"],
];
const kcRole = (p) => p.keycloak_roles;
export function globalRoles(p) {
  const out = new Set(p.roles);
  for (const m of S.mappings) {
    const hit = m.keycloak_role.startsWith("group:") ? p.groups.includes(m.keycloak_role.slice(6)) : kcRole(p).includes(m.keycloak_role);
    if (hit) out.add(m.global_role);
  }
  return [...out];
}
const mfa = (p) => (p.mfa === true ? "set up" : p.mfa === "asked" ? "asked" : "none");
function personRow(p) {
  return { id: p.username, username: p.username, name: p.name, email: p.email, enabled: p.enabled !== false, roles: globalRoles(p),
    keycloak_roles: [...p.keycloak_roles, ...p.groups.map((g) => `group:${g}`), "offline_access", `default-roles-eaexplorer`],
    projects: projects.filter((x) => x.members.some((m) => m.username === p.username)).map((x) => ({ id: x.id, name: x.name, roles: x.members.filter((m) => m.username === p.username).map((m) => m.role) })),
    models: S.models.filter((m) => m.people.some((u) => u.username === p.username)).map((m) => ({ id: m.id, name: m.name, roles: m.people.find((u) => u.username === p.username).roles })),
    keycloak_url: `#/keycloak/users/${encodeURIComponent(p.username)}`, last_sign_in: p.last };
}
on("GET", "/api/v1/people", ({ query }) => { const q = (query.get("search") || "").toLowerCase();
  return S.people.filter((p) => !q || `${p.username} ${p.name} ${p.email}`.toLowerCase().includes(q)).map(personRow); });
on("GET", "/api/v1/people/mfa", () => ({ states: Object.fromEntries(S.people.map((p) => [p.username, mfa(p)])) }));
on("POST", "/api/v1/people/mfa-reset", ({ body }) => { const us = (body && body.usernames) || []; us.forEach((u) => { const p = person(u); if (p) p.mfa = "asked"; });
  return { asked: us.length, message: `${us.length} ${us.length === 1 ? "person is" : "people are"} asked to set up their authenticator at their next sign-in.` }; });
on("GET", "/api/v1/roles", () => ROLES.map(([code, name, scope, description]) => ({ code, name, scope, description,
  keycloak_roles: S.mappings.filter((m) => m.global_role === code).map((m) => m.keycloak_role) })));
on("GET", "/api/v1/keycloak-roles", () => [{ name: "eax-super-admin", description: "EA Explorer Super Admin" }, { name: "eax-it-admin", description: "EA Explorer IT Admin" },
  { name: "eax-user-admin", description: "EA Explorer User Admin" }, { name: "eax-keycloak-admin", description: "Keycloak console" }, { name: "eax-auditor", description: "Read everything" },
  { name: "eax-model-creator", description: "Makes models" }, { name: "eax-library-admin", description: "The model library" }, { name: "eax-user", description: "Architect" }]);
on("GET", "/api/v1/role-mappings", () => S.mappings.map((m) => ({ id: m.id, keycloak_role: m.keycloak_role, app_role: m.global_role })));
on("POST", "/api/v1/role-mappings", ({ body }) => { const kc = String(body.keycloak_role || "").trim(); if (!kc || !body.app_role) fail(400, "Fill in the Keycloak name and the global role.");
  if (S.mappings.some((m) => m.keycloak_role === kc && m.global_role === body.app_role)) fail(409, `${kc} gives that role already.`);
  const m = { id: S.guid(), keycloak_role: kc, global_role: body.app_role }; S.mappings.push(m); return { id: m.id, keycloak_role: kc, app_role: m.global_role }; });
on("DELETE", "/api/v1/role-mappings/([^/]+)", ({ params }) => { const i = S.mappings.findIndex((m) => m.id === params[0]); if (i < 0) fail(404, "No such mapping."); S.mappings.splice(i, 1); return { deleted: true }; });
on("GET", "/api/v1/models/([^/]+)/people", ({ params }) => model(params[0]).people.flatMap((u) => u.roles.map((role) => ({ username: u.username, role, created_at: "2026-11-02T09:00:00+02:00", created_by: "admin",
  name: person(u.username)?.name, email: person(u.username)?.email }))));
on("POST", "/api/v1/models/([^/]+)/people", ({ params, body }) => { const m = model(params[0]); const u = String(body.username || "").trim(); if (!person(u)) fail(404, `No one called ${u} signs in to EA Explorer.`);
  const have = m.people.find((x) => x.username === u); if (have) { if (!have.roles.includes(body.role)) have.roles.push(body.role); } else m.people.push({ username: u, roles: [body.role] }); return { ok: true }; });
on("DELETE", "/api/v1/models/([^/]+)/people/([^/]+)", ({ params, query }) => { const m = model(params[0]); const r = query.get("role");
  m.people = m.people.map((x) => (x.username !== params[1] ? x : { ...x, roles: r ? x.roles.filter((y) => y !== r) : [] })).filter((x) => x.roles.length); return { ok: true }; });
on("GET", "/api/v1/users/search", ({ query }) => { const q = (query.get("q") || "").toLowerCase(); return S.people.filter((p) => `${p.username} ${p.name}`.toLowerCase().includes(q)).map((p) => ({ username: p.username, name: p.name, email: p.email })); });
on("GET", "/api/v1/admin/security/mfa", () => ({ required: true, enforced_for: "everyone", set_up: S.people.filter((p) => p.mfa === true).length, total: S.people.length }));
