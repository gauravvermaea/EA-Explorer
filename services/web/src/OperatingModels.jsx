// Operating models (Release 17, D1109; owner, 6 Dec 2026: the look agreed on the canvas, then "Please build it I assume
// people will be able to add more of the elements as they see fit in each area"): a tab of the project beside the
// Business Model Canvas and the customer journeys. Any number of operating models, each with states: the current
// state, any number of transitions, the target state. The picture is edited where it stands: every area is a list
// (＋ add, ✎ change, ↑ ↓ move, × remove), lanes have their steps, suppliers, locations, information and systems may
// link to an element of the project's models. Compare with another state: the differences are orange, listed as gaps,
// and the gaps chosen become tasks of the project. Export as PDF, PNG or PowerPoint; save a state as a template.
import { useEffect, useRef, useState } from "react";
import { apiDownload, apiFetch } from "./auth";
import { refreshAll, useApi } from "./ModelViews";
import { liveProjects } from "./ModelMarks";
import "./operating-models.css";   // not OperatingModels.css: two files may not differ only by extension (Windows)

const KINDS = { current: "Current state", transition: "Transition", target: "Target state" };
const STATUSES = { draft: "Draft", agreed: "Agreed" };
// the agreed look: the flow in the middle, teams top left, governance top right, escalation bottom left
const PLACES = {
  value: "om-value", teams: "om-teams", forums: "om-forums", triggers: "om-triggers", lanes: "om-lanes", side: "om-side",
  outputs: "om-outputs", feedback: "om-feedback", escalation: "om-escalation", measures: "om-measures", risks: "om-risks",
  suppliers: "om-foot", locations: "om-foot", information: "om-foot", systems: "om-foot",
};
const MARK = { added: "new", changed: "changed", removed: "gone" };
const when = (v) => (v ? new Date(v).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "");

// an item in one line, as the picture says it
function line(area, it) {
  const g = (k) => (it[k] || "").trim();
  switch (area) {
    case "value": return g("text") + (g("journey") ? ` (journey: ${g("journey")})` : "");
    case "triggers": return g("text") + (g("source") ? ` ← ${g("source")}` : "");
    case "outputs": return g("text") + (g("service_level") ? ` · ${g("service_level")}` : "");
    case "feedback": return g("text") + (g("to") ? ` → ${g("to")}` : "");
    case "teams": return `${g("name")}${g("count") ? ` (${g("count")})` : ""}${g("does") ? `: ${g("does")}` : ""}${g("decides") ? `; decides ${g("decides")}` : ""}`;
    case "forums": return `${g("name")}${g("cadence") ? ` · ${g("cadence")}` : ""}${g("chair") ? ` · chair ${g("chair")}` : ""}${g("decides") ? `: ${g("decides")}` : ""}`;
    case "escalation": return g("text") + (g("who") || g("within") ? ` (${[g("who"), g("within") && `within ${g("within")}`].filter(Boolean).join(", ")})` : "");
    case "measures": return `${g("name")}${g("target") ? `: ${g("current") || "?"} → ${g("target")}` : g("current") ? `: ${g("current")}` : ""}${g("owner") || g("cadence") ? ` (${[g("owner"), g("cadence")].filter(Boolean).join(", ")})` : ""}`;
    case "risks": return `${g("risk")}${g("control") ? ` → ${g("control")}` : ""}${g("owner") ? ` (${g("owner")})` : ""}`;
    default: return g("name") || g("text");
  }
}

