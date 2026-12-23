// The organisation's reference library (owner, 8 Nov 2026, phase 13.0.8, D300): #/reference-library[/<entry>].
// Documents and links in a free folder tree, with title, description, source and tags; search finds words inside the
// documents too; every version of a file is kept. Everyone reads it; Super Admins change it. Projects link to entries
// from their Reference tab (EnterprisePicker).
import { useEffect, useMemo, useState } from "react";
import { apiDownload, apiFetch, apiUpload } from "./auth";
import { refreshAll, useApi } from "./ModelViews";
import { Field, Modal } from "./ModelOps";
import { fmtDateTime } from "./fmt";

const size = (n) => (n > 1048576 ? `${(n / 1048576).toFixed(1)} MB` : n > 1024 ? `${Math.round(n / 1024)} kB` : `${n || 0} B`);

export default function ReferenceLibraryPage({ route }) {
  const id = route.replace(/^#\/reference-library\/?/, "").split("?")[0];
  return <section className="page">{id ? <EntryPage id={id} /> : <Library />}</section>;
}

// the TOGAF guides EA Explorer follows, with their pages at The Open Group (Release 12, R12.9): references only, no text
function Guides() {
  const { data } = useApi("/api/v1/reference-library/guides");
  if (!data) return null;
  return (
    <details className="ba-box">
      <summary><b>The TOGAF guides EA Explorer follows</b> <span className="small quiet">{data.guides.length}, at The Open Group</span></summary>
      <table className="grid-table small"><thead><tr><th>Number</th><th>Guide</th><th>What EA Explorer uses it for</th><th>Where</th></tr></thead>
        <tbody>{data.guides.map((g) => (
          <tr key={g.code}><td>{g.code}</td><td><a href={g.url} target="_blank" rel="noreferrer">{g.title}</a></td><td>{g.used_for}</td>
            <td className="quiet">{g.where}</td></tr>))}</tbody></table>
    </details>
  );
}

function Library() {
  // opened on a folder from the repository map (D324): #/reference-library?folder=...
  const [folder, setFolder] = useState(() => decodeURIComponent((window.location.hash.match(/[?&]folder=([^&]+)/) || [])[1] || ""));
  const [q, setQ] = useState("");
  const [query, setQuery] = useState("");
  const [tag, setTag] = useState("");
  const [kind, setKind] = useState("");
  const [deep, setDeep] = useState(false);
  // the first-run setup's guides step opens the zip upload (Release 12, R12.12): #/reference-library?upload=guides
  // and #/reference-library?upload=togaf | archimate | other opens that collection's (D1269)
  const asked = () => { const m = /[?&]upload=(guides|togaf|archimate|other)\b/.exec(window.location.hash); return m ? { k: m[1] } : null; };
  const [dlg, setDlg] = useState(asked);
  useEffect(() => {          // the same link followed while this page is open (R14: the full test, 24 Nov 2026)
    const seen = () => { const d = asked(); if (d) setDlg(d); };
    window.addEventListener("hashchange", seen);
    return () => window.removeEventListener("hashchange", seen);
  }, []);
  const [msg, setMsg] = useState({ ok: true, text: "" });
  const url = `/api/v1/reference-library?folder=${encodeURIComponent(folder)}&q=${encodeURIComponent(query)}&tag=${encodeURIComponent(tag)}&kind=${kind}&deep=${deep}`;
  const { data, error } = useApi(url);
  const depth = (f) => (f ? f.split("/").length : 0);
  async function act(fn) {
    try { const r = await fn(); setMsg({ ok: true, text: r?.message || "Done." }); refreshAll(); return r; } catch (e) { setMsg({ ok: false, text: e.message }); return null; }
  }
  if (error) return <p className="status bad">{error}</p>;
  if (!data) return <p className="quiet">Loading...</p>;
  const can = data.may_write;
  return (
    <div>
      <h1>Reference library</h1>
      <p className="quiet">The organisation's reference material, for everyone: standards, regulations, reference architectures, research, useful web
        pages. Search finds words inside the documents too. Every version of a file is kept. Super Admins add and change it; a project links to an
        entry from its Reference tab. (Each project's own reference material stays on its Reference tab.)</p>
      <Guides />
      {msg.text && <p className={`status ${msg.ok ? "ok" : "bad"}`}>{msg.text}</p>}
      <form className="row-gap filters" onSubmit={(e) => { e.preventDefault(); setQuery(q.trim()); }}>
        <input type="search" value={q} onChange={(e) => { setQ(e.target.value); if (!e.target.value) setQuery(""); }} placeholder="Search titles, tags and inside documents" aria-label="Search" style={{ minWidth: 320 }} />
        <button type="submit">Search</button>
        <select value={tag} onChange={(e) => setTag(e.target.value)} aria-label="Tag"><option value="">Any tag</option>
          {data.tags.map((t) => <option key={t.tag} value={t.tag}>{t.tag} ({t.n})</option>)}</select>
        <select value={kind} onChange={(e) => setKind(e.target.value)} aria-label="Kind"><option value="">Documents and links</option>
          <option value="file">Documents</option><option value="link">Links</option></select>
        <label className="small"><input type="checkbox" checked={deep} onChange={(e) => setDeep(e.target.checked)} /> include sub-folders</label>
        {can && <span className="push-right row-gap">
          <button type="button" className="primary" onClick={() => setDlg({ k: "file" })}>⬆ Add documents</button>
          <button type="button" onClick={() => setDlg({ k: "link" })}>🔗 Add a link</button>
          <button type="button" title="Your organisation's own guides, as a zip or a folder: its folders are kept" onClick={() => setDlg({ k: "guides" })}>⬆ Guides</button>
          <button type="button" title="Your licensed copies of the TOGAF Standard and its Series Guides, as a zip or a folder" onClick={() => setDlg({ k: "togaf" })}>⬆ TOGAF books</button>
          <button type="button" title="Your licensed copies of the ArchiMate Specification and its guides, as a zip or a folder" onClick={() => setDlg({ k: "archimate" })}>⬆ ArchiMate books</button>
          <button type="button" title="Any other reference material, as a zip or a folder: its folders are kept" onClick={() => setDlg({ k: "other" })}>⬆ Other reference material</button>
          <button type="button" onClick={() => { const n = window.prompt(`A new folder${folder ? ` in ${folder}` : ""}`, "");
            if (n && n.trim()) void act(() => apiFetch("/api/v1/reference-library/folders", { method: "POST", body: JSON.stringify({ path: folder ? `${folder}/${n.trim()}` : n.trim() }) })).then((r) => r && setFolder(r.path)); }}>＋ Folder</button>
        </span>}
      </form>
      <div className="ref-layout">
        <nav className="ref-tree" aria-label="Folders">
          <button className={`linkish ref-folder${!folder ? " on" : ""}`} onClick={() => setFolder("")}>📚 Reference library <span className="small quiet">{data.top_entries || ""}</span></button>
          {data.folders.map((f) => (
            <button key={f.path} className={`linkish ref-folder${folder === f.path ? " on" : ""}`} style={{ paddingLeft: 6 + 14 * depth(f.path) }}
              onClick={() => setFolder(f.path)} title={f.description || f.path}>📁 {f.path.split("/").pop()} <span className="small quiet">{f.entries || ""}</span></button>
          ))}
          {can && folder && <button className="linkish small bad-text" style={{ marginTop: 8 }}
            onClick={() => act(() => apiFetch("/api/v1/reference-library/folders", { method: "POST", body: JSON.stringify({ path: folder, delete: true }) })).then((r) => r && setFolder(""))}>Remove this folder (if empty)</button>}
        </nav>
        <div>
          <p className="small quiet">{data.searching ? `${data.entries.length} found${folder ? ` in ${folder}` : ""}` : (folder || "The top of the library")}</p>
          {!data.entries.length ? <p className="quiet">{data.searching ? "Nothing matches." : "Nothing here yet."}</p> : (
            <table className="grid-table">
              <thead><tr><th>Title</th><th>Tags</th><th>Source</th>{(data.searching || deep) && <th>Folder</th>}<th>Changed</th><th /></tr></thead>
              <tbody>{data.entries.map((e) => (
                <tr key={e.id}>
                  <td>{e.kind === "link" ? "🔗" : "📄"} <a href={`#/reference-library/${e.id}`}><b>{e.title}</b></a>
                    {e.kind === "file" && <span className="small quiet"> v{e.version}{e.has_text ? "" : " · no text to search"}</span>}
                    {e.description && <div className="small quiet">{e.description.slice(0, 160)}</div>}
                    {e.excerpt && <div className="small ref-excerpt">…{e.excerpt}…</div>}</td>
                  <td>{e.tags.map((t) => <button key={t} className="tag-chip" onClick={() => setTag(t)}>{t}</button>)}</td>
                  <td className="small">{e.source}</td>
                  {(data.searching || deep) && <td className="small">{e.folder || "–"}</td>}
                  <td className="small nowrap">{fmtDateTime(e.modified_at)}</td>
                  <td className="nowrap small">{e.kind === "link" ? <a href={e.url} target="_blank" rel="noreferrer">Open ↗</a>
                    : <button className="linkish" onClick={() => act(() => apiDownload(`/api/v1/reference-library/${e.id}/file`, e.file_name))}>⬇ Download</button>}</td>
                </tr>
              ))}</tbody>
            </table>
          )}
        </div>
      </div>
      {dlg && COLLECTIONS[dlg.k] && can && <CollectionDialog k={dlg.k} onClose={(m) => { setDlg(null); if (m) setMsg({ ok: true, text: m }); }} />}
      {dlg && !COLLECTIONS[dlg.k] && <AddDialog k={dlg.k} folder={folder} folders={data.folders} onClose={(m) => { setDlg(null); if (m) setMsg({ ok: true, text: m }); }} />}
    </div>
  );
}

// what can be uploaded as a zip or a folder (Release 12, R12.12, D885; D1269, owner, 23 Dec 2026, 08:16: "just the way we
// can upload TOGAF books, can we also add archimate books. Also add the ability to add other reference material, which can
// be a folder or a zip"): unpacked into the library, its folders kept, each file stored in Documents; uploading it again
// after changes keeps a new version of what changed. The books are your licensed copies: never copied or published.
export const COLLECTIONS = {
  guides: { title: "Your organisation's guides", folder: "Organisation guides", tag: "Organisation guide",
    what: "Put your guides in folders as you see fit." },
  togaf: { title: "TOGAF books", folder: "Standards/TOGAF", tag: "TOGAF book", licensed: true,
    what: "Your organisation's licensed copies of the TOGAF Standard and the TOGAF Series Guides (The Open Group), as you downloaded them." },
  archimate: { title: "ArchiMate books", folder: "Standards/ArchiMate", tag: "ArchiMate book", licensed: true,
    what: "Your organisation's licensed copies of the ArchiMate Specification and its guides (The Open Group), as you downloaded them." },
  other: { title: "Other reference material", folder: "Other reference material", tag: "Reference material",
    what: "Anything else your architects should be able to find: regulations, research, reference architectures, papers." },
};
const PART = 80 * 1024 * 1024;   // the front door takes 100 MB a request: a folder goes in parts of 80 MB at most
const ONE = 95 * 1024 * 1024;

function CollectionDialog({ k, onClose }) {
  const c = COLLECTIONS[k];
  const [how, setHow] = useState("zip");
  const [zip, setZip] = useState(null);
  const [files, setFiles] = useState([]);
  const [folder, setFolder] = useState(c.folder);
  const [ai, setAi] = useState(false);
  const [busy, setBusy] = useState("");
  const [err, setErr] = useState("");
  const big = (how === "zip" ? (zip ? [zip] : []) : files).filter((f) => f.size > ONE);
  const ready = (how === "zip" ? !!zip : files.length > 0) && !big.length;
  function form() {
    const fd = new FormData(); fd.append("folder", folder);
    if (c.licensed) fd.append("ai", ai ? "true" : "false");
    return fd;
  }
  async function save() {
    setErr(""); setBusy("Unpacking and storing…");
    try {
      let r;
      if (how === "zip") {
        const fd = form(); fd.append("file", zip);
        r = await apiUpload(`/api/v1/reference-library/collections/${k}`, fd);
      } else {
        // the same top folder in every part, so each part lands where the whole folder would
        const parts = [[]]; let size = 0;
        for (const f of files) {
          if (parts[parts.length - 1].length && (size + f.size > PART || parts[parts.length - 1].length >= 400)) { parts.push([]); size = 0; }
          parts[parts.length - 1].push(f); size += f.size;
        }
        const sum = { added: 0, updated: 0, unchanged: 0 };
        for (let i = 0; i < parts.length; i += 1) {
          setBusy(parts.length > 1 ? `Uploading part ${i + 1} of ${parts.length}…` : "Uploading and storing…");
          const fd = form();
          for (const f of parts[i]) { fd.append("files", f); fd.append("paths", f.webkitRelativePath || f.name); }
          r = await apiUpload(`/api/v1/reference-library/collections/${k}`, fd);
          sum.added += r.added || 0; sum.updated += r.updated || 0; sum.unchanged += r.unchanged || 0;
        }
        if (parts.length > 1) r = { message: `${c.title} are in the Reference library under ${r.folder}: ${sum.added} added`
          + (sum.updated ? `, ${sum.updated} updated (a new version kept)` : "") + (sum.unchanged ? `, ${sum.unchanged} unchanged` : "") + "." };
      }
      refreshAll(); onClose(r.message);
    } catch (e) { setErr(e.message); setBusy(""); }
  }
  return (
    <Modal title={`${c.title}, as a zip or a folder`} onClose={() => onClose()} wide
      actions={<><button onClick={() => onClose()}>Cancel</button><button className="primary" disabled={!ready || !!busy} title={!ready ? (big.length ? "A file is larger than 95 MB." : "Choose a zip or a folder first.") : busy ? "Wait: it is still working." : ""} onClick={save}>{busy || "Upload"}</button></>}>
      {err && <p className="status bad">{err}</p>}
      <p className="quiet small">{c.what} Each file is stored in Documents, keeps its folder, is tagged {c.tag} and is found by search like any
        document here. Upload the same zip or folder again after changes: what changed gets a new version, the rest stays as it is. At most 500 files
        and 500 MB at a time; a zip, and each file, at most 95 MB (a bigger folder is sent in parts by itself).</p>
      {c.licensed && <p className="small">These are The Open Group's publications. They are kept in this installation only, for the people who
        sign in to it: EA Explorer never copies, publishes or sends them anywhere. Each is tagged Licensed copy and marked not for AI unless you say
        your licence allows it.</p>}
      <div className="ed-form">
        <div className="row-gap" role="radiogroup" aria-label="Upload">
          <label><input type="radio" name="how" checked={how === "zip"} onChange={() => setHow("zip")} /> a zip</label>
          <label><input type="radio" name="how" checked={how === "folder"} onChange={() => setHow("folder")} /> a folder</label>
        </div>
        {how === "zip"
          ? <Field label="The zip"><input type="file" accept=".zip,application/zip" onChange={(e) => setZip(e.target.files[0] || null)} /></Field>
          : <Field label="The folder" hint={files.length ? `${files.length} files` : "Its sub-folders come too."}>
              <input type="file" webkitdirectory="" directory="" multiple onChange={(e) => setFiles(Array.from(e.target.files || []))} /></Field>}
        {!!big.length && <p className="status bad small">Larger than 95 MB, so not uploaded this way: {big.map((f) => f.name).join(", ")}. Add it with Add documents in parts, or keep it outside the library.</p>}
        <Field label="Into the folder"><input value={folder} onChange={(e) => setFolder(e.target.value)} /></Field>
        {c.licensed && <label className="small"><input type="checkbox" checked={ai} onChange={(e) => setAi(e.target.checked)} /> our licence allows AI assistants to read these</label>}
      </div>
    </Modal>
  );
}

function AddDialog({ k, folder, folders, onClose }) {
  const [f, setF] = useState({ folder, title: "", url: "", description: "", source: "", tags: "" });
  const [files, setFiles] = useState([]);
  const [busy, setBusy] = useState("");
  const [err, setErr] = useState("");
  const set = (key, v) => setF((x) => ({ ...x, [key]: v }));
  async function save() {
    setErr("");
    try {
      if (k === "link") {
        const r = await apiFetch("/api/v1/reference-library/links", { method: "POST", body: JSON.stringify(f) });
        refreshAll(); onClose(r.message); return;
      }
      const failed = [];
      for (const [i, file] of files.entries()) {
        setBusy(`Adding ${i + 1} of ${files.length}…`);
        const fd = new FormData(); fd.append("file", file);
        for (const key of ["folder", "description", "source", "tags"]) if (f[key]) fd.append(key, f[key]);
        if (files.length === 1 && f.title.trim()) fd.append("title", f.title.trim());
        try { await apiUpload("/api/v1/reference-library/files", fd); } catch (e) { failed.push(`${file.name}: ${e.message}`); }
      }
      refreshAll();
      if (failed.length) { setErr(`Not added: ${failed.join("; ")}`); setBusy(""); return; }
      onClose(`${files.length} document${files.length === 1 ? "" : "s"} added.`);
    } catch (e) { setErr(e.message); setBusy(""); }
  }
  const ready = k === "link" ? f.title.trim() && f.url.trim() : files.length > 0;
  return (
    <Modal title={k === "link" ? "Add a link" : "Add documents"} onClose={() => onClose()} wide
      actions={<><button onClick={() => onClose()}>Cancel</button><button className="primary" disabled={!ready || !!busy} title={(!ready) ? "Not ready yet: what it needs is still loading." : (!!busy) ? "Wait: it is still working." : ""} onClick={save}>{busy || "Add"}</button></>}>
      {err && <p className="status bad">{err}</p>}
      <div className="ed-form">
        <Field label="Folder"><input list="ref-folders" value={f.folder} onChange={(e) => set("folder", e.target.value)} placeholder="the top of the library" />
          <datalist id="ref-folders">{folders.map((x) => <option key={x.path} value={x.path} />)}</datalist></Field>
        {k === "file" && <Field label="Files" hint="(one or more; the text inside PDF, Word, PowerPoint and Excel files is kept for search)">
          <input type="file" multiple onChange={(e) => { setFiles([...files, ...e.target.files]); e.target.value = ""; }} />
          {files.length > 0 && <ul className="small">{files.map((x, i) => <li key={`${x.name}${i}`}>{x.name}
            <button className="linkish" onClick={() => setFiles(files.filter((_y, j) => j !== i))}> Remove</button></li>)}</ul>}</Field>}
        {(k === "link" || files.length <= 1) && <Field label="Title" hint={k === "file" ? "(empty: from the file's name)" : ""}>
          <input value={f.title} onChange={(e) => set("title", e.target.value)} /></Field>}
        {k === "link" && <Field label="Address"><input value={f.url} onChange={(e) => set("url", e.target.value)} placeholder="https://" /></Field>}
        <Field label="Description"><textarea rows={3} value={f.description} onChange={(e) => set("description", e.target.value)} /></Field>
        <div className="row-gap">
          <Field label="Source"><input value={f.source} onChange={(e) => set("source", e.target.value)} placeholder="e.g. The Open Group, a regulator, a team" /></Field>
          <Field label="Tags" hint="(comma separated)"><input value={f.tags} onChange={(e) => set("tags", e.target.value)} /></Field>
        </div>
      </div>
    </Modal>
  );
}

function EntryPage({ id }) {
  const { data: e, error } = useApi(`/api/v1/reference-library/${id}`);
  const [edit, setEdit] = useState(null);
  const [msg, setMsg] = useState({ ok: true, text: "" });
  async function act(fn) {
    try { const r = await fn(); setMsg({ ok: true, text: r?.message || "Done." }); refreshAll(); return r; } catch (er) { setMsg({ ok: false, text: er.message }); return null; }
  }
  if (error) return <><p><a href="#/reference-library">‹ Reference library</a></p><p className="status bad">{error}</p></>;
  if (!e) return <p className="quiet">Loading...</p>;
  function newVersion() {
    const inp = document.createElement("input");
    inp.type = "file";
    inp.onchange = () => {
      const file = inp.files[0];
      if (!file) return;
      const note = window.prompt("What changed in this version? (optional)", "") || "";
      const fd = new FormData(); fd.append("file", file); fd.append("note", note);
      void act(() => apiUpload(`/api/v1/reference-library/${id}/versions`, fd));
    };
    inp.click();
  }
  return (
    <div>
      <p className="small"><a href="#/reference-library">‹ Reference library</a>{e.folder && <> › {e.folder}</>}</p>
      <h1>{e.kind === "link" ? "🔗" : "📄"} {e.title}</h1>
      {msg.text && <p className={`status ${msg.ok ? "ok" : "bad"}`}>{msg.text}</p>}
      <div className="row-gap">
        {e.kind === "link" ? <a className="button primary" href={e.url} target="_blank" rel="noreferrer">Open ↗</a>
          : <button className="primary" onClick={() => act(() => apiDownload(`/api/v1/reference-library/${id}/file`, e.file_name))}>⬇ Download (v{e.version})</button>}
        {e.may_write && <>
          {e.kind === "file" && <button onClick={newVersion}>⬆ New version</button>}
          <button onClick={() => setEdit({ title: e.title, description: e.description, source: e.source, tags: e.tags.join(", "), folder: e.folder, url: e.url })}>✎ Change</button>
          <button className="danger" onClick={() => { if (window.confirm(`Delete ${e.title} from the reference library? Its files go to the document store's trash.`))
            void act(() => apiFetch(`/api/v1/reference-library/${id}`, { method: "DELETE" })).then((r) => { if (r) window.location.hash = "#/reference-library"; }); }}>Delete</button></>}
      </div>
      <table className="grid-table" style={{ marginTop: 12 }}><tbody>
        {e.kind === "link" && <tr><th>Address</th><td><a href={e.url} target="_blank" rel="noreferrer">{e.url}</a></td></tr>}
        {e.kind === "file" && <tr><th>File</th><td>{e.file_name}{e.has_text ? "" : <span className="quiet"> (no text could be read from it for search)</span>}</td></tr>}
        <tr><th>Description</th><td style={{ whiteSpace: "pre-line" }}>{e.description || <span className="quiet">–</span>}</td></tr>
        <tr><th>Source</th><td>{e.source || <span className="quiet">–</span>}</td></tr>
        <tr><th>Tags</th><td>{e.tags.map((t) => <span key={t} className="chip small">{t}</span>)}</td></tr>
        <tr><th>Added</th><td>{e.created_by}, {fmtDateTime(e.created_at)}</td></tr>
        <tr><th>Changed</th><td>{e.modified_by}, {fmtDateTime(e.modified_at)}</td></tr>
      </tbody></table>
      {e.kind === "file" && <>
        <h3>Versions</h3>
        <table className="grid-table small"><thead><tr><th>Version</th><th>File</th><th>Size</th><th>What changed</th><th>By</th><th /></tr></thead>
          <tbody>{e.versions.map((v) => (
            <tr key={v.version}><td>v{v.version}{v.version === e.version && " (current)"}</td><td>{v.file_name}</td><td>{size(v.size_bytes)}</td>
              <td>{v.note}</td><td>{v.by_user} · {fmtDateTime(v.at)}</td>
              <td><button className="linkish" onClick={() => act(() => apiDownload(`/api/v1/reference-library/${id}/file?version=${v.version}`, v.file_name))}>⬇</button></td></tr>
          ))}</tbody></table></>}
      {edit && (
        <Modal title={`Change ${e.title}`} onClose={() => setEdit(null)} wide
          actions={<><button onClick={() => setEdit(null)}>Cancel</button><button className="primary" disabled={!edit.title.trim()} title={(!edit.title.trim()) ? "Fill in the title first." : ""}
            onClick={() => act(() => apiFetch(`/api/v1/reference-library/${id}`, { method: "PUT", body: JSON.stringify(edit) })).then((r) => r && setEdit(null))}>Save</button></>}>
          <div className="ed-form">
            <Field label="Title"><input value={edit.title} onChange={(x) => setEdit({ ...edit, title: x.target.value })} /></Field>
            {e.kind === "link" && <Field label="Address"><input value={edit.url} onChange={(x) => setEdit({ ...edit, url: x.target.value })} /></Field>}
            <Field label="Folder"><input value={edit.folder} onChange={(x) => setEdit({ ...edit, folder: x.target.value })} /></Field>
            <Field label="Description"><textarea rows={3} value={edit.description} onChange={(x) => setEdit({ ...edit, description: x.target.value })} /></Field>
            <Field label="Source"><input value={edit.source} onChange={(x) => setEdit({ ...edit, source: x.target.value })} /></Field>
            <Field label="Tags"><input value={edit.tags} onChange={(x) => setEdit({ ...edit, tags: x.target.value })} /></Field>
          </div>
        </Modal>
      )}
    </div>
  );
}

// a project's Reference tab: link an entry of the organisation's library into the project's Reference area
export function EnterprisePicker({ p, folder, onClose }) {
  const [q, setQ] = useState("");
  const { data } = useApi(`/api/v1/reference-library/pick?q=${encodeURIComponent(q)}`);
  const [err, setErr] = useState("");
  const [done, setDone] = useState([]);
  const list = useMemo(() => data?.entries || [], [data]);
  async function link(e) {
    setErr("");
    try {
      await apiFetch(`/api/v1/projects/${p.id}/links`, { method: "POST", body: JSON.stringify({ title: e.title, url: `#/reference-library/${e.id}`,
        folder, description: `From the enterprise reference library${e.folder ? ` (${e.folder})` : ""}`, kind: "Artifact" }) });
      setDone([...done, e.id]); refreshAll();
    } catch (er) { setErr(er.message); }
  }
  return (
    <Modal title="Link from the enterprise reference library" onClose={onClose} wide actions={<button className="primary" onClick={onClose}>Done</button>}>
      <p className="small quiet">Each entry is linked into this project's Reference area; the link always opens the library's current version.</p>
      <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search the library" aria-label="Search the library" style={{ width: "100%" }} />
      {err && <p className="status bad">{err}</p>}
      {!data ? <p className="quiet">Loading...</p> : !list.length ? <p className="quiet">Nothing found{q ? "" : ": the library is empty"}.</p> : (
        <table className="grid-table small" style={{ marginTop: 8 }}><tbody>{list.map((e) => (
          <tr key={e.id}><td>{e.kind === "link" ? "🔗" : "📄"} <b>{e.title}</b> <span className="quiet">{e.folder}</span></td>
            <td>{(e.tags || []).join(", ")}</td>
            <td className="nowrap">{done.includes(e.id) ? <span className="quiet">linked</span> : <button className="linkish" onClick={() => link(e)}>＋ Link it</button>}</td></tr>
        ))}</tbody></table>
      )}
    </Modal>
  );
}
