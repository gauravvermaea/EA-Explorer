// Architecture trade-offs (D1263; owner, 22 Dec 2026): a project's Trade-offs tab, in its Architecture group. One
// trade-off per architecture question, in four steps: the question and its criteria (each weighted 1 to 5 and traced to
// the vision, principles, requirements, the sponsor's asks or key questions), the options (pros, cons, a score on each
// criterion, what each satisfies or goes against), the comparison side by side (weighted scores, Excel), and the
// decision (one option or parts of several, each taken for some criteria; what the selection meets and does not; why,
// consequences, notes; sign-off by the project's sign-off people through the Governance log). Every rule and figure is
// the API's (eax/tradeoffs.py); this screen sends what the person typed and shows what comes back.
import { useEffect, useMemo, useState } from "react";
import { apiDownload, apiFetch, apiUpload, currentUser } from "./auth";
import { fmtDateTime } from "./fmt";
import { refreshAll, useApi } from "./ModelViews";
import { Field, Modal } from "./ModelOps";
import "./trade-offs.css";   // not tradeoffs.css: two files may not differ only by extension (Windows)

const KIND_NAME = { vision: "Vision", principle: "Principle", requirement: "Requirement", ask: "Ask", question: "Key question" };
const EFFECT_NAME = { satisfies: "Satisfies", partly: "Partly", against: "Goes against" };
const RESULT_CLASS = { met: "ok", partly: "warn", "not met": "bad" };
const STATUS_CLASS = { open: "", weighed: "info", decided: "info", waiting: "warn", rejected: "bad", signed_off: "ok" };
const STEP_TABS = [["question", "The question and criteria"], ["options", "Options"], ["compare", "Compare"], ["decision", "Decision and sign-off"]];
const LABEL = (s) => (s == null ? "not scored" : s >= 4 ? "Supports" : s === 3 ? "Partly" : "Does not");
const SCORE_CLASS = (s) => (s == null ? "" : s >= 4 ? "ok" : s === 3 ? "warn" : "bad");
const blankOption = () => ({ name: "", description: "", estimate: "", view: "", pros: [], cons: [], scores: {}, links: [], selected: false, part: "", taken_for: [] });

export function RefChip({ r, effect }) {
  return (
    <span className={`to-ref to-${r.kind}${r.gone ? " gone" : ""}`} title={r.gone ? "No longer in the project: kept as it was" : KIND_NAME[r.kind]}>
      <b>{KIND_NAME[r.kind]}</b> · {r.label}{effect && r.effect && r.effect !== "satisfies" ? ` (${EFFECT_NAME[r.effect].toLowerCase()})` : ""}{r.gone ? " (gone)" : ""}
    </span>
  );
}

function Pill({ cls, children }) {
  return <span className={`to-pill ${cls || ""}`}>{children}</span>;
}

