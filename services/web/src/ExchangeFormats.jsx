// XML exchange (Release 19.8, D1255; owner, 19 Dec 2026): the XML formats a model downloads in and uploads from.
// EA Explorer's own (eax-model/1), the ArchiMate 4 exchange draft, and the custom ones a Model Admin (of any model) or a
// Super Admin adds: an XSD and two XSLTs (into EA Explorer's XML and out of it). An uploaded XML file is recognised by its
// namespace, so Upload and Merge take any of them with nothing to choose.
import { useState } from "react";
import { apiFetch, apiUpload } from "./auth";
import { refreshAll, useApi } from "./ModelViews";

const FORMATS = "/api/v1/exchange-formats";

// The format to download in: a select, and (for those who may) the formats to add or remove
export function XmlFormatPicker({ value, onChange }) {
  const { data, error } = useApi(FORMATS);
  const [manage, setManage] = useState(false);
  const formats = data?.formats || [];
  if (error) return <p className="status bad">{error}</p>;
  const chosen = formats.find((f) => f.code === value);
  return (
    <div>
      <select aria-label="XML format" value={value} onChange={(e) => onChange(e.target.value)}>
        {formats.map((f) => <option key={f.code} value={f.code}>{f.name}{f.builtin ? "" : " (custom)"}</option>)}
      </select>
      {chosen && <p className="quiet small-note">{chosen.description}</p>}
      <p className="quiet small-note">
        <a href="#" onClick={(e) => { e.preventDefault(); setManage(!manage); }}>{manage ? "Hide the formats" : "The XML formats..."}</a>
      </p>
      {manage && <FormatList formats={formats} mayManage={!!data?.may_manage} />}
    </div>
  );
}

function FormatList({ formats, mayManage }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");
  async function files(code) {
    setError("");
    try {
      const out = await apiFetch(`${FORMATS}/${encodeURIComponent(code)}`);
      for (const [part, text] of Object.entries(out)) {
        if (part === "code") continue;
        const a = document.createElement("a");
        a.href = URL.createObjectURL(new Blob([text], { type: "application/xml" }));
        a.download = `${code}-${part}.${part === "xsd" ? "xsd" : "xsl"}`;
        a.click();
      }
    } catch (e) { setError(e.message); }
  }
  async function remove(code) {
    if (!window.confirm(`Remove the XML format ${code}? Files already made in it stay as they are.`)) return;
    setBusy(code); setError("");
    try { await apiFetch(`${FORMATS}/${encodeURIComponent(code)}`, { method: "DELETE" }); refreshAll(); }
    catch (e) { setError(e.message); }
    setBusy("");
  }
  return (
    <div className="ed-form">
      <table className="grid-table small">
        <thead><tr><th>Format</th><th>Namespace</th><th></th></tr></thead>
        <tbody>
          {formats.map((f) => (
            <tr key={f.code}>
              <td><b>{f.name}</b><br /><span className="quiet">{f.code}{f.builtin ? ", comes with EA Explorer" : `, added by ${f.created_by || "?"}`}</span></td>
              <td><code>{f.namespace}</code></td>
              <td>
                <button type="button" onClick={() => files(f.code)} title="Its XSD and XSLTs: to read, or to start a format of your own from">⬇ Files</button>
                {!f.builtin && <button type="button" disabled={!mayManage || busy === f.code}
                  title={mayManage ? "Remove this format" : "Only a Model Admin (of any model) or a Super Admin removes formats."}
                  onClick={() => remove(f.code)}>Remove</button>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {error && <p className="status bad">{error}</p>}
      {mayManage ? <AddFormat /> : <p className="quiet small-note">A Model Admin (of any model) or a Super Admin adds formats.</p>}
    </div>
  );
}

function AddFormat() {
  const [code, setCode] = useState("");
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [parts, setParts] = useState({ xsd: null, to_eax: null, from_eax: null });
  const [error, setError] = useState("");
  const [done, setDone] = useState("");
  const [busy, setBusy] = useState(false);
  const ready = code && name && parts.xsd && parts.to_eax && parts.from_eax;
  async function add() {
    setBusy(true); setError(""); setDone("");
    const form = new FormData();
    form.append("code", code); form.append("name", name); form.append("description", description);
    for (const [k, f] of Object.entries(parts)) form.append(k, f);
    try { const out = await apiUpload(FORMATS, form); setDone(`Added ${out.name} (${out.namespace}).`); refreshAll(); }
    catch (e) { setError(e.message); }
    setBusy(false);
  }
  const file = (k, label, tip) => (
    <label title={tip}>{label} <input type="file" accept=".xsd,.xsl,.xslt,.xml" onChange={(e) => setParts({ ...parts, [k]: e.target.files?.[0] || null })} /></label>
  );
  return (
    <fieldset>
      <legend>Add a format</legend>
      <label>Code <input value={code} onChange={(e) => setCode(e.target.value)} placeholder="acme-cmdb" /></label>
      <label>Name <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Acme CMDB" /></label>
      <label>Description <input value={description} onChange={(e) => setDescription(e.target.value)} /></label>
      {file("xsd", "XSD", "The format's schema: it must name a targetNamespace, which is how an upload is recognised")}
      {file("to_eax", "XSLT into EA Explorer's XML", "Turns a file of the format into eax-model/1 (download EA Explorer's own format's files to see it)")}
      {file("from_eax", "XSLT out of EA Explorer's XML", "Turns eax-model/1 into a file of the format")}
      <p className="quiet small-note">The XSLTs run with no access to files or the network. Each file is checked before the format is kept.</p>
      <button type="button" className="primary" disabled={!ready || busy}
        title={ready ? "" : "Give the code, the name and all three files."} onClick={add}>{busy ? "Checking..." : "Add the format"}</button>
      {done && <p className="status ok">{done}</p>}
      {error && <p className="status bad">{error}</p>}
    </fieldset>
  );
}
