// Model content (D1329): entity types, entities, relationships, data entry, the entity page, the graph and history, in
// the shapes of repository.py and content.py; writes change the model in memory and are kept as uncommitted changes
// until committed (changes.js).
import { on, fail, model, modelOut, typeOf, typeOut, relTypeOut, S } from "./server.js";

const dom = (t) => S.MM.domains.find((d) => d.id === t.domain_id);
export const entityOf = (m, id) => m.ents.find((e) => e.id === id || e.display_id === id || e.name.toLowerCase() === String(id).toLowerCase())
  || fail(404, `No entity '${id}' in model '${m.name}'.`);
const isAllowed = (s, r, t) => S.MM.allowed.some((a) => a.source === s && a.rel === r && a.target === t);
export function locked(m) { if (m.is_locked) fail(409, `${m.name} is locked: it is kept as it is. Copy it to change it (Create a model from this).`); }
export const pickValues = (a) => (a.pick_list_id ? (S.MM.pickLists.find((p) => p.id === a.pick_list_id)?.values || []) : []);

export function attrsOf(t) {
  return t.attributes.map((ia) => ({ item_id: ia.item_id, attribute_id: ia.attr.id, code: ia.attr.code, name: ia.attr.name, description: ia.attr.description,
    column_name: ia.attr.column_name, data_type: ia.attr.data_type, data_type_name: ia.attr.data_type.replace("_", " "), unit: ia.attr.unit, is_required: ia.is_required,
    section: ia.section || "General", default_value: null, help_text: null, pick_list_id: ia.attr.pick_list_id, inherited: false, retired: false,
    quality_weight: ia.is_required ? 3 : 1, pick_list: ia.attr.pick_list, pick_list_values: pickValues(ia.attr) }));
}
function rulesOf(t) {
  return S.MM.rules.filter((r) => !r.type || r.type === t.code).map((r) => ({ id: r.id, rule_type_code: r.rule, field_name: ["Name", "Description"].includes(r.attr) ? r.attr.toLowerCase() : null,
    attribute_code: r.attr, field: r.attr, rule: r.rule.replace("_", " "), param1: r.p1, param2: r.p2, severity: r.severity, message: r.message, all_types: !r.type }));
}
export function checks(m, e) {
  const t = typeOf(e.type); const out = [];
  for (const a of t.attributes) if (a.is_required && (e.values[a.attr.code] === undefined || e.values[a.attr.code] === "")) out.push({ rule: "mandatory", field: a.attr.name, code: a.attr.code, severity: "warning", message: `${a.attr.name} is required.` });
  if (!e.description) out.push({ rule: "mandatory", field: "Description", code: "description", severity: "warning", message: "It has no description." });
  return out;
}
const relCount = (m, e) => m.rels.filter((r) => r.source === e.id || r.target === e.id).length;
export function rowOut(m, e) {
  const p = e.parent && m.ents.find((x) => x.id === e.parent); const c = checks(m, e);
  return { id: e.id, display_id: e.display_id, name: e.name, description: e.description, status: e.status, parent_id: p ? p.id : null, parent_name: p ? p.name : null,
    modified_at: e.modified_at, modified_by: e.modified_by, row_version: e.history.length, created_mm_version: 4, modified_mm_version: 4, relationship_count: relCount(m, e),
    values: { ...e.values }, errors: c.filter((x) => x.severity === "error").length, warnings: c.filter((x) => x.severity !== "error").length,
    messages: c.map((x) => x.message), checks: c };
}
export function entityDetail(m, e) {
  const t = typeOf(e.type); const p = e.parent && m.ents.find((x) => x.id === e.parent); const warnings = checks(m, e);
  const attributes = attrsOf(t).map((a) => ({ code: a.code, name: a.name, section: a.section, data_type: a.data_type, data_type_name: a.data_type_name, unit: a.unit,
    is_required: a.is_required, value: e.values[a.code] === undefined ? null : String(e.values[a.code]), ref_id: null, ref_type: null, override: null,
    pick_list_values: a.pick_list_values, warnings: warnings.filter((w) => w.code === a.code) }));
  const rels = m.rels.filter((r) => r.source === e.id || r.target === e.id).map((r) => {
    const out = r.source === e.id; const o = m.ents.find((x) => x.id === (out ? r.target : r.source)); const rt = S.MM.rtByCode[r.type]; const ot = typeOf(o.type);
    return { id: r.id, relationship_type_id: rt.id, relationship_type: rt.name, relationship_type_code: rt.code, verb: rt.verb, category: rt.category, direction: out ? "outgoing" : "incoming",
      other_id: o.id, other_display_id: o.display_id, other_name: o.name, other_type: ot.name, other_type_id: ot.id, other_colour: ot.colour, name: null, status: "active",
      modified_at: r.modified_at, modified_by: r.modified_by, allowed: out ? isAllowed(e.type, r.type, o.type) : isAllowed(o.type, r.type, e.type), values: r.values || {} };
  }).sort((a, b) => (a.direction < b.direction ? 1 : -1) || a.other_name.localeCompare(b.other_name));
  const allowed = [...S.MM.allowed.filter((a) => a.source === e.type).map((a) => ({ direction: "outgoing", relationship_type: a.rel, verb: S.MM.rtByCode[a.rel].verb, other_type_id: S.MM.tByCode[a.target].id, other_type: S.MM.tByCode[a.target].name })),
    ...S.MM.allowed.filter((a) => a.target === e.type).map((a) => ({ direction: "incoming", relationship_type: a.rel, verb: S.MM.rtByCode[a.rel].verb, other_type_id: S.MM.tByCode[a.source].id, other_type: S.MM.tByCode[a.source].name }))];
  const mo = modelOut(m);
  return { id: e.id, display_id: e.display_id, name: e.name, description: e.description, status: e.status, tags: e.tags || [], entity_type: t.name, entity_type_code: t.code,
    entity_type_id: t.id, domain: dom(t).name, colour: t.colour, entity_type_status: "active", parent_id: p ? p.id : null, parent_name: p ? p.name : null,
    created_at: e.created_at, created_by: e.created_by, modified_at: e.modified_at, modified_by: e.modified_by, row_version: e.history.length, created_mm_version: 4, modified_mm_version: 4,
    content_areas: [], type_areas: [], repository_area: t.repository_default || "",
    model: { id: mo.id, name: mo.name, kind: mo.kind, kind_name: mo.kind_name, version_label: null, is_locked: mo.is_locked, source_model_id: mo.source_model_id,
      source_model_name: mo.source_model_name, parent_model_id: mo.parent_model_id, parent_model_name: mo.parent_model_name },
    lineage: { copied_from: null, copied_from_guid: null, type_from: null, copies: [] }, attributes, warnings, relationships: rels,
    children: m.ents.filter((c) => c.parent === e.id).map((c) => ({ id: c.id, display_id: c.display_id, name: c.name })), allowed, saved_warnings: [] };
}
function listRow(m, e) {
  const t = typeOf(e.type); const p = e.parent && m.ents.find((x) => x.id === e.parent);
  return { id: e.id, display_id: e.display_id, name: e.name, description: (e.description || "").slice(0, 300), entity_type: t.name, entity_type_id: t.id, domain: dom(t).name,
    colour: t.colour, parent_name: p ? p.name : null, status: e.status, relationship_count: relCount(m, e), modified_at: e.modified_at, modified_by: e.modified_by };
}
export function relOut(m, r) {
  const s = m.ents.find((x) => x.id === r.source), t = m.ents.find((x) => x.id === r.target); const rt = S.MM.rtByCode[r.type];
  return { id: r.id, relationship_type: rt.name, relationship_type_code: rt.code, verb: rt.verb, source_id: s.id, source_display_id: s.display_id, source_name: s.name,
    source_type: typeOf(s.type).name, source_colour: typeOf(s.type).colour, target_id: t.id, target_display_id: t.display_id, target_name: t.name, target_type: typeOf(t.type).name,
    target_colour: typeOf(t.type).colour, name: null, status: "active", allowed: isAllowed(s.type, r.type, t.type), values: r.values || {} };
}
const typeFull = (m, t) => ({ ...typeOut(t, m), attributes: attrsOf(t), rules: rulesOf(t),
  outgoing: S.MM.allowed.filter((a) => a.source === t.code).map((a) => ({ id: a.id, relationship_type: a.rel, relationship_type_id: S.MM.rtByCode[a.rel].id, verb: S.MM.rtByCode[a.rel].verb,
    other_type_id: S.MM.tByCode[a.target].id, other_type: S.MM.tByCode[a.target].name, note: a.note, source_multiplicity: null, target_multiplicity: null, attributes: [] })),
  incoming: S.MM.allowed.filter((a) => a.target === t.code).map((a) => ({ id: a.id, relationship_type: a.rel, relationship_type_id: S.MM.rtByCode[a.rel].id, verb: S.MM.rtByCode[a.rel].verb,
    other_type_id: S.MM.tByCode[a.source].id, other_type: S.MM.tByCode[a.source].name, note: a.note, source_multiplicity: null, target_multiplicity: null, attributes: [] })) });
