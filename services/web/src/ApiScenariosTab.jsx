// System Admin › Tools › Self-test › API scenarios (D1029; owner, 30 Nov 2026: "describe the end to end scenario testing we
// have done, ensure it has its own tab + it runs in full. People should be able to view it"). Every API scenario
// (services/api/eax/testing/api_scenarios.py, D1019): each screen's or workflow's calls in order, positive and negative,
// with how each went in a run (the latest by default). With no run yet, every scenario shows as "not run", so the tab
// describes the testing on its own. Every signed-in person reads the same under Documentation › End-to-end tests.
import { useEffect, useState } from "react";
import { apiFetch } from "./auth";
import { fmtDateTime } from "./fmt";

const OUT = { passed: "ok-text", failed: "bad-text", warning: "warn-text", skipped: "quiet", "not run": "quiet" };
const hasScenarios = (r) => (r.suites || []).includes("api-scenario") && r.state !== "queued" && r.state !== "running";

export default function ApiScenariosTab({ runs }) {
  const withRuns = (runs || []).filter(hasScenarios);
  const [runId, setRunId] = useState(null);
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  const [words, setWords] = useState("");
  const [kind, setKind] = useState("");
  const [outcome, setOutcome] = useState("");
  const [open, setOpen] = useState({});
  const id = runId || withRuns[0]?.id || 0;
  useEffect(() => {
    setData(null); setErr("");
    apiFetch(`/api/v1/admin/tests/api-scenarios${id ? `?run=${id}` : ""}`).then(setData).catch((e) => setErr(e.message));
  }, [id]);
  const w = words.trim().toLowerCase();
  const rows = (data?.scenarios || []).filter((s) => (!kind || s.kind === kind) && (!outcome || s.outcome === outcome)
    && (!w || `${s.id} ${s.screen} ${s.title} ${s.about}`.toLowerCase().includes(w)));
  const c = data?.counts || {};
  return (
    <div className="scenarios-tab">
      <p className="quiet small">Each screen's or workflow's API calls, in the order the screen makes them, run without a browser by the
        api-scenario suite in every Full test (or <code>eax test api-scenario</code>). Positive scenarios make their own data, read it back
        field by field and remove it; negative ones check the refusal, its words, and that nothing was saved. The story (the Story tab)
        is the same testing through the screens. Every signed-in person can read both under Documentation › End-to-end tests.</p>
      <div className="row-gap filters">
        <label>Run <select value={id} onChange={(e) => setRunId(Number(e.target.value))}>
          {withRuns.map((r) => <option key={r.id} value={r.id}>{`${r.id} · ${fmtDateTime(r.finished_at || r.started_at)} · ${r.state}`}</option>)}
          {!withRuns.length && <option value={0}>No run yet</option>}
        </select></label>
        <label>Kind <select value={kind} onChange={(e) => setKind(e.target.value)}>
          <option value="">Both</option><option value="positive">Positive</option><option value="negative">Negative</option></select></label>
        <label>How it went <select value={outcome} onChange={(e) => setOutcome(e.target.value)}>
          <option value="">Any</option>{["passed", "failed", "warning", "skipped", "not run"].map((o) => <option key={o} value={o}>{o}</option>)}</select></label>
        <label>Find <input type="search" value={words} onChange={(e) => setWords(e.target.value)} placeholder="Id, screen or words" /></label>
        <a href="#/documentation/api-scenarios">Every step of every scenario</a>
      </div>
      {err && <p className="status bad">{err}</p>}
      {!data && !err && <p className="quiet">Loading the scenarios…</p>}
      {data && <>
        <p className="small">{c.scenarios || 0} scenarios: {c.positive || 0} positive, {c.negative || 0} negative
          {data.run ? <> · run {data.run}: <span className="ok-text">{c.passed || 0} passed</span>, <span className="bad-text">{c.failed || 0} failed</span>,
            {" "}{c.warning || 0} with a warning, <span className="quiet">{c.skipped || 0} skipped, {c["not run"] || 0} not run</span></>
            : <> · no run with the API scenarios yet</>} · showing {rows.length}</p>
        <table className="grid-table small">
          <thead><tr><th>Id</th><th>Screen</th><th>Scenario</th><th>Kind</th><th>As</th><th>How it went</th></tr></thead>
          <tbody>{rows.map((s) => [
            <tr key={s.id}>
              <td className="nowrap"><button className="linkish" onClick={() => setOpen({ ...open, [s.id]: !open[s.id] })}>{open[s.id] ? "▾" : "▸"} {s.id}</button></td>
              <td>{s.screen}</td><td>{s.title}{s.risky && <span className="chip">risky suite only</span>}</td>
              <td className={s.kind === "negative" ? "warn-text" : ""}>{s.kind}</td><td>{s.roles.join(", ")}</td>
              <td className={OUT[s.outcome] || ""}>{s.outcome}{s.ms ? <div className="quiet">{(s.ms / 1000).toFixed(1)} s</div> : null}</td>
            </tr>,
            open[s.id] && (
              <tr key={`${s.id}-more`} className="scenario-more"><td colSpan={6}>
                <p>{s.about}</p>
                {s.detail && <p className={OUT[s.outcome] || ""}>{s.detail}</p>}
                <ol>{s.steps.map((x, i) => <li key={i}><code>{x}</code></li>)}</ol>
                {s.cleanup.length > 0 && <p className="quiet">Clean-up: {s.cleanup.join("; ")}</p>}
              </td></tr>
            ),
          ])}</tbody>
        </table>
      </>}
    </div>
  );
}
