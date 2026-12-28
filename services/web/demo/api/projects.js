// Projects and their documents (D1329), in the shapes of projects.py: the ADM phases, steps and deliverables from EA
// Explorer's own project library (seed.json), members, principles, key questions, stakeholders, sign-off, and the
// documents (the DMS): versions, check-out and check-in, accept, sign-off, tags, archive and delete.
import SEED from "../seed.json";
import { on, fail, S } from "./server.js";

const LIB = SEED.project_library;
const D = (d) => `2026-${d}T09:00:00+02:00`;
const PHASE_ORDER = LIB.phases.map((p) => p.code);
let stepId = 0;

function steps(doneUpTo, current) {
  const d = PHASE_ORDER.indexOf(doneUpTo), c = PHASE_ORDER.indexOf(current);
  return LIB.steps.map((s) => {
    stepId += 1; const i = PHASE_ORDER.indexOf(s.phase);
    const done = i <= d || (i === c && s.seq <= 2);
    return { id: stepId, phase: s.phase, seq: s.seq, name: s.name, library_id: stepId, own: false, removed: false, removed_reason: null,
      done_at: done ? D(`${String(9 + Math.min(i, 3)).padStart(2, "0")}-${String(1 + s.seq).padStart(2, "0")}`) : null, done_by: done ? "gverma" : null, done_note: null,
      parent: null, added_by: "admin", added_at: D("09-01"), due_date: null, events: done ? [{ at: D("10-01"), by: "gverma", action: "done", note: null }] : [] };
  });
}
const STATES = ["Approved", "Accepted", "In review", "Draft", "Rejected"];
function project(spec) {
  const items = LIB.items.map((it) => ({ id: S.guid(), lib: it.id, phase: it.phase, name: it.name, kind: it.kind, type: it.type, library_id: it.id,
    chosen: it.default !== "Not selected", folder: it.folder || `09_ADM_Phase_Workspaces/${it.phase}`, approved_folder: (it.folder || "") + "/Approved", placeholder: false,
    templates: "", note: null, not_needed_reason: null, not_needed_by: null, content_area: "", not_needed_at: null, added_by: "admin", stored: true, live_view: null, live_view_as: null }));
  const p = { id: S.guid(), cycle: 1, status: "active", repo_state: "ready", repo_note: "", created_by: "admin", created_at: D("09-01"), parent_id: null, parent_name: null,
    is_library: false, base_id: null, members: [], signoff: [], models: [], principles: [], stakeholders: [], key_questions: [], governance: [], documents: [], phases_done: {},
    goals: [], ...spec, items };
  p.steps = steps(spec.doneUpTo, spec.current);
  PHASE_ORDER.slice(0, PHASE_ORDER.indexOf(spec.doneUpTo) + 1).forEach((ph) => { p.phases_done[ph] = { by: "gverma", at: D("12-15"), note: "" }; });
  return p;
}
function doc(p, item, state, extra = {}) {
  const versions = extra.versions || (state === "Draft" ? 1 : 3);
  const ext = item.type === "Presentation" ? "pptx" : item.type === "Spreadsheet" ? "xlsx" : "docx";
  const d = { id: S.guid(), item_id: item.id, folder: state === "Approved" ? item.approved_folder : item.folder, file_name: `${item.name}.${ext}`, versions, origin: "upload", state,
    kind: item.kind, signed_version: state === "Approved" ? versions : null, user_version: `${versions}.0`, out_version: null, tags: extra.tags || [], content_area: "",
    accepted_by: ["Accepted", "Approved"].includes(state) ? "gverma" : null, accepted_at: ["Accepted", "Approved"].includes(state) ? D("12-10") : null, accepted_note: null, accepted_evidence: null,
    archived_by: null, archived_at: null, deleted_by: null, deleted_at: null, checked_in_at: D("12-08"), checked_in_by: extra.by || "gverma",
    checked_out_by: extra.checkedOut ? extra.checkedOut : null, checked_out_at: extra.checkedOut ? D("12-27") : null, created_by: extra.by || "gverma", created_at: D("10-02"),
    modified_by: extra.by || "gverma", modified_at: D("12-20"), stored: true, link_url: "", link_project: null, link_document: null, link_item: null,
    description: extra.description || `${item.name} for ${p.name}.`, is_link: false, title: item.name, no_file: false, scanned_by: "ClamAV", scanned_at: D("12-20"),
    history: Array.from({ length: versions }, (_, i) => ({ version: i + 1, at: D(`1${i}-0${2 + i}`), by: extra.by || "gverma", action: i ? "checked in" : "uploaded", comment: i ? "Comments from the review" : "First version" })) };
  p.documents.push(d); return d;
}

