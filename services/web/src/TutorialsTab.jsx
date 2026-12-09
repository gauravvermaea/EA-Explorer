// System Admin › Tools › Self-test › Tutorials (D1133; owner, 8 Dec 2026, 22:03: "I need a tab to run these tests with or
// wothout folming"; "Fllming is not on by default command line or UI"). The tutorials suite (services/api/eax/testing/
// tutorials_check.py, D1131): every tutorial's files downloaded from the tutorials repository, every lesson's loads done
// on the screens in a browser in models of the run's own (D1138: always on the screens, counted in the screens' coverage),
// every answer file read. Run it here, filmed or not (not by default): filmed, one video a chain, played and downloaded
// here. A run's checks, by tutorial.
import { useEffect, useState } from "react";
import { apiBlobUrl, apiDownload, apiFetch } from "./auth";
import { fmtDateTime } from "./fmt";

const OUT = { passed: ["ok-text", "✓"], failed: ["bad-text", "✗"], skipped: ["quiet", "–"], warning: ["warn-text", "!"] };
const STATE = { queued: "Starting", running: "Running", passed: "Passed", failed: "Failed", error: "Could not finish", stopped: "Stopped" };

function Video({ runId, path, chain }) {
  const [url, setUrl] = useState("");
  const [err, setErr] = useState("");
  useEffect(() => () => { if (url) URL.revokeObjectURL(url); }, [url]);
  const play = () => apiBlobUrl(`/api/v1/admin/tests/${runId}/files/${path}`).then(setUrl).catch((e) => setErr(e.message));
  return (
    <div className="tutorial-video">
      <b>{chain}</b>{" "}
      {!url && <button onClick={play}>▶ Play</button>}{" "}
      <button onClick={() => apiDownload(`/api/v1/admin/tests/${runId}/files/${path}`).catch((e) => setErr(e.message))}>⬇ Download</button>
      {err && <span className="bad-text small"> {err}</span>}
      {url && <video className="story-shot" src={url} controls autoPlay aria-label={`The ${chain} tutorials, filmed`} />}
    </div>
  );
}

export default function TutorialsTab({ busy, onStarted, onOpen }) {
  const [runs, setRuns] = useState(null);
  const [runId, setRunId] = useState(null);
  const [data, setData] = useState(null);
  const [film, setFilm] = useState(false);          // never filmed unless asked (owner, 22:03)
  const [starting, setStarting] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");
  useEffect(() => {
    apiFetch("/api/v1/admin/tests/suite-runs/tutorials").then((d) => setRuns(d.runs)).catch((e) => setErr(e.message));
  }, []);
  const id = runId || runs?.[0]?.id || 0;
  useEffect(() => {
    if (!id) return;
    setData(null);
    apiFetch(`/api/v1/admin/tests/${id}/tutorials`).then(setData).catch((e) => setErr(e.message));
  }, [id]);
  const start = async () => {
    setStarting(true); setMsg(""); setErr("");
    try {
      const r = await apiFetch("/api/v1/admin/tests", { method: "POST", body: JSON.stringify({ level: "detailed", suites: ["tutorials"], film }) });
      setMsg(r.message); onStarted();
    } catch (e) { setErr(e.message); } finally { setStarting(false); }
  };
  const byTutorial = {};
  for (const c of data?.checks || []) { const k = c.tutorial || "All"; byTutorial[k] = [...(byTutorial[k] || []), c]; }
  return (
    <section className="tutorials-tab" aria-label="Tutorials">
      <p className="quiet small">The tutorials, done as a learner does them: every tutorial's starting and answer files downloaded from the
        tutorials repository, every lesson's Excel loads done on the screens in models of the run's own (uploaded, mapped where the
        lesson says, added and committed; the lessons about mistakes must show exactly their mistakes), and every answer file read.
        It is part of the Full test too, where its screens count in the screens' coverage. Filmed, each group of tutorials is
        also one video, kept with the run.</p>
      <div className="row-gap">
        <label><input type="checkbox" checked={film} onChange={(e) => setFilm(e.target.checked)} /> Film it (slower: a video a group of
          tutorials)</label>
        <button className="primary" disabled={busy || starting} title={busy ? "A run is going on: wait for it." : ""} onClick={start}>
          {starting ? "Starting..." : film ? "▶ Run the tutorials, filmed" : "▶ Run the tutorials"}</button>
        {busy && <span className="quiet small">A run is going on: wait for it.</span>}
      </div>
      {msg && <p className="status good small">{msg} Follow it on the Run tab.</p>}
      {err && <p className="status bad small">{err}</p>}
      <p className="quiet small">From the command line: <code>eax test tutorials</code>, or <code>eax test tutorials --film</code> to film it.</p>
      <h4>Runs</h4>
      {runs === null ? <p className="quiet small">Loading...</p> : !runs.length ? <p className="quiet small">None yet: run it above, or a Full test.</p> : (
        <label>Run <select value={id} onChange={(e) => setRunId(Number(e.target.value))}>
          {runs.map((r) => <option key={r.id} value={r.id}>{`${r.id} · ${fmtDateTime(r.finished_at || r.queued_at)} · ${STATE[r.state] || r.state} · ${r.passed} passed, ${r.failed} failed`}</option>)}
        </select> <button className="linkish" onClick={() => onOpen(id)}>the whole run</button></label>)}
      {id > 0 && !data && !err && <p className="quiet small">Loading the run...</p>}
      {data && <>
        <p className="small"><span className="ok-text">{data.counts.passed} passed</span>, <span className="bad-text">{data.counts.failed} failed</span>,
          {" "}<span className="quiet">{data.counts.skipped} skipped</span></p>
        {data.videos.length > 0 && <>
          <h4>Filmed</h4>
          {data.videos.map((v) => <Video key={v.video} runId={id} path={v.video} chain={v.chain} />)}
        </>}
        <h4>By tutorial</h4>
        <table className="grid-table small">
          <thead><tr><th scope="col">Tutorial</th><th scope="col">Checked</th><th scope="col">How it went</th></tr></thead>
          <tbody>{Object.entries(byTutorial).map(([t, cs]) => cs.map((c, i) => (
            <tr key={`${t}-${i}`}>{i === 0 && <td rowSpan={cs.length} className="nowrap"><b>{t}</b></td>}
              <td>{c.what}{c.detail && <div className={c.outcome === "failed" ? "bad-text" : "quiet"}>{c.detail}</div>}</td>
              <td className={OUT[c.outcome]?.[0]}>{OUT[c.outcome]?.[1]} {c.outcome}{c.ms ? <div className="quiet">{Math.round(c.ms / 1000)} s</div> : null}</td></tr>)))}
          </tbody>
        </table>
        <details className="small"><summary>The loads it does, in the lessons' order</summary>
          <ul>{data.chains.map((ch) => <li key={ch.chain}><b>{ch.chain}</b>: {ch.loads.map((l) => `${l.tutorial} ${l.file}${l.how === "map" ? " (columns mapped)" : l.how === "problems" ? " (its mistakes shown, not added)" : ""}`).join(" → ")}</li>)}</ul>
          <p>The files come from <a href={data.repository} target="_blank" rel="noreferrer">{data.repository}</a>.</p>
        </details>
      </>}
    </section>
  );
}
