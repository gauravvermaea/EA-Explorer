// The clickable demo's data (D1329): EA Explorer's own seed (seed.json, made by make_seed.py) built into the models,
// projects and people the screens read, kept in memory. Everything here is invented: Protea Insurance is the product's
// demo company. Changes made in the demo stay in the browser tab; reloading starts again.
import SEED from "../seed.json";

let n = 0;
export const guid = () => {
  n += 1;
  const h = (n * 2654435761 >>> 0).toString(16).padStart(8, "0");
  return `${h}-0000-4000-8000-${String(n).padStart(12, "0")}`;
};
export const now = () => new Date().toISOString();
const DAY = (d) => `2026-${d}T09:00:00+02:00`;
export const ME = "admin";

// ---------------------------------------------------------------- the metamodel (ArchiMate 4, as the seed builds it)
function metamodel() {
  const domains = SEED.domains.map((d, i) => ({ id: guid(), code: d.code, name: d.name, description: "", colour: d.colour, sort: i }));
  const dByName = Object.fromEntries(domains.map((d) => [d.name, d]));
  const pickLists = Object.entries(SEED.pick_lists).map(([code, values]) => ({ id: guid(), code, name: code.replace(/(?<=[a-z])(?=[A-Z])/g, " "), values }));
  const plByCode = Object.fromEntries(pickLists.map((p) => [p.code, p]));
  const attrTypes = SEED.attribute_types.map((a) => ({ id: guid(), ...a, column_name: a.code.replace(/(?<=[a-z0-9])(?=[A-Z])/g, "_").toLowerCase(),
    pick_list_id: a.pick_list && plByCode[a.pick_list] ? plByCode[a.pick_list].id : null }));
  const atByCode = Object.fromEntries(attrTypes.map((a) => [a.code, a]));
  const types = SEED.entity_types.map((t, i) => ({ id: guid(), ...t, domain_id: dByName[t.domain].id, domain_colour: dByName[t.domain].colour, colour: dByName[t.domain].colour,
    table_name: t.code.replace(/(?<=[a-z0-9])(?=[A-Z])/g, "_").toLowerCase(), status: "active", fill_colour: null, content_area: "", repository_area: "", sort: i,
    attributes: (SEED.item_attributes[t.code] || []).filter(([a]) => atByCode[a]).map(([a, req, section]) => ({ item_id: guid(), attr: atByCode[a], is_required: req, section })) }));
  const relTypes = SEED.relationship_types.map((r, i) => ({ id: guid(), code: r.code, name: r.code, verb: r.verb, category: r.category, is_directed: r.directed,
    description: r.description, status: "active", attributes: [], sort: i }));
  const tByCode = Object.fromEntries(types.map((t) => [t.code, t]));
  const rtByCode = Object.fromEntries(relTypes.map((r) => [r.code, r]));
  const allowed = SEED.allowed.filter(([s, r, t]) => tByCode[s] && tByCode[t] && rtByCode[r])
    .map(([s, r, t, note]) => ({ id: guid(), source: s, rel: r, target: t, note }));
  const rules = SEED.rules.map((r) => ({ id: guid(), ...r }));
  return { domains, pickLists, attrTypes, types, relTypes, allowed, rules, tByCode, rtByCode, version: 4 };
}
export const MM = metamodel();

// ---------------------------------------------------------------- the models
let displaySeq = 0;
function entity(m, type, name, description, values = {}, parent = null, by = "admin", at = DAY("12-15")) {
  const t = MM.tByCode[type];
  displaySeq += 1;
  return { id: guid(), model: m.id, type, name, description: description || "", values: { ...values }, parent, status: "active",
    display_id: `${t ? t.id_prefix : "ENT"}-${String(displaySeq).padStart(4, "0")}`, created_at: at, created_by: by, modified_at: at, modified_by: by,
    history: [{ id: guid(), at, by, op: "create", what: "Created", values: { ...values } }] };
}
function relationship(m, type, source, target, by = "admin", at = DAY("12-15")) {
  return { id: guid(), model: m.id, type, source, target, values: {}, created_at: at, created_by: by, modified_at: at, modified_by: by };
}

