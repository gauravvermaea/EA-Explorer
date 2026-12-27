// System Admin › Site pairings (Release 6.5, D749; owner, 17 Nov 2026, 19:30 to 19:40). Two EA Explorer sites paired one
// way: Site 1 sends, Site 2 takes. On Site 2 a Super Admin makes a pairing key; on Site 1 a Super Admin gives Site 2's
// address and the key and chooses content sync (models, projects, the organisation's content) or DR sync (all that,
// with the users and their roles; Site 2 read only). Site 2 accepts. Batches go in order, each answered; Site 2 commits
// them by hand (looking first) or by itself (DR always by itself). A DR copy takes over by stopping its pairing; failing
// back is pairing the other way. The site's purpose (PROD by default) is a label set on System settings.
import { useRef, useState } from "react";
import { apiFetch } from "./auth";
import { useApi } from "./ModelViews";
import { Field, Modal } from "./ModelOps";
import { fmtDateTime } from "./fmt";

const post = (path, body, method = "POST") => apiFetch(path, { method, body: JSON.stringify(body || {}) });
const STATUS = { key: "key made: waiting for the sending site", waiting: "waiting to be accepted", accepted: "paired",
  refused: "refused", stopped: "stopped" };
const KIND = { content: "Content sync", dr: "DR sync" };
const BATCH = { queued: "queued", sending: "sending", sent: "sent", failed: "failed", received: "received",
  waiting: "waiting for a Super Admin", committing: "being committed", committed: "committed", discarded: "discarded",
  duplicate: "duplicate: already in the queue, not taken again" };

// what a content pairing sends (owner, 29 Nov 2026, 17:52: "when we sync what can we sync projects or models or both? Also
// when selecting models or projects can I have a search"): the entire site, or chosen models, projects and the
// organisation's content, any mix; one search filters both lists, and the ticked ones stay ticked while hidden
// What is sent (owner, 29 Nov 2026, 17:52-17:53: "filter on model and project selection"; "show models in one tab project in
// another and allow me to filter"): the models, the projects and the organisation's content each on a tab, each list with
// its own filter, only the chosen ones, and tick or untick those shown
function ChooseList({ items, k, value, onChange, what }) {
  const [q, setQ] = useState("");
  const [onlyChosen, setOnlyChosen] = useState(false);
  const chosen = new Set(value?.[k] || []);
  const hit = (n) => !q.trim() || String(n || "").toLowerCase().includes(q.trim().toLowerCase());
  const shown = items.filter((it) => hit(it.name) && (!onlyChosen || chosen.has(it.id)));
  const set = (ids, on) => {
    const cur = new Set(value?.[k] || []);
    ids.forEach((id) => (on ? cur.add(id) : cur.delete(id)));
    onChange({ ...value, all: false, [k]: [...cur] });
  };
  return (
    <div role="tabpanel">
      <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder={`Filter ${what} by name`}
        aria-label={`Filter ${what}`} />{" "}
      <label className="check small"><input type="checkbox" checked={onlyChosen} onChange={(e) => setOnlyChosen(e.target.checked)} /> Only
        the chosen ones</label>
      <p className="small">{shown.length} of {items.length} shown, {chosen.size} chosen.{" "}
        <button className="linkish small" onClick={() => set(shown.map((it) => it.id), true)}>Tick those shown</button>{" · "}
        <button className="linkish small" onClick={() => set(shown.map((it) => it.id), false)}>Untick those shown</button></p>
      <div className="pairing-list">
        {shown.map((it) => (
          <label key={it.id} className="check small"><input type="checkbox" checked={chosen.has(it.id)}
            onChange={() => set([it.id], !chosen.has(it.id))} /> {it.name}</label>))}
        {shown.length === 0 && <p className="quiet small">{items.length ? `No ${what.replace(/s$/, "")} matches.` : `There are no ${what} on this site.`}</p>}
      </div>
    </div>
  );
}

