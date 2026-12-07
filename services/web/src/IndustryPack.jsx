// The industry packs' files (phase 39; owner 10 Nov 2026, D546 to D549): tiles to click and download on the library's
// Pack tab and on a reference model's page. The files are kept in the repository (library/industry-packs), put into
// Documents (Mayan) at start-up, and downloaded through the API: the book, the workbook, the metamodel Excel to study,
// the metamodel template, the ArchiMate 4 views, the Excel templates, the PowerPoints and the read-me.
import { useEffect, useState } from "react";
import { apiDownload, apiFetch, can } from "./auth";

const ICONS = { readme: "📄", book: "📘", workbook: "📗", metamodel: "📊", metamodel_template: "🧾", example_views: "🗺️",
  template: "📑", powerpoint: "📽️" };

export function size(n) {
  if (!n && n !== 0) return "";
  if (n < 1024) return `${n} B`;
  if (n < 1048576) return `${Math.round(n / 1024)} KB`;
  return `${(n / 1048576).toFixed(1)} MB`;
}

async function download(f) {
  await apiDownload(f.download, f.file_name);
}

function FileRow({ f }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  return (
    <li className="pack-file">
      <span className="pack-file-name" title={f.file_name}>{f.title}</span>
      <span className="quiet small">{f.type} · {size(f.file_size)}{f.versions > 1 ? ` · version ${f.versions}` : ""}</span>
      <button className="small" disabled={busy} title={`Download ${f.file_name}`}
        onClick={async () => { setBusy(true); setError(""); try { await download(f); } catch (e) { setError(e.message); } finally { setBusy(false); } }}>
        {busy ? "…" : "Download"}
      </button>
      {error && <span className="status error small">{error}</span>}
    </li>
  );
}

function LoadButton({ onDone }) {
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  if (!can("library.curate")) return null;
  return (
    <span className="pack-load">
      <button className="small" disabled={busy}
        title="Load the industry packs shipped with EA Explorer (library/industry-packs) into Documents now: new and changed files only"
        onClick={async () => {
          setBusy(true); setMsg("");
          try { const out = await apiFetch("/api/v1/industry-packs/load", { method: "POST", body: JSON.stringify({ folder: "shipped" }) }); setMsg(out.message); onDone?.(); }
          catch (e) { setMsg(e.message); } finally { setBusy(false); }
        }}>{busy ? "Loading…" : "Load packs from the folder on the server"}</button>
      {msg && <span className="quiet small"> {msg}</span>}
    </span>
  );
}

// model: a library reference model's id (guid); industry: a pack's own id instead (one installed from GitHub, D1118);
// compact: a smaller version for the model page
export function IndustryPackTiles({ model, industry, compact = false }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [n, setN] = useState(0);
  useEffect(() => {
    let live = true;
    setData(null); setError("");
    apiFetch(industry ? `/api/v1/industry-packs/${industry}` : `/api/v1/models/${model}/industry-pack`)
      .then((d) => live && setData(d)).catch((e) => live && setError(e.message));
    return () => { live = false; };
  }, [model, industry, n]);
  if (error) return <p className="status error">{error}</p>;
  if (!data) return <p className="quiet"><span className="spinner" aria-hidden="true" /> Reading the pack…</p>;
  if (!data.industry) return compact ? null : <p className="quiet">{data.message}</p>;
  return (
    <section className={`industry-pack${compact ? " compact" : ""}`} aria-label={`${data.name} industry pack`}>
      <div className="pack-head">
        <h3>{data.name} industry pack</h3>
        <span className="quiet small">{data.files} file{data.files === 1 ? "" : "s"} · {size(data.size)}
          {data.from_github && <> · version {data.from_github.version}, from {data.from_github.source_name}</>}</span>
        {!data.from_github && <LoadButton onDone={() => setN(n + 1)} />}
      </div>
      <div className="pack-grid">
        {data.tiles.map((t) => (
          <div key={t.kind} className={`pack-tile ${t.state === "loaded" ? "loaded" : "not-loaded"}`}>
            <div className="pack-name"><span><span aria-hidden="true">{ICONS[t.kind] || "📄"}</span> {t.title}</span>
              {t.state !== "loaded" && <span className="phase">not loaded</span>}</div>
            {!compact && <p>{t.about}</p>}
            {t.files.length ? <ul className="pack-files">{t.files.map((f) => <FileRow key={f.id} f={f} />)}</ul>
              : <p className="quiet small">Not loaded yet. Ask an admin to run <code>eax packs load</code>.</p>}
          </div>
        ))}
      </div>
    </section>
  );
}