const formOf = (m, t) => ({ model: { id: m.id, name: m.name, is_locked: m.is_locked, kind: m.kind }, entity_type: typeOut(t, m), retired: false,
  attributes: attrsOf(t).map((a) => ({ ...a, section: a.section || "General" })), rules: rulesOf(t), quality_bands: [],
  fields: [{ code: "name", name: "Name", required: true }, { code: "description", name: "Description" }, { code: "parent", name: "Part of (parent)" }, { code: "tags", name: "Tags" }] });
const table = (m, t) => ({ entity_type: typeOut(t, m), columns: attrsOf(t).map((a) => ({ code: a.code, name: a.name, data_type: a.data_type, unit: a.unit, is_required: a.is_required, section: a.section })),
  rows: m.ents.filter((e) => e.type === t.code).sort((a, b) => a.display_id.localeCompare(b.display_id)).map((e) => rowOut(m, e)), rules: rulesOf(t).length });

// ---------------------------------------------------------------- reads
on("GET", "/api/v1/models/library", ({ query }) => S.models.filter((m) => (m.kind === "template" || m.kind === "reference") && (query.get("withdrawn") || m.library_state !== "withdrawn")).map((m) => {
  const by = {}; m.ents.forEach((e) => { by[e.type] = (by[e.type] || 0) + 1; });
  const counts = m.kind === "template" ? S.MM.types.filter((t) => !t.is_connector).map((t) => ({ entity_type: t.name, domain: dom(t).name, colour: t.colour, count: 0 }))
    : Object.entries(by).map(([c, n]) => ({ entity_type: typeOf(c).name, domain: dom(typeOf(c)).name, colour: typeOf(c).colour, count: n })).sort((a, b) => b.count - a.count);
  const rels = {}; m.rels.forEach((r) => { rels[r.type] = (rels[r.type] || 0) + 1; });
  return { ...modelOut(m), is_top: m.name === "Root", built_on: m.name === "Root" ? null : m.kind === "template" ? m.name : "ArchiMate 4", counts_by_type: counts,
    relationship_counts: Object.entries(rels).map(([k, n]) => ({ relationship_type: k, count: n })), relationship_type_count: S.MM.relTypes.length,
    domains: S.MM.domains.map((d) => ({ name: d.name, colour: d.colour, types: S.MM.types.filter((t) => t.domain_id === d.id && !t.is_connector).length })) };
}));
on("GET", "/api/v1/models/([^/]+)/entity-types/([^/]+)", ({ params }) => { const m = model(params[0]); return typeFull(m, typeOf(params[1]) || fail(404, "No such entity type.")); });
on("GET", "/api/v1/models/([^/]+)/entity-types/([^/]+)/table", ({ params }) => { const m = model(params[0]); return table(m, typeOf(params[1]) || fail(404, "No such entity type.")); });
on("GET", "/api/v1/models/([^/]+)/forms/([^/]+)", ({ params }) => { const m = model(params[0]); return formOf(m, typeOf(params[1]) || fail(404, "No such entity type.")); });
on("GET", "/api/v1/models/([^/]+)/entry/([^/]+)", ({ params }) => { const m = model(params[0]); const t = typeOf(params[1]) || fail(404, "No such entity type."); return { ...formOf(m, t), rows: table(m, t).rows }; });
on("GET", "/api/v1/models/([^/]+)/entity-list", ({ params, query }) => {
  const m = model(params[0]); const t = query.get("type") && typeOf(query.get("type"));
  return m.ents.filter((e) => !t || e.type === t.code).map((e) => listRow(m, e)).slice(0, Number(query.get("limit") || 2000));
});
on("GET", "/api/v1/models/([^/]+)/entity-picker", ({ params, query }) => {
  const m = model(params[0]); const q = (query.get("q") || "").toLowerCase(); const ts = query.getAll("type").map((x) => typeOf(x)?.code).filter(Boolean);
  return m.ents.filter((e) => (!q || e.name.toLowerCase().includes(q) || e.display_id.toLowerCase().startsWith(q)) && (!ts.length || ts.includes(e.type)))
    .sort((a, b) => (b.name.toLowerCase() === q) - (a.name.toLowerCase() === q) || a.name.localeCompare(b.name)).slice(0, 50)
    .map((e) => ({ id: e.id, display_id: e.display_id, name: e.name, entity_type: typeOf(e.type).name, entity_type_id: typeOf(e.type).id, colour: typeOf(e.type).colour, status: e.status }));
});
on("GET", "/api/v1/models/([^/]+)/entities/([^/]+)", ({ params }) => { const m = model(params[0]); return entityDetail(m, entityOf(m, params[1])); });
on("GET", "/api/v1/models/([^/]+)/entities/([^/]+)/rules", ({ params }) => { const m = model(params[0]); const e = entityOf(m, params[1]); const c = checks(m, e);
  return { entity: { id: e.id, name: e.name }, rules: rulesOf(typeOf(e.type)).map((r) => ({ ...r, passed: !c.some((x) => x.code === r.attribute_code), result: c.some((x) => x.code === r.attribute_code) ? "failed" : "passed" })), warnings: c }; });