function Scope({ value, onChange }) {
  const { data: models } = useApi("/api/v1/models");
  const { data: plist } = useApi("/api/v1/projects");
  const [tab, setTab] = useState("models");
  const ms = (Array.isArray(models) ? models : models?.models || []).filter((m) => m.kind !== "template")
    .map((m) => ({ id: String(m.id), name: m.name }));
  const ps = (plist?.projects || []).map((p) => ({ id: String(p.guid || p.id), name: p.name }));
  const all = value?.all !== false;
  const nM = (value?.models || []).length;
  const nP = (value?.projects || []).length;
  const TABS = [["models", `Models (${nM} chosen)`], ["projects", `Projects (${nP} chosen)`],
    ["organisation", `Organisation${value?.organisation ? " (chosen)" : ""}`]];
  return (
    <div>
      <label className="check"><input type="radio" checked={all} onChange={() => onChange({ all: true })} /> The entire site: every
        model and project (and any made later) and the organisation's content</label>
      <label className="check"><input type="radio" checked={!all} onChange={() => onChange({ all: false, models: [], projects: [], organisation: false })} /> Chosen
        models and projects: any mix of models, projects and the organisation's content</label>
      {!all && (
        <div className="pairing-scope">
          <div className="tabs" role="tablist">
            {TABS.map(([k, l]) => (
              <button key={k} role="tab" aria-selected={tab === k} className={tab === k ? "tab on" : "tab"} onClick={() => setTab(k)}>{l}</button>))}
          </div>
          {tab === "models" && <ChooseList items={ms} k="models" value={value} onChange={onChange} what="models" />}
          {tab === "projects" && <>
            <p className="quiet small">A project brings its own documents and settings; its models are chosen on the Models tab.</p>
            <ChooseList items={ps} k="projects" value={value} onChange={onChange} what="projects" /></>}
          {tab === "organisation" && (
            <div role="tabpanel">
              <label className="check small"><input type="checkbox" checked={!!value.organisation}
                onChange={() => onChange({ ...value, all: false, organisation: !value.organisation })} /> The organisation's content (its own
                views, templates, skills, the board, the library)</label>
            </div>)}
          <p className="quiet small">Chosen: {nM} model{nM === 1 ? "" : "s"}, {nP} project{nP === 1 ? "" : "s"}
            {value.organisation ? ", the organisation's content" : ""}.</p>
        </div>)}
    </div>
  );
}