// the fields of one item, to add or change it
function ItemForm({ area, spec, item, cadences, journeys, url, busy, onSave, onCancel }) {
  const fields = area === "steps" ? [{ key: "text", label: "Step" }] : spec.fields;
  const main = area === "steps" ? "text" : spec.main;
  const [f, setF] = useState(() => Object.fromEntries(fields.map((x) => [x.key, item?.[x.key] || ""]).concat(
    [["journey_id", item?.journey_id || ""], ["entity", item?.link?.entity || ""]])));
  const [q, setQ] = useState("");
  const { data: found } = useApi(spec?.chips && q.trim().length > 1 ? `${url}/operating-models/elements?area=${area}&q=${encodeURIComponent(q.trim())}` : null);
  const save = () => {
    const body = Object.fromEntries(fields.filter((x) => x.key !== "journey").map((x) => [x.key, f[x.key]]));
    if (area === "value") body.journey_id = f.journey_id;
    if (spec?.chips) body.entity = f.entity;
    onSave(body);
  };
  const ready = !!(f[main] || "").trim() || (spec?.chips && f.entity);
  // Escape closes the form, and the main field is ready to type in: done here, not by a key handler on the form's box
  // or autoFocus (SonarQube javascript:S6848, S9379)
  const mainRef = useRef(null);
  useEffect(() => { mainRef.current?.focus(); }, []);
  useEffect(() => {
    const esc = (e) => { if (e.key === "Escape") onCancel(); };
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, [onCancel]);
  return (
    <div className="om-form">
      {fields.map((x) => x.key === "journey" ? (
        <select key="journey" value={f.journey_id} onChange={(e) => setF({ ...f, journey_id: e.target.value })} aria-label="Customer journey">
          <option value="">no customer journey</option>
          {(journeys || []).map((j) => <option key={j.id} value={j.id}>{j.name}</option>)}
        </select>
      ) : x.key === "cadence" ? (
        <select key="cadence" value={f.cadence} onChange={(e) => setF({ ...f, cadence: e.target.value })} aria-label={x.label}>
          <option value="">{x.label}…</option>
          {cadences.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      ) : (
        <input key={x.key} ref={x.key === main ? mainRef : undefined} value={f[x.key]} placeholder={x.label} aria-label={x.label}
          inputMode={x.key === "count" ? "numeric" : undefined}
          onChange={(e) => setF({ ...f, [x.key]: e.target.value })}
          onKeyDown={(e) => { if (e.key === "Enter" && ready) save(); }} />
      ))}
      {spec?.chips && (
        <div className="om-link">
          {f.entity ? <span className="small">linked to {item?.link?.entity === f.entity ? `${item.link.display_id || ""} ${item.name}` : "the element chosen"}{" "}
            <button className="linkish" onClick={() => setF({ ...f, entity: "" })}>take the link off</button></span>
            : <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Link to an element of the project's models (type to find)" aria-label="Find an element" />}
          {!f.entity && (found?.elements || []).slice(0, 8).map((e) => (
            <button key={e.entity} className="linkish small" onClick={() => { setF({ ...f, entity: e.entity, [main]: f[main] || e.name }); setQ(""); }}>
              {e.display_id} {e.name} <span className="quiet">({e.entity_type})</span></button>))}
        </div>
      )}
      <div className="row-gap small">
        <button className="primary small" disabled={!ready || busy} title={!ready ? "Fill in the name first." : busy ? "Wait: it is still working." : ""} onClick={save}>Save</button>
        <button className="linkish" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}

// one item where it stands on the picture, with its tools
function Item({ area, it, mark, may, onEdit, onMove, onRemove, chip }) {
  return (
    <div className={`om-item${chip ? " chip-like" : ""}${mark ? " om-diff" : ""}${mark === "removed" ? " om-gone" : ""}`} title={it.link ? `${it.link.entity_type} ${it.link.display_id} in the model` : ""}>
      <span className="om-text">{line(area, it)}{it.link && " 🔗"}</span>
      {mark && <span className="om-tag">{MARK[mark]}</span>}
      {may && mark !== "removed" && (
        <span className="om-tools">
          <button className="linkish" onClick={onEdit} title="Change it" aria-label="Change it">✎</button>
          <button className="linkish" onClick={() => onMove(-1)} title="Move it up" aria-label="Move it up">↑</button>
          <button className="linkish" onClick={() => onMove(1)} title="Move it down" aria-label="Move it down">↓</button>
          <button className="linkish" onClick={onRemove} title="Remove it" aria-label="Remove it">×</button>
        </span>
      )}
    </div>
  );
}

function Board({ s, areas, marks, removed, may, cadences, journeys, url, busy, act }) {
  const [editing, setEditing] = useState("");       // "<area>:<id>" or "new:<area>" or "new:steps:<lane>"
  const spec = Object.fromEntries(areas.map((a) => [a.key, a]));
  const base = `${url}/operating-model-states/${s.id}`;
  const c = s.content;
  const run = (fn) => act(fn).then((r) => { if (r) setEditing(""); return r; });
  const form = (area, item, onSave) => (
    <ItemForm key={`f${area}${item?.id || ""}`} area={area} spec={spec[area] || { fields: [], main: "text" }} item={item} cadences={cadences}
      journeys={journeys} url={url} busy={busy} onCancel={() => setEditing("")} onSave={onSave} />);
  const itemOf = (area, it, lane) => (editing === `${area}:${it.id}`
    ? form(area, it, (b) => run(() => apiFetch(`${base}/${area}/${it.id}`, { method: "PUT", body: JSON.stringify(b) })))
    : <Item key={it.id} area={area} it={it} mark={marks[`${area}:${it.id}`]} may={may} chip={spec[area]?.chips || area === "steps"}
      onEdit={() => setEditing(`${area}:${it.id}`)}
      onMove={(d) => run(() => apiFetch(`${base}/${area}/${it.id}`, { method: "PUT", body: JSON.stringify({ move: d }) }))}
      onRemove={() => run(() => apiFetch(`${base}/${area}/${it.id}`, { method: "DELETE" }))} lane={lane} />);
  const adder = (area, extra = {}, label = "＋ add") => {
    if (!may) return null;
    const key = `new:${area}${extra.lane ? `:${extra.lane}` : ""}`;
    return editing === key
      ? form(area, null, (b) => run(() => apiFetch(base, { method: "POST", body: JSON.stringify({ ...b, area, ...extra }) })))
      : <button className="linkish small om-add" onClick={() => setEditing(key)}>{label}</button>;
  };
  const gone = (area) => (removed[area] || []).map((it) => <Item key={`x${it.id}`} area={area} it={it} mark="removed" may={false} />);
  const box = (area, extra = null) => (
    <section key={area} className={`om-box ${PLACES[area]} om-${area}`}>
      <h4 title={spec[area]?.help}>{spec[area]?.label}</h4>
      <div className={spec[area]?.chips ? "om-chips" : "om-list"}>
        {(c[area] || []).map((it) => itemOf(area, it))}{gone(area)}
      </div>
      {extra}
      {adder(area)}
    </section>
  );
  const lanes = (
    <section key="lanes" className="om-box om-lanes">
      <h4 title={spec.lanes?.help}>{spec.lanes?.label}</h4>
      {[...(c.lanes || []), ...(removed.lanes || [])].map((ln) => {
        const goneLane = (removed.lanes || []).includes(ln);
        const lm = goneLane ? "removed" : marks[`lanes:${ln.id}`];
        return (
          <div key={ln.id} className={`om-lane${lm ? " om-diff" : ""}${goneLane ? " om-gone" : ""}`}>
            <div className="om-lane-head">
              {editing === `lanes:${ln.id}` ? form("lanes", ln, (b) => run(() => apiFetch(`${base}/lanes/${ln.id}`, { method: "PUT", body: JSON.stringify(b) })))
                : <Item area="lanes" it={ln} mark={lm} may={may && !goneLane} onEdit={() => setEditing(`lanes:${ln.id}`)}
                  onMove={(d) => run(() => apiFetch(`${base}/lanes/${ln.id}`, { method: "PUT", body: JSON.stringify({ move: d }) }))}
                  onRemove={() => run(() => apiFetch(`${base}/lanes/${ln.id}`, { method: "DELETE" }))} />}
            </div>
            <div className="om-steps">
              {(ln.steps || []).map((st, i) => <span key={st.id} className="om-step-wrap">{i > 0 && <span className="om-arrow">→</span>}
                {goneLane ? <Item area="steps" it={st} mark="removed" may={false} chip /> : itemOf("steps", st, ln.id)}</span>)}
              {!goneLane && ((removed.steps_by_lane || {})[ln.id] || []).map((st) => <Item key={`x${st.id}`} area="steps" it={st} mark="removed" may={false} chip />)}
              {!goneLane && adder("steps", { lane: ln.id }, "＋ step")}
            </div>
          </div>
        );
      })}
      {adder("lanes", {}, "＋ lane")}
    </section>
  );
  return (
    <div className="om-board">
      {box("value")}
      {box("teams")}{box("forums")}
      {box("triggers")}{lanes}{box("outputs")}
      {box("side")}
      {box("feedback")}
      {box("escalation", <div className="om-fast"><b className="small">Fast track</b>
        <div className="om-list">{(c.fast_track || []).map((it) => itemOf("fast_track", it))}{gone("fast_track")}</div>{adder("fast_track")}</div>)}
      {box("measures")}{box("risks")}
      <div className="om-footers">{["suppliers", "locations", "information", "systems"].map((a) => box(a))}</div>
    </div>
  );
}

function NewModel({ url, templates, act, busy, onMade, onCancel }) {
  const [f, setF] = useState({ name: "", description: "", template: "starter" });
  return (
    <div className="goal-box">
      <div className="own-row">
        <input placeholder="Name, e.g. Claims operations" value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} aria-label="Operating model name" />
        <select value={f.template} onChange={(e) => setF({ ...f, template: e.target.value })} aria-label="Start from">
          {templates.map((t) => <option key={t.id} value={t.id}>{t.builtin ? t.name : `Template: ${t.name}${t.from_project ? ` (from ${t.from_project})` : ""}`}</option>)}
        </select>
      </div>
      <input className="wide" placeholder="What part of the organisation it covers (optional)" value={f.description}
        onChange={(e) => setF({ ...f, description: e.target.value })} aria-label="Description" />
      <div className="row-gap">
        <button className="primary" disabled={!f.name.trim() || busy} title={!f.name.trim() ? "Fill in the name first." : busy ? "Wait: it is still working." : ""}
          onClick={() => act(() => apiFetch(`${url}/operating-models`, { method: "POST", body: JSON.stringify(f) })).then((r) => r && onMade(r.id, r.state))}>Make the operating model</button>
        <button className="linkish" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}

function Gaps({ g, may, url, mid, act, busy }) {
  const [pick, setPick] = useState({});
  const chosen = Object.keys(pick).filter((k) => pick[k]);
  if (!g.gaps.length) return <p className="small quiet">No differences: the two states are the same.</p>;
  return (
    <div className="om-gaps">
      <h4>Gaps from {g.from.name} to {g.to.name}</h4>
      <table className="grid-table small">
        <thead><tr>{may && <th><label className="small"><input type="checkbox" checked={chosen.length === g.gaps.length}
          onChange={(e) => setPick(Object.fromEntries(g.gaps.map((x) => [x.key, e.target.checked])))} /> every gap</label></th>}<th>Area</th><th>Change</th><th>What</th><th>Was</th></tr></thead>
        <tbody>{g.gaps.map((x) => (
          <tr key={x.key}>{may && <td><input type="checkbox" aria-label={`Choose ${x.text}`} checked={!!pick[x.key]} onChange={(e) => setPick({ ...pick, [x.key]: e.target.checked })} /></td>}
            <td>{x.label}{x.lane ? ` (${x.lane})` : ""}</td><td><span className="om-tag">{MARK[x.change]}</span></td><td>{x.text}</td><td className="quiet">{x.was}</td></tr>))}
        </tbody>
      </table>
      {may && <div className="row-gap small">
        <button className="primary" disabled={!chosen.length || busy} title={!chosen.length ? "Choose the gaps first." : busy ? "Wait: it is still working." : ""}
          onClick={() => act(() => apiFetch(`${url}/operating-models/${mid}/tasks`, { method: "POST", body: JSON.stringify({ from: g.from.id, to: g.to.id, keys: chosen }) }))
            .then((r) => r && setPick({}))}>Make tasks of the chosen gaps</button>
        <span className="quiet">Each becomes a task of the project (the Tasks tab), to plan the work.</span></div>}
    </div>
  );
}

export function OperatingModelsTab({ p }) {
  const url = `/api/v1/projects/${p.id}`;
  const { data: list } = useApi(`${url}/operating-models`);
  const { data: plist_ } = useApi("/api/v1/projects");
  const plist = plist_ && { ...plist_, projects: liveProjects(plist_.projects) };   // never a frozen project (D360)
  const [sel, setSel] = useState("");
  const [stateSel, setStateSel] = useState("");
  const [cmpWith, setCmpWith] = useState("");
  const [making, setMaking] = useState(false);
  const [dialog, setDialog] = useState("");          // rename | copy | template | state | rename-state
  const [form, setForm] = useState({});
  const [hist, setHist] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const models = list?.models || [];
  const current = sel || models[0]?.id || "";
  const { data: m } = useApi(current ? `${url}/operating-models/${current}` : null);
  const states = m?.states || [];
  const s = states.find((x) => x.id === stateSel) || states[states.length - 1];
  const { data: g } = useApi(m && s && cmpWith && cmpWith !== s.id ? `${url}/operating-models/${m.id}/gaps?from=${cmpWith}&to=${s.id}` : null);
  const may = p.may_contribute && !p.frozen;
  async function act(fn) {
    setBusy(true); setMsg("");
    try { const r = await fn(); setMsg(r?.message || ""); refreshAll(); return r || true; }
    catch (e) { setMsg(e.message); return false; } finally { setBusy(false); }
  }
  const choose = (id) => { setSel(id); setStateSel(""); setCmpWith(""); setDialog(""); setHist(false); };
  // what was removed going to this state, from the state it is compared with
  const removed = {};
  if (g && s) {
    const was = states.find((x) => x.id === cmpWith)?.content || {};
    const gone = new Set(g.gaps.filter((x) => x.change === "removed").map((x) => x.key));
    for (const k of Object.keys(was)) removed[k] = (was[k] || []).filter((it) => gone.has(`${k}:${it.id}`));
    removed.steps_by_lane = Object.fromEntries((was.lanes || []).map((ln) => [ln.id, (ln.steps || []).filter((st) => gone.has(`steps:${st.id}`))]));
  }
  const exp = (fmt) => apiDownload(`${url}/operating-models/${m.id}/export?format=${fmt}&state=${s.id}${g ? `&compare=${cmpWith}` : ""}`,
    `${m.name} ${s.name}.${fmt}`).catch((e) => setMsg(e.message));
  const saveDialog = () => {
    const calls = {
      rename: () => apiFetch(`${url}/operating-models/${m.id}`, { method: "PUT", body: JSON.stringify(form) }),
      copy: () => apiFetch(`${url}/operating-models/${m.id}/copy`, { method: "POST", body: JSON.stringify(form) }),
      template: () => apiFetch(`${url}/operating-models/${m.id}/template`, { method: "POST", body: JSON.stringify({ ...form, state: s.id }) }),
      state: () => apiFetch(`${url}/operating-models/${m.id}/states`, { method: "POST", body: JSON.stringify(form) }),
      "rename-state": () => apiFetch(`${url}/operating-model-states/${s.id}`, { method: "PUT", body: JSON.stringify(form) }),
    };
    void act(calls[dialog]).then((r) => { if (!r) return; setDialog(""); if (dialog === "state" && r.id) setStateSel(r.id); if (dialog === "copy" && !form.project && r.id) choose(r.id); });
  };
  const needs = dialog === "copy" ? false : !(form.name || "").trim() && dialog !== "state";
  return (
    <div className="om-tab">
      <p className="quiet small">Operating models for this project: how a part of the organisation delivers its value promise, on one page.
        Each has a current state, any number of transitions and a target state. Change any area where it stands: every area takes as
        many items as you need. Compare two states to see the gaps in orange, and make tasks of the ones to work on.</p>
      <div className="bmc-list">
        {models.map((x) => (
          <button key={x.id} className={`bmc-card${x.id === current ? " on" : ""}`} onClick={() => choose(x.id)}>
            <b>{x.name}</b>
            <span className="small">{STATUSES[x.status]} · {x.states.map((st) => st.name).join(" → ")}</span>
          </button>
        ))}
        {may && !making && <button className="bmc-card new" onClick={() => setMaking(true)}>＋ New operating model</button>}
      </div>
      {making && <NewModel url={url} templates={list?.templates || []} act={act} busy={busy} onCancel={() => setMaking(false)}
        onMade={(id) => { setMaking(false); if (id) choose(id); }} />}
      {!models.length && !making && <p className="quiet">No operating model yet.{may ? " Make the first: the starter gives every area something to change." : ""}</p>}

      {m && s && <>
        <div className="bmc-head">
          <div>
            <h3>{m.name} <span className={`chip ${m.status}`}>{STATUSES[m.status]}</span></h3>
            <div className="small quiet">{m.description && <>{m.description} · </>}{m.changed_by || m.created_by}, {when(m.changed_at || m.created_at)}</div>
          </div>
          <div className="row-gap small bmc-actions">
            <select value={cmpWith} onChange={(e) => setCmpWith(e.target.value)} aria-label="Compare with">
              <option value="">Compare with…</option>
              {states.filter((x) => x.id !== s.id).map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
            </select>
            <select value="" onChange={(e) => e.target.value && exp(e.target.value)} aria-label="Export">
              <option value="">Export…</option><option value="pdf">PDF</option><option value="png">PNG picture</option><option value="pptx">PowerPoint</option>
            </select>
            {may && <select value="" onChange={(e) => { const v = e.target.value; if (!v) return;
              if (v === "rename") { setDialog("rename"); setForm({ name: m.name, description: m.description }); }
              else if (v === "copy") { setDialog("copy"); setForm({ name: "", project: "" }); }
              else if (v === "template") { setDialog("template"); setForm({ name: `${m.name}: ${s.name}`, description: "" }); }
              else if (v === "rename-state") { setDialog("rename-state"); setForm({ name: s.name, kind: s.kind }); }
              else if (v === "remove-state") { if (window.confirm(`Remove the state ${s.name} and everything in it?`)) void act(() => apiFetch(`${url}/operating-model-states/${s.id}`, { method: "DELETE" })).then((r) => r && setStateSel("")); }
              else if (v === "delete") { if (window.confirm(`Remove the operating model ${m.name} with all its states?`)) void act(() => apiFetch(`${url}/operating-models/${m.id}`, { method: "DELETE" })).then((r) => r && choose("")); }
              else if (v.startsWith("status:")) void act(() => apiFetch(`${url}/operating-models/${m.id}`, { method: "PUT", body: JSON.stringify({ status: v.slice(7) }) }));
            }} aria-label="More">
              <option value="">More…</option>
              {m.status === "draft" ? <option value="status:agreed">Mark it agreed</option> : <option value="status:draft">Make it a draft again</option>}
              <option value="rename">Rename or describe…</option>
              <option value="rename-state">Rename this state…</option>
              {states.length > 1 && <option value="remove-state">Remove this state</option>}
              <option value="template">Save this state as a template…</option>
              <option value="copy">Copy it (here or to another project)…</option>
              <option value="delete">Remove this operating model</option>
            </select>}
            <button className="linkish" onClick={() => setHist(!hist)}>History ({m.history.length})</button>
          </div>
        </div>
        <div className="om-states" role="tablist" aria-label="States">
          {states.map((x) => (
            <button key={x.id} role="tab" aria-selected={x.id === s.id} className={`om-state ${x.kind}${x.id === s.id ? " on" : ""}`}
              onClick={() => { setStateSel(x.id); if (cmpWith === x.id) setCmpWith(""); }}>
              <span className="small quiet">{KINDS[x.kind]}</span> {x.name} <span className="small quiet">· {x.items}</span></button>))}
          {may && <button className="linkish small" onClick={() => { setDialog("state"); setForm({ kind: states.some((x) => x.kind === "target") ? "transition" : "target", name: "", from: s.id }); }}>＋ state</button>}
          {may && s.kind === "transition" && <>
            <button className="linkish small" title="Move this transition earlier" aria-label="Move this transition earlier"
              onClick={() => act(() => apiFetch(`${url}/operating-model-states/${s.id}`, { method: "PUT", body: JSON.stringify({ move: -1 }) }))}>‹</button>
            <button className="linkish small" title="Move this transition later" aria-label="Move this transition later"
              onClick={() => act(() => apiFetch(`${url}/operating-model-states/${s.id}`, { method: "PUT", body: JSON.stringify({ move: 1 }) }))}>›</button></>}
        </div>
        {dialog && (
          <div className="goal-box bmc-dialog">
            {dialog === "state" && <div className="own-row">
              <select value={form.kind} onChange={(e) => setForm({ ...form, kind: e.target.value })} aria-label="Kind of state">
                {Object.entries(KINDS).filter(([k]) => k === "transition" || !states.some((x) => x.kind === k)).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
              <select value={form.from} onChange={(e) => setForm({ ...form, from: e.target.value })} aria-label="Copy from">
                <option value="">empty</option>
                {states.map((x) => <option key={x.id} value={x.id}>a copy of {x.name}</option>)}</select></div>}
            {dialog !== "copy" && <input className="wide" value={form.name || ""} placeholder={dialog === "state" ? "Name (optional), e.g. Transition 1: digital intake" : "Name"}
              onChange={(e) => setForm({ ...form, name: e.target.value })} aria-label="New name" />}
            {dialog === "rename-state" && <select value={form.kind} onChange={(e) => setForm({ ...form, kind: e.target.value })} aria-label="Kind of state">
              {Object.entries(KINDS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>}
            {(dialog === "rename" || dialog === "template") && <input className="wide" value={form.description || ""} placeholder="What it is for"
              onChange={(e) => setForm({ ...form, description: e.target.value })} aria-label="Description" />}
            {dialog === "template" && <p className="small quiet">The organisation's templates are offered to every project when a new operating model is made.</p>}
            {dialog === "copy" && <><select value={form.project} onChange={(e) => setForm({ ...form, project: e.target.value })} aria-label="To project">
              <option value="">this project</option>
              {(plist?.projects || []).filter((x) => x.id !== p.id && !x.base_kind).map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}</select>
              <input className="wide" value={form.name || ""} placeholder="Name (optional)" onChange={(e) => setForm({ ...form, name: e.target.value })} aria-label="Name of the copy" /></>}
            <div className="row-gap">
              <button className="primary" disabled={busy || needs} title={busy ? "Wait: it is still working." : needs ? "Fill in the name first." : ""} onClick={saveDialog}>
                {{ rename: "Save", copy: "Copy it", template: "Save the template", state: "Add the state", "rename-state": "Save" }[dialog]}</button>
              <button className="linkish" onClick={() => setDialog("")}>Cancel</button>
            </div>
          </div>
        )}
        {g && <p className="small om-legend"><span className="om-tag">orange</span> differs from {g.from.name}: {g.counts.added} new, {g.counts.changed} changed,
          {" "}{g.counts.removed} gone (crossed out). <button className="linkish" onClick={() => setCmpWith("")}>Close the comparison</button></p>}
        <Board s={s} areas={list?.areas || []} marks={g?.marks || {}} removed={removed} may={may} cadences={list?.cadences || []}
          journeys={m.journeys} url={url} busy={busy} act={act} />
        {g && <Gaps g={g} may={may} url={url} mid={m.id} act={act} busy={busy} />}
        {hist && <ul className="small kq-history">{m.history.map((h, i) => <li key={i}><span className="quiet">{when(h.at)}</span> {h.username} {h.action}{h.note ? `: ${h.note}` : ""}</li>)}</ul>}
      </>}
      {msg && <p className="small status">{msg}</p>}
    </div>
  );
}