on("GET", "/api/v1/models/([^/]+)/entities/([^/]+)/history", ({ params }) => { const m = model(params[0]); const e = entityOf(m, params[1]);
  return { entity: { id: e.id, name: e.name, display_id: e.display_id }, events: e.history.slice().reverse().map((h, i) => ({ id: h.id, at: h.at, by: h.by, operation: h.op === "create" ? "INSERT" : "UPDATE",
    version: e.history.length - i, label: h.what, kind: "entity", item: e.name, changes: h.changes || Object.entries(h.values || {}).map(([k, v]) => ({ field: k, old: null, new: String(v) })) })) }; });
on("GET", "/api/v1/models/([^/]+)/entities/([^/]+)/(decisions|found-in)", () => []);
on("GET", "/api/v1/models/([^/]+)/content/entities/([^/]+)/relationship-options", ({ params }) => {
  const m = model(params[0]); const e = entityOf(m, params[1]); const t = typeOf(e.type);
  const allowed = [...S.MM.allowed.filter((a) => a.source === t.code).map((a) => ({ direction: "outgoing", relationship_type_id: S.MM.rtByCode[a.rel].id, relationship_type: a.rel, verb: S.MM.rtByCode[a.rel].verb,
    other_type_id: S.MM.tByCode[a.target].id, other_type: S.MM.tByCode[a.target].name, colour: S.MM.tByCode[a.target].colour, from_content: false })),
  ...S.MM.allowed.filter((a) => a.target === t.code).map((a) => ({ direction: "incoming", relationship_type_id: S.MM.rtByCode[a.rel].id, relationship_type: a.rel, verb: S.MM.rtByCode[a.rel].verb,
    other_type_id: S.MM.tByCode[a.source].id, other_type: S.MM.tByCode[a.source].name, colour: S.MM.tByCode[a.source].colour, from_content: false }))];
  return { entity: { id: e.id, name: e.name, entity_type: t.name }, allowed, relationship_types: S.MM.relTypes.map((r) => ({ id: r.id, name: r.name, verb: r.verb })),
    entity_types: S.MM.types.filter((x) => !x.is_connector).map((x) => ({ id: x.id, name: x.name, domain: dom(x).name })) };
});
on("GET", "/api/v1/models/([^/]+)/relationship-types", ({ params }) => { const m = model(params[0]);
  return S.MM.relTypes.map((r) => ({ ...relTypeOut(r), allowed_pairs: S.MM.allowed.filter((a) => a.rel === r.code).length, relationship_count: m.rels.filter((x) => x.type === r.code).length, outside_rules: 0 })); });