// ---------------------------------------------------------------- the three projects
const master = project({ name: "Master Demo Project", purpose: "strategy", description: "Protea Insurance's enterprise transformation: digital claims, one policy platform, fraud scoring. Every tab filled in: the project every screen of the demo shows.",
  doneUpTo: "E", current: "F", sponsor: { name: "Naledi Dlamini", role: "Chief Executive", contact: "naledi.dlamini@protea.example", asks: ["One-day glass claims", "Half of service on digital channels"], notes_html: "" },
  scope: { breadth: "Enterprise", depth: "Segment", domains: ["Business", "Data", "Application", "Technology"], start: "2026-09-01", end: "2028-09-30", horizon: "2028", notes: "Life products are out of scope." } });
const claims = project({ name: "Claims Modernisation", purpose: "portfolio", description: "Digital first notice of loss and fraud scoring for the claims segment.", doneUpTo: "A", current: "B",
  sponsor: { name: "Thandi Mokoena", role: "Head of Claims", contact: "thandi.mokoena@protea.example", asks: ["40% of claims lodged digitally"], notes_html: "" },
  scope: { breadth: "Segment", depth: "Capability", domains: ["Business", "Application"], start: "2026-11-01", end: "2027-11-30", horizon: "2027", notes: "" } });
const cloudp = project({ name: "Cloud Migration 2027", purpose: "solution", description: "Move the remaining workloads from the Midrand data centre to Azure South Africa.", doneUpTo: "P", current: "A",
  sponsor: { name: "Sipho Ndlovu", role: "Chief Information Officer", contact: "sipho.ndlovu@protea.example", asks: ["Midrand lease not renewed"], notes_html: "" },
  scope: { breadth: "Capability", depth: "Detailed", domains: ["Technology"], start: "2027-01-05", end: "2027-12-15", horizon: "2027", notes: "Data stays in South Africa." } });
export const projects = [master, claims, cloudp];

const mid = (n) => S.models.find((m) => m.name === n).id;
master.models = [{ id: mid("Master Demo Model"), how: "added", role: "baseline", role_seq: 1, home: true }];
claims.models = [{ id: mid("Claims Modernisation: Baseline"), how: "added", role: "baseline", role_seq: 1, home: false }, { id: mid("Claims Modernisation: Target"), how: "derived", role: "target", role_seq: 1, home: true }];
cloudp.models = [{ id: mid("Cloud Migration Landscape"), how: "added", role: "baseline", role_seq: 1, home: true }];
master.members = [["gverma", "project-admin"], ["jbotha", "lead-architect"], ["tmokoena", "architect"], ["sndlovu", "architect"], ["apatel", "stakeholder"], ["pvdmerwe", "stakeholder"]]
  .map(([username, role]) => ({ username, role, added_by: "admin", added_at: D("09-01") }));
claims.members = [["tmokoena", "project-admin"], ["nkhumalo", "architect"], ["gverma", "lead-architect"]].map(([username, role]) => ({ username, role, added_by: "admin", added_at: D("11-01") }));
cloudp.members = [["sndlovu", "project-admin"], ["gverma", "architect"]].map(([username, role]) => ({ username, role, added_by: "admin", added_at: D("12-20") }));
master.signoff = [{ phase: "", username: "pvdmerwe" }, { phase: "A", username: "pvdmerwe" }, { phase: "F", username: "jbotha" }];
master.principles = [
  ["BP-01", "Reuse before buy before build", "Prefer what we have, then what we can buy, and build last.", "Each new system costs about R2m a year to run.", "Every proposal shows the reuse options it considered.", "Business"],
  ["DP-01", "Data is an asset with an owner", "Every data object has a named owner.", "POPIA accountability.", "No data object without an owner in the repository.", "Data"],
  ["AP-01", "Digital channels share one service layer", "Every channel calls the same services.", "One answer to the customer.", "No channel-specific business logic.", "Application"],
  ["TP-01", "Cloud first, not cloud only", "New workloads go to the cloud unless a rule keeps them on premises.", "Elastic cost and resilience.", "On-premises hosting needs a dispensation.", "Technology"],
].map(([code, name, statement, rationale, implications, area], i) => ({ id: i + 1, code, name, statement, rationale, implications, library_id: null, area, created_by: "gverma",
  inherited_from: null, mandatory: i < 2, from_base: false, guid: S.guid(), origin_guid: null, refines: null }));