// ---------------------------------------------------------------- the link picker
// Picks the project's own items an option or a criterion points to; each with its effect when the caller asks for one.
function LinkPicker({ title, linkable, kinds, value, effect, onClose, onDone }) {
  const [kind, setKind] = useState(kinds[0]);
  const [q, setQ] = useState("");
  const [picked, setPicked] = useState(() => Object.fromEntries((value || []).map((r) => [`${r.kind}|${r.ref}`, r])));
  const items = (linkable?.items?.[kind] || []).filter((x) => !q || `${x.label} ${x.detail}`.toLowerCase().includes(q.toLowerCase()));
  const count = Object.keys(picked).length;
  const toggle = (x) => setPicked((p) => {
    const k = `${kind}|${x.ref}`;
    const n = { ...p };
    if (n[k]) delete n[k]; else n[k] = { kind, ref: x.ref, label: x.label, ...(effect ? { effect: "satisfies" } : {}) };
    return n;
  });
  return (
    <Modal title={title} wide onClose={onClose}
      actions={<><button onClick={onClose}>Cancel</button><button className="primary" onClick={() => onDone(Object.values(picked))}>Link {count}</button></>}>
      <p className="small quiet">Pick from the project's own items; each links to the real item.</p>
      <div className="tabs sub" role="tablist">
        {kinds.map((k) => <button key={k} role="tab" aria-selected={kind === k} className={`tab${kind === k ? " on" : ""}`} onClick={() => setKind(k)}>
          {KIND_NAME[k] === "Ask" ? "Sponsor's asks" : KIND_NAME[k] === "Vision" ? "Vision" : `${KIND_NAME[k]}s`} {(linkable?.items?.[k] || []).length}</button>)}
      </div>
      <input className="to-search" placeholder={`Find a ${KIND_NAME[kind].toLowerCase()}`} aria-label="Find" value={q} onChange={(e) => setQ(e.target.value)} />
      <div className="to-picklist">
        {items.length === 0 && <p className="small quiet">None in this project{q ? " with those words" : ""}.</p>}
        {items.slice(0, 300).map((x) => {
          const k = `${kind}|${x.ref}`;
          return (
            <div key={k} className="to-pick">
              <label aria-label={`${x.label}${x.detail ? ` ${x.detail}` : ""}`}><input type="checkbox" checked={!!picked[k]} onChange={() => toggle(x)} /> <span><b>{x.label}</b><span className="small quiet"> {x.detail}</span></span></label>
              {effect && picked[k] && (
                <select aria-label={`What ${x.label} gets`} value={picked[k].effect} onChange={(e) => setPicked((p) => ({ ...p, [k]: { ...p[k], effect: e.target.value } }))}>
                  {Object.entries(EFFECT_NAME).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                </select>)}
            </div>);
        })}
      </div>
      <p className="small quiet">{count} picked{items.length > 300 ? ` · ${items.length - 300} more: narrow with Find` : ""}</p>
    </Modal>
  );
}

// ---------------------------------------------------------------- the list
function NewTradeoff({ p, onClose }) {
  const [question, setQuestion] = useState("");
  const [traded, setTraded] = useState("");
  const [msg, setMsg] = useState("");
  async function make() {
    setMsg("");
    try {
      const r = await apiFetch(`/api/v1/projects/${p.id}/tradeoffs`, { method: "POST", body: JSON.stringify({ question, traded_off: traded }) });
      refreshAll();
      window.location.hash = `#/projects/${p.id}/tradeoffs/${r.id}`;
      onClose();
    } catch (e) { setMsg(e.message); }
  }
  return (
    <Modal title="New trade-off" onClose={onClose} problem={msg}
      actions={<><button onClick={onClose}>Cancel</button><button className="primary" disabled={!question.trim()} title={question.trim() ? "Make it and open its first step" : "Write the question being decided first"} onClick={make}>Make the trade-off</button></>}>
      <Field label="The question being decided" hint="the architecture question, concern or choice it settles">
        <input value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Where should claim documents live after the move?" />
      </Field>
      <Field label="What is being traded off" hint="optional">
        <textarea rows={3} value={traded} onChange={(e) => setTraded(e.target.value)} />
      </Field>
    </Modal>
  );
}

export default function TradeoffsTab({ p, sub }) {
  if (sub) return <TradeoffPage p={p} tid={sub} />;
  return <TradeoffList p={p} />;
}

function TradeoffList({ p }) {
  const { data, error } = useApi(`/api/v1/projects/${p.id}/tradeoffs`);
  const [filter, setFilter] = useState("");
  const [adding, setAdding] = useState(false);
  if (error) return <p className="status bad">{error}</p>;
  if (!data) return <p className="quiet">Loading…</p>;
  const rows = data.tradeoffs.filter((t) => !filter || t.status === filter);
  return (
    <div className="to-tab">
      <div className="to-head">
        <div>
          <h3>Architecture trade-offs</h3>
          <p className="small quiet">Each trade-off settles one architecture question: the criteria come from the vision, principles and requirements,
            every option is weighed against them, and the choice is recorded with why it was made and who signed it off.</p>
        </div>
        {data.may_edit && !p.frozen && <button className="primary" onClick={() => setAdding(true)}>+ New trade-off</button>}
      </div>
      <div className="to-filters">
        <button className={`chip${!filter ? " on" : ""}`} onClick={() => setFilter("")}>All {data.tradeoffs.length}</button>
        {Object.entries(data.statuses).map(([k, l]) => data.counts[k] ? (
          <button key={k} className={`chip${filter === k ? " on" : ""}`} onClick={() => setFilter(k)}>{l} {data.counts[k]}</button>) : null)}
      </div>
      {data.tradeoffs.length === 0 ? <p className="quiet">No trade-off yet.{data.may_edit ? " Make one for each architecture question the project must settle." : ""}</p> : (
        <table className="grid-table to-list">
          <thead><tr><th scope="col">Trade-off: the question</th><th scope="col">Phase</th><th scope="col" className="num">Criteria</th>
            <th scope="col" className="num">Options</th><th scope="col">Selected</th><th scope="col">Status</th><th scope="col">Changed</th></tr></thead>
          <tbody>{rows.map((t) => (
            <tr key={t.id}>
              <td><a href={`#/projects/${p.id}/tradeoffs/${t.id}`}>{t.ref} {t.question}</a>
                {t.answers?.length > 0 && <div className="small quiet">answers {t.answers.map((a) => a.label).join("; ")}</div>}</td>
              <td>{t.phase || <span className="quiet">—</span>}</td><td className="num">{t.criteria_count}</td><td className="num">{t.options_count}</td>
              <td className="small">{t.selected.length ? t.selected.join("; ") : <span className="quiet">not yet</span>}</td>
              <td><Pill cls={STATUS_CLASS[t.status]}>{t.status_label}</Pill>{t.record && <div className="small quiet">{t.record.ref}</div>}</td>
              <td className="small">{fmtDateTime(t.changed_at)}<div className="quiet">{t.changed_by}</div></td>
            </tr>))}</tbody>
        </table>)}
      <p className="small quiet">A signed-off trade-off is kept as an Architecture Decision Record in the Governance log.</p>
      {adding && <NewTradeoff p={p} onClose={() => setAdding(false)} />}
    </div>
  );
}

// ---------------------------------------------------------------- one trade-off
function TradeoffPage({ p, tid }) {
  const path = `/api/v1/projects/${p.id}/tradeoffs/${tid}`;
  const { data: t, error } = useApi(path);
  const { data: linkable } = useApi(`/api/v1/projects/${p.id}/tradeoffs/linkable`);
  const [step, setStep] = useState("question");
  const [msg, setMsg] = useState("");
  if (error) return <p className="status bad">{error} <a href={`#/projects/${p.id}/tradeoffs`}>Trade-offs</a></p>;
  if (!t) return <p className="quiet">Loading…</p>;
  const edit = t.may_edit && !p.frozen;
  async function save(body, then) {
    setMsg("");
    try {
      const r = await apiFetch(path, { method: "PUT", body: JSON.stringify(body) });
      setMsg(r.message); refreshAll();
      if (then) setStep(then);
      return true;
    } catch (e) { setMsg(e.message); return false; }
  }
  async function remove() {
    if (!window.confirm(`Remove ${t.ref}? Its decision record, if any, stays in the Governance log.`)) return;
    try { await apiFetch(path, { method: "DELETE" }); refreshAll(); window.location.hash = `#/projects/${p.id}/tradeoffs`; }
    catch (e) { setMsg(e.message); }
  }
  const excel = async () => { try { await apiDownload(`${path}/export`, `${t.ref}.xlsx`); } catch (e) { setMsg(e.message); } };
  return (
    <div className="to-tab">
      <div className="small"><a href={`#/projects/${p.id}/tradeoffs`}>Trade-offs</a> ›</div>
      <div className="to-head">
        <div>
          <div className="small quiet">{t.ref}{t.phase ? ` · Phase ${t.phase}` : ""} · by {t.created_by}</div>
          <h3>{t.question}</h3>
        </div>
        <div className="to-actions">
          <Pill cls={STATUS_CLASS[t.status]}>{t.status_label}</Pill>
          <button title="The comparison as an Excel workbook" onClick={excel}>⬇ Excel</button>
          {edit && <button title="Remove this trade-off (not one signed off)" onClick={remove}>Remove…</button>}
        </div>
      </div>
      {t.locked && <div className="lock-banner">Signed off: locked. Its decision record {t.signoff?.record?.ref} is in the Governance log.</div>}
      <div className="to-steps" role="tablist">
        {STEP_TABS.map(([k, l], i) => <button key={k} role="tab" aria-selected={step === k} className={`to-step${step === k ? " on" : ""}`} onClick={() => setStep(k)}>
          <span className="to-num">{i + 1}</span>{l}</button>)}
      </div>
      {msg && <p className="status small" role="status">{msg}</p>}
      {step === "question" && <QuestionStep t={t} edit={edit} linkable={linkable} save={save} go={setStep} />}
      {step === "options" && <OptionsStep t={t} p={p} edit={edit} linkable={linkable} save={save} />}
      {step === "compare" && <CompareStep t={t} excel={excel} go={setStep} />}
      {step === "decision" && <DecisionStep t={t} p={p} edit={edit} save={save} path={path} setMsg={setMsg} />}
      {t.history?.length > 0 && (
        <details className="to-history"><summary>History ({t.history.length})</summary>
          <ul className="small">{t.history.map((h, i) => <li key={i}>{fmtDateTime(h.at)} · {h.by_user} · {h.action}{h.note ? `: ${h.note}` : ""}</li>)}</ul>
        </details>)}
    </div>
  );
}

// ---------------------------------------------------------------- step 1: the question and its criteria
function Weight({ value, onChange, disabled, name }) {
  return (
    <span className="to-weight" role="radiogroup" aria-label={`Weight of ${name}`}>
      {[1, 2, 3, 4, 5].map((n) => <button key={n} type="button" role="radio" aria-checked={value === n} aria-label={`${n} of 5`} disabled={disabled}
        className={n <= value ? "on" : ""} onClick={() => onChange(n)} />)}
      <span className="small quiet">{value} of 5</span>
    </span>
  );
}

function QuestionStep({ t, edit, linkable, save, go }) {
  const [f, setF] = useState(() => ({ question: t.question, traded_off: t.traded_off, phase: t.phase, answers: t.answers, criteria: t.criteria }));
  const [pick, setPick] = useState(null);     // {what: "answers"} | {what: "sources", i}
  const [suggest, setSuggest] = useState(false);
  useEffect(() => setF({ question: t.question, traded_off: t.traded_off, phase: t.phase, answers: t.answers, criteria: t.criteria }), [t]);
  const crit = (i, k, v) => setF((x) => ({ ...x, criteria: x.criteria.map((c, j) => (j === i ? { ...c, [k]: v } : c)) }));
  const covered = new Set(f.criteria.flatMap((c) => (c.sources || []).map((s) => `${s.kind}|${s.ref}`)));
  const offers = ["principle", "requirement", "vision"].flatMap((k) => (linkable?.items?.[k] || []).filter((x) => !covered.has(`${k}|${x.ref}`)).map((x) => ({ ...x, kind: k })));
  const body = () => ({ ...f, criteria: f.criteria.map((c) => ({ ...c, weight: Number(c.weight) || 3 })) });
  return (
    <div className="to-cols">
      <div className="to-main">
        <Field label="The question being decided" hint="the architecture question, concern or choice this trade-off settles">
          <input value={f.question} disabled={!edit} onChange={(e) => setF({ ...f, question: e.target.value })} />
        </Field>
        <Field label="What is being traded off">
          <textarea rows={2} value={f.traded_off} disabled={!edit} onChange={(e) => setF({ ...f, traded_off: e.target.value })} />
        </Field>
        <Field label="ADM phase">
          <select value={f.phase} disabled={!edit} onChange={(e) => setF({ ...f, phase: e.target.value })}>
            <option value="">(not set)</option>{(linkable?.phases || []).map((x) => <option key={x} value={x}>{x}</option>)}
          </select>
        </Field>
        <div className="to-block">
          <div className="to-label">It answers</div>
          <div className="to-chips">{f.answers.map((r) => <RefChip key={`${r.kind}${r.ref}`} r={r} />)}
            {edit && <button className="linkish" onClick={() => setPick({ what: "answers" })}>+ Link a key question or ask</button>}
            {!f.answers.length && !edit && <span className="quiet small">nothing linked</span>}</div>
        </div>
        <div className="to-block">
          <div className="to-label">Criteria for selection</div>
          <div className="small quiet">Each criterion weighted 1 to 5 and traced to where it comes from.</div>
          {edit && <div className="to-row">
            <button title="Offers a criterion for each principle, requirement and vision item not yet covered" onClick={() => setSuggest(true)}>Suggest from vision, principles and requirements</button>
            <button onClick={() => setF({ ...f, criteria: [...f.criteria, { name: "", description: "", weight: 3, sources: [] }] })}>+ Add a criterion</button>
          </div>}
          <table className="grid-table to-crit">
            <thead><tr><th scope="col">#</th><th scope="col">Criterion</th><th scope="col">Weight</th><th scope="col">Comes from</th><th scope="col"><span className="quiet small">Remove</span></th></tr></thead>
            <tbody>{f.criteria.map((c, i) => (
              <tr key={c.id || `new${i}`}>
                <td>{i + 1}</td>
                <td>{edit ? <>
                  <input aria-label={`Criterion ${i + 1} name`} value={c.name} placeholder="Keeps documents legally for 7 years" onChange={(e) => crit(i, "name", e.target.value)} />
                  <input aria-label={`Criterion ${i + 1} description`} className="small" value={c.description} placeholder="What it means" onChange={(e) => crit(i, "description", e.target.value)} />
                </> : <><b>{c.name}</b><div className="small quiet">{c.description}</div></>}</td>
                <td><Weight value={Number(c.weight) || 3} disabled={!edit} name={c.name || `criterion ${i + 1}`} onChange={(n) => crit(i, "weight", n)} /></td>
                <td><div className="to-chips">{(c.sources || []).map((r) => <RefChip key={`${r.kind}${r.ref}`} r={r} />)}
                  {edit && <button className="linkish small" onClick={() => setPick({ what: "sources", i })}>✎ Change</button>}</div></td>
                <td>{edit && <button className="linkish" title="Take this criterion out (its scores go with it)" aria-label={`Remove criterion ${i + 1}`}
                  onClick={() => setF({ ...f, criteria: f.criteria.filter((_, j) => j !== i) })}>✕</button>}</td>
              </tr>))}</tbody>
          </table>
          {!f.criteria.length && <p className="small quiet">No criterion yet.</p>}
        </div>
        {edit && <div className="to-row end"><button onClick={() => save(body())}>Save</button>
          <button className="primary" onClick={() => save(body(), "options")}>Next: the options ›</button></div>}
        {!edit && <div className="to-row end"><button className="primary" onClick={() => go("options")}>Next: the options ›</button></div>}
      </div>
      <aside className="to-side">
        <h4>Where criteria come from</h4>
        <p className="small quiet">The vision, principles and requirements set the criteria; each option is then weighed against them.</p>
        {Object.keys(KIND_NAME).map((k) => <div key={k} className="to-count"><RefChip r={{ kind: k, label: "" }} /><span className="small">{(linkable?.items?.[k] || []).length} in the project</span></div>)}
      </aside>
      {pick && <LinkPicker title={pick.what === "answers" ? "What does this trade-off answer?" : `Where does ${f.criteria[pick.i]?.name || "this criterion"} come from?`}
        linkable={linkable} kinds={pick.what === "answers" ? ["question", "ask"] : ["vision", "principle", "requirement", "ask", "question"]}
        value={pick.what === "answers" ? f.answers : f.criteria[pick.i]?.sources} onClose={() => setPick(null)}
        onDone={(v) => { if (pick.what === "answers") setF({ ...f, answers: v }); else crit(pick.i, "sources", v); setPick(null); }} />}
      {suggest && <SuggestCriteria offers={offers} onClose={() => setSuggest(false)}
        onDone={(xs) => { setF({ ...f, criteria: [...f.criteria, ...xs.map((x) => ({ name: x.label.slice(0, 200), description: "", weight: 3, sources: [{ kind: x.kind, ref: x.ref, label: x.label }] }))] }); setSuggest(false); }} />}
    </div>
  );
}

function SuggestCriteria({ offers, onClose, onDone }) {
  const [on, setOn] = useState({});
  const chosen = offers.filter((x) => on[`${x.kind}|${x.ref}`]);
  return (
    <Modal title="Suggested criteria" wide onClose={onClose}
      actions={<><button onClick={onClose}>Cancel</button><button className="primary" disabled={!chosen.length} title={chosen.length ? "Add them as criteria" : "Tick at least one first"} onClick={() => onDone(chosen)}>Add {chosen.length}</button></>}>
      <p className="small quiet">One for each principle, requirement and vision item no criterion comes from yet. Keep the ones that matter here; rename them after.</p>
      {offers.length === 0 && <p className="small quiet">Every one is covered already.</p>}
      <div className="to-picklist">{offers.slice(0, 300).map((x) => {
        const k = `${x.kind}|${x.ref}`;
        return <div key={k} className="to-pick"><label><input type="checkbox" checked={!!on[k]} onChange={() => setOn({ ...on, [k]: !on[k] })} />
          <RefChip r={x} /> <span className="small quiet">{x.detail}</span></label></div>;
      })}</div>
    </Modal>
  );
}

// ---------------------------------------------------------------- step 2: the options
function Lines({ label, value, onChange, disabled, cls }) {
  return (
    <div className={`to-pc ${cls}`}>
      <div className="to-label">{label}</div>
      {disabled ? <ul className="small">{(value || []).map((x, i) => <li key={i}>{x}</li>)}</ul>
        : <textarea aria-label={label} rows={4} value={(value || []).join("\n")} placeholder="One a line" onChange={(e) => onChange(e.target.value.split("\n"))} />}
    </div>
  );
}

function OptionsStep({ t, p, edit, linkable, save }) {
  const [opts, setOpts] = useState(t.options);
  const [pick, setPick] = useState(null);
  useEffect(() => setOpts(t.options), [t]);
  const set = (i, k, v) => setOpts((xs) => xs.map((o, j) => (j === i ? { ...o, [k]: v } : o)));
  const body = () => ({ options: opts.map((o) => ({ ...o, pros: (o.pros || []).filter((x) => x.trim()), cons: (o.cons || []).filter((x) => x.trim()) })) });
  const letter = (i) => "ABCDEFGHIJKL"[i];
  return (
    <div>
      <div className="to-row">
        <div className="small quiet" style={{ flex: 1 }}>Each option with its pros and cons, how it scores on each criterion (4 or 5 supports it, 3 partly, 1 or 2 does not),
          and the vision, principles, requirements, asks and key questions it satisfies.</div>
        {edit && <button onClick={() => setOpts([...opts, blankOption()])}>+ Add an option</button>}
      </div>
      {!t.criteria.length && <p className="status warn small">No criterion yet: add them in step 1 to score the options.</p>}
      {opts.length === 0 && <p className="quiet">No option yet.</p>}
      {opts.map((o, i) => (
        <section key={o.id || `new${i}`} className="to-option" aria-label={`Option ${letter(i)}`}>
          <div className="to-opthead">
            <span className="to-letter">{letter(i)}</span>
            {edit ? <input aria-label={`Option ${letter(i)} name`} className="to-optname" value={o.name} placeholder="Name of the option" onChange={(e) => set(i, "name", e.target.value)} />
              : <h4>{o.name}</h4>}
            {edit && <button className="linkish" title="Take this option out" aria-label={`Remove option ${letter(i)}`} onClick={() => setOpts(opts.filter((_, j) => j !== i))}>✕</button>}
          </div>
          {edit ? <div className="to-grid3">
            <Field label="What it is"><textarea rows={2} value={o.description} onChange={(e) => set(i, "description", e.target.value)} /></Field>
            <Field label="Estimate" hint="cost and time"><input value={o.estimate} placeholder="R 1.2 m over 5 years · 6 months" onChange={(e) => set(i, "estimate", e.target.value)} /></Field>
            <Field label="Shown in" hint="a view of the project">
              <select value={o.view} onChange={(e) => set(i, "view", e.target.value)}>
                <option value="">(none)</option>{(p.views || []).map((v) => <option key={v.code} value={v.code}>{v.code} {v.name}</option>)}
              </select>
            </Field>
          </div> : <p className="small">{o.description} {o.estimate && <span className="quiet">· Estimate: {o.estimate}</span>}
            {o.view && <> · Shown in: <a href={`#/projects/${p.id}/views`}>{o.view}</a></>}</p>}
          <div className="to-grid2">
            <Lines label="Pros" cls="pro" value={o.pros} disabled={!edit} onChange={(v) => set(i, "pros", v)} />
            <Lines label="Cons" cls="con" value={o.cons} disabled={!edit} onChange={(v) => set(i, "cons", v)} />
          </div>
          <div className="to-grid2">
            <div>
              <div className="to-label">Criteria it supports (score 1 to 5)</div>
              <table className="grid-table to-scores">
                <thead><tr><th scope="col">Criterion</th><th scope="col">This option</th></tr></thead>
                <tbody>{t.criteria.map((c) => {
                  const s = o.scores?.[c.id];
                  return (
                    <tr key={c.id}><th scope="row">{c.name}</th>
                      <td>{edit ? <select aria-label={`Option ${letter(i)} on ${c.name}`} value={s ?? ""} onChange={(e) => set(i, "scores", { ...o.scores, [c.id]: e.target.value === "" ? null : Number(e.target.value) })}>
                        <option value="">not scored</option>{[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{LABEL(n)} · {n}</option>)}
                      </select> : <Pill cls={SCORE_CLASS(s)}>{LABEL(s)}{s != null ? ` · ${s}` : ""}</Pill>}</td></tr>);
                })}</tbody>
              </table>
            </div>
            <div>
              <div className="to-row"><div className="to-label" style={{ flex: 1 }}>What it satisfies</div>
                {edit && <button className="linkish" onClick={() => setPick(i)}>+ Link…</button>}</div>
              <div className="to-chips">{(o.links || []).filter((r) => r.effect !== "against").map((r) => <RefChip key={`${r.kind}${r.ref}`} r={r} effect />)}
                {!(o.links || []).some((r) => r.effect !== "against") && <span className="small quiet">nothing linked</span>}</div>
              <div className="to-label">Goes against</div>
              <div className="to-chips">{(o.links || []).filter((r) => r.effect === "against").map((r) => <RefChip key={`${r.kind}${r.ref}`} r={r} />)}
                {!(o.links || []).some((r) => r.effect === "against") && <span className="small quiet">nothing</span>}</div>
            </div>
          </div>
        </section>))}
      {edit && <div className="to-row end"><button onClick={() => save(body())}>Save</button><button className="primary" onClick={() => save(body(), "compare")}>Next: compare ›</button></div>}
      {pick !== null && <LinkPicker title={`What does ${letter(pick)} · ${opts[pick]?.name || "this option"} satisfy?`} linkable={linkable} effect
        kinds={["vision", "principle", "requirement", "ask", "question"]} value={opts[pick]?.links} onClose={() => setPick(null)}
        onDone={(v) => { set(pick, "links", v); setPick(null); }} />}
    </div>
  );
}

// ---------------------------------------------------------------- step 3: compare
function CompareStep({ t, excel, go }) {
  const ev = t.evaluation;
  const sel = new Set(t.options.filter((o) => o.selected).map((o) => o.id));
  const head = (o) => <th scope="col" key={o.id} className={sel.has(o.id) ? "to-selcol" : ""}>{o.letter} · {o.name}{sel.has(o.id) && <> <Pill cls="info">selected</Pill></>}</th>;
  return (
    <div>
      <div className="to-label">Criteria, side by side</div>
      <p className="small quiet">Each option's support and score on each criterion; the weighted score is the sum of weight times score.</p>
      {!t.options.length ? <p className="quiet">No option yet.</p> : (
        <div className="to-scroll"><table className="grid-table to-compare">
          <thead><tr><th scope="col">Criterion</th><th scope="col" className="num">Weight</th>{t.options.map(head)}</tr></thead>
          <tbody>{t.criteria.map((c) => (
            <tr key={c.id}><th scope="row">{c.name}</th><td className="num">{c.weight}</td>
              {t.options.map((o) => { const s = o.scores?.[c.id]; return <td key={o.id} className={sel.has(o.id) ? "to-selcol" : ""}><Pill cls={SCORE_CLASS(s)}>{LABEL(s)}{s != null ? ` · ${s}` : ""}</Pill></td>; })}</tr>))}</tbody>
          <tfoot><tr><th scope="row">Weighted score</th><td className="num">of {ev.max}</td>
            {ev.options.map((o) => <td key={o.id} className={sel.has(o.id) ? "to-selcol" : ""}><b>{o.total}</b>{ev.highest === o.id ? " · highest" : ""}</td>)}</tr></tfoot>
        </table></div>)}
      <div className="to-label">What each option satisfies</div>
      <p className="small quiet">The vision, principles, requirements, the sponsor's asks and key questions, as linked on each option or named by a criterion.</p>
      {ev.items.length === 0 ? <p className="small quiet">Nothing linked yet.</p> : (
        <div className="to-scroll"><table className="grid-table to-compare">
          <thead><tr><th scope="col">Vision, principle, requirement, ask or question</th>{t.options.map(head)}</tr></thead>
          <tbody>{ev.items.map((it) => (
            <tr key={`${it.kind}${it.ref}`}><th scope="row"><RefChip r={it} /></th>
              {t.options.map((o) => { const e = it.effects[o.id]; return <td key={o.id} className={sel.has(o.id) ? "to-selcol" : ""}>
                {e ? <Pill cls={e === "satisfies" ? "ok" : e === "partly" ? "warn" : "bad"}>{EFFECT_NAME[e]}</Pill> : <span className="quiet">—</span>}</td>; })}</tr>))}</tbody>
        </table></div>)}
      <div className="to-row end"><button onClick={excel}>⬇ Excel</button><button onClick={() => go("options")}>‹ The options</button>
        <button className="primary" onClick={() => go("decision")}>Next: decide ›</button></div>
    </div>
  );
}

// ---------------------------------------------------------------- step 4: the decision and sign-off
function DecisionStep({ t, p, edit, save, path, setMsg }) {
  const [opts, setOpts] = useState(t.options);
  const [f, setF] = useState({ why: t.why, consequences: t.consequences, notes: t.notes });
  const [dialog, setDialog] = useState(null);     // send | approve | reject | record
  useEffect(() => { setOpts(t.options); setF({ why: t.why, consequences: t.consequences, notes: t.notes }); }, [t]);
  const dirty = useMemo(() => JSON.stringify(opts.map((o) => [o.selected, o.part, o.taken_for])) !== JSON.stringify(t.options.map((o) => [o.selected, o.part, o.taken_for]))
    || f.why !== t.why || f.consequences !== t.consequences || f.notes !== t.notes, [opts, f, t]);
  const set = (i, k, v) => setOpts((xs) => xs.map((o, j) => (j === i ? { ...o, [k]: v } : o)));
  const sel = t.evaluation.selection;
  const so = t.signoff;
  const me = (currentUser().preferred_username || "").toLowerCase();
  return (
    <div>
      <div className="to-label">What is selected</div>
      <p className="small quiet">One option, or parts of several combined. For each selected option, tick the criteria it is taken for (none ticked: all of them).</p>
      {opts.map((o, i) => (
        <div key={o.id} className={`to-pickopt${o.selected ? " on" : ""}`}>
          <label className="to-optcheck" aria-label={`${o.letter} · ${o.name}`}><input type="checkbox" disabled={!edit} checked={!!o.selected} onChange={(e) => set(i, "selected", e.target.checked)} />
            <span><b>{o.letter} · {o.name}</b><span className="small quiet"> score {t.evaluation.options[i]?.total} of {t.evaluation.max} on its own</span></span></label>
          {o.selected && <>
            {edit ? <input className="small" aria-label={`What is taken from ${o.letter}`} value={o.part || ""} placeholder="What is taken from it (optional): its approved retention rules"
              onChange={(e) => set(i, "part", e.target.value)} /> : o.part && <div className="small">{o.part}</div>}
            <div className="to-label">Taken for these criteria</div>
            <div className="to-chips">{t.criteria.map((c) => {
              const on = (o.taken_for || []).includes(c.id);
              const s = o.scores?.[c.id];
              return <label key={c.id} className={`to-critpick${on ? " on" : ""}`}><input type="checkbox" disabled={!edit} checked={on}
                onChange={() => set(i, "taken_for", on ? o.taken_for.filter((x) => x !== c.id) : [...(o.taken_for || []), c.id])} />
                {c.name} <span className="quiet">· {LABEL(s)}{s != null ? ` ${s}` : ""}</span></label>;
            })}</div>
          </>}
        </div>))}
      {!opts.length && <p className="quiet">No option yet: add them in step 2.</p>}
      <div className="to-label">What the selection meets</div>
      <p className="small quiet">Each criterion is met by the option it is taken from; its score there decides Met (4 or 5), Partly (3) or Not met (1 or 2, or no option).</p>
      {dirty && <p className="status warn small">Save to see what this selection meets.</p>}
      {!sel ? <p className="small quiet">Nothing is selected yet.</p> : <>
        <div className="to-chips">
          <Pill>Criteria: {sel.criteria_counts.met} met · {sel.criteria_counts.partly} partly · {sel.criteria_counts["not met"]} not met</Pill>
          <Pill cls="info">Combined score {sel.score} of {t.evaluation.max}{Object.keys(sel.alone).length > 1 ? ` (${Object.entries(sel.alone).map(([k, v]) => `${k} alone ${v}`).join(", ")})` : ""}</Pill>
          <Pill cls={sel.item_counts["not met"] ? "bad" : sel.item_counts.partly ? "warn" : "ok"}>Vision, principles, requirements: {sel.item_counts.met} met · {sel.item_counts.partly} partly · {sel.item_counts["not met"]} not met</Pill>
        </div>
        <table className="grid-table to-meets">
          <thead><tr><th scope="col">Criterion</th><th scope="col" className="num">Weight</th><th scope="col">Met by</th><th scope="col">Result</th></tr></thead>
          <tbody>{sel.criteria.map((r) => <tr key={r.id}><th scope="row">{r.name}</th><td className="num">{r.weight}</td>
            <td>{r.by ? `${r.by} · ${r.score}` : "none"}</td><td><Pill cls={RESULT_CLASS[r.result]}>{r.result}</Pill></td></tr>)}</tbody>
        </table>
        {sel.items.length > 0 && <table className="grid-table to-meets">
          <thead><tr><th scope="col">Vision, principle, requirement, ask or question</th><th scope="col">Met by</th><th scope="col">Result</th><th scope="col">Goes against</th></tr></thead>
          <tbody>{sel.items.map((it) => <tr key={`${it.kind}${it.ref}`}><th scope="row"><RefChip r={it} /></th><td>{it.by.join(", ") || "none"}</td>
            <td><Pill cls={RESULT_CLASS[it.result]}>{it.result}</Pill></td><td>{it.against.join(", ")}</td></tr>)}</tbody>
        </table>}
        {t.evaluation.warnings.length > 0 && <div className="status warn small to-warn" role="status">
          <b>To read before signing (a warning only: nothing is blocked):</b><ul>{t.evaluation.warnings.map((w, i) => <li key={i}>{w}</li>)}</ul></div>}
      </>}
      <Field label="Why it was selected"><textarea rows={4} disabled={!edit} value={f.why} onChange={(e) => setF({ ...f, why: e.target.value })} /></Field>
      <Field label="Consequences and risks" hint="what this decision commits the project to"><textarea rows={3} disabled={!edit} value={f.consequences} onChange={(e) => setF({ ...f, consequences: e.target.value })} /></Field>
      <Field label="Notes"><textarea rows={2} disabled={!edit} value={f.notes} onChange={(e) => setF({ ...f, notes: e.target.value })} /></Field>
      {edit && <div className="to-row end"><button onClick={() => save({ options: opts, ...f })}>Save the decision</button></div>}
      <section className="to-signoff" aria-label="Sign-off">
        <div className="to-row"><h4 style={{ flex: 1, margin: 0 }}>Sign-off</h4>
          {so.record && <span className="small">Decision record <a href={`#/projects/${p.id}/governance?kind=Architecture Decision Record`}>{so.record.ref}</a> · {so.record.approval}</span>}
          {so.record?.approval === "Approved" ? <Pill cls="ok">Signed off</Pill> : so.quorum > 0 && <Pill cls="warn">{so.approved} of {so.quorum} needed</Pill>}</div>
        <p className="small quiet">The project's sign-off people{so.quorum ? `; ${so.quorum} of ${so.people.length} must agree` : ""}. Sent, the trade-off becomes an Architecture Decision Record in the
          Governance log; signed off, it is locked.</p>
        {so.people.length === 0 ? <p className="small status warn">Nobody signs off in this project yet: set who signs off (Edit › People and sign-off), or record a decision taken outside.</p> : (
          <table className="grid-table">
            <thead><tr><th scope="col">Who</th><th scope="col">Decision</th><th scope="col">When</th><th scope="col">Comment</th></tr></thead>
            <tbody>{so.people.map((x) => <tr key={x.who}><th scope="row">{x.who}</th>
              <td>{x.decision ? <Pill cls={x.decision === "approved" ? "ok" : x.decision === "rejected" ? "bad" : "warn"}>{x.decision === "approved" ? "Signed off" : x.decision === "rejected" ? "Rejected" : "Waiting"}</Pill> : <span className="quiet">not asked yet</span>}</td>
              <td className="small">{x.at ? fmtDateTime(x.at) : ""}</td><td className="small">{x.comment}</td></tr>)}</tbody>
          </table>)}
        {so.record?.evidence && <p className="small">Recorded with {so.record.evidence}{so.record.note ? `: ${so.record.note}` : ""}.</p>}
        {!so.record?.evidence && so.record?.approval === "Approved" && so.record.note && <p className="small">{so.record.note}</p>}
        <div className="to-row">
          {so.mine && <><button className="primary" onClick={() => setDialog("approve")}>✔ Sign off as {me}</button><button onClick={() => setDialog("reject")}>Reject…</button></>}
          {edit && !["waiting", "signed_off"].includes(t.status) && <button className={so.mine ? "" : "primary"} disabled={dirty} title={dirty ? "Save the decision first" : "Ask the project's sign-off people"}
            onClick={() => setDialog("send")}>Send for sign-off…</button>}
          {edit && t.status !== "signed_off" && <button disabled={dirty} title={dirty ? "Save the decision first" : "A decision taken outside the application: a reason or a file"} onClick={() => setDialog("record")}>Record a decision taken outside…</button>}
        </div>
      </section>
      {dialog && <SignoffDialog act={dialog} t={t} path={path} onClose={() => setDialog(null)} setMsg={setMsg} />}
    </div>
  );
}

const SIGN_TITLE = { send: "Send for sign-off", approve: "Sign off", reject: "Reject the trade-off", record: "Record a decision taken outside" };
function SignoffDialog({ act, t, path, onClose, setMsg }) {
  const [text, setText] = useState("");
  const [file, setFile] = useState(null);
  const [problem, setProblem] = useState("");
  async function go() {
    setProblem("");
    try {
      let r;
      if (act === "record" && file) {
        const form = new FormData();
        form.append("action", "record"); form.append("reason", text); form.append("file", file);
        r = await apiUpload(`${path}/signoff`, form);
      } else {
        const key = act === "send" ? "note" : act === "record" ? "reason" : "comment";
        r = await apiFetch(`${path}/signoff`, { method: "POST", body: JSON.stringify({ action: act, [key]: text }) });
      }
      setMsg(r.message); refreshAll(); onClose();
    } catch (e) { setProblem(e.message); }
  }
  const label = { send: "A note for the sign-off people", approve: "Comment", reject: "Why it is rejected", record: "Who decided, when, and the reason" }[act];
  return (
    <Modal title={SIGN_TITLE[act]} onClose={onClose} problem={problem}
      actions={<><button onClick={onClose}>Cancel</button><button className="primary" disabled={act === "reject" && !text.trim()} title={act === "reject" && !text.trim() ? "Say why it is rejected first" : SIGN_TITLE[act]} onClick={go}>
        {{ send: "Send", approve: "Sign off", reject: "Reject", record: "Record it" }[act]}</button></>}>
      {act === "send" && t.evaluation.warnings.length > 0 && <p className="small status warn">{t.evaluation.warnings.length} warning{t.evaluation.warnings.length > 1 ? "s" : ""} go with it: the sign-off people see what is not met.</p>}
      <Field label={label} hint={act === "reject" ? "needed" : "optional"}><textarea rows={3} value={text} onChange={(e) => setText(e.target.value)} /></Field>
      {act === "record" && <Field label="Evidence" hint="minutes, an email, a signed page: a reason or a file"><input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} /></Field>}
    </Modal>
  );
}