on("GET", "/api/v1/models/([^/]+)/relationships", ({ params, query }) => { const m = model(params[0]); const t = query.get("type");
  return m.rels.filter((r) => !t || r.type === t || S.MM.rtByCode[r.type].id === t).map((r) => relOut(m, r)); });
on("GET", "/api/v1/models/([^/]+)/content/relationships/([^/]+)", ({ params }) => { const m = model(params[0]); const r = m.rels.find((x) => x.id === params[1]) || fail(404, "No such relationship."); return relOut(m, r); });
on("GET", "/api/v1/models/([^/]+)/metamodel/pick-lists", ({ params }) => { model(params[0]); return S.MM.pickLists.map((p) => ({ id: p.id, code: p.code, name: p.name, values: p.values,
  used_by: S.MM.attrTypes.filter((a) => a.pick_list_id === p.id).map((a) => a.name) })); });
on("GET", "/api/v1/models/([^/]+)/graph", ({ params, query }) => {
  const m = model(params[0]); const depth = Math.max(1, Math.min(Number(query.get("depth") || 1), 6)); const limit = Number(query.get("limit") || 300);
  const focus = query.get("focus") ? entityOf(m, query.get("focus")) : null; const types = query.getAll("type").map((x) => typeOf(x)?.code).filter(Boolean);
  const dir = query.get("direction") || "both"; let ids; const dist = {};
  if (focus) {
    ids = new Set([focus.id]); dist[focus.id] = 0; let front = [focus.id];
    for (let d = 1; d <= depth; d++) {
      const next = [];
      for (const r of m.rels) {
        if ((dir !== "in") && front.includes(r.source) && !ids.has(r.target)) { ids.add(r.target); dist[r.target] = d; next.push(r.target); }
        if ((dir !== "out") && front.includes(r.target) && !ids.has(r.source)) { ids.add(r.source); dist[r.source] = dir === "split" ? -d : d; next.push(r.source); }
      }
      for (const e of m.ents) { if (front.includes(e.parent) && !ids.has(e.id)) { ids.add(e.id); dist[e.id] = d; next.push(e.id); }
        if (front.includes(e.id) && e.parent && !ids.has(e.parent)) { ids.add(e.parent); dist[e.parent] = -d; next.push(e.parent); } }
      front = next;
    }
  } else ids = new Set(m.ents.filter((e) => !types.length || types.includes(e.type)).map((e) => e.id));
  let nodes = m.ents.filter((e) => ids.has(e.id)); const truncated = nodes.length > limit; nodes = nodes.slice(0, limit); const keep = new Set(nodes.map((n) => n.id));
  const edges = [...m.rels.filter((r) => keep.has(r.source) && keep.has(r.target)).map((r) => ({ id: r.id, source: r.source, target: r.target, relationship_type_code: r.type,
    relationship_type: r.type, verb: S.MM.rtByCode[r.type].verb, allowed: true })),
  ...nodes.filter((c) => c.parent && keep.has(c.parent)).map((c) => ({ id: c.id, source: c.parent, target: c.id, relationship_type_code: "Parent", relationship_type: "Parent", verb: "contains", allowed: true }))];
  return { model: m.name, nodes: nodes.map((e) => { const t = typeOf(e.type); return { id: e.id, display_id: e.display_id, name: e.name, entity_type: t.name, entity_type_id: t.id,
    domain: dom(t).name, colour: t.colour, domain_order: dom(t).sort, notation: t.notation, focus: focus ? e.id === focus.id : false, distance: dist[e.id] ?? null }; }),
  edges, truncated, limit, direction: focus ? dir : "both" };
});