master.goals = [{ id: 1, name: "Settle simple claims in one day", description: "80% of glass and minor motor claims within 24 hours",
  outcomes: [{ id: 11, name: "Glass claims settled straight through", description: "", measure: "Share settled with no person", target_date: "2027-12-31" }] },
{ id: 2, name: "Retire the legacy policy system", description: "Every product on the new platform", outcomes: [{ id: 21, name: "PAS-90 switched off", description: "", measure: "Products on PAS-90", target_date: "2028-09-30" }] }];
master.key_questions = [
  ["Which claims can be settled with no person involved?", "Glass and minor motor claims under R8,000: about 31% of volume.", "accepted"],
  ["Can PAS-90 be switched off before vendor support ends?", "Yes, if wave 2 starts by January 2028.", "accepted"],
  ["What does fraud scoring save each year?", "R18m to R26m, from the pilot.", "answered"],
  ["Do brokers accept the new commission statements?", "", "open"],
].map(([question, approach, status], i) => ({ id: i + 1, id_guid: S.guid(), sort_order: i + 1, question, asked_by: "pvdmerwe", approach, template_key: null, status,
  accepted_at: status === "accepted" ? D("12-12") : null, accept_note: null, accept_recorded_by: status === "accepted" ? "gverma" : null, evidence: null, evidence_name: null, events: [], links: [], views: [] }));
master.stakeholders = [
  ["Naledi Dlamini", "Chief Executive", "Executive", "High", "High", "Cost ratio and growth"], ["Pieter van der Merwe", "Chief Financial Officer", "Executive", "High", "High", "The R63m budget"],
  ["Thandi Mokoena", "Head of Claims", "Business", "Medium", "High", "Settlement times and staff"], ["Sipho Ndlovu", "Chief Information Officer", "IT", "High", "High", "Migration risk"],
  ["Ayesha Patel", "Chief Risk Officer", "Risk", "High", "Medium", "POPIA and conduct"], ["Broker Council", "Brokers", "External", "Medium", "Medium", "Commission changes"],
  ["Contact Centre staff", "Staff", "Business", "Low", "High", "Jobs and new tools"],
].map(([name, role, category, power, interest, concern]) => ({ id: S.guid(), name, role, category, power, interest, class: power === "High" && interest === "High" ? "Manage closely" : power === "High" ? "Keep satisfied" : interest === "High" ? "Keep informed" : "Monitor",
  concerns: concern, concern, notes: [], username: null }));
master.governance = [["Duck Creek as the new policy platform", "Approved"], ["WhatsApp through Clickatell, not a direct Meta integration", "Approved"],
  ["Dispensation: PAS-90 stays on premises until decommission", "Dispensation"], ["Commission engine replaced by SAP, not rebuilt", "Approved"]]
  .map(([title, outcome], i) => ({ id: S.guid(), number: `AD-0${i + 1}`, kind: outcome === "Dispensation" ? "Dispensation" : "Decision", title, outcome, status: "closed", raised_by: "gverma", raised_at: D(`1${i % 3}-1${i}`) }));