// ---------------------------------------------------------------- industry packs from GitHub (D1118)
// Everyone sees the packs installed from GitHub as tiles; a Library Admin or Super Admin also sees where packs come from
// (EA Explorer's own repository and any added), checks them for new and updated packs and installs them, at any time
// after setup, with no new build of EA Explorer.
const STATE = { new: "New", update: "Update", installed: "Installed", "newer installed": "Newer installed", error: "Cannot be read" };

function Sources({ onChange }) {
  const [list, setList] = useState(null);
  const [f, setF] = useState({ url: "", branch: "", folder: "", name: "" });
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const load = () => apiFetch("/api/v1/industry-packs/sources").then(setList).catch((e) => setMsg(e.message));
  useEffect(() => { void load(); }, []);
  async function act(fn) {
    setBusy(true); setMsg("");
    try { const r = await fn(); setMsg(r?.message || ""); await load(); onChange?.(); return true; }
    catch (e) { setMsg(e.message); return false; } finally { setBusy(false); }
  }
  return (
    <div className="pack-sources">
      <h4>Where packs come from</h4>
      <ul className="plain">
        {(list || []).map((s) => (
          <li key={s.id}>
            <label title={s.enabled ? "Switch this source off: Check for packs no longer reads it" : "Switch this source on"}>
              <input type="checkbox" checked={s.enabled} disabled={busy} aria-label={`Read ${s.name}`}
                onChange={(e) => act(() => apiFetch(`/api/v1/industry-packs/sources/${s.id}`, { method: "PUT", body: JSON.stringify({ enabled: e.target.checked }) }))} />
              {" "}<b>{s.name}</b></label>{" "}
            <a href={s.address} target="_blank" rel="noreferrer" className="quiet small">{s.repo} · {s.branch} · {s.folder}</a>
            {!s.default && <button className="linkish small" disabled={busy} title="Remove this source: the packs installed from it stay"
              onClick={() => act(() => apiFetch(`/api/v1/industry-packs/sources/${s.id}`, { method: "DELETE" }))}>Remove source</button>}
          </li>
        ))}
      </ul>
      <div className="row-gap small">
        <input value={f.url} onChange={(e) => setF({ ...f, url: e.target.value })} aria-label="GitHub repository"
          placeholder="https://github.com/your-organisation/your-packs" size={42} />
        <input value={f.branch} onChange={(e) => setF({ ...f, branch: e.target.value })} aria-label="Branch" placeholder="main" size={10} />
        <input value={f.folder} onChange={(e) => setF({ ...f, folder: e.target.value })} aria-label="Folder" placeholder="industry-packs" size={14} />
        <input value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} aria-label="Source name" placeholder="A name for it" size={18} />
        <button className="small" disabled={busy || !f.url.trim()} title={!f.url.trim() ? "Fill in the GitHub repository first." : "Add this repository as a source of industry packs"}
          onClick={() => act(() => apiFetch("/api/v1/industry-packs/sources", { method: "POST", body: JSON.stringify(f) }))
            .then((ok) => ok && setF({ url: "", branch: "", folder: "", name: "" }))}>Add source</button>
      </div>
      {msg && <p className="quiet small">{msg}</p>}
    </div>
  );
}