// ---------------------------------------------------------------- writes (kept as uncommitted changes)
export function record(m, op, item, what) { m.changes.push({ id: S.guid(), op, item, what, at: S.now(), by: S.ME }); m.modified_at = S.now(); }
function setValues(e, t, values) {
  const changes = [];
  for (const [k, v] of Object.entries(values || {})) {
    const a = t.attributes.find((x) => x.attr.code === k || x.attr.name === k); if (!a) continue;
    const old = e.values[a.attr.code]; const nv = v === "" || v === null ? undefined : (["integer", "decimal", "currency", "percent"].includes(a.attr.data_type) && !Number.isNaN(+v) ? +v : v);
    if (String(old ?? "") !== String(nv ?? "")) { changes.push({ field: a.attr.name, old: old == null ? null : String(old), new: nv == null ? null : String(nv) }); if (nv === undefined) delete e.values[a.attr.code]; else e.values[a.attr.code] = nv; }
  }
  return changes;
}
export function createEntity(m, data, light) {
  locked(m);
  const t = typeOf(data.entity_type) || fail(400, "Choose the entity type.");
  const name = String(data.name || "").trim(); if (!name) fail(400, "Fill in the name.", { fields: ["name"] });
  const e = { id: S.guid(), model: m.id, type: t.code, name, description: data.description || "", values: {}, parent: data.parent ? entityOf(m, data.parent).id : null, status: "active",
    display_id: `${t.id_prefix}-${String(m.ents.length + 1000).padStart(4, "0")}`, tags: data.tags || [], created_at: S.now(), created_by: S.ME, modified_at: S.now(), modified_by: S.ME, history: [] };
  setValues(e, t, data.values); e.history.push({ id: S.guid(), at: S.now(), by: S.ME, op: "create", what: "Created", values: { ...e.values } });
  m.ents.push(e); record(m, "entity.create", `${t.name}: ${e.name}`, "Added");
  return light ? { id: e.id, display_id: e.display_id, name: e.name, saved_warnings: checks(m, e) } : { ...entityDetail(m, e), saved_warnings: checks(m, e) };
}
export function updateEntity(m, e, data, light) {
  locked(m); const t = typeOf(e.type); const changes = [];
  if (data.name !== undefined && data.name !== e.name) { changes.push({ field: "Name", old: e.name, new: data.name }); e.name = String(data.name).trim(); }
  if (data.description !== undefined && data.description !== e.description) { changes.push({ field: "Description", old: e.description, new: data.description }); e.description = data.description; }
  if (data.parent !== undefined) e.parent = data.parent ? entityOf(m, data.parent).id : null;
  if (data.tags !== undefined) e.tags = data.tags;
  changes.push(...setValues(e, t, data.values));
  if (changes.length) { e.modified_at = S.now(); e.modified_by = S.ME; e.history.push({ id: S.guid(), at: S.now(), by: S.ME, op: "update", what: "Changed", changes }); record(m, "entity.update", `${t.name}: ${e.name}`, changes.map((c) => c.field).join(", ")); }
  return light ? { id: e.id, display_id: e.display_id, name: e.name, saved_warnings: checks(m, e) } : { ...entityDetail(m, e), saved_warnings: checks(m, e) };
}
on("POST", "/api/v1/models/([^/]+)/content/entities", ({ params, body }) => createEntity(model(params[0]), body || {}));
on("POST", "/api/v1/models/([^/]+)/content/entities/check", ({ params, body }) => { const m = model(params[0]); const t = typeOf(body.entity_type);
  const draft = { type: t.code, name: body.name, description: body.description, values: body.values || {} }; return { warnings: checks(m, draft), errors: 0 }; });