// the master project's documents: one for each deliverable of phases P to F, in every state the DMS has
const its = (p, ph) => p.items.filter((i) => i.phase === ph && i.chosen);
["P", "A", "B", "C", "D", "E"].forEach((ph, k) => its(master, ph).slice(0, 3).forEach((it, j) => doc(master, it, k < 2 ? "Approved" : j === 0 ? "Accepted" : STATES[(k + j) % 4], { tags: [`phase ${ph}`] })));
its(master, "F").slice(0, 2).forEach((it, j) => doc(master, it, j ? "Draft" : "In review", { tags: ["phase F"] }));
const out = master.documents.find((d) => d.state === "Draft"); if (out) { out.state = "Draft"; out.checked_out_by = "sndlovu"; out.checked_out_at = D("12-28"); }
its(master, "G").slice(0, 1).forEach((it) => doc(master, it, "Rejected", { tags: ["phase G"], description: "Sent back: the scope of wave 2 is not agreed." }));
its(claims, "A").slice(0, 2).forEach((it) => doc(claims, it, "Approved", { by: "tmokoena" }));
its(claims, "B").slice(0, 1).forEach((it) => doc(claims, it, "Draft", { by: "nkhumalo" }));

// ---------------------------------------------------------------- shapes
export const projectOf = (id) => projects.find((p) => p.id === id || p.name.toLowerCase() === String(id).toLowerCase()) || fail(404, `No project '${id}'.`);
const docOf = (p, id) => p.documents.find((d) => d.id === id) || fail(404, "No such document.");
const live = (p) => p.documents.filter((d) => !d.archived_at && !d.deleted_at);
function completion(p) { const st = p.steps.filter((s) => !s.removed); const done = Object.keys(p.phases_done).length; const total = LIB.phases.length;
  return { percent: Math.round(100 * done / total), done, total, completed_at: null, completed_by: null, phases: total, phases_done: done, steps: st.length, steps_done: st.filter((s) => s.done_at).length }; }
const ITER = [["full", "Full cycle", ["P", "A", "B", "C", "D", "E", "F", "G", "H"], "Every phase, Preliminary to H."], ["capability", "Architecture Capability iteration", ["P", "A"], "Establishes or changes the architecture capability."],
  ["development", "Architecture Development iteration", ["B", "C", "D"], "Develops the architecture: phases B to D."], ["transition", "Transition Planning iteration", ["E", "F"], "Plans the transition: phases E and F."],
  ["governance", "Architecture Governance iteration", ["G", "H"], "Governs the implementation: phases G and H."]];
