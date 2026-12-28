// System Admin › Tools › Self-test › Demos (D1295; owner, 27 Dec 2026, 07:45: "there is no seperate tab for demo"). The
// demos suite of a run (services/api/eax/testing/demos_check.py, D1286): every demo of the videos played scene by scene in
// the test runner's browser, nothing filmed or spoken. Each demo with how it went, how long it took, the problems it
// found scene by scene and a picture of the first one. The run's own detail lists the same results among the others.
import { useEffect, useState } from "react";
import { apiBlobUrl, apiFetch } from "./auth";
import { fmtDateTime } from "./fmt";

const OUT = { passed: "ok-text", failed: "bad-text", warning: "warn-text", skipped: "quiet" };
const hasDemos = (r) => (r.suites || []).includes("demos") && r.state !== "queued" && r.state !== "running";
// "3 problem(s): scene 13 (#/admin/x): red message: ...; scene 31 (...)" → one line per scene
const problems = (detail) => String(detail || "").replace(/^\d+ problem\(s\):\s*/, "").split(/;\s(?=scene \d+)/).filter(Boolean);

export default function DemosTab({ runs, onOpen, busy, onStarted }) {
  const withDemos = (runs || []).filter(hasDemos);
  const [starting, setStarting] = useState(false);
  const [started, setStarted] = useState("");
  const [runId, setRunId] = useState(null);
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  const [open, setOpen] = useState({});
  const [shot, setShot] = useState(null);
  const id = runId || withDemos[0]?.id || 0;
  useEffect(() => {
    setData(null); setErr(""); setOpen({});
    if (!id) return;
    apiFetch(`/api/v1/admin/tests/${id}?suite=demos`).then(setData).catch((e) => setErr(e.message));
  }, [id]);
  useEffect(() => () => { if (shot?.url) URL.revokeObjectURL(shot.url); }, [shot]);
  const show = async (r) => {
    try { setShot({ name: r.name, url: await apiBlobUrl(`/api/v1/admin/tests/${id}/screenshot/${r.id}`) }); } catch (e) { setErr(e.message); }
  };
  // a run of the demos alone (owner, 27 Dec 2026, 16:16: "why demo run tab doesnt have a button to run it?"; D1304): the same
  // self-test start as the Tutorials tab, with the demos suite only; followed on the Run tab, where Watch shows the browser
  const start = async () => {
    setStarting(true); setErr(""); setStarted("");
    try {
      const r = await apiFetch("/api/v1/admin/tests", { method: "POST", body: JSON.stringify({ level: "detailed", suites: ["demos"] }) });
      setStarted(r.message || "Started."); onStarted?.();
    } catch (e) { setErr(e.message); } finally { setStarting(false); }
  };
  const rows = (data?.results || []).filter((r) => r.suite === "demos" || !r.suite)
    .sort((a, b) => String(a.name).localeCompare(String(b.name), undefined, { numeric: true }));
  const count = (o) => rows.filter((r) => r.outcome === o).length;
  return (
    <div className="demos-tab">
      <p className="quiet small">Every demo of the videos played scene by scene, the way it is filmed, by the demos suite in every Full test
        (or <code>eax test demos</code>): each screen opened, its tabs followed and looked at, and a red message, a screen that does not
        open or a sample that is not there counted as a problem. Nothing is filmed or spoken. While a run plays them, Watch on the Run tab
        shows the browser live.</p>
      <div className="row-gap">
        <button className="primary" disabled={busy || starting} title={busy ? "A run is going on: wait for it." : "Play every demo now, nothing filmed"}
          onClick={start}>{starting ? "Starting..." : "▶ Run the demos"}</button>
        {busy && <span className="quiet small">A run is going on: wait for it.</span>}
        <span className="quiet small">From the command line: <code>eax test demos</code>.</span>
      </div>
      {started && <p className="status good small">{started} Follow it on the Run tab.</p>}
      <div className="row-gap filters">
        <label>Run <select value={id} onChange={(e) => setRunId(Number(e.target.value))}>
          {withDemos.map((r) => <option key={r.id} value={r.id}>{`${r.id} · ${fmtDateTime(r.finished_at || r.started_at)} · ${r.state}`}</option>)}
          {!withDemos.length && <option value={0}>No run with the demos yet</option>}
        </select></label>
        {id ? <button className="linkish" onClick={() => onOpen(id)}>the whole run</button> : null}
      </div>
      {err && <p className="status bad">{err}</p>}
      {!id && <p className="quiet">No run has played the demos yet: they run in every Full test, or with <code>eax test demos</code>.</p>}
      {id && !data && !err && <p className="quiet">Loading the demos…</p>}
      {data && <>
        <p className="small">{rows.length} demos · <span className="ok-text">{count("passed")} passed</span>, <span className="bad-text">{count("failed")} failed</span>
          {count("skipped") ? <span className="quiet">, {count("skipped")} skipped</span> : null}</p>
        <table className="grid-table small">
          <thead><tr><th>Demo</th><th>How it went</th><th>Time</th><th>Problems</th><th /></tr></thead>
          <tbody>{rows.map((r) => {
            const list = r.outcome === "passed" ? [] : problems(r.detail);
            return (
              <tr key={r.id}>
                <td>{String(r.name).replace(/^demo:\s*/, "")}</td>
                <td className={OUT[r.outcome] || ""}>{r.outcome}</td>
                <td className="nowrap">{r.duration_ms ? `${Math.round(r.duration_ms / 1000)} s` : ""}</td>
                <td>{list.length === 0 ? (r.outcome === "passed" ? <span className="quiet">none</span> : <span className="quiet">{r.detail}</span>) : (
                  <>{(open[r.id] ? list : list.slice(0, 2)).map((p, i) => <div key={i} className={OUT[r.outcome] || ""}>{p}</div>)}
                    {list.length > 2 && <button className="linkish" onClick={() => setOpen({ ...open, [r.id]: !open[r.id] })}>
                      {open[r.id] ? "fewer" : `${list.length - 2} more`}</button>}</>)}</td>
                <td>{r.has_screenshot && <button className="linkish" onClick={() => show(r)}>Picture</button>}</td>
              </tr>);
          })}</tbody>
        </table>
      </>}
      {shot && (
        <div className="story-player" role="dialog" aria-label={`The first problem of ${shot.name}`}>
          <div className="row-gap"><b>{shot.name}</b><button className="push-right" onClick={() => setShot(null)}>Close</button></div>
          <img className="story-shot" src={shot.url} alt={shot.name} />
        </div>)}
    </div>
  );
}
