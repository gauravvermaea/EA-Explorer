// The clickable demo's API (D1329): every /api call the screens make is answered here, in the browser, from the demo's
// data (store.js), in the shapes EA Explorer's API gives (services/api/eax: repository.py, api/*.py). Writes change the
// data in memory. A call with no answer here is logged (window.__eaxDemoMissing) and gets an empty answer, so a screen
// never waits for a server that is not there.
import * as S from "./store.js";

const routes = [];
export function on(method, pattern, fn) { routes.push([method, new RegExp(`^${pattern}$`), fn]); }
export class ApiError extends Error { constructor(status, message, extra) { super(message); this.status = status; this.extra = extra; } }
export const fail = (status, message, extra) => { throw new ApiError(status, message, extra); };
window.__eaxDemoMissing = [];
window.__eaxDemoCalls = [];

const fixedFirst = () => routes.slice().sort((a, b) => (a[1].source.includes("(") ? 1 : 0) - (b[1].source.includes("(") ? 1 : 0));
export function handle(method, path, query, body) {
  window.__eaxDemoCalls.push(`${method} ${path}`);
  for (const [m, re, fn] of fixedFirst()) {
    if (m !== method && m !== "*") continue;
    const hit = path.match(re);
    if (hit) return fn({ params: hit.slice(1).map(decodeURIComponent), query, body, method, path });
  }
  window.__eaxDemoMissing.push(`${method} ${path}`);
  if (method !== "GET") return { ok: true, message: "Done." };
  throw new ApiError(404, "This is not in the demo yet: on a real installation it shows here.");
}

// ---------------------------------------------------------------- shared shapes
const PERMS = ["system.operate", "users.read", "roles.map", "users.manage", "keycloak.console", "models.all", "models.create", "models.delete",
  "library.curate", "settings.manage", "projects.create", "projects.library", "surveys.create", "maturity.manage", "governance.board",
  "discovery.manage", "model.read", "model.content", "model.commit", "model.history", "model.metamodel", "model.lock", "model.people", "model.derive"];
export const PERMISSIONS = Object.fromEntries(PERMS.map((p) => [p, true]));
export const model = (id) => S.models.find((m) => m.id === id || m.name.toLowerCase() === String(id).toLowerCase()) || fail(404, `No model '${id}', or you may not read it.`);
export const typeOf = (code) => S.MM.tByCode[code] || S.MM.types.find((t) => t.id === code || t.name.toLowerCase() === String(code).toLowerCase() || t.table_name === code);
export const person = (u) => S.people.find((p) => p.username === u);

export function modelOut(m) {
  const src = m.source && S.models.find((x) => x.id === m.source); const par = m.parent && S.models.find((x) => x.id === m.parent);
  const ents = m.ents.filter((e) => !typeOf(e.type)?.is_connector);
  return { id: m.id, name: m.name, description: m.description, kind: m.kind, kind_name: { template: "Root metamodel", reference: "Reference model", project: "Project model", library: "Library model" }[m.kind],
    parent_model_id: par ? par.id : null, parent_model_name: par ? par.name : null, source_model_id: src ? src.id : null, source_model_name: src ? src.name : null,
    source_model_kind: src ? src.kind : null, source_tag_name: null, metamodel_name: m.metamodel_name, metamodel_version: m.metamodel_version, is_locked: m.is_locked,
    status: m.status, owner: m.owner, lifecycle: m.lifecycle, industry: m.industry, version_label: m.version_label, lock_level: m.lock_level, lock_reason: m.is_locked ? "Kept as it was: copy it to change it." : null,
    locked_at: m.is_locked ? m.created_at : null, locked_by: m.is_locked ? "admin" : null, frozen_at: null, frozen_by: null, frozen_note: null, library_state: m.library_state,
    copy_state: null, copy_note: null, history_from_source: false, is_draft: m.is_draft, approval_state: m.approval_state, published_at: m.library_state ? m.created_at : null,
    published_by: m.library_state ? "admin" : null, created_at: m.created_at, created_by: m.created_by, modified_at: m.modified_at, modified_by: m.modified_by,
    content_schema: m.kind === "reference" ? "library" : "core", is_test_data: false, icon: m.icon, icon_version: null,
    entity_type_count: m.kind === "template" ? S.MM.types.filter((t) => !t.is_connector).length : new Set(ents.map((e) => e.type)).size,
    entity_count: ents.length, relationship_count: m.rels.length };
}
export function typeOut(t, m) {
  return { id: t.id, domain_id: t.domain_id, code: t.code, name: t.name, description: t.description, aspect: t.aspect, content_area: t.content_area, repository_area: t.repository_area,
    id_prefix: t.id_prefix, table_name: t.table_name, status: t.status, notation: t.notation, fill_colour: t.fill_colour, is_connector: t.is_connector, domain_colour: t.domain_colour,
    colour: t.colour, domain: S.MM.domains.find((d) => d.id === t.domain_id)?.name, attribute_count: t.attributes.length,
    entity_count: m ? m.ents.filter((e) => e.type === t.code).length : 0, content_default: t.content_default, repository_default: t.repository_default, drawio: t.drawio,
    base_id: null, base_name: null, derived: [] };
}
export function relTypeOut(r) { return { id: r.id, code: r.code, name: r.name, verb: r.verb, category: r.category, is_directed: r.is_directed, description: r.description, status: r.status, attributes: [] }; }
export const ok = (extra) => ({ ok: true, ...extra });
export { S };