export function listing(p) {
  return { id: p.id, name: p.name, purpose: p.purpose, description: p.description, cycle: p.cycle, status: p.status, repo_state: p.repo_state, created_by: p.created_by, is_test_data: false,
    is_library: false, reference_items: 0, created_at: p.created_at, parent_name: null, parent_id: null, base_id: null, my_roles: ["project-admin"], people: p.members.length,
    models: p.models.length, items: p.items.filter((i) => i.chosen).length, documents: live(p).length, completion: completion(p) };
}
function detail(p, show = []) {
  const docs = p.documents.filter((d) => (!d.archived_at || show.includes("archived")) && (!d.deleted_at || show.includes("deleted"))).map(({ history, ...d }) => d);
  const models = p.models.map((pm) => { const m = S.models.find((x) => x.id === pm.id); const par = m.parent && S.models.find((x) => x.id === m.parent); const src = m.source && S.models.find((x) => x.id === m.source);
    return { id: m.id, name: m.name, kind: m.kind, copy_state: null, has_parent: !!par, parent_model_id: par ? par.id : null, parent_name: par ? par.name : null, parent_model_name: par ? par.name : null,
      source_model_name: src ? src.name : null, source_model_kind: src ? src.kind : null, source_tag_name: null, metamodel_name: m.metamodel_name, how: pm.how, role: pm.role, role_seq: pm.role_seq, home: pm.home }; });
  return { name: p.name, purpose: p.purpose, description: p.description, cycle: p.cycle, status: p.status, repo_state: p.repo_state, repo_note: "", created_by: p.created_by, created_at: p.created_at,
    id: p.id, me: S.ME, parent_id: null, parent_name: null, my_roles: ["project-admin", "super-admin"], may_admin: true, may_contribute: true, may_undo: true, may_manage: true, may_plan: true,
    members: p.members, signoff: p.signoff, models, scenario_planning: 0, monte_carlo: 0, agile: null, plan: 0, principles: p.principles, phases_done: p.phases_done, base_kind: "", base_chain: [],
    base_offers: 0, principle_area_list: ["Business", "Data", "Application", "Technology"], principle_areas: ["Business", "Data", "Application", "Technology"], is_super: true,
    phases: LIB.phases.map((x) => ({ code: x.code, name: x.name, workspace: x.workspace })), steps: p.steps, items: p.items, libraries: [{ id: "lib-eax", name: "EA Explorer's templates", kind: "eax", state: "ready", shared: true }],
    templates: {}, class_templates: {}, documents: docs, virus_scan: { on: true, chosen: false }, hidden_documents: { archived: p.documents.filter((d) => d.archived_at && !d.deleted_at).length, deleted: p.documents.filter((d) => d.deleted_at).length },
    signoff_quorum: null, document_tags: [...new Set(p.documents.flatMap((d) => d.tags))].sort((x, y) => x.localeCompare(y)), folders: [...new Set(p.items.map((i) => i.folder))].sort((x, y) => String(x).localeCompare(String(y))),
    scope: p.scope, sponsor: p.sponsor, notes_html: "", goals_notes_html: "", home_model: (p.models.find((m) => m.home) || {}).id || null, finished_at: null, finished_by: null, finish_note: "",
    frozen: false, merged_into: null, template: { code: "togaf-adm", name: "TOGAF ADM", icon: "🏛", finish: "" }, children: [], goals: p.goals, pending_goals: [], views: [],
    key_questions: p.key_questions, placeholder_views: [], template_checks: null, placeholder_file_types: [], model_types: ["Capability", "Application Component", "Business Process"],
    signoffs: p.documents.filter((d) => d.state === "In review").map((d) => ({ id: `so-${d.id}`, document: d.id, file_name: d.file_name, state: "open", asked_by: "gverma", asked_at: D("12-26"),
      signers: p.signoff.map((s) => ({ username: s.username, decision: null })), mine: true })),
    project_files: [], stakeholders: p.stakeholders, is_library: false, completion: completion(p), may_finish: true,
    iteration: { code: "full", name: "Full cycle", phases: ITER[0][2], label: "Full cycle", chosen: false, by: null, at: null, frozen_phases: [], may_change: true },
    iteration_history: [], iterations: ITER.map(([code, name, phases, about]) => ({ code, name, phases, about })) };
}

// ---------------------------------------------------------------- routes
on("GET", "/api/v1/projects", () => ({ projects: projects.map(listing), may_create: true, setup: { done: true, confirmed: true, offered: 1, done_by: "admin", done_at: D("09-01") }, may_manage: true }));
on("GET", "/api/v1/projects/([^/]+)", ({ params, query }) => detail(projectOf(params[0]), (query.get("show") || "").split(",")));
on("GET", "/api/v1/projects/([^/]+)/documents", ({ params, query }) => detail(projectOf(params[0]), (query.get("show") || "").split(",")).documents);
on("GET", "/api/v1/projects/([^/]+)/documents/([^/]+)/(history|versions)", ({ params }) => { const d = docOf(projectOf(params[0]), params[1]);
  return d.history.slice().reverse().map((h) => ({ version: h.version, at: h.at, by: h.by, by_user: h.by, action: h.action, note: h.comment, comment: h.comment, file_name: d.file_name, size: 24576 + h.version * 1024 })); });
const fileOf = (p, d, v) => ({ __file: true, type: "text/plain", content: `${d.title}\n${"=".repeat(d.title.length)}\n\n${d.description}\n\nProject: ${p.name}\nVersion ${v || d.versions}, ${d.state}.\n\n(This file is made by the demo: on a real installation it is the document Documents keeps.)\n` });
on("GET", "/api/v1/projects/([^/]+)/documents/([^/]+)/file", ({ params, query }) => { const p = projectOf(params[0]); return fileOf(p, docOf(p, params[1]), query.get("version")); });
on("GET", "/api/v1/projects/([^/]+)/documents/([^/]+)/versions/([0-9]+)", ({ params }) => { const p = projectOf(params[0]); return fileOf(p, docOf(p, params[1]), params[2]); });
const evt = (d, action, comment) => d.history.push({ version: d.versions, at: S.now(), by: S.ME, action, comment: comment || "" });
on("POST", "/api/v1/projects/([^/]+)/documents/([^/]+)/checkout", ({ params }) => { const d = docOf(projectOf(params[0]), params[1]);
  if (d.checked_out_by) fail(409, `${d.file_name} is checked out to ${d.checked_out_by} already.`); d.checked_out_by = S.ME; d.checked_out_at = S.now(); evt(d, "checked out"); return { ok: true, document: d.id }; });