function PairDialog({ onClose, onDone }) {
  const [d, setD] = useState({ name: "", url: "https://", key: "", kind: "content", send_mode: "manual", every_minutes: 60, scope: { all: true }, trust: "" });
  const [cert, setCert] = useState(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const set = (k, v) => setD({ ...d, [k]: v });
  async function check() {
    setErr("");
    try { setCert(await apiFetch(`/api/v1/pairings/certificate?url=${encodeURIComponent(d.url)}`)); } catch (e) { setErr(e.message); }
  }
  async function save() {
    setBusy(true); setErr("");
    try { await post("/api/v1/pairings", d); onDone(); } catch (e) { setErr(e.message); setBusy(false); }
  }
  return (
    <Modal title="Pair with a site" wide onClose={onClose}
      actions={<><button onClick={onClose}>Cancel</button><button className="primary" disabled={busy || !d.name || !d.key} onClick={save}
        title={!d.name ? "Give the pairing a name first." : !d.key ? "Paste the pairing key made on the other site first." : "Pair with the other site"}>{busy ? "Pairing..." : "Pair"}</button></>}>
      <div className="ed-form">
        <p className="quiet small">This site sends; the other site takes what is sent over its own. Make the key on the other site first
          (System Admin › Site pairings › Make a key) and paste it here.</p>
        <Field label="Name"><input value={d.name} onChange={(e) => set("name", e.target.value)} placeholder="DR site, Johannesburg" /></Field>
        <Field label="The other site's address"><input value={d.url} onChange={(e) => set("url", e.target.value)} placeholder="https://ea-dr.example.com" /></Field>
        <Field label="Pairing key" hint="(made on the other site, shown there once)"><input value={d.key} onChange={(e) => set("key", e.target.value)} autoComplete="off" /></Field>
        <Field label="What is sent">
          <select value={d.kind} onChange={(e) => set("kind", e.target.value)}>
            <option value="content">Content sync: models, projects and content; the other site commits by hand or by itself</option>
            <option value="dr">DR sync: content, users and roles; committed by itself; the other site is read only</option>
          </select>
        </Field>
        {d.kind === "content" && (
          <Field label="When">
            <select value={d.send_mode} onChange={(e) => set("send_mode", e.target.value)}>
              <option value="manual">By hand (Sync now)</option>
              <option value="auto">By itself: what changed, every few minutes</option>
            </select>
          </Field>)}
        {(d.kind === "dr" || d.send_mode === "auto") && (
          <Field label="Every (minutes)"><input type="number" min={5} max={10080} value={d.every_minutes} onChange={(e) => set("every_minutes", Number(e.target.value))} /></Field>)}
        {d.kind === "content" && <Field label="What"><Scope value={d.scope} onChange={(v) => set("scope", v)} /></Field>}
        <Field label="The other site's certificate" tip="Only when it is not one this site trusts (a laptop's own): compare the fingerprint with the one the other site shows on its Site pairings page, then trust it.">
          <span><button onClick={check} disabled={!d.url.startsWith("https://")}>Read its fingerprint</button>
            {cert && <> <code className="small">{cert.sha256}</code> <label className="check small"><input type="checkbox" checked={d.trust === cert.sha256}
              onChange={(e) => set("trust", e.target.checked ? cert.sha256 : "")} /> It matches: trust it</label></>}</span>
        </Field>
        {err && <p className="status bad">{err}</p>}
      </div>
    </Modal>
  );
}

// Copy with feedback (owner, 29 Nov 2026, 17:48: "When a key is copied i need some sort of feedback its being copied"):
// Copied for a few seconds, or, where the browser refuses the clipboard, the key selected with how to copy it by hand
export function CopyButton({ text, what = "It" }) {
  const [state, setState] = useState("");
  const ref = useRef(null);
  async function copy() {
    try {
      if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
      await navigator.clipboard.writeText(text);
      setState("copied");
    } catch {
      const shown = ref.current?.closest(".ed-form")?.querySelector("code.pairing-key");   // the key on the screen
      const sel = window.getSelection?.();
      if (sel && shown) { const r = document.createRange(); r.selectNodeContents(shown); sel.removeAllRanges(); sel.addRange(r); }
      setState("select");
    }
    setTimeout(() => setState(""), 4000);
  }
  return (
    <span className="copy-button" ref={ref}>
      <button onClick={copy} aria-live="polite">{state === "copied" ? "✓ Copied" : "Copy"}</button>
      {state === "copied" && <span className="status good small" role="status"> {what} is copied: paste it on the other site.</span>}
      {state === "select" && <span className="status warn small" role="status"> The browser did not let the page copy it: it is
        selected, press Ctrl+C (Cmd+C on a Mac).</span>}
    </span>
  );
}

function KeyDialog({ onClose, onDone }) {
  const [name, setName] = useState("");
  const [out, setOut] = useState(null);
  const [err, setErr] = useState("");
  async function make() {
    setErr("");
    try { setOut(await post("/api/v1/pairings/keys", { name })); } catch (e) { setErr(e.message); }
  }
  return (
    <Modal title="Make a pairing key" onClose={() => { if (out) onDone(); onClose(); }}
      actions={out ? <button className="primary" onClick={() => { onDone(); onClose(); }}>Done</button>
        : <><button onClick={onClose}>Cancel</button><button className="primary" onClick={make}>Make the key</button></>}>
      <div className="ed-form">
        {!out ? (
          <>
            <p className="quiet small">For the site that will send to this one. It is shown once; this site keeps only its fingerprint.</p>
            <Field label="Name"><input value={name} onChange={(e) => setName(e.target.value)} placeholder="From production" /></Field>
          </>
        ) : (
          <>
            <p>Give this key to the sending site's Super Admin. It is not shown again.</p>
            <p><code className="pairing-key">{out.key}</code></p>
            <CopyButton text={out.key} what="The key" />
          </>)}
        {err && <p className="status bad">{err}</p>}
      </div>
    </Modal>
  );
}

function Batches({ p, onChange }) {
  const [gen, setGen] = useState(0);
  const { data, error } = useApi(`/api/v1/pairings/${p.id}/batches?g=${gen}`);
  const [msg, setMsg] = useState("");
  if (error) return <p className="status bad">{error}</p>;
  if (!data) return <p>Loading...</p>;
  const clear = async () => {
    if (!window.confirm("Clear the batches that are done with (committed, discarded and duplicates) from the list, with their files? "
      + "Nothing waiting to be committed is touched, and a batch sent again later is still refused.")) return;
    try { const r = await post(`/api/v1/pairings/${p.id}/clear`); setMsg(r.say); setGen((g) => g + 1); onChange(); }
    catch (e) { setMsg(e.message); }
  };
  const done = (data.batches || []).filter((b) => b.direction === "in" && ["committed", "discarded", "duplicate"].includes(b.status)).length;
  const act = async (b, action) => {
    if (action === "discard" && !window.confirm(`Discard batch ${b.seq}? Its content is not taken; the next one may then be committed.`)) return;
    try { const r = await post(`/api/v1/sync-batches/${b.id}/${action}`); setMsg(r.message || r.status); setTimeout(() => { setGen((g) => g + 1); onChange(); }, 2500); }
    catch (e) { setMsg(e.message); }
  };
  return (
    <div className="pairing-batches">
      {msg && <p className="status ok small">{msg}</p>}
      {p.side === "receiver" && (
        <p className="small row-gap">
          <span className="quiet">Batches done with (committed, discarded, duplicates) are cleared every 10 minutes once older than
            the setting <i>Site sync: keep committed batches (hours)</i>.</span>
          <button onClick={clear} disabled={!done}>Clear those done with now</button>
        </p>)}
      {data.batches.length === 0 ? <p className="quiet small">No batches yet.</p> : (
        <table className="grid-table small">
          <thead><tr><th>#</th><th>State</th><th>Holds</th><th>Size</th><th>When</th><th>Answer and notes</th><th /></tr></thead>
          <tbody>{data.batches.map((b) => (
            <tr key={b.id}>
              <td title={b.batch_id ? `Batch id ${b.batch_id}` : "No batch id (sent before 19.9)"}>{b.seq}
                {b.batch_id && <div className="quiet mono">{String(b.batch_id).slice(0, 13)}…</div>}</td>
              <td>{b.direction === "in" && b.status === "failed" ? "failed: not all of it taken; tried again in order, or discard it" : (BATCH[b.status] || b.status)}{b.error && <div className="bad-text">{b.error}</div>}</td>
              <td>{(b.items || []).map((i) => i.name || i.id).join(", ")}</td>
              <td>{Math.max(1, Math.round((b.size || 0) / 1024))} KB</td>
              <td>{fmtDateTime(b.committed_at || b.sent_at || b.created_at)}</td>
              <td className="quiet">{b.reply ? `${b.reply.status || ""}${b.reply.site2 ? `, on the other site: ${b.reply.site2}` : ""}` : ""}
                {b.status === "duplicate" && b.attempts > 1 && <div>Sent {b.attempts} times.</div>}
                {(b.notes || []).length > 0 && <ul>{b.notes.map((n, i) => <li key={i}>{n}</li>)}</ul>}</td>
              <td>{b.direction === "in" && ["waiting", "received", "failed"].includes(b.status) && (
                <><button onClick={() => act(b, "commit")}>{b.status === "failed" ? "Try again" : "Commit"}</button> <button onClick={() => act(b, "discard")}>Discard</button></>)}</td>
            </tr>))}</tbody>
        </table>)}
    </div>
  );
}

// what a pairing was set up with, and what may be changed (owner, 29 Nov 2026, 17:48: "I need to be able to open the what was
// configured / edit it"): the sending side's what and when, the receiving side's commit; the address, the key and the kind
// stay (a pairing is made again for those)
function OpenDialog({ p, onClose, onDone }) {
  const sender = p.side === "sender";
  const [d, setD] = useState({ send_mode: p.send_mode || "manual", every_minutes: p.every_minutes || 60, scope: p.scope || { all: true },
    commit_mode: p.commit_mode || "manual" });
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const set = (k, v) => setD({ ...d, [k]: v });
  const dr = p.kind === "dr";
  async function save() {
    setBusy(true); setErr("");
    try {
      await post(`/api/v1/pairings/${p.id}`, sender ? { action: "change", send_mode: d.send_mode, every_minutes: d.every_minutes, scope: d.scope }
        : { action: "change", commit_mode: d.commit_mode }, "PUT");
      onDone(); onClose();
    } catch (e) { setErr(e.message); setBusy(false); }
  }
  return (
    <Modal title={`${p.name}: ${sender ? "sending" : "receiving"}`} wide onClose={onClose}
      actions={<><button onClick={onClose}>Close</button><button className="primary" disabled={busy} onClick={save}>{busy ? "Saving..." : "Save the changes"}</button></>}>
      <div className="ed-form">
        <table className="grid-table small"><tbody>
          <tr><th scope="row">This site</th><td>{sender ? "sends (Site 1)" : "takes (Site 2)"}</td></tr>
          <tr><th scope="row">{sender ? "Sends to" : "Comes from"}</th><td>{p.peer_name || "?"}{p.peer_url ? ` · ${p.peer_url}` : ""}</td></tr>
          <tr><th scope="row">Kind</th><td>{KIND[p.kind]}{dr ? " (the entire site, sent by itself, committed by itself)" : ""}</td></tr>
          <tr><th scope="row">State</th><td>{STATUS[p.status] || p.status}{p.last_error ? ` · ${p.last_error}` : ""}</td></tr>
          {sender && <tr><th scope="row">Certificate trusted</th><td>{p.peer_pin ? <code className="small">{p.peer_pin}</code> : "one this site trusts already"}</td></tr>}
          <tr><th scope="row">Batches</th><td>{sender ? `next is ${p.next_seq}` : `last taken ${p.last_seq}`}{p.last_sent_at ? `; last sent ${fmtDateTime(p.last_sent_at)}` : ""}
            {p.last_received_at ? `; last received ${fmtDateTime(p.last_received_at)}` : ""}</td></tr>
          <tr><th scope="row">Made</th><td>{fmtDateTime(p.created_at)} by {p.created_by}{p.modified_at ? `; changed ${fmtDateTime(p.modified_at)}` : ""}</td></tr>
          {p.note && <tr><th scope="row">Note</th><td>{p.note}</td></tr>}
        </tbody></table>
        {sender && !dr && <>
          <Field label="When">
            <select value={d.send_mode} onChange={(e) => set("send_mode", e.target.value)}>
              <option value="manual">By hand (Sync now)</option>
              <option value="auto">By itself: what changed, every few minutes</option>
            </select></Field>
          {d.send_mode === "auto" && <Field label="Every (minutes)"><input type="number" min={5} max={10080} value={d.every_minutes}
            onChange={(e) => set("every_minutes", Number(e.target.value))} /></Field>}
          <Field label="What"><Scope value={d.scope} onChange={(v) => set("scope", v)} /></Field>
          <p className="quiet small">The entire site takes in models and projects made later by itself; with chosen ones, tick a new
            one here and it goes at the next sync.</p></>}
        {sender && dr && <Field label="Every (minutes)"><input type="number" min={5} max={10080} value={d.every_minutes}
          onChange={(e) => set("every_minutes", Number(e.target.value))} /></Field>}
        {!sender && !dr && <Field label="Commit">
          <select value={d.commit_mode} onChange={(e) => set("commit_mode", e.target.value)}>
            <option value="manual">By a Super Admin (looking first)</option><option value="auto">By itself</option>
          </select></Field>}
        <p className="quiet small">The address, the key and the kind stay as they were made: to change them, remove the pairing and
          pair again.</p>
        {err && <p className="status bad">{err}</p>}
      </div>
    </Modal>
  );
}

function Row({ p, refresh, setMsg }) {
  const [open, setOpen] = useState(false);
  const [editing, setEditing] = useState(false);
  const [mode, setMode] = useState(p.commit_mode);
  const act = async (action, extra = {}) => {
    const sure = { stop: p.side === "receiver" && p.kind === "dr"
      ? "Stop the DR pairing and take over? This site stops being read only and people can work here. Failing back is pairing the other way."
      : "Stop this pairing? Nothing more is sent or taken until it is set up again.", remove: "Remove this pairing and its queue?" }[action];
    if (sure && !window.confirm(sure)) return;
    try {
      if (action === "remove") await apiFetch(`/api/v1/pairings/${p.id}`, { method: "DELETE" });
      else if (action === "send") { const r = await post(`/api/v1/pairings/${p.id}/send`); setMsg({ ok: true, text: r.message }); }
      else await post(`/api/v1/pairings/${p.id}`, { action, ...extra }, "PUT");
      refresh();
    } catch (e) { setMsg({ ok: false, text: e.message }); }
  };
  const b = p.batches || {};
  return (
    <>
      <tr>
        <td><b>{p.name}</b><div className="quiet small">{p.status === "key" ? "no site yet" : `${p.peer_name || "?"} · ${p.peer_url}`}</div></td>
        <td>{KIND[p.kind]}</td>
        <td>{STATUS[p.status] || p.status}{p.last_error && <div className="bad-text small">{p.last_error}</div>}</td>
        <td className="small">{p.side === "sender"
          ? (p.send_mode === "auto" ? `by itself, every ${p.every_minutes} min` : "by hand")
          : (p.commit_mode === "auto" ? "committed by itself" : "committed by a Super Admin")}
          <div className="quiet">{p.side === "sender" ? (p.scope?.all !== false ? "the entire site" : "chosen models and projects") : ""}</div></td>
        <td className="small">{p.lag}{Object.keys(b).length > 0 && <div className="quiet">{Object.entries(b).map(([k, n]) => `${n} ${BATCH[k] || k}`).join(", ")}</div>}</td>
        <td className="pairing-actions">
          {p.side === "sender" && p.status === "accepted" && <button className="primary" onClick={() => act("send")}>Sync now</button>}
          {p.side === "receiver" && p.status === "waiting" && (
            <>
              {p.kind === "content" && <select value={mode} onChange={(e) => setMode(e.target.value)}><option value="manual">Commit by hand</option><option value="auto">Commit by itself</option></select>}
              <button className="primary" onClick={() => act("accept", { commit_mode: mode })}>Accept</button>
              <button onClick={() => act("refuse")}>Refuse</button>
            </>)}
          {p.side === "receiver" && p.status === "accepted" && p.kind === "content" && (
            <button onClick={() => act("change", { commit_mode: p.commit_mode === "auto" ? "manual" : "auto" })}>
              {p.commit_mode === "auto" ? "Commit by hand" : "Commit by itself"}</button>)}
          {["waiting", "accepted"].includes(p.status) && <button onClick={() => act("stop")}>{p.side === "receiver" && p.kind === "dr" ? "Stop and take over" : "Stop"}</button>}
          {p.side === "sender" && p.status === "stopped" && <button onClick={() => act("resume")}>Resume</button>}
          <button onClick={() => setEditing(true)}>Open</button>
          <button onClick={() => setOpen(!open)}>{open ? "Hide batches" : "Batches"}</button>
          <button className="linkish" onClick={() => act("remove")}>Remove</button>
        </td>
      </tr>
      {open && <tr><td colSpan={6}><Batches p={p} onChange={refresh} /></td></tr>}
      {editing && <OpenDialog p={p} onClose={() => setEditing(false)} onDone={refresh} />}
    </>
  );
}

export default function PairingsPage() {
  const [gen, setGen] = useState(0);
  const { data, error } = useApi(`/api/v1/pairings?g=${gen}`);
  const [dialog, setDialog] = useState("");
  const [msg, setMsg] = useState({ ok: true, text: "" });
  if (error) return <p className="status bad">{error}</p>;
  if (!data) return <p>Loading...</p>;
  const refresh = () => setGen((g) => g + 1);
  const sending = data.pairings.filter((p) => p.side === "sender");
  const receiving = data.pairings.filter((p) => p.side === "receiver");
  const table = (rows) => (
    <table className="grid-table">
      <thead><tr><th>Pairing</th><th>Kind</th><th>State</th><th>How</th><th>Last</th><th /></tr></thead>
      <tbody>{rows.map((p) => <Row key={p.id} p={p} refresh={refresh} setMsg={setMsg} />)}</tbody>
    </table>
  );
  return (
    <div className="pairings-page">
      <p className="quiet">This site (<b>{data.local}</b>) is <b>{data.purpose}</b> (System settings › Site purpose: a label only). Sites are paired one way:
        the sending site's content goes over the other's, over HTTPS, in numbered batches each answered. Content sync carries models,
        projects and the organisation's content; DR sync adds the users and their roles (without their passwords: on the DR site people
        sign in through your directory, or set one with Forgot password) and keeps the other site read only.</p>
      {data.dr_copy && <p className="status warn">This site is a DR copy of <b>{data.dr_copy.from}</b>: read only. To work here (a failover),
        stop its DR pairing below. To fail back later, pair this site with the other one the other way.</p>}
      <div className="toolbar">
        <button className="primary" onClick={() => setDialog("pair")}>Pair with a site...</button>
        <button onClick={() => setDialog("key")}>Make a key...</button>
      </div>
      {msg.text && <p className={`status ${msg.ok ? "ok" : "bad"}`} role="status">{msg.text}</p>}
      <h3>Sending to</h3>
      {sending.length ? table(sending) : <p className="quiet">None: Pair with a site to send this site's content to another.</p>}
      <h3>Receiving from</h3>
      {receiving.length ? table(receiving) : <p className="quiet">None: Make a key for a site that will send here.</p>}
      {dialog === "pair" && <PairDialog onClose={() => setDialog("")} onDone={() => { setDialog(""); refresh(); }} />}
      {dialog === "key" && <KeyDialog onClose={() => setDialog("")} onDone={refresh} />}
    </div>
  );
}