function model(spec) {
  return { id: guid(), kind: "project", status: "active", lifecycle: "active", library_state: null, is_locked: false, lock_level: null, is_draft: false,
    approval_state: null, metamodel_name: "ArchiMate 4", metamodel_version: "4.0", version_label: null, industry: "Insurance", owner: "EA Administrator",
    created_at: DAY("11-02"), created_by: "admin", modified_at: DAY("12-27"), modified_by: "admin", parent: null, source: null, icon: null,
    ents: [], rels: [], tags: [], commits: [], changes: [], views: [], people: [], ...spec };
}
function fill(m, keep) {
  const byName = {};
  for (const e of SEED.entities) {
    if (keep && !keep(e)) continue;
    if (!MM.tByCode[e.type]) continue;
    const x = entity(m, e.type, e.name, e.description, e.values, null);
    m.ents.push(x); byName[e.name] = x;
  }
  for (const e of SEED.entities) if (e.parent && byName[e.name] && byName[e.parent]) byName[e.name].parent = byName[e.parent].id;
  for (const [s, r, t] of SEED.relationships) if (byName[s] && byName[t] && MM.rtByCode[r]) m.rels.push(relationship(m, r, byName[s].id, byName[t].id));
  return m;
}

const root = model({ name: "Root", kind: "template", description: "The top of the model hierarchy: the metamodel every root metamodel is made from.", industry: null, library_state: "published", metamodel_name: "Root" });
const archimate = model({ name: "ArchiMate 4", kind: "template", description: "The ArchiMate 4 metamodel: 49 entity types, 11 relationship types and the rules of the specification.", industry: null, library_state: "published", source: root.id });
const master = fill(model({ name: "Master Demo Model", description: "Protea Insurance's whole architecture, every layer filled in: strategy, business, applications, data, technology and the roadmap. The model every screen of the demo shows.", source: archimate.id }));
const CLAIMS = /claim|fraud|policyholder|whatsapp|assess|settle|lodge|payment/i;
const near = (m, re) => { const ids = new Set(m.ents.filter((e) => re.test(e.name)).map((e) => e.name)); return (e) => ids.has(e.name); };
const baseline = fill(model({ name: "Claims Modernisation: Baseline", description: "Claims as they are in 2026, tagged Baseline 2026 and locked.", source: master.id, is_locked: true, lock_level: "locked",
  owner: "Thandi Mokoena" }), near(master, CLAIMS));
const target = fill(model({ name: "Claims Modernisation: Target", description: "Claims in 2028: digital first notice of loss, straight-through glass claims, fraud scoring.", source: baseline.id, parent: baseline.id,
  owner: "Thandi Mokoena" }), near(master, CLAIMS));
for (const [type, name, desc] of [["ApplicationComponent", "WhatsApp Claims Channel", "Lodge and track claims in WhatsApp"], ["ApplicationComponent", "Fraud Scoring Engine", "Scores every claim before payment"],
  ["Requirement", "Lodge a claim on WhatsApp", "A customer lodges and tracks a claim in WhatsApp"], ["Requirement", "Straight-through glass claims", "Glass claims under R8,000 settled with no person involved"],
  ["WorkPackage", "Digital first notice of loss", "Build the WhatsApp and app claims journey"], ["WorkPackage", "Fraud scoring roll-out", "FRISS scoring on every claim"]]) {
  target.ents.push(entity(target, type, name, desc, type === "WorkPackage" ? { Owner: "Head of Claims" } : { Owner: "Head of Claims" }, null, "tmokoena", DAY("12-20")));
}
const cloud = fill(model({ name: "Cloud Migration Landscape", description: "Applications and the technology they run on: what moves from the Midrand data centre to Azure South Africa.", source: master.id,
  owner: "Sipho Ndlovu" }), (e) => ["ApplicationComponent", "Node", "SystemSoftware", "Device", "CommunicationNetwork", "TechnologyInterface", "Artifact", "Location"].includes(e.type));
const hr = model({ name: "HR reference model (Soetdoring Group)", kind: "reference", description: "From the HR starter pack: the people function of a South African company. Read-only: copy it to start a model.",
  source: archimate.id, is_locked: true, lock_level: "locked", library_state: "published", industry: "HR", owner: "Library" });
for (const [type, names] of [["Capability", ["Workforce Planning and the Establishment", "Talent Acquisition", "Onboarding", "Learning and Development", "Performance Management", "Reward and Remuneration", "Payroll", "Employee Relations", "Health and Safety", "HR Analytics"]],
  ["ApplicationComponent", ["Global Human Capital Suite", "Payroll Bureau", "Learning Hub", "Recruitment Portal"]], ["ValueStream", ["Hire to Retire"]], ["Process", ["Recruit", "Onboard", "Pay", "Develop", "Exit"]]]) {
  for (const nm of names) hr.ents.push(entity(hr, type, nm, "", { Owner: "Chief People Officer" }, null, "library", DAY("12-28")));
}
const caps = hr.ents.filter((e) => e.type === "Capability"); const apps = hr.ents.filter((e) => e.type === "ApplicationComponent");
caps.forEach((c, i) => hr.rels.push(relationship(hr, "Serving", apps[i % apps.length].id, c.id, "library")));