on("POST", "/api/v1/projects/([^/]+)/documents/([^/]+)/undo-checkout", ({ params }) => { const d = docOf(projectOf(params[0]), params[1]); d.checked_out_by = null; d.checked_out_at = null; evt(d, "check-out undone"); return { ok: true }; });
on("POST", "/api/v1/projects/([^/]+)/documents/([^/]+)/checkin", ({ params, body }) => { const d = docOf(projectOf(params[0]), params[1]);
  d.versions += 1; d.user_version = `${d.versions}.0`; d.checked_out_by = null; d.checked_out_at = null; d.checked_in_at = S.now(); d.checked_in_by = S.ME; d.modified_at = S.now(); d.modified_by = S.ME;
  if (["Approved", "Accepted", "Rejected"].includes(d.state)) d.state = "Draft"; evt(d, "checked in", body && body.get ? body.get("comment") : ""); return { ok: true, version: d.versions, message: `Version ${d.versions} checked in.` }; });
on("POST", "/api/v1/projects/([^/]+)/documents/([^/]+)/accept", ({ params, body }) => { const d = docOf(projectOf(params[0]), params[1]);
  d.state = "Accepted"; d.accepted_by = S.ME; d.accepted_at = S.now(); d.accepted_note = body && body.get ? body.get("note") : ""; evt(d, "accepted", d.accepted_note); return { ok: true, state: d.state }; });
on("POST", "/api/v1/projects/([^/]+)/documents/([^/]+)/signoff", ({ params }) => { const d = docOf(projectOf(params[0]), params[1]); d.state = "In review"; evt(d, "sent for sign-off"); return { ok: true, state: d.state }; });
on("POST", "/api/v1/projects/([^/]+)/signoffs/([^/]+)/(decide|record)", ({ params, body }) => { const p = projectOf(params[0]); const d = docOf(p, params[1].replace(/^so-/, ""));
  const yes = !body || body.decision !== "reject" && body.decision !== "rejected" && body.approve !== false; d.state = yes ? "Approved" : "Rejected"; d.signed_version = yes ? d.versions : null; evt(d, yes ? "signed off" : "rejected", body && body.note);
  return { ok: true, state: d.state }; });
on("POST", "/api/v1/projects/([^/]+)/documents/([^/]+)/tags", ({ params, body }) => { const d = docOf(projectOf(params[0]), params[1]); d.tags = (body && body.tags) || []; return { ok: true, tags: d.tags }; });
on("POST", "/api/v1/projects/([^/]+)/documents/([^/]+)/(title|kind|content-area)", ({ params, body }) => { const d = docOf(projectOf(params[0]), params[1]);
  if (params[2] === "title") d.title = body.title; if (params[2] === "kind") d.kind = body.kind; return { ok: true }; });
on("POST", "/api/v1/projects/([^/]+)/documents/([^/]+)/(archive|delete)", ({ params, body }) => { const d = docOf(projectOf(params[0]), params[1]); const undo = body && body.undo;
  if (params[2] === "archive") { d.archived_at = undo ? null : S.now(); d.archived_by = undo ? null : S.ME; } else { d.deleted_at = undo ? null : S.now(); d.deleted_by = undo ? null : S.ME; } return { ok: true }; });
on("POST", "/api/v1/projects/([^/]+)/items/([^/]+)/documents", ({ params, body }) => { const p = projectOf(params[0]); const it = p.items.find((i) => i.id === params[1]) || fail(404, "No such deliverable.");
  const f = body && body.get ? body.get("file") : null; const d = doc(p, it, "Draft", { versions: 1 }); if (f && f.name) d.file_name = f.name; d.created_at = S.now(); d.modified_at = S.now(); return { ok: true, document: d.id, id: d.id }; });
