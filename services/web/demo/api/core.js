// Start-up, who is signed in, settings and the models (repository.py's list_models, get_model, get_metamodel).
import { on, fail, model, modelOut, typeOut, relTypeOut, PERMISSIONS, S } from "./server.js";

const VERSION = "19.6.1";
on("GET", "/api/v1/heartbeat", () => ({ status: "ok", service: "eaexplorer-api", version: VERSION, versions_match: true, warning: null, deployment: "laptop",
  time: S.now(), database: { reachable: true, version: VERSION }, jobs: { waiting: 0, running: 0, failed: 0 }, maintenance: null,
  site_purpose: "DEMO", dr_copy: null, test_in_progress: null, build: 431 }));
on("GET", "/api/v1/startup", () => ({ ready: true, done: true, steps: [], services: [], message: "" }));
on("GET", "/api/v1/me", () => {
  const p = S.people[0];
  return { username: p.username, email: p.email, name: p.name, roles: p.roles, keycloak_roles: p.keycloak_roles, permissions: PERMISSIONS, sees_every_model: true,
    models: S.models.map((m) => ({ id: m.id, name: m.name, roles: ["model-admin"], permissions: Object.keys(PERMISSIONS).filter((k) => k.startsWith("model.")) })),
    auditor: false, view_only: false, break_glass: false, parts: { projects: true, repository: true, references: true, library: true },
    library: { mode: "ours", link: "", search_link: "", service: true }, jenkins: null };
});
on("GET", "/api/v1/me/notifications/counts", () => ({ received: 3, sent: 1, unread: 3, tasks: 0, merge_requests: 1, service_desk: 0, surveys: 1, total: 4 }));
on("GET", "/api/v1/banner", () => ({ banner: null }));
on("GET", "/api/v1/branding", () => ({}));
on("GET", "/api/v1/tasks", () => []);
on("GET", "/api/v1/operations/updates/notice", () => ({ show: false }));
on("GET", "/api/v1/settings", () => ({ date_format: "YYYY-MM-DD", number_format: "1 234,56", currency: "ZAR", currency_symbol: "R", timezone: "Africa/Johannesburg",
  organisation: "Protea Insurance", ai: { enabled: false } }));
on("GET", "/api/v1/documents-ocr", () => ({ on: true, window: { from: "19:00", until: "06:00" }, waiting: 14, held: 0, done: 312, last: S.now() }));

on("GET", "/api/v1/models", ({ query }) => {
  const kind = query.get("kind"), q = (query.get("search") || query.get("q") || "").toLowerCase();
  const order = { template: 1, reference: 2, project: 3 };
  return S.models.filter((m) => (!kind || m.kind === kind) && (!q || `${m.name} ${m.description} ${m.owner}`.toLowerCase().includes(q)))
    .sort((a, b) => (order[a.kind] || 4) - (order[b.kind] || 4) || a.name.localeCompare(b.name)).map(modelOut);
});
on("GET", "/api/v1/models/([^/]+)", ({ params }) => modelOut(model(params[0])));
on("GET", "/api/v1/models/([^/]+)/metamodel", ({ params }) => {
  const m = model(params[0]);
  const types = S.MM.types.map((t) => typeOut(t, m));
  return { model: modelOut(m), domains: S.MM.domains.map((d) => ({ id: d.id, code: d.code, name: d.name, description: d.description, colour: d.colour,
    entity_types: types.filter((t) => t.domain_id === d.id) })), relationship_types: S.MM.relTypes.map(relTypeOut) };
});
on("GET", "/api/v1/me/favourites", () => []);
