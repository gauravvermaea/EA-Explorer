// System Admin › Settings › Antivirus (D1242; owner, 18 Dec 2026, 22:08: "antivurus need its own tab"): virus scanning of
// every upload with ClamAV (D1236) on or off, whether ClamAV answers and its version, what happens to an upload while it
// does not answer (the setting antivirus_unavailable, keep by default), how many files were scanned, kept unchecked and
// refused, and the newest viruses found. Only a Super Admin changes the switch and the setting; IT Admins see them. The
// switch is the same as System admin › Services and .\eax service antivirus on|off. Not in Lite or the Lab (lite.js).
import { useEffect, useState } from "react";
import { apiFetch, can } from "./auth";
import { fmtDateTime } from "./fmt";

export default function AntivirusAdmin() {
  const [d, setD] = useState(null);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  const mine = can("settings.manage");
  const load = () => apiFetch("/api/v1/admin/antivirus").then(setD).catch((e) => setMsg(e.message));
  useEffect(() => {
    void load();
    const t = setInterval(load, 10000);          // ClamAV may be loading its virus list: read again every 10 seconds
    return () => clearInterval(t);
  }, []);
  if (!d) return msg ? <p className="status bad">{msg}</p> : <p className="quiet">Loading...</p>;
  if (!d.used) return <p className="quiet">This kind of installation has no virus scanning: your computer's own antivirus checks files.</p>;
  const turn = async (on) => {
    setBusy(true);
    setMsg(on ? "Starting ClamAV..." : "Stopping ClamAV...");
    try {
      await apiFetch("/api/v1/admin/services/antivirus", { method: "PUT", body: JSON.stringify({ on }) });
      setMsg(on ? "On. ClamAV downloads its virus list in the background (a few minutes the first time); uploads keep working meanwhile."
        : "Off. Uploaded files are no longer checked for viruses.");
      await load();
    } catch (e) { setMsg(e.message); }
    setBusy(false);
  };
  const setWhenDown = async (v) => {
    try {
      const out = await apiFetch("/api/v1/admin/settings", { method: "PUT", body: JSON.stringify({ antivirus_unavailable: v }) });
      setMsg(out.note || "Saved."); await load();
    } catch (e) { setMsg(e.message); }
  };
  const state = !d.on ? ["off", "Off: uploaded files are not checked"]
    : d.answering ? ["running", `On: ClamAV is answering (${d.engine})`]
    : ["busy", "On: ClamAV is not answering yet (starting, or loading its virus list)"];
  return (
    <div className="antivirus-admin">
      <h2>Antivirus: check uploaded files for viruses (ClamAV)</h2>
      <p className="quiet">While it is on, every file is checked by ClamAV before it is kept: documents and deliverables, templates,
        a model's imports, the service desk's attachments and backups uploaded to be restored. A file with a virus is refused with the
        virus's name and written to the audit trail; a clean file is marked "Scanned by ClamAV" on the file screens. ClamAV keeps its
        virus list up to date by itself and uses about 1 to 1.5 GB of memory, so it is off on a laptop unless you switch it on.</p>
      <label className="switch-label">
        <input type="checkbox" checked={!!d.on} disabled={!mine || busy} onChange={(e) => turn(e.target.checked)} />
        {" "}Check uploads for viruses (ClamAV): <b>{d.on ? "on" : "off"}</b></label>
      <p><span className={`svc-state ${state[0]}`}>{state[1]}</span></p>
      {d.warning && <p className="small status warn">⚠ {d.warning}</p>}
      {!mine && <p className="small quiet">Only a Super Admin changes these.</p>}

      <h3>While ClamAV is not answering</h3>
      <p className="small quiet">ClamAV takes a few minutes to start and to load its virus list. Meanwhile an upload is either kept
        unchecked, without the mark, or refused until ClamAV answers.</p>
      <label className="small">While ClamAV is not answering{" "}
        <select value={d.when_down || "keep"} disabled={!mine} onChange={(e) => setWhenDown(e.target.value)}>
          <option value="keep">Keep the file unchecked (the default)</option>
          <option value="refuse">Refuse the upload</option>
        </select></label>

      <h3>What it has checked</h3>
      <table className="grid-table small">
        <tbody>
          <tr><th>Scanned clean</th><td>{d.counts?.clean ?? 0}</td></tr>
          <tr><th>Kept unchecked (off, or not answering)</th><td>{d.counts?.unchecked ?? 0}</td></tr>
          <tr><th>Refused with a virus</th><td>{d.counts?.infected ?? 0}</td></tr>
          <tr><th>Last scanned</th><td>{d.last_scan_at ? fmtDateTime(d.last_scan_at) : "Never"}</td></tr>
        </tbody>
      </table>

      <h3>Viruses found</h3>
      {(d.found || []).length === 0 ? <p className="small quiet">None.</p> : (
        <table className="grid-table small">
          <thead><tr><th>When</th><th>File</th><th>Virus</th></tr></thead>
          <tbody>{d.found.map((f) => <tr key={`${f.scanned_at}-${f.file_name}`}><td>{fmtDateTime(f.scanned_at)}</td><td>{f.file_name}</td><td>{f.virus}</td></tr>)}</tbody>
        </table>)}
      {msg && <p className="small quiet">{msg}</p>}
    </div>
  );
}