on("POST", "/api/v1/projects/([^/]+)/items/([^/]+)/(choose|not-needed)", ({ params, body }) => { const p = projectOf(params[0]); const it = p.items.find((i) => i.id === params[1]) || fail(404, "No such deliverable.");
  if (params[2] === "choose") it.chosen = !!(body && body.chosen !== false); else { it.not_needed_reason = body && body.reason; it.not_needed_by = S.ME; it.not_needed_at = S.now(); it.chosen = false; } return { ok: true }; });
on("POST", "/api/v1/projects/([^/]+)/steps/([0-9]+)/done", ({ params, body }) => { const p = projectOf(params[0]); const s = p.steps.find((x) => String(x.id) === params[1]) || fail(404, "No such step.");
  const done = !body || body.done !== false; s.done_at = done ? S.now() : null; s.done_by = done ? S.ME : null; s.events.push({ at: S.now(), by: S.ME, action: done ? "done" : "undone", note: null }); return { ok: true, step: s }; });
on("POST", "/api/v1/projects/([^/]+)/phases/([^/]+)", ({ params, body }) => { const p = projectOf(params[0]);
  if (!body || body.complete !== false) p.phases_done[params[1]] = { by: S.ME, at: S.now(), note: (body && body.note) || "" }; else delete p.phases_done[params[1]]; return { ok: true, phases_done: p.phases_done }; });
on("GET", "/api/v1/projects/([^/]+)/key-questions", ({ params }) => ({ questions: projectOf(params[0]).key_questions, placeholders: [], file_types: [] }));
on("GET", "/api/v1/projects/([^/]+)/stakeholders", ({ params }) => projectOf(params[0]).stakeholders);
on("GET", "/api/v1/projects/([^/]+)/principles", ({ params }) => projectOf(params[0]).principles);
on("GET", "/api/v1/projects/([^/]+)/governance", ({ params }) => projectOf(params[0]).governance);
on("PUT", "/api/v1/projects/([^/]+)/people", ({ params, body }) => { const p = projectOf(params[0]); if (body && body.members) p.members = body.members.map((m) => ({ ...m, added_by: S.ME, added_at: S.now() }));
  if (body && body.signoff) p.signoff = body.signoff; return detail(p); });
const ROLE_NAMES = { "project-admin": "Project Admin", "lead-architect": "Lead Architect", "project-manager": "Project Manager", architect: "Architect", "model-admin": "Model Admin",
  "model-sub-admin": "Model Sub Admin", stakeholder: "Stakeholder" };
on("GET", "/api/v1/projects/library", () => ({ purposes: LIB.purposes, phases: LIB.phases.map((x) => ({ ...x, inputs: "" })),
  steps: LIB.steps.map((x, i) => ({ id: i + 1, ...x, marking: "Kept", note: "" })), items: LIB.items.map((x) => ({ ...x, default_pick: x.default, work_folder: x.folder, approved_folder: `${x.folder}/Approved`, templates: "" })),
  folders: LIB.folders, templates: [], principles: [], views: [], item_templates: {}, template_index: {},
  project_templates: LIB.project_templates.map((t) => ({ code: t.code, name: t.name, icon: t.icon, description: t.description, spec: t, builtin: true, retired: false, modified_by: "admin", modified_at: D("09-01") })),
  model_roles: { current: "Current state", target: "Target state", transition: "Transition state", scenario: "Scenario", reference: "Reference", "working-copy": "Working copy" },
  roles: Object.entries(ROLE_NAMES).map(([code, name]) => ({ code, name })), org_base: "org-base",
  libraries: [{ id: "lib-eax", name: "EA Explorer's templates", kind: "eax", state: "ready", shared: true, items: LIB.items.length, steps: LIB.steps.length, created_by: "admin" }],
  setup: { done: true, confirmed: true, offered: 1, done_by: "admin", done_at: D("09-01") }, may_manage: true, folder_files: [],
  download: { togaf: "https://publications.opengroup.org/i094", togaf_title: "The TOGAF Standard, 10th Edition: Template Deliverables (The Open Group I094)" } }));
on("GET", "/api/v1/projects/bases", () => []);
on("GET", "/api/v1/projects/library/template-setup", () => ({ done: true, confirmed: true, offered: 1, libraries: [{ id: "lib-eax", name: "EA Explorer's templates", shared: true, state: "ready" }] }));