baseline.tags = [{ id: guid(), name: "Baseline 2026", description: "Claims as they were at the start of the programme", created_at: DAY("11-10"), created_by: "tmokoena", locked: true }];
master.tags = [{ id: guid(), name: "Architecture Definition approved", description: "As the board approved it", created_at: DAY("12-15"), created_by: "admin", locked: true }];
master.commits = [
  { id: guid(), at: DAY("12-15"), by: "admin", message: "Phase B to D: baseline and target signed off", changes: 42 },
  { id: guid(), at: DAY("12-20"), by: "jbotha", message: "Requirements from the claims workshop", changes: 9 },
  { id: guid(), at: DAY("12-27"), by: "admin", message: "Work packages and plateaus for the roadmap", changes: 14 },
];

export const models = [root, archimate, master, baseline, target, cloud, hr];
export const MASTER = master;

// ---------------------------------------------------------------- people (Keycloak)
export const people = [
  { username: "admin", name: "EA Administrator", email: "admin@protea.example", roles: ["super-admin"], keycloak_roles: ["eax-super-admin"], groups: ["EA Team"], mfa: true, last: DAY("12-28") },
  { username: "gverma", name: "Gaurav Verma", email: "gaurav.verma@protea.example", roles: ["model-creator", "library-admin"], keycloak_roles: [], groups: ["EA Team"], mfa: true, last: DAY("12-28") },
  { username: "tmokoena", name: "Thandi Mokoena", email: "thandi.mokoena@protea.example", roles: ["model-creator"], keycloak_roles: [], groups: ["Claims Leadership"], mfa: true, last: DAY("12-28") },
  { username: "sndlovu", name: "Sipho Ndlovu", email: "sipho.ndlovu@protea.example", roles: ["it-admin", "model-creator"], keycloak_roles: ["eax-it-admin"], groups: ["IT Leadership"], mfa: true, last: DAY("12-27") },
  { username: "apatel", name: "Ayesha Patel", email: "ayesha.patel@protea.example", roles: ["auditor"], keycloak_roles: [], groups: ["Risk and Compliance"], mfa: true, last: DAY("12-21") },
  { username: "pvdmerwe", name: "Pieter van der Merwe", email: "pieter.vdmerwe@protea.example", roles: ["user"], keycloak_roles: [], groups: ["Executive Committee"], mfa: false, last: DAY("12-18") },
  { username: "lnaidoo", name: "Lerato Naidoo", email: "lerato.naidoo@protea.example", roles: ["user-admin"], keycloak_roles: ["eax-user-admin"], groups: ["HR"], mfa: true, last: DAY("12-27") },
  { username: "jbotha", name: "Johan Botha", email: "johan.botha@protea.example", roles: ["user", "library-admin"], keycloak_roles: [], groups: ["EA Team"], mfa: true, last: DAY("12-28") },
  { username: "nkhumalo", name: "Nomsa Khumalo", email: "nomsa.khumalo@protea.example", roles: ["user"], keycloak_roles: [], groups: ["Business Analysts"], mfa: false, last: null },
];
master.people = [{ username: "gverma", roles: ["model-admin"] }, { username: "jbotha", roles: ["committer"] }, { username: "pvdmerwe", roles: ["report-viewer"] }];
baseline.people = [{ username: "tmokoena", roles: ["model-admin"] }];
target.people = [{ username: "tmokoena", roles: ["model-admin"] }, { username: "nkhumalo", roles: ["committer"] }];
cloud.people = [{ username: "sndlovu", roles: ["model-admin"] }];
export const mappings = [
  { id: guid(), keycloak_role: "eax-super-admin", global_role: "super-admin" }, { id: guid(), keycloak_role: "eax-it-admin", global_role: "it-admin" },
  { id: guid(), keycloak_role: "eax-user-admin", global_role: "user-admin" }, { id: guid(), keycloak_role: "group:EA Team", global_role: "model-creator" },
  { id: guid(), keycloak_role: "group:Risk and Compliance", global_role: "auditor" }, { id: guid(), keycloak_role: "group:Claims Leadership", global_role: "model-creator" },
];