on("PATCH", "/api/v1/models/([^/]+)/content/entities/([^/]+)", ({ params, body }) => { const m = model(params[0]); return updateEntity(m, entityOf(m, params[1]), body || {}); });
on("DELETE", "/api/v1/models/([^/]+)/content/entities/([^/]+)", ({ params }) => { const m = model(params[0]); locked(m); const e = entityOf(m, params[1]);
  m.ents = m.ents.filter((x) => x.id !== e.id); m.rels = m.rels.filter((r) => r.source !== e.id && r.target !== e.id); record(m, "entity.delete", `${typeOf(e.type).name}: ${e.name}`, "Deleted");
  return { deleted: true, id: e.id, name: e.name }; });
on("POST", "/api/v1/models/([^/]+)/content/entities/([^/]+)/(retire|restore)", ({ params }) => { const m = model(params[0]); locked(m); const e = entityOf(m, params[1]);
  e.status = params[2] === "retire" ? "retired" : "active"; record(m, "entity.status", `${typeOf(e.type).name}: ${e.name}`, e.status === "retired" ? "Retired" : "Restored"); return entityDetail(m, e); });
on("POST", "/api/v1/models/([^/]+)/content/relationships", ({ params, body }) => {
  const m = model(params[0]); locked(m); const s = entityOf(m, body.source), t = entityOf(m, body.target);
  const rt = S.MM.relTypes.find((r) => r.name === body.relationship_type || r.id === body.relationship_type || r.code === body.relationship_type) || fail(400, "Choose the relationship type.");
  const inside = isAllowed(s.type, rt.code, t.type);
  if (!inside && !body.allow_outside) fail(409, `The metamodel does not allow ${typeOf(s.type).name} ${rt.verb} ${typeOf(t.type).name}.`, { outside_metamodel: true });
  const r = { id: S.guid(), model: m.id, type: rt.code, source: s.id, target: t.id, values: body.values || {}, created_at: S.now(), created_by: S.ME, modified_at: S.now(), modified_by: S.ME };
  m.rels.push(r); record(m, "relationship.create", `${s.name} ${rt.verb} ${t.name}`, "Added");
  return { id: r.id, relationship_type: rt.name, outside_metamodel: !inside };
});
on("PATCH", "/api/v1/models/([^/]+)/content/relationships/([^/]+)", ({ params, body }) => { const m = model(params[0]); locked(m); const r = m.rels.find((x) => x.id === params[1]) || fail(404, "No such relationship.");
  if (body.values) r.values = { ...r.values, ...body.values }; record(m, "relationship.update", r.type, "Changed"); return relOut(m, r); });
on("DELETE", "/api/v1/models/([^/]+)/content/relationships/([^/]+)", ({ params }) => { const m = model(params[0]); locked(m); const r = m.rels.find((x) => x.id === params[1]) || fail(404, "No such relationship.");
  m.rels = m.rels.filter((x) => x !== r); record(m, "relationship.delete", r.type, "Deleted"); return { deleted: true }; });
export { modelOut };