export function IndustryPacksFromGitHub() {
  const [have, setHave] = useState(null);
  const [found, setFound] = useState(null);
  const [busy, setBusy] = useState("");
  const [msg, setMsg] = useState("");
  const [n, setN] = useState(0);
  const admin = can("library.curate");
  useEffect(() => {
    apiFetch("/api/v1/industry-packs").then((l) => setHave(l.filter((p) => p.from_github))).catch((e) => setMsg(e.message));
  }, [n]);
  async function check() {
    setBusy("check"); setMsg("");
    try { const r = await apiFetch("/api/v1/industry-packs/check", { method: "POST", body: "{}" }); setFound(r); setMsg(r.message); }
    catch (e) { setMsg(e.message); } finally { setBusy(""); }
  }
  async function install(p) {
    setBusy(p.id); setMsg("");
    try { const r = await apiFetch("/api/v1/industry-packs/install", { method: "POST", body: JSON.stringify({ source: p.source, pack: p.id }) }); setMsg(r.message); setN(n + 1); await check(); }
    catch (e) { setMsg(e.message); } finally { setBusy(""); }
  }
  async function remove(id) {
    setBusy(id); setMsg("");
    try { const r = await apiFetch(`/api/v1/industry-packs/installed/${id}`, { method: "DELETE" }); setMsg(r.message); setN(n + 1); if (found) await check(); }
    catch (e) { setMsg(e.message); } finally { setBusy(""); }
  }
  if (!admin && !have?.length) return null;
  return (
    <section className="packs-github" aria-label="Industry packs from GitHub">
      <h2>Industry packs from GitHub</h2>
      <p className="quiet small">More industry packs, added without a new version of EA Explorer: each from a GitHub repository's
        industry-packs folder, checked file by file before it is installed.</p>
      {admin && <>
        <Sources onChange={() => setFound(null)} />
        <button className="primary small" disabled={!!busy} onClick={check}
          title="Read every source switched on and list its packs: new, updates and installed">{busy === "check" ? "Checking…" : "Check for packs"}</button>
        {found && (
          <table className="grid-table small">
            <thead><tr><th>Pack</th><th>Version</th><th>Installed</th><th>From</th><th>State</th><th /></tr></thead>
            <tbody>
              {found.packs.map((p) => (
                <tr key={`${p.source}:${p.id}`}>
                  <td title={p.about || p.error || ""}><b>{p.name}</b>{p.industry && p.industry !== p.name ? <span className="quiet"> · {p.industry}</span> : null}
                    {p.models ? <span className="quiet"> · with {p.models} model{p.models === 1 ? "" : "s"} for the library</span> : null}</td>
                  <td>{p.version}</td><td>{p.installed_version || "–"}</td><td>{p.source_name}</td>
                  <td title={p.error || ""}>{STATE[p.state] || p.state}</td>
                  <td>{(p.state === "new" || p.state === "update") &&
                    <button className="small" disabled={!!busy} onClick={() => install(p)}
                      title={`${p.state === "new" ? "Install" : "Update to"} ${p.name} ${p.version}: ${p.files} files, ${size(p.size)}${p.models ? `; its ${p.models === 1 ? "model goes" : "models go"} in the library as reference models` : ""}`}>
                      {busy === p.id ? "Installing…" : p.state === "new" ? "Install" : "Update"}</button>}</td>
                </tr>
              ))}
              {found.problems.map((x) => <tr key={x.source}><td colSpan={6} className="status error">{x.source_name}: {x.error}</td></tr>)}
            </tbody>
          </table>
        )}
      </>}
      {msg && <p className="quiet small">{msg}</p>}
      {(have || []).map((p) => (
        <div key={p.industry} className="pack-github-one">
          <IndustryPackTiles industry={p.industry} />
          {admin && <button className="linkish small" disabled={!!busy} title="Take this pack out of the library (its documents stay in Documents)"
            onClick={() => remove(p.industry)}>Remove pack</button>}
        </div>
      ))}
    </section>
  );
}
