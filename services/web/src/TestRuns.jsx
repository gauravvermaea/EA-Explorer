// System Admin › Tools › Self-test (phase 36.1, D367, D522 to D529; made simple in R2.0.1, D592): Super Admins and IT
// Admins test this installation, from here or with `eax test smoke|full`: one runner, one results store, so a run started
// in either place shows in both.
//   Run           two choices only: the Smoke test or the Full test (owner, 12 Nov 2026: "Not too many options"); it
//                 asks to confirm, then starts its own test container, tests, writes the report and removes the container;
//                 follow it live, stop it
//   History       every run: its results with each failure explained (what was asked and what came back; a screenshot or
//                 video), its report (HTML or Excel) and its fixtures; Run the failed ones again (R2.36, D605): a new run
//                 of only the checks that failed, whose results show each check then and now
//   Test data     every self_test_<id>_<n> model, project, account and credential of every run; tick and delete them,
//                 or Delete all test data (for good: type DELETE), as a background task with its progress (D593)
// Each run makes the data it needs and tests only inside it; nothing else changes. The test container's image is
// prepared whenever a test starts (D584): nothing to build by hand; its build shows here while it runs.
// Health shows the last run in one line (LastSelfTest).
import { useEffect, useRef, useState } from "react";
import ApiHarness from "./ApiHarness";
import CoverageCharts from "./CoverageCharts";
import FullSummary from "./FullSummary";
import ApiScenariosTab from "./ApiScenariosTab";
import DemosTab from "./DemosTab";
import StoryTab from "./StoryTab";
import TutorialsTab from "./TutorialsTab";
import TestWatch from "./TestWatch";
import { Phases } from "./TestPhases";
import { journey, makeFrame, sweep } from "./selfTestDriver.js";
import { apiBlobUrl, apiDownload, apiFetch, can } from "./auth";
import { Modal } from "./ModelOps";
import { fmtDateTime, byText } from "./fmt";
import { trackTask } from "./tasks";
import { useSubTab } from "./adminNav";

const SUITES = [
  ["api", "API", "every endpoint, with no token and as every role: allowed and refused, never a server error"],
  ["api-scenario", "API scenarios", "each screen's and workflow's calls in order, without a browser: positive and negative, each making and removing its own data, the data read back and checked, each refusal's words checked (D1019, docs/api-scenarios.md)"],
  ["ui", "Browser", "the main journeys through the screens"],
  ["story", "The story", "one connected story through the screens: the admin, model admin, project lead, architect, approver and stakeholder taking turns, a picture a scene (the Story tab; D1026)"],
  ["demos", "Demos", "every demo of the videos played scene by scene as it is filmed, nothing filmed or spoken: each screen opened, its tabs followed and looked at; watch it live (D1286)"],
  ["tutorials", "Tutorials", "every tutorial's files downloaded from the tutorials repository, every lesson's loads done in models of the run's own, every answer file read (the Tutorials tab, where it can also be filmed; D1131, D1133)"],
  ["db", "Database", "read-only checks of the database"],
  ["jobs", "Jobs", "the job queue: the runner takes jobs, the alert checks run, nothing stuck or left by a stopped runner, every scheduled job has its lock, and Cancel, Move and Kill work (on probe jobs, rolled back) (R5.46)"],
  ["mcp", "MCP", "the MCP server over HTTP, as an AI client calls it: every tool listed, every tool that reads called with the run's own data (never a server error), a change kept as the person's own, refused without a token, with a read-only token and without the role, and every call in the AI activity log"],
  ["security", "Security", "headers, cookies, the dependencies, code and secrets scans, Release 3's attacks, OWASP ZAP (signed in and not) and Trivy; a gate on high and critical findings (R5.17)"],
  ["performance", "Performance", "the benchmark: the test model filled, every read timed, then k6 with many people at once, against the last release's baseline (R5.18); only when chosen on its own, never in the full test (R5.29)", true],
  ["backup", "Backups", "the last: an infrastructure and an application backup, each restored into a scratch copy, then removed (R2.45)"],
];
const STATE = { queued: "Starting", running: "Running", passed: "Passed", failed: "Failed", error: "Could not finish", stopped: "Stopped" };
const OUTCOME = { passed: "Passed", failed: "Failed", warning: "Warning", skipped: "Skipped" };
const cls = (s) => (s === "passed" ? "ok-text" : s === "failed" || s === "error" ? "bad-text" : s === "warning" || s === "stopped" ? "warn-text" : "quiet");
const short = (g) => String(g || "").replace(/-/g, "").slice(0, 12);
const open_ = (r) => r && (r.state === "queued" || r.state === "running");

function took(r) {
  if (!r.started_at) return "";
  const end = r.finished_at ? new Date(r.finished_at) : new Date();
  const s = Math.max(0, Math.round((end - new Date(r.started_at)) / 1000));
  return s < 90 ? `${s} s` : `${Math.round(s / 60)} min`;
}
const what = (r) => (r.repeat_of ? `The failed checks of run ${r.repeat_of} again${r.repeat_warnings ? " (and its warnings)" : ""}`
  : r.level === "smoke" ? "Smoke test" : isQuick(r.suites) ? "Quick test" : r.suites.length >= 4 ? "Full test"
  : `Detailed: ${r.suites.join(", ")}`)
  + (r.role ? ` · role ${r.role}` : "") + (r.area ? ` · area ${r.area}` : "") + (r.watch ? " · in a browser" : "");
// the quick test's suites (D1190; the API's store.QUICK_SUITES, sent with the estimates as quick_suites)
const QUICK_SUITES = ["api", "ui", "db", "jobs", "mcp"];
function isQuick(suites) {
  const byName = (a, b) => a.localeCompare(b);    // SonarQube javascript:S2871 (the full test of 15 Dec 2026)
  const s = [...(suites || [])].sort(byName);
  return s.length === QUICK_SUITES.length && [...QUICK_SUITES].sort(byName).every((x, i) => x === s[i]);
}
const repeatable = (r) => r && !open_(r) && (r.failed > 0 || r.skipped > 0);

// Run the failed ones again (R2.36, D605): a new run of only the checks that failed in run `id` (and its warnings if
// asked), in fresh test data (earlier test data is removed first, as before every run)
function RepeatButton({ run, busy, onStarted, small }) {
  const [warnings, setWarnings] = useState(false);
  const [msg, setMsg] = useState("");
  if (!repeatable(run)) return null;
  const go = async () => {
    setMsg("");
    try {
      const x = await apiFetch(`/api/v1/admin/tests/${run.id}/repeat`, { method: "POST", body: JSON.stringify({ warnings }) });
      onStarted(x);
    } catch (e) { setMsg(e.message); }
  };
  return (
    <span className="test-repeat">
      <button className={small ? "linkish" : ""} disabled={busy || (!run.failed && !warnings)} onClick={go}
        title="A new run of only the checks that failed here, in fresh test data; its results show each check then and now">
        Run the failed ones again</button>
      {!small && run.skipped > 0 && <label className="small"><input type="checkbox" checked={warnings}
        onChange={(e) => setWarnings(e.target.checked)} /> and the warnings</label>}
      {msg && <span className="bad-text small"> {msg}</span>}
    </span>
  );
}

// ---------------------------------------------------------------- the page
// The security trend (R5.17): the security suite's failed checks and warnings per run and kind, the newest gate, and the
// findings accepted for now with their reasons and the date after which they fail again.
function SecurityTrend({ onOpen }) {
  const [d, setD] = useState(null);
  const [err, setErr] = useState("");
  useEffect(() => { apiFetch("/api/v1/admin/tests/security").then(setD).catch((e) => setErr(e.message)); }, []);
  if (err) return <p className="status bad">{err}</p>;
  if (!d) return <p><span className="spinner" aria-hidden="true" /> Reading…</p>;
  const kinds = [...new Set(d.trend.flatMap((t) => Object.keys(t.kinds)))].sort(byText);
  return (
    <div className="security-trend">
      <p className="quiet small">The security suite runs {d.weekly ? "every Sunday at 03:20 by itself (System settings), " : ""}nightly in CI and
        whenever it is started here: the front door's headers, the dependencies, the code and secrets scans, the attacks of Release 3,
        ZAP (signed in and not) and Trivy. A high or critical finding that is not accepted fails the run; a new one raises an alert.</p>
      {d.gate && <p className={d.gate.outcome === "failed" ? "status bad" : "status ok"}>Newest gate (run{" "}
        <button className="linkish" onClick={() => onOpen(d.gate.run_id)}>{d.gate.run_id}</button>): {d.gate.outcome}. {d.gate.detail}</p>}
      {!d.trend.length ? <p>No security run yet.</p> : (
        <table className="grid-table small">
          <thead><tr><th>Run</th><th>When</th>{kinds.map((k) => <th key={k}>{k}</th>)}</tr></thead>
          <tbody>{d.trend.slice().reverse().map((t) => (
            <tr key={t.run}><td><button className="linkish" onClick={() => onOpen(t.run)}>{t.run}</button></td><td>{fmtDateTime(t.at)}</td>
              {kinds.map((k) => { const c = t.kinds[k]; return <td key={k} className={c?.failed ? "bad" : c?.warning ? "warn" : ""}>
                {c ? `${c.failed} failed, ${c.warning} warnings` : "-"}</td>; })}</tr>))}</tbody>
        </table>)}
      <h3>Accepted for now</h3>
      {!d.accepted.length ? <p>None.</p> : (
        <table className="grid-table small">
          <thead><tr><th>Finding</th><th>Where</th><th>Why</th><th>Until</th><th>By</th></tr></thead>
          <tbody>{d.accepted.map((a, i) => <tr key={i} className={a.expired ? "bad" : ""}><td>{a.id}</td><td>{a.where || "anywhere"}</td>
            <td>{a.reason}</td><td>{a.until}{a.expired ? " (past: it fails again)" : ""}</td><td>{a.by}</td></tr>)}</tbody>
        </table>)}
    </div>
  );
}

// The benchmark's trend (R5.18): each operation's median per run, one data size, with each release's baseline; an
// operation more than the margin slower than the last release's baseline fails the run.
function PerformanceTrend() {
  const [size, setSize] = useState("");
  const [d, setD] = useState(null);
  const [err, setErr] = useState("");
  useEffect(() => { apiFetch(`/api/v1/admin/tests/performance${size ? `?size=${size}` : ""}`).then(setD).catch((e) => setErr(e.message)); }, [size]);
  if (err) return <p className="status bad">{err}</p>;
  if (!d) return <p><span className="spinner" aria-hidden="true" /> Reading…</p>;
  const ops = d.operations.filter((o) => d.runs.some((r) => r.ops[o.key] != null));
  const versions = Object.keys(d.baselines);
  const last = versions.length ? d.baselines[versions[versions.length - 1]] : {};
  return (
    <div className="performance-trend">
      <p className="quiet small">The benchmark runs only when asked for (never with the full test): <code>eax test performance</code>, and nightly in CI: the run's test
        model filled to a fixed size, every read that matters timed alone, then k6 with many people at once. An operation more than
        {" "}{d.margin}% slower than the last release's baseline, errors, or a container over its memory limit fail the run. Medians in ms.</p>
      {d.sizes.length > 1 && <label>Data <select value={size || d.size} onChange={(e) => setSize(e.target.value)}>
        {d.sizes.map((s) => <option key={s}>{s}</option>)}</select></label>}
      {!d.runs.length ? <p>No benchmark yet: run <code>eax test performance</code>.</p> : (
        <table className="grid-table small">
          <thead><tr><th>Operation</th>{versions.length > 0 && <th>Baseline {versions[versions.length - 1]}</th>}
            {d.runs.slice(-8).map((r) => <th key={r.folder} title={r.folder}>{r.version} {r.folder.slice(4, 8)}</th>)}</tr></thead>
          <tbody>{ops.map((o) => (
            <tr key={o.key}><td>{o.label}</td>{versions.length > 0 && <td className="quiet">{last[o.key] ?? "-"}</td>}
              {d.runs.slice(-8).map((r) => { const v = r.ops[o.key]; const b = last[o.key];
                const slow = v != null && b && v > b * (1 + d.margin / 100) && v - b > 25;
                return <td key={r.folder} className={slow ? "bad" : ""}>{v ?? "-"}</td>; })}</tr>))}
            <tr><td>k6: 95th percentile under load</td>{versions.length > 0 && <td />}
              {d.runs.slice(-8).map((r) => <td key={r.folder}>{r.load_p95 ?? "-"}</td>)}</tr></tbody>
        </table>)}
    </div>
  );
}

export default function SelfTest() {
  const [tab, setTab] = useSubTab("self-test");   // each tab at #/admin/self-test/<tab> (D898); watch opens on Run
  // #/admin/self-test/watch[/<run>] (eax test watch --browser, R5.20): the run (or the one going on) watched, its Live browser open
  const asked = /#\/admin\/self-test\/watch(?:\/(\d+))?/.exec(window.location.hash || "");
  const [watchRun, setWatchRun] = useState(asked ? Number(asked[1] || 0) : null);
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  const [open, setOpen] = useState(null);
  const load = async () => { try { setData(await apiFetch("/api/v1/admin/tests")); setErr(""); } catch (e) { setErr(e.message); } };
  useEffect(() => { void load(); }, []);
  const live = data?.runs?.find(open_);
  const building = !!data?.runner?.build?.busy;
  useEffect(() => {
    if (!live && !building) return undefined;
    const t = setInterval(load, 3000);
    return () => clearInterval(t);
  }, [live?.id, building]);
  const built = () => { setTab("run"); void load(); };
  const repeated = () => { setOpen(null); setTab("run"); void load(); };
  if (!can("system.operate")) return <p className="status bad">The self-test is for Super Admins and IT Admins.</p>;
  return (
    <div className="self-test">
      <p className="quiet small">Tests this installation, in fixtures of its own: each run makes models, a project and test accounts
        named <code>self_test_&lt;id&gt;_&lt;n&gt;</code> and tests only inside them, so nothing else changes and runs can be repeated.
        The same runs come from <code>eax test</code> and CI. Fixtures stay until you purge them (Test fixtures).</p>
      <div className="tabs sub" role="tablist" aria-label="Self-test">
        {[["run", "Run"], ["summary", "Summary"], ["history", "History"], ["security", "Security"], ["performance", "Performance"], ["fixtures", "Test data"], ["harness", "API harness"], ["manual", "Manual tests"], ["risky", "Risky tests"], ["replication", "Full site replication"], ["story", "Story"], ["demos", "Demos"], ["tutorials", "Tutorials"], ["api-scenarios", "API scenarios"]].map(([k, l]) => (
          <button key={k} role="tab" aria-selected={tab === k} className={`tab${tab === k ? " on" : ""}`} onClick={() => setTab(k)}>{l}</button>))}
      </div>
      {err && <p className="status bad">{err}</p>}
      {tab === "run" && data?.runner?.build?.busy && <TestRunner runner={data.runner || {}} onBuilt={built} onChange={load} />}
      {tab === "run" && data && (live ? <LiveRun runId={live.id} onChange={load} onOpen={setOpen} />
        : <Chooser data={data} onStarted={load} />)}
      {tab === "run" && data && !live && data.runs[0] && (
        <p className="small last-run">Last run: <button className="linkish" onClick={() => setOpen(data.runs[0].id)}>
          {data.runs[0].id}</button> <span className={cls(data.runs[0].state)}>{STATE[data.runs[0].state]}</span> · {what(data.runs[0])}
          {" "}· {fmtDateTime(data.runs[0].finished_at || data.runs[0].queued_at)}</p>)}
      {tab === "history" && data && <History runs={data.runs} onOpen={setOpen} busy={!!live} onRepeat={repeated}
        keepDays={data.runner?.keep_days} onChange={load} />}
      {tab === "summary" && <FullSummary onOpen={setOpen} />}
      {tab === "security" && <SecurityTrend onOpen={setOpen} />}
      {tab === "performance" && <PerformanceTrend />}
      {tab === "fixtures" && <FixturesTab runs={data?.runs || []} />}
      {tab === "harness" && <ApiHarness />}
      {tab === "manual" && <ManualTests />}
      {tab === "risky" && data && <SuiteRunsTab kind="risky" runner={data.runner || {}} busy={!!live} onStarted={() => { setTab("run"); void load(); }} onOpen={setOpen} />}
      {tab === "replication" && data && <SuiteRunsTab kind="replication" runner={data.runner || {}} busy={!!live} onStarted={() => { setTab("run"); void load(); }} onOpen={setOpen} />}
      {tab === "story" && data && <StoryTab runs={data.runs} />}
      {tab === "demos" && data && <DemosTab runs={data.runs} busy={!!live} onStarted={() => { setTab("run"); void load(); }} onOpen={setOpen} />}
      {tab === "tutorials" && data && <TutorialsTab busy={!!live} onStarted={() => { setTab("run"); void load(); }} onOpen={setOpen} />}
      {tab === "api-scenarios" && data && <ApiScenariosTab runs={data.runs} />}
      {open && <RunDetail id={open} busy={!!live} onRepeat={repeated} onClose={() => { setOpen(null); void load(); }} />}
      {watchRun !== null && (watchRun || live) && <TestWatch runId={watchRun || live.id} live
        onClose={() => { setWatchRun(null); window.location.hash = "#/admin/self-test"; }} />}
    </div>
  );
}

// ---------------------------------------------------------------- the manual tests (owner, 29 Nov 2026, 11:46)
// The repository's manual test pack (manual-tests/): every area and step, each step's newest result, a result recorded
// here (its history kept), and the steps as Excel or the whole pack as a zip to take away.
const MANUAL_RESULTS = ["Pass", "Fail", "Blocked", "Not run"];
const RESULT_CLASS = { Pass: "good", Fail: "bad", Blocked: "warn", "Not run": "quiet" };

function ManualTests() {
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  const [area, setArea] = useState("");
  const load = async () => { try { setData(await apiFetch("/api/v1/admin/tests/manual")); setErr(""); } catch (e) { setErr(e.message); } };
  useEffect(() => { void load(); }, []);
  if (err) return <p className="status bad">{err}</p>;
  if (!data) return <p className="quiet">Loading the manual tests...</p>;
  if (!data.pack) return <p className="status warn">The manual test pack is not here: the folder manual-tests is mounted into the api
    container at /data/manual-tests (docker-compose.yml). Start EA Explorer again from its folder.</p>;
  const shown = data.areas.find((a) => a.area === area) || data.areas[0];
  const c = data.counts || {};
  const download = (path, name) => apiDownload(path, name).catch((e) => setErr(e.message));
  return (
    <section className="manual-tests">
      <p className="quiet small">What the automated tests cannot do: people, phones, other apps, two sites, real clouds and your own AI
        through MCP. Do the steps, record each result here (earlier results are kept), or take the steps away as Excel.
        The test data and prompts are in the pack. New steps are added in the repository (manual-tests/cases.py).</p>
      <p className="small">
        {MANUAL_RESULTS.map((r) => <span key={r} className={`status ${RESULT_CLASS[r]}`}>{r}: {c[r] || 0} </span>)}
        <span className="quiet">Not filled in: {c["not filled in"] || 0}</span>
      </p>
      <p>
        <button className="secondary" onClick={() => download("/api/v1/admin/tests/manual/workbook", "manual-tests.xlsx")}>Download the steps (Excel)</button>{" "}
        <button className="secondary" onClick={() => download("/api/v1/admin/tests/manual/pack", "manual-tests.zip")}>Download the pack (zip: test data, prompts, steps)</button>
      </p>
      <label className="small">Area{" "}
        <select value={shown?.area || ""} onChange={(e) => setArea(e.target.value)} aria-label="Area">
          {data.areas.map((a) => {
            const done = a.steps.filter((s) => s.last).length;
            return <option key={a.area} value={a.area}>{a.area} ({done}/{a.steps.length})</option>;
          })}
        </select>
      </label>
      {shown && <>
        <p className="quiet small">{shown.about}</p>
        <table className="grid-table small manual-steps">
          <thead><tr><th scope="col">Id</th><th scope="col">What to do</th><th scope="col">Test data</th><th scope="col">What should happen</th>
            <th scope="col">Result</th></tr></thead>
          <tbody>{shown.steps.map((s) => <ManualStep key={s.id} step={s} onSaved={load} />)}</tbody>
        </table>
      </>}
    </section>
  );
}

function ManualStep({ step, onSaved }) {
  const [result, setResult] = useState(step.last?.result || "");
  const [notes, setNotes] = useState(step.last?.notes || "");
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  const save = async () => {
    setBusy(true);
    try {
      await apiFetch("/api/v1/admin/tests/manual", { method: "POST", body: JSON.stringify({ case: step.id, result, notes }) });
      setMsg("Saved."); onSaved();
    } catch (e) { setMsg(e.message); } finally { setBusy(false); }
  };
  const last = step.last;
  return (
    <tr>
      <td>{step.id}</td><td>{step.do}</td><td>{step.data}</td><td>{step.expect}</td>
      <td>
        <select value={result} onChange={(e) => setResult(e.target.value)} aria-label={`Result of ${step.id}`}>
          <option value="">Choose...</option>
          {MANUAL_RESULTS.map((r) => <option key={r} value={r}>{r}</option>)}
        </select>
        <textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="What you saw" aria-label={`Notes on ${step.id}`} />
        <button className="small" disabled={!result || busy} onClick={save}>Save</button>
        {last && <p className={`small status ${RESULT_CLASS[last.result] || ""}`}>{last.result}, {last.tested_by}, {fmtDateTime(last.tested_at)}
          {last.version ? ` (${last.version})` : ""}{last.times > 1 ? `; ${last.times} results` : ""}</p>}
        {msg && <p className="small quiet">{msg}</p>}
      </td>
    </tr>
  );
}

// ---------------------------------------------------------------- choosing and starting
// Two choices only (owner, 12 Nov 2026, R2.0.1, D592: "Test from UI - Smoke or Full ... Not too many options"): a smoke test
// or the full test (every suite: the API, the database, security, then every page and journey in a headless browser).
// And the quick test between them (D1190; owner, 14 Dec 2026, 12:31: "Put it on the main page where can do full and smoke
// tests"): at most 15 minutes, stopped there.
// Each run starts its own test container, tests, reports and removes the container; it makes the data it needs itself.
const CHOICES = [
  ["smoke", "Smoke test", "every role signs in, every main area answers, every page opens and the key journeys work once"],
  ["quick", "Quick test", "more than the smoke test: every API endpoint as every role, every page and journey, the database, the job queue and MCP; stopped at 15 minutes, whatever it is doing"],
  ["full", "Full test", "everything: every API endpoint for every role, the database, security, then every page and journey in a browser"],
];

function Chooser({ data, onStarted }) {
  const [ask, setAsk] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [slow, setSlow] = useState(false);
  const [risky, setRisky] = useState(false);
  const runner = data.runner || {};
  const est = (k) => (k === "smoke" ? data.estimates.smoke : k === "quick" ? (data.estimates.quick || [7, 15])
    : SUITES.filter((x) => !x[3]).reduce((a, [s]) => [a[0] + data.estimates[s][0] - 1, a[1] + data.estimates[s][1] - 2], [1, 2]));
  const start = async () => {
    setBusy(true); setMsg("");
    try {
      const r = await apiFetch("/api/v1/admin/tests", { method: "POST", body: JSON.stringify({ ...(ask === "smoke"
        ? { level: "smoke", suites: [] } : ask === "quick" ? { quick: true }
          : { level: "detailed", suites: SUITES.filter((x) => !x[3]).map(([k]) => k), risky }), live_slow: slow && ask !== "quick" }) });
      setMsg(r.message); setAsk(""); onStarted();
    } catch (e) { setMsg(e.message); setAsk(""); } finally { setBusy(false); }
  };
  const minutes = (k) => { const [lo, hi] = est(k); return `${Math.max(1, lo)} to ${Math.max(2, hi)} minutes`; };
  return (
    <section className="self-test-choose" aria-label="Choose a self-test">
      {runner.message && runner.image_present !== false && <p className="status warn small">{runner.message}</p>}
      <div className="self-test-choices">
        {CHOICES.map(([k, label, what]) => (
          <div key={k} className="card self-test-choice">
            <h3>{label}</h3>
            <p className="small">{what}.</p>
            <p className="quiet small">About {minutes(k)}.</p>
            <button className={k === "smoke" ? "primary" : ""} disabled={busy || !!runner.build?.busy} title={busy ? "A test run is going on: wait for it to finish." : runner.build?.busy ? "The test runner is still being built: wait a few minutes." : undefined} onClick={() => setAsk(k)}>
              Start the {label.toLowerCase()}</button>
          </div>))}
        {/* the owner, 14 Dec 2026, 17:19: "Please ensure this is written on the page where testing starts" (D1195): the
            upgrade tests beside the three choices; run from the command line, since they stop this installation */}
        <div className="card self-test-choice self-test-upgrade">
          <h3>Upgrade test</h3>
          <p className="small">Old releases downloaded from GitHub into a folder of their own and upgraded to main (this code):
            straight, and one release at a time, with the smoke test, the content and the fingerprints checked. The report says
            which release went to which.</p>
          <p className="small"><code>eax test upgrade</code>: from the last two published releases (three once this one is
            published).</p>
          <p className="small"><code>eax test upgrade --from 18.0.0</code>: from the release you choose, through every release
            after it, up to main.</p>
          <p className="quiet small">From the command line only: it stops this installation while it runs and starts it again.
            Hours. Also in <code>eax test full</code>.</p>
        </div>
      </div>
      {msg && <p className="small">{msg}</p>}
      <p className="quiet small">From the command line: <code>eax test smoke</code>, <code>eax test quick</code> or <code>eax test full</code> (the same runs; they show here too), and <code>eax test upgrade</code> or <code>eax test upgrade --from &lt;version&gt;</code> for the upgrades.</p>
      {/* the owner, 16 Nov 2026, 22:53: "In the testing page also mention and document to run backup and dr testing manually
          with the commands; call out it is not tested in this page" */}
      <section className="card self-test-elsewhere" aria-label="Backups, disaster recovery and upgrades: not tested here">
        <h3>Not tested on this page: backups, disaster recovery and upgrades</h3>
        <p className="small">Neither the smoke test nor the full test started here tests a full backup and restore or a disaster
          recovery: those stop EA Explorer, so they are run by hand from the command line, in the EA Explorer folder
          (<code>.\eax</code> on Windows, <code>./eax</code> on Linux and macOS). Each asks nothing and writes a report.</p>
        <table className="small">
          <thead><tr><th>Test</th><th>Command</th><th>What it does</th></tr></thead>
          <tbody>
            <tr><td>The backup and restore test</td><td><code>eax test backup-restore</code></td>
              <td>The maintenance page on; two backups with test content between them; each restored and every table and file
                compared; the installation left as it was. About 30 minutes. Report in <code>work/tests/backup-restore-&lt;time&gt;/</code>.</td></tr>
            <tr><td>The restore drill (DR rehearsal)</td><td><code>.\dr\eax-drill -Install &lt;this folder&gt; -Dr &lt;new folder&gt; -Temp &lt;folder&gt;</code>
              <br /><code>./dr/eax-drill.sh --install &lt;this folder&gt; --dr &lt;new folder&gt; --temp &lt;folder&gt;</code></td>
              <td>Backs this installation up, shuts it down, builds a copy in a new folder from its own code with eax-dr, restores
                it and compares every table and file; then removes the copy and both folders and starts this installation again.
                Report in <code>work/tests/drill-&lt;time&gt;/</code>.</td></tr>
            <tr><td>A DR pack, rebuilt on another machine</td><td><code>eax dr-pack &lt;folder&gt;</code>, then on the other machine
              <br /><code>.\eax-dr -Pack .. -Install &lt;folder&gt;</code></td>
              <td>The real recovery: the pack carries the backup, the version, the env file and the code; eax-dr rebuilds and
                compares with the pack's fingerprint.</td></tr>
            {/* the upgrades (D1194, D1195; owner, 14 Dec 2026, 17:16: "allow upgrades testing to be done from a given source
                version all the way upto latets. On the main page give commands for it"; "latest being main") */}
            <tr><td>Upgrades from the last releases</td><td><code>eax test upgrade</code></td>
              <td>The newest published releases (two before a release is published, three after) downloaded from GitHub into a
                folder of their own, each upgraded to the latest (this code, main, until this version is published; then this
                release), straight and one release at a time, with
                the smoke test and the content and fingerprints checked. This installation is stopped while it runs and started
                again. Hours. Also in <code>eax test full</code>; its results on the Summary tab. Report in
                <code>work/tests/upgrade-test-&lt;time&gt;/</code>.</td></tr>
            <tr><td>Upgrades from a release you choose, up to main</td><td><code>eax test upgrade --from 18.0.0</code></td>
              <td>That release (14.8.0 or newer) downloaded from GitHub and upgraded through every published release after it up
                to this code (main): straight, and one release at a time with every step checked.</td></tr>
          </tbody>
        </table>
        <p className="quiet small">How and when: <a href="#/documentation/backup-disaster-recovery">Disaster recovery: the DR pack and
          the DR tool</a> and <a href="#/documentation/backup-drill-monthly">Restore drill: once a month</a> (each with a PDF).
          <code>eax test full</code> from the command line runs the backup and restore test at its end.</p>
      </section>
      {ask && (
        <Modal title={`Start the ${ask === "smoke" ? "smoke test" : ask === "quick" ? "quick test" : "full test"} now?`} onClose={() => setAsk("")}
          actions={<><button onClick={() => setAsk("")}>Cancel</button>
            <button className="primary" disabled={busy} onClick={start}>{busy ? "Starting..." : "Start now"}</button></>}>
          <p>It starts a test container of its own, tests, writes the report and removes the container. It takes about <b>{minutes(ask)}</b>
            {runner.image_present === false ? <>, plus about {(runner.build_minutes || [5, 15]).join(" to ")} minutes the first time to prepare
              the test container</> : ""}.</p>
          <p className="small">It makes the models, project and test accounts it needs (<code>self_test_&lt;id&gt;_&lt;n&gt;</code>) and tests only
            inside them; nothing else changes.</p>
          {ask === "full" && <label className="check small">
            <input type="checkbox" checked={risky} disabled={!runner.risky_allowed} onChange={(e) => setRisky(e.target.checked)} /> With
            the <b>risky tests</b>: model restores, deletions and settings put back, then <b>full site replication</b> (the entire
            site sent and put back over itself, as content and as DR). About 30 to 60 minutes more.
            {!runner.risky_allowed && <span className="quiet"> Not on this installation: {runner.risky_why || "a laptop or an installation marked as a test one only"}.</span>}
          </label>}
          {ask === "quick" && <p className="small">It is stopped at <b>15 minutes</b>, whatever it is doing; what ran by then is its report.</p>}
          {ask !== "quick" && <label className="check small"><input type="checkbox" checked={slow} onChange={(e) => setSlow(e.target.checked)} /> To be watched:
            slow motion, and pause after each step while someone has the Live browser open (Step, Continue); every journey's video and
            trace kept (R5.20). Slower.</label>}
        </Modal>)}
    </section>
  );
}

// the Risky tests and Full site replication tabs (owner, 29 Nov 2026, 15:56: "Make 2 more entries and tabs: Risky test,
// Full site replication tests"; D999): what each does, whether this installation may run it, Start, and the runs that ran it
const KINDS = {
  risky: {
    title: "Risky tests",
    intro: "The risky suite runs inside the full test, only when asked, and only on a laptop or an installation marked as a test one: it changes the installation, then puts it back.",
    does: [
      "A model put back over itself from its own backup; old job and resource history and old logs deleted; the log settings, the allow list, the web debug log and the alert email tried, then put back as they were.",
      "Settings exported and imported back, then the import undone; stuck jobs cleared; a person's authenticator set up again (test accounts only).",
      "Then full site replication (the next tab): the entire site sent and put back over itself, as content and as DR.",
      "Never a restart, the installation taken down, the secrets rotated or a full restore.",
    ],
    start: { level: "detailed", suites: SUITES.filter((x) => !x[3]).map(([k]) => k), risky: true },
    label: "Start the full test with the risky tests",
    commands: [
      ["eax test full --risky", "Everything: the dev check, the self-test with the risky suite (and full site replication), the backup and restore tests, SonarQube, the DR drill, the release and upgrade tests, the site mirror test and every safe eax command."],
      ["eax test full", "The same without the risky suite: nothing is put back over the site."],
      ["eax test replication", "Full site replication alone (the next tab)."],
    ],
    minutes: "the full test's time plus about 30 to 60 minutes",
  },
  replication: {
    title: "Full site replication",
    intro: "The site pairing tested both ways, inside the test runner: a simulator plays the other site. Content sync and DR sync, chosen models and the entire site. The entire site is put back over itself, so only on a laptop or an installation marked as a test one.",
    does: [
      "Sending, with a model and a project of its own: a gap, a damaged batch, the other site down and back, an incremental sync of only what changed, stopped, resumed, refused, waiting then sent by the minute job, a certificate not trusted, bad input; the organisation; the entire site as content (never the people); the entire site as DR (never a password).",
      "Receiving: every answer, committed in order only, discarded, the model made again from the batch and a later change over it, stopped, removed, refused, committed by itself.",
      "The entire site received as content and committed over itself: every model and project checked against what was sent.",
      "The entire site received as DR, with one test person more, committed by itself: read only while it is a DR copy, every model, project and person checked, then taken over (read only lifted).",
      "Its own model, project, person and pairings are removed at the end. Content changed on this installation between the sending and the putting back is overwritten.",
    ],
    start: { level: "detailed", suites: ["db"], replication: true },
    label: "Start full site replication",
    commands: [
      ["eax test replication", "Full site replication: content and DR, chosen models and the entire site, both ways, the entire site put back over itself (in the test runner; a test installation only)."],
      ["eax test site-mirror", "The site mirror test on this computer: content and DR, chosen models and the entire site sent, both ways; DR received with this site's own people only, nothing else put back over the site. Sets EAX_REMOTE_SECRET_KEY when it is missing."],
      ["eax test full --risky", "Everything, with both of the above."],
      ["eax test full", "Everything, with the site mirror test (--no-mirror leaves it out) and without full site replication."],
      ["eax sync-demo out", "Site pairing shown live, EA Explorer to the utility: pair with https://localhost:8080, then every change you commit is printed (docs/sync-demo.md)."],
      ["eax sync-demo in", "Site pairing shown live, the utility to EA Explorer: paste a key made on Site pairings, and random values appear in the model you choose."],
      ["eax sync-sim sink | source", "The simulator by hand: it plays the other site for the manual test 02 Site mirror."],
      ["eax sync-demo clean", "Removes every pairing with the demo."],
    ],
    minutes: "about 20 to 45 minutes",
  },
};

// the site replication demo, from the command line (owner, 29 Nov 2026, 17:22: "add in that tab how to run the site
// replication demo from command line and test it with details. They need all commands"); docs/sync-demo.md in full
const DEMO_STEPS = [
  ["Before you start", [
    ["", "EA Explorer running on this computer (the api rebuilt with D1001, so https://localhost reaches this computer), you signed in as a Super Admin, and a model with entities: for example Model Admin > New model 'Protea Claims (02 mirror)', then Import and export > Upload manual-tests\\02-site-mirror\\protea-claims-model.zip, and commit."],
    ["eax test site-mirror", "Once, if site pairing was never used here: it sets EAX_REMOTE_SECRET_KEY (pairings keep their keys with it)."],
  ]],
  ["EA Explorer to the utility (out): step 02-18", [
    ["eax sync-demo out", "1. It listens on port 8080 and shows a key and its certificate's fingerprint."],
    ["", "2. Site pairings > Pair with a site: the other site's address https://localhost:8080; the pairing key it shows; Content sync; The entire site (or Chosen models and projects, and tick them); press Read for the certificate and tick It matches: trust it; Save."],
    ["", "3. Sync now on the pairing. The utility says it is paired, then the first batch: every model sent, with what it holds (entities by type, relationships)."],
  ]],
  ["Every change shown: step 02-19", [
    ["", "4. Change something in a model you chose and commit it: a value, a description, an entity added or deleted, a relationship. Within 10 seconds the utility prints it: ~ the value before -> after, + added, - removed."],
    ["", "5. Ctrl+C; remove the pairing; start it again and pair with Chosen models: only that model comes."],
    ["--port 8091 --push-every 5", "Another port (then https://localhost:8091); send what changed every 5 seconds."],
  ]],
  ["The utility to EA Explorer (in): step 02-20", [
    ["eax sync-demo in", "1. It asks for a key."],
    ["", "2. Site pairings > Make a key (any name); copy it (shown once)."],
    ["", "3. Paste it in the utility; choose the model that gets the values (a number from its list, or the name). It pairs and accepts the pairing for you."],
    ["", "4. Every 15 seconds it changes one value in that model at random (a number it holds up or down 5 to 25%, else a description), sends it and commits it, and prints the entity and the value."],
    ["", "5. Open the model on EA Explorer and refresh: each value is there; Changes shows each as a commit by sync:<the key's name>."],
    ["eax sync-demo in --into \"Protea Claims (02 mirror)\" --every 10 --count 5", "The model named (no question), a value every 10 seconds, five in all."],
    ["--commit itself", "Let EA Explorer commit each by itself within the minute (the minute job) instead of at once."],
    ["--seed 42", "The same random values every time."],
  ]],
  ["The simulator by hand (also step 02 of the manual test)", [
    ["eax sync-sim sink --port 8080 --gap-at 2 --damage-at 3", "Plays the other site: pair with https://localhost:8080 and what it prints, then Sync now three times: a gap, then a damaged batch, each sent again."],
    ["eax sync-sim source --key <key> --replay work/sync-sim/received", "Sends to this site with a key made on Site pairings: every answer, then real batches to commit or discard."],
  ]],
  ["Clean up", [
    ["eax sync-demo clean", "Removes every pairing with the demo, on either side. The values sent stay in the model (each a commit, with a backup and a tag before it): use a test model and delete it afterwards."],
    ["", "Delete the folders work/sync-demo and work/sync-sim when no longer needed."],
  ]],
];

function ReplicationDemo() {
  return (
    <section className="card" aria-label="The site replication demo">
      <h4>The site replication demo, from the command line</h4>
      <p className="small">Shows site pairing working while you watch: change something in a model on EA Explorer and see it printed
        on the command line (out); let the utility make random values and see them in a model (in). It plays the other site, so one
        installation is enough. It is the manual test 02 Site mirror, steps 02-18 to 02-20 (Manual tests tab: record the results
        there). In full: <a href="#/documentation/sync-demo">Site pairing, shown live (eax sync-demo)</a>.</p>
      {DEMO_STEPS.map(([title, rows]) => (
        <div key={title}>
          <h5>{title}</h5>
          <table className="grid-table small">
            <tbody>{rows.map(([c, w], i) => (
              <tr key={i}><td>{c ? <code>{c}</code> : <span className="quiet">on the screens</span>}</td><td>{w}</td></tr>))}</tbody>
          </table>
        </div>))}
    </section>
  );
}

function SuiteRunsTab({ kind, runner, busy, onStarted, onOpen }) {
  const k = KINDS[kind];
  const [runs, setRuns] = useState(null);
  const [ask, setAsk] = useState(false);
  const [msg, setMsg] = useState("");
  const [starting, setStarting] = useState(false);
  const load = async () => { try { setRuns((await apiFetch(`/api/v1/admin/tests/suite-runs/${kind}`)).runs); } catch (e) { setMsg(e.message); } };
  useEffect(() => { void load(); }, [kind]);
  const start = async () => {
    setStarting(true); setMsg("");
    try {
      const r = await apiFetch("/api/v1/admin/tests", { method: "POST", body: JSON.stringify(k.start) });
      setAsk(false); setMsg(r.message); onStarted();
    } catch (e) { setMsg(e.message); setAsk(false); } finally { setStarting(false); }
  };
  return (
    <section className="self-test-suite-runs" aria-label={k.title}>
      <h3>{k.title}</h3>
      <p className="small">{k.intro}</p>
      <ul className="small">{k.does.map((d) => <li key={d}>{d}</li>)}</ul>
      {runner.risky_allowed
        ? <p className="status good small">This installation may run it (a laptop, or one marked as a test installation).</p>
        : <p className="status warn small">Not on this installation: {runner.risky_why || "a laptop or an installation marked as a test one only"}.</p>}
      <p><button className="primary" disabled={!runner.risky_allowed || busy || starting} title={(!runner.risky_allowed) ? "Risky tests are not allowed on this installation (see the note above)." : (busy) ? "Wait: it is still working." : (starting) ? "Wait: it is still working." : ""} onClick={() => setAsk(true)}>{k.label}</button>
        {busy && <span className="quiet small"> A run is going on: wait for it.</span>}</p>
      <h4>From the command line</h4>
      <p className="quiet small">In the EA Explorer folder: <code>.\eax</code> on Windows, <code>./eax</code> on Linux and macOS.</p>
      <table className="grid-table small">
        <thead><tr><th scope="col">Command</th><th scope="col">What it does</th></tr></thead>
        <tbody>{k.commands.map(([c, w]) => <tr key={c}><td><code>{c}</code></td><td>{w}</td></tr>)}</tbody>
      </table>
      {kind === "replication" && <ReplicationDemo />}
      {msg && <p className="small">{msg}</p>}
      <h4>Runs</h4>
      {runs === null ? <p className="quiet small">Loading...</p> : runs.length === 0 ? <p className="quiet small">None yet.</p> : (
        <table className="grid-table small">
          <thead><tr><th scope="col">Run</th><th scope="col">State</th><th scope="col" className="num">Passed</th>
            <th scope="col" className="num">Failed</th><th scope="col">Started</th><th scope="col">By</th></tr></thead>
          <tbody>{runs.map((r) => (
            <tr key={r.id}><td><button className="linkish" onClick={() => onOpen(r.id)}>{r.id}</button></td>
              <td className={cls(r.state)}>{STATE[r.state] || r.state}</td><td className="num">{r.passed}</td>
              <td className={`num${r.failed ? " bad-text" : ""}`}>{r.failed}</td>
              <td>{fmtDateTime(r.queued_at)}</td><td>{r.started_by}</td></tr>))}</tbody>
        </table>)}
      {ask && (
        <Modal title={`${k.label}?`} onClose={() => setAsk(false)}
          actions={<><button onClick={() => setAsk(false)}>Cancel</button>
            <button className="primary" disabled={starting} title={(starting) ? "Wait: it is still working." : ""} onClick={start}>{starting ? "Starting..." : "Start now"}</button></>}>
          <p>It takes {k.minutes}. It changes this installation and puts it back; content changed by people while it runs may be
            overwritten. Only on a laptop or a test installation.</p>
        </Modal>)}
    </section>
  );
}

function TestRunner({ runner, onBuilt, onChange }) {
  const b = runner.build || {};
  const [watching, setWatching] = useState(b.busy ? b.run_id : null);
  const [msg, setMsg] = useState("");
  const [auto, setAuto] = useState(!!runner.auto_build);
  useEffect(() => { setAuto(!!runner.auto_build); }, [runner.auto_build]);
  useEffect(() => { if (b.busy && b.run_id) setWatching(b.run_id); }, [b.busy, b.run_id]);
  if (runner.image_present === null || runner.image_present === undefined) return null;     // the helper is not reachable
  const build = async () => {
    setMsg("");
    try { const r = await apiFetch("/api/v1/admin/tests/build", { method: "POST" }); setWatching(r.run_id); onChange(); } catch (e) { setMsg(e.message); }
  };
  const saveAuto = async (on) => {
    setAuto(on);
    try { await apiFetch("/api/v1/admin/tests/settings", { method: "PUT", body: JSON.stringify({ auto_build: on }) }); onChange(); } catch (e) { setAuto(!on); setMsg(e.message); }
  };
  const autoBox = (
    <label className="check small" title="When the image for the running version is missing, the operations helper builds it in the background after each start and each update">
      <input type="checkbox" checked={auto} onChange={(e) => saveAuto(e.target.checked)} /> Build it automatically after each start or update</label>);
  if (watching) return <RunnerBuild id={watching} onRetry={build} onBuilt={() => { setWatching(null); onBuilt(); }} />;
  // nothing to build by hand (owner, 11 Nov 2026, D584): Start prepares the runner; Advanced keeps a rebuild for when it is needed
  return (
    <details className="small self-test-runner">
      <summary>Advanced: the test runner</summary>
      <p>{runner.image_present ? <>The test runner <code>{runner.image}</code> is built.</>
        : <>The test runner is not built yet: it is built when a test starts (about {runner.size_gb || 1.5} GB,
          {" "}{(runner.build_minutes || [5, 15]).join(" to ")} minutes the first time).</>}
        {b.state === "failed" && <span className="status bad"> The last build failed{b.reason ? `: ${b.reason}` : ""}.</span>}</p>
      <div className="toolbar">
        <button onClick={build}>{b.state === "failed" ? "Retry the build" : "Rebuild the test runner"}</button>
        {autoBox}
      </div>
      {msg && <p className="status bad small">{msg}</p>}
      <p className="quiet small">The same as <code>eax test --build</code>. Never needed before a test: Start and <code>eax test</code> prepare it.</p>
    </details>
  );
}

function RunnerBuild({ id, onRetry, onBuilt }) {
  const [d, setD] = useState(null);
  const [log, setLog] = useState("");
  const [err, setErr] = useState("");
  const from = useRef(0);
  const pre = useRef(null);
  useEffect(() => {
    let stop = false;
    from.current = 0; setLog("");
    const tick = async () => {
      try {
        const r = await apiFetch(`/api/v1/admin/tests/build/${encodeURIComponent(id)}?from=${from.current}`);
        if (stop) return;
        from.current = r.next; if (r.text) setLog((l) => (l + r.text).slice(-60000)); setD(r); setErr("");
        if (r.finished) { stop = true; if (r.ok) setTimeout(onBuilt, 2500); }
      } catch (e) { setErr(e.message); }
    };
    void tick();
    const t = setInterval(() => { if (!stop) void tick(); }, 2000);
    return () => { stop = true; clearInterval(t); };
  }, [id]);
  useEffect(() => { if (pre.current) pre.current.scrollTop = pre.current.scrollHeight; }, [log]);
  const steps = d?.steps || [];
  const done = steps.filter((s) => s.state === "done").length;
  return (
    <section className="self-test-runner panel-soft" aria-live="polite" aria-label="Building the test runner">
      <h3>{!d?.finished ? "Building the test runner..." : d.ok ? "The test runner is built" : "The build failed"}</h3>
      <div className="runner-meter" role="progressbar" aria-valuemin={0} aria-valuemax={steps.length || 5} aria-valuenow={done}>
        <span style={{ width: `${steps.length ? (100 * done) / steps.length : 3}%` }} /></div>
      <ol className="build-steps">
        {steps.map((s) => <li key={s.key} className={s.state}>
          <span className={cls(s.state === "done" ? "passed" : s.state)}>{s.state === "done" ? "✓" : s.state === "failed" ? "✗" : s.state === "running" ? "▶" : "·"}</span> {s.label}</li>)}
      </ol>
      {d?.finished && d.ok && <p className="status good small">Ready: the Run tab opens in a moment.</p>}
      {d?.finished && !d.ok && <>
        <p className="status bad small">Why: {d.reason || "see the log below"}</p>
        <button className="primary" onClick={onRetry}>Retry</button></>}
      {err && <p className="status warn small">{err}</p>}
      <details open><summary>The build's log</summary>
        <pre ref={pre} className="build-log">{log || "Starting..."}</pre></details>
      <p className="quiet small">Started by {d?.status?.by || "?"} · {d?.status?.command || "eax test --build"}. You can leave this page; the build goes on.</p>
    </section>
  );
}

// how many checks are left (R2.40; owner, 12 Nov 2026: "please tell how many tests are left as well when in the screen"):
// as many as the newest finished run of the same kind had (a repeat: as many as it repeats)
function Progress({ p }) {
  if (!p) return null;
  if (p.total == null) return <p className="small quiet test-progress">{p.done} checks so far; how many are left is not known ({p.how}).</p>;
  return (
    <div className="test-progress" title={`About ${p.total} checks in all: ${p.how}`}>
      <div className="test-progress-bar"><span style={{ width: `${p.percent}%` }} /></div>
      <p className="small"><b>{p.done}</b> of about {p.total} checks done · <b>{p.left}</b> left ({p.percent}%)</p>
    </div>
  );
}

// ---------------------------------------------------------------- a run going on
function LiveRun({ runId, onChange, onOpen }) {
  const [d, setD] = useState(null);
  const [stopAsk, setStopAsk] = useState(false);
  const [watching, setWatching] = useState(false);
  const [msg, setMsg] = useState("");
  const load = () => apiFetch(`/api/v1/admin/tests/${runId}`).then(setD).catch((e) => setMsg(e.message));
  useEffect(() => { void load(); const t = setInterval(load, 2500); return () => clearInterval(t); }, [runId]);
  useEffect(() => { if (d && !open_(d.run)) onChange(); }, [d?.run?.state]);
  if (!d) return <p>Loading...</p>;
  const r = d.run, t = d.tally;
  const stop = async () => {
    try { const x = await apiFetch(`/api/v1/admin/tests/${runId}/stop`, { method: "POST" }); setMsg(x.message); } catch (e) { setMsg(e.message); }
    setStopAsk(false);
  };
  return (
    <section className="self-test-live" aria-live="polite">
      <h2>Self-test {r.id} <span className="quiet small">({short(r.run_guid)})</span>: <span className={cls(r.state)}>{STATE[r.state]}</span></h2>
      <p className="small">{what(r)} · started by {r.started_by} ({r.trigger}) · {took(r)}</p>
      <div className="kpi-row">
        <div className="kpi"><b className="ok-text">{t.passed}</b><span>passed</span></div>
        <div className={`kpi${t.failed ? " bad" : ""}`}><b>{t.failed}</b><span>failed</span></div>
        <div className="kpi"><b>{t.warning}</b><span>warnings</span></div>
        <div className="kpi"><b>{t.skipped}</b><span>skipped</span></div>
      </div>
      <Phases phases={d.phases} />
      <Progress p={d.progress} />
      <HealthPanel h={d.health} />
      <p className="self-test-step"><span className="spinner" aria-hidden="true" /> {r.stop_asked ? `Stopping (asked by ${r.stop_asked})...` : r.step || "Starting..."}</p>
      <div className="toolbar">
        <button className="primary" onClick={() => setWatching(true)}>Watch</button>
        <button onClick={() => setStopAsk(true)} disabled={!!r.stop_asked}>Stop</button>
        <button className="linkish" onClick={() => onOpen(r.id)}>Results so far</button>
        {msg && <span className="small">{msg}</span>}
      </div>
      {watching && <TestWatch runId={r.id} onClose={() => setWatching(false)} />}
      {d.browser && <BrowserDriver runId={r.id} browser={d.browser} />}
      {d.results.filter((x) => x.outcome === "failed").slice(0, 8).map((x) => (
        <p key={x.id} className="small bad-text">✗ {x.suite} · {x.name}: {x.detail.slice(0, 200)}</p>))}
      {stopAsk && (
        <Modal title={`Stop self-test ${r.id}?`} onClose={() => setStopAsk(false)}
          actions={<><button onClick={() => setStopAsk(false)}>Keep running</button><button className="primary" onClick={stop}>Stop it</button></>}>
          <p>It ends at its next step and keeps what it has found so far; its fixtures stay (purge them later).</p>
        </Modal>)}
    </section>
  );
}

// ---------------------------------------------------------------- the journeys, watched in this browser (D529)
function browserName() {
  const ua = navigator.userAgent;
  const brands = navigator.userAgentData?.brands?.filter((b) => !/Not.?A.?Brand|Chromium/i.test(b.brand)) || [];
  if (brands[0]) return `${brands[0].brand} ${brands[0].version} (watched here)`;
  const m = /(Firefox|Edg|Chrome|Safari)\/([\d.]+)/.exec(ua);
  return m ? `${m[1] === "Edg" ? "Edge" : m[1]} ${m[2]} (watched here)` : `${ua.slice(0, 80)} (watched here)`;
}

async function snapshot(frame) {
  // what the frame shows, drawn without any extension: its page and styles into an SVG, the SVG onto a canvas
  try {
    const doc = frame.contentDocument;
    const w = frame.clientWidth, h = frame.clientHeight;
    const css = [...doc.styleSheets].map((s) => { try { return [...s.cssRules].map((r) => r.cssText).join("\n"); } catch { return ""; } }).join("\n");
    const body = new XMLSerializer().serializeToString(doc.body);
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><foreignObject width="100%" height="100%">`
      + `<div xmlns="http://www.w3.org/1999/xhtml" style="width:${w}px;height:${h}px;overflow:hidden;background:#fff"><style>${css.replace(/</g, "\\3c ")}</style>${body}</div></foreignObject></svg>`;
    const img = new Image();
    img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
    await img.decode();
    const c = document.createElement("canvas");
    c.width = w; c.height = h;
    c.getContext("2d").drawImage(img, 0, 0);
    return c.toDataURL("image/png");
  } catch { return null; }
}

// ---------------------------------------------------------------- the same from the command line (D578)

function BrowserDriver({ runId, browser }) {
  // the page sweep, then the journeys, in a frame of this page (selfTestDriver.js: the same rules as the headless runner)
  const frame = useRef(null);
  const js = browser.journeys || [];
  const [rows, setRows] = useState(js.map((j) => ({ name: j.name, role: j.role, state: "waiting", detail: "" })));
  const [pages, setPages] = useState({ done: 0, of: (browser.pages || []).length, failed: 0 });
  const [now, setNow] = useState("");
  const started = useRef(false);
  const set = (i, patch) => setRows((rs) => rs.map((r, k) => (k === i ? { ...r, ...patch } : r)));
  useEffect(() => {
    if (started.current) return;
    started.current = true;
    void (async () => {
      const name = browserName();
      const errors = [];
      const f = makeFrame(frame.current, browser.ticket, (e) => errors.push(e));
      const post = async (results, done) => {
        try { await apiFetch(`/api/v1/admin/tests/${runId}/browser`, { method: "POST", body: JSON.stringify({ results, done }) }); }
        catch { /* the run may have been stopped */ }
      };
      if ((browser.pages || []).length) {
        await sweep(f, browser, errors, async (nm, outcome, detail, ms, wantShot) => {
          const shot = wantShot ? await snapshot(frame.current) : null;
          if (nm.startsWith("page: ") && outcome !== "skipped") {
            setPages((p) => ({ ...p, done: p.done + 1, failed: p.failed + (outcome === "failed" ? 1 : 0) }));
          }
          await post([{ name: nm, outcome, detail, ms, browser: name, screenshot: shot }]);
        }, (route, n, of) => { setNow(`page ${n + 1} of ${of}: ${route}`); setPages((p) => ({ ...p, of })); });
      }
      for (const [i, j] of js.entries()) {
        const t0 = Date.now();
        set(i, { state: "running" });
        setNow(`${j.name} as ${j.role}`);
        errors.length = 0;
        let [outcome, detail] = await journey(f, j);
        if (outcome === "passed" && errors.length) { outcome = "failed"; detail = errors.slice(0, 10).join("; "); }
        const shot = outcome === "failed" ? await snapshot(frame.current) : null;
        set(i, { state: outcome, detail });
        await post([{ name: j.name, outcome, detail, ms: Date.now() - t0, browser: name, screenshot: shot }]);
      }
      setNow("done");
      await post([], true);
    })();
  }, []);
  return (
    <div className="self-test-watch">
      <div>
        {pages.of > 0 && <p className="small">Pages opened <b>{pages.done}</b> of {pages.of}{pages.failed ? <span className="bad-text"> · {pages.failed} failed</span> : ""}</p>}
        <ol className="self-test-steps" aria-label="Journeys in this browser">
          {rows.map((r) => <li key={r.name} className={r.state}><span className={cls(r.state)}>{r.state === "running" ? "▶" : r.state === "passed" ? "✓" : r.state === "failed" ? "✗" : "·"}</span>
            {" "}{r.name} <span className="quiet small">as {r.role}</span>{r.detail && r.state === "failed" && <div className="small bad-text">{r.detail}</div>}</li>)}
        </ol>
      </div>
      <div className="self-test-frame-wrap">
        <p className="quiet small">{now === "done" ? "The pages and journeys have finished in this browser." : `Now: ${now || "starting"}`}</p>
        <iframe ref={frame} title="The self-test's pages and journeys in this browser" className="self-test-frame" />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- history and a run's results
// deleting test results (R2.43; owner, 12 Nov 2026: "delete test logs both on web and UI so that all the captured images,
// logs videos all are deleted"): a run, every finished one, or those older than N days; and how long they are kept
function DeleteResults({ keepDays, onChange }) {
  const [ask, setAsk] = useState(null);       // {runs, label}
  const [typed, setTyped] = useState("");
  const [days, setDays] = useState(keepDays ?? 30);
  const [msg, setMsg] = useState("");
  useEffect(() => { setDays(keepDays ?? 30); }, [keepDays]);
  const go = async () => {
    try {
      const x = await apiFetch(ask.prune ? "/api/v1/admin/tests/prune" : "/api/v1/admin/tests/delete", { method: "POST", body: JSON.stringify(ask.body) });
      setMsg(x.message); setAsk(null); setTyped(""); onChange();
    } catch (e) { setMsg(e.message); }
  };
  const saveDays = async () => {
    try { await apiFetch("/api/v1/admin/tests/settings", { method: "PUT", body: JSON.stringify({ keep_days: Number(days) || 0 }) }); setMsg(Number(days) ? `Test results are kept ${days} days.` : "Test results are kept until deleted."); onChange(); }
    catch (e) { setMsg(e.message); }
  };
  return (
    <div className="row-gap filters test-delete">
      <button onClick={() => setAsk({ body: { runs: "all" }, label: "every finished test run" })}>Delete all test results...</button>
      <button onClick={() => setAsk({ prune: true, body: { runs: "all" }, label: "every finished test run and full test" })}
        title="The reports, logs, videos, scanners' reports and screenshots go; the summaries, counts and results stay (D825)">
        Delete the detailed files, keep the summaries...</button>
      <label className="small">Keep test results <input type="number" min="0" max="3650" value={days} onChange={(e) => setDays(e.target.value)} style={{ width: 70 }} /> days
        (0: until deleted)</label>
      <button className="linkish" onClick={saveDays}>Save</button>
      {msg && <span className="small">{msg}</span>}
      {ask && (
        <Modal title={ask.prune ? "Delete the detailed files?" : "Delete test results for good?"} onClose={() => setAsk(null)}
          actions={<><button onClick={() => setAsk(null)}>Keep them</button>
            <button className="danger" disabled={typed !== "DELETE"} title={(typed !== "DELETE") ? "Type DELETE in the box to confirm." : ""} onClick={go}>Delete</button></>}>
          {ask.prune ? <p>This deletes the detailed files of {ask.label}: the reports, logs, videos, scanners' reports and
            screenshots in work/tests, and the SonarQube, backup and restore and dev check results run by themselves. Their
            summaries, counts and results stay (Summary and History). It cannot be undone. A run still going is left.</p>
            : <p>This deletes {ask.label} for good: its test data, its results and screenshots, and its reports, logs and videos
            in work/tests. It cannot be undone. A run still going is left.</p>}
          <label>Type DELETE <input value={typed} onChange={(e) => setTyped(e.target.value)} autoFocus /></label>
        </Modal>)}
    </div>
  );
}

function History({ runs, onOpen, busy, onRepeat, keepDays, onChange }) {
  const [msg, setMsg] = useState("");
  if (!runs.length) return <><DeleteResults keepDays={keepDays} onChange={onChange} /><p className="quiet">No self-test yet.</p></>;
  const del = async (r) => {
    // eslint-disable-next-line no-alert
    if (!window.confirm(`Delete self-test ${r.id} for good: its test data, results, screenshots, report, log and videos?`)) return;
    try { const x = await apiFetch("/api/v1/admin/tests/delete", { method: "POST", body: JSON.stringify({ runs: [r.id] }) }); setMsg(x.message); onChange(); }
    catch (e) { setMsg(e.message); }
  };
  const prune = async (r) => {
    // eslint-disable-next-line no-alert
    if (!window.confirm(`Delete self-test ${r.id}'s detailed files (report, log, videos, screenshots)? Its summary, counts and results stay.`)) return;
    try { const x = await apiFetch("/api/v1/admin/tests/prune", { method: "POST", body: JSON.stringify({ runs: [r.id] }) }); setMsg(x.message); onChange(); }
    catch (e) { setMsg(e.message); }
  };
  return (
    <>
    <DeleteResults keepDays={keepDays} onChange={onChange} />
    {msg && <p className="small status">{msg}</p>}
    <table className="grid-table test-run-table">
      <thead><tr><th>Run</th><th>Started</th><th>By</th><th>What</th><th>Result</th><th className="num">Passed</th>
        <th className="num">Failed</th><th className="num">Skipped, warnings</th><th>Took</th><th>Fixtures</th><th /></tr></thead>
      <tbody>
        {runs.map((r) => (
          <tr key={r.id}>
            <td>{r.id} <span className="quiet small">{short(r.run_guid)}</span></td>
            <td className="nowrap">{fmtDateTime(r.started_at || r.queued_at)}</td>
            <td>{r.started_by}<span className="quiet small"> · {r.trigger}</span></td>
            <td className="small">{what(r)}{r.command && <div><code className="quiet" title="The same run from the command line">{r.command}</code></div>}</td>
            <td><span className={cls(r.state)}>{STATE[r.state] || r.state}</span>
              {r.state === "error" && r.message && <div className="bad-text small">{r.message}</div>}
              {r.followed_up_by && <div className="ok-text small">followed up by run {r.followed_up_by}</div>}</td>
            <td className="num">{r.passed || ""}</td>
            <td className={`num${r.failed ? " bad-text" : ""}`}>{r.failed || ""}</td>
            <td className="num">{r.skipped || ""}</td>
            <td className="nowrap small">{took(r)}</td>
            <td className="small">{r.purged_at ? <span className="quiet">removed</span> : r.fixtures}
              {r.files_deleted_at && <div className="quiet">files deleted, summary kept</div>}</td>
            <td className="nowrap"><button className="linkish" onClick={() => onOpen(r.id)}>Results</button>
              {r.failed > 0 && !r.followed_up_by && <> · <RepeatButton run={r} busy={busy} onStarted={onRepeat} small /></>}
              {!open_(r) && !r.files_deleted_at && <> · <button className="linkish" onClick={() => prune(r)}
                title="The detailed files go; the summary, counts and results stay">Keep summary only</button></>}
              {!open_(r) && <> · <button className="linkish" onClick={() => del(r)}>Delete</button></>}</td>
          </tr>
        ))}
      </tbody>
    </table>
    </>
  );
}

// the functional health of a run and its ring (R2.35, owner, 12 Nov 2026): every check is critical or not
// (eax/testing/health.py); Not healthy when a critical one failed, Degraded when many non-critical ones failed or a
// critical one warns, else Healthy. Security findings are shown beside it, never counted against it.
const RING_COLOURS = { "critical failed": "#b42318", "non-critical failed": "#e8833a", warning: "#d4a72c", skipped: "#9aa3af", passed: "#2e7d4f" };
const HEALTH_CLASS = { Healthy: "ok", Degraded: "amber", "Not healthy": "bad", "Not known": "off" };
function Ring({ parts, size = 120, label }) {
  const total = parts.reduce((a, [, n]) => a + n, 0) || 1;
  const r = size / 2 - 10, c = 2 * Math.PI * r, cx = size / 2;
  let at = 0;
  const failed = parts.filter(([k]) => k.endsWith("failed")).reduce((a, [, n]) => a + n, 0);
  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} role="img" aria-label={`${label}: ${failed} failed of ${total}`}>
      <circle cx={cx} cy={cx} r={r} fill="none" stroke="#e5e7eb" strokeWidth="16" />
      {parts.filter(([, n]) => n > 0).map(([k, n]) => {
        const f = n / total;
        const el = <circle key={k} cx={cx} cy={cx} r={r} fill="none" stroke={RING_COLOURS[k]} strokeWidth="16"
          strokeDasharray={`${f * c} ${c}`} strokeDashoffset={-at * c} transform={`rotate(-90 ${cx} ${cx})`}><title>{`${k}: ${n}`}</title></circle>;
        at += f;
        return el;
      })}
      <text x={cx} y={cx - 2} textAnchor="middle" fontSize="20" fontWeight="700" fill="currentColor">{failed}</text>
      <text x={cx} y={cx + 15} textAnchor="middle" fontSize="11" fill="currentColor">failed</text>
    </svg>
  );
}
export function HealthPanel({ h }) {
  if (!h) return null;
  const c = h.critical, nc = h.non_critical;
  const parts = [["critical failed", c.failed], ["non-critical failed", nc.failed], ["warning", c.warning + nc.warning],
    ["skipped", c.skipped + nc.skipped], ["passed", c.passed + nc.passed]];
  return (
    <div className="test-health">
      <Ring parts={parts} label="Every check" />
      <div>
        <p><span className={`rag ${HEALTH_CLASS[h.health] || "off"}`}>Functional health: {h.health}</span></p>
        <p className="small">{h.reason}</p>
        <p className="small quiet">Critical: {c.passed} passed, {c.failed} failed, {c.warning} warnings, {c.skipped} skipped ·
          Non-critical: {nc.passed} passed, {nc.failed} failed, {nc.warning} warnings · Security (not counted in the health):
          {" "}{h.security.failed} failed, {h.security.warning} warnings</p>
        <p className="small test-legend">{Object.entries(RING_COLOURS).map(([k, col]) => <span key={k}><i style={{ background: col }} />{k}</span>)}</p>
      </div>
    </div>
  );
}

// a repeat beside the run it repeats (R2.36): each check then and now
function RepeatPanel({ rp }) {
  if (!rp) return null;
  return (
    <div className="test-repeat-panel">
      <p><b>Repeat of self-test {rp.of}</b>{rp.with_warnings ? " (with its warnings)" : ""}: {rp.fixed} of {rp.checks.length} now pass
        {rp.all_passed ? `; self-test ${rp.of} is marked as followed up.` : "."}</p>
      <table className="grid-table test-results"><thead><tr><th>Suite</th><th>Check</th><th>Then</th><th>Now</th></tr></thead>
        <tbody>{rp.checks.map((c) => (
          <tr key={`${c.suite} ${c.name}`}><td className="small">{c.suite}</td><td className="small">{c.name}</td>
            <td><span className={cls(c.then)}>{OUTCOME[c.then] || c.then}</span></td>
            <td><span className={cls(c.now)}>{OUTCOME[c.now] || c.now}</span></td></tr>))}</tbody></table>
    </div>
  );
}

function RunDetail({ id, onClose, busy, onRepeat }) {
  const [outcome, setOutcome] = useState("");
  const [suite, setSuite] = useState("");
  const [d, setD] = useState(null);
  const [err, setErr] = useState("");
  const [shot, setShot] = useState(null);
  const [watching, setWatching] = useState(false);
  useEffect(() => {
    const q = new URLSearchParams({ ...(outcome ? { outcome } : {}), ...(suite ? { suite } : {}) });
    apiFetch(`/api/v1/admin/tests/${id}?${q}`).then(setD).catch((e) => setErr(e.message));
  }, [id, outcome, suite]);
  const showShot = async (r) => { try { setShot({ name: r.name, url: await apiBlobUrl(`/api/v1/admin/tests/${id}/screenshot/${r.id}`) }); } catch (e) { setErr(e.message); } };
  const file = (name) => apiDownload(`/api/v1/admin/tests/${id}/files/${name}`, name.split("/").pop()).catch((e) => setErr(e.message));
  const rep = (fmt) => apiDownload(`/api/v1/admin/tests/${id}/report?format=${fmt}`, `self-test-${id}.${fmt}`).catch((e) => setErr(e.message));
  const run = d?.run;
  return (
    <Modal wide title={`Self-test ${id}${run ? `: ${STATE[run.state] || run.state}` : ""}`} onClose={onClose}
      actions={<>{run && open_(run) && <button className="primary" onClick={() => setWatching(true)}>Watch</button>}
        {run && <RepeatButton run={run} busy={busy} onStarted={onRepeat} />}
        <button onClick={() => rep("html")}>Download report (HTML)</button><button onClick={() => rep("xlsx")}>Excel</button>
        <button onClick={onClose}>Close</button></>}>
      {err && <p className="status bad">{err}</p>}
      {run && <p className="small">{what(run)} · {run.message} · version {run.version || "?"} · started by {run.started_by} ({run.trigger})
        {" "}{fmtDateTime(run.started_at || run.queued_at)}{run.purged_at ? ` · fixtures removed by ${run.purged_by}` : ""}</p>}
      {run?.followed_up_by && <p className="status ok small">Followed up: every check that failed here passes in run {run.followed_up_by}.</p>}
      {watching && <TestWatch runId={id} onClose={() => setWatching(false)} />}
      {d?.phases && <Phases phases={d.phases} />}
      {d?.health && <HealthPanel h={d.health} />}
      <CoverageCharts c={d?.coverage} />
      <RepeatPanel rp={d?.repeat} />
      <div className="toolbar">
        <label>Show <select value={outcome} onChange={(e) => setOutcome(e.target.value)}>
          <option value="">everything</option>{Object.entries(OUTCOME).map(([k, l]) => <option key={k} value={k}>{l.toLowerCase()} only</option>)}</select></label>
        <label>Suite <select value={suite} onChange={(e) => setSuite(e.target.value)}>
          <option value="">all</option><option value="smoke">Smoke</option>{SUITES.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select></label>
        {d?.files?.filter((f) => !f.startsWith("videos/") && !f.startsWith("report")).map((f) => (
          <button key={f} className="linkish small" onClick={() => file(f)}>{f}</button>))}
      </div>
      {d && (d.results.length === 0 ? <p className="quiet">Nothing to show{outcome ? ` that ${outcome}` : ""}.</p> : (
        <div className="test-results-scroll">
          <table className="grid-table test-results">
            <thead><tr><th>Suite</th><th>Check</th><th>Outcome</th><th>Why</th><th /></tr></thead>
            <tbody>
              {d.results.map((r) => (
                <tr key={r.id}>
                  <td className="small">{r.suite}</td>
                  <td className="small">{r.name}{r.browser && <div className="quiet small">{r.browser}</div>}</td>
                  <td><span className={cls(r.outcome)}>{OUTCOME[r.outcome]}</span></td>
                  <td className="small test-detail">{r.detail}
                    {(r.request || r.response) && <details><summary>What was asked and what came back</summary>
                      <pre className="test-exchange">{r.request}{"\n\n"}{r.response}</pre></details>}</td>
                  <td className="nowrap small">
                    {r.has_screenshot && <button className="linkish small" onClick={() => showShot(r)}>Screenshot</button>}
                    {r.video && <button className="linkish small" onClick={() => file(r.video)}>Video</button>}
                    {r.video && d?.files?.includes(r.video.replace(/\.webm$/, ".trace.zip")) && <button className="linkish small"
                      title="The Playwright trace: every action, the page before and after, the network and the console (open it at trace.playwright.dev or with npx playwright show-trace)"
                      onClick={() => file(r.video.replace(/\.webm$/, ".trace.zip"))}>Trace</button>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
      {d?.fixtures?.length > 0 && <details className="small"><summary>Its fixtures ({d.fixtures.length})</summary>
        <ul>{d.fixtures.map((f) => <li key={f.id}>{f.kind}: {f.name}{f.purged_at ? " (removed)" : ""}</li>)}</ul></details>}
      {shot && <Modal wide title={shot.name} onClose={() => setShot(null)} actions={<button onClick={() => setShot(null)}>Close</button>}>
        <img className="test-shot" src={shot.url} alt={`What the page looked like when "${shot.name}" failed`} />
      </Modal>}
    </Modal>
  );
}

// ---------------------------------------------------------------- test fixtures and purging them (D529)
function FixturesTab({ runs }) {
  const [rows, setRows] = useState(null);
  const [run, setRun] = useState("");
  const [sel, setSel] = useState(new Set());
  const [ask, setAsk] = useState(false);
  const [typed, setTyped] = useState("");
  const [task, setTask] = useState(null);
  const [err, setErr] = useState("");
  const [dry, setDry] = useState(null);          // the dry run: what would go, nothing deleted (R2.11)
  const load = () => apiFetch(`/api/v1/admin/tests/fixtures${run ? `?run=${run}` : ""}`).then((x) => setRows(x.fixtures)).catch((e) => setErr(e.message));
  useEffect(() => { void load(); setSel(new Set()); }, [run]);
  useEffect(() => {
    if (!task || task.status === "done" || task.status === "failed") return undefined;
    const t = setInterval(() => apiFetch(`/api/v1/tasks/${task.id}`).then((x) => { setTask(x); if (x.status === "done" || x.status === "failed") void load(); }).catch(() => {}), 1500);
    return () => clearInterval(t);
  }, [task?.id, task?.status]);
  if (!rows) return err ? <p className="status bad">{err}</p> : <p>Loading...</p>;
  const runsOf = [...new Set(rows.map((r) => r.run_id))];
  const flip = (id) => setSel((s) => { const n = new Set(s); if (n.has(id)) n.delete(id); else n.add(id); return n; });
  const purge = async () => {
    setErr("");
    try {
      const out = await apiFetch("/api/v1/admin/tests/fixtures/purge", { method: "POST", body: JSON.stringify({ fixtures: [...sel], confirm: typed }) });
      trackTask(out.task, "#/admin/self-test"); setTask(out.task); setAsk(false); setTyped(""); setSel(new Set());
    } catch (e) { setErr(e.message); }
  };
  const chosen = rows.filter((r) => sel.has(r.id));
  const dryRun = (ids) => {
    setDry({ loading: true });
    apiFetch("/api/v1/admin/tests/fixtures/purge", { method: "POST", body: JSON.stringify({ fixtures: ids, dry_run: true }) })
      .then(setDry).catch((e) => setDry({ text: e.message }));
  };
  const askFor = (ids) => { setSel(new Set(ids)); setAsk(true); dryRun(ids); };
  return (
    <section className="self-test-fixtures" aria-label="Test fixtures">
      <div className="toolbar">
        <label>Run <select value={run} onChange={(e) => setRun(e.target.value)}>
          <option value="">every run</option>{[...new Set([...runsOf, ...runs.filter((r) => r.fixtures > 0).map((r) => r.id)])].sort((a, b) => b - a)
            .map((id) => <option key={id} value={id}>{id}</option>)}</select></label>
        <button onClick={() => setSel(new Set(rows.map((r) => r.id)))} disabled={!rows.length}>{run ? "All of this run" : "All runs"}</button>
        <button onClick={() => setSel(new Set())} disabled={!sel.size}>None</button>
        <button disabled={!sel.size} onClick={() => dryRun([...sel])}>Dry run ({sel.size})</button>
        <button className="danger" disabled={!sel.size} title={(!sel.size) ? "Choose at least one first." : ""} onClick={() => askFor([...sel])}>Delete selected ({sel.size})</button>
        {/* one click for all of it, as `eax test clean` (R2.0.1, D593); each run also removes what earlier runs left */}
        {!run && <button className="danger" disabled={!rows.length} title={(!rows.length) ? "Choose at least one of the rows first." : ""} onClick={() => askFor(rows.map((r) => r.id))}>
          Delete all test data</button>}
        {err && <span className="small bad-text">{err}</span>}
      </div>
      {task && <p className={`small ${task.status === "failed" ? "bad-text" : ""}`}>Purging: {task.status}{task.progress != null ? ` ${task.progress}%` : ""}
        {task.note ? ` · ${task.note}` : ""}{task.message ? ` · ${task.message}` : ""}</p>}
      <p className="quiet small">Every test run removes its own test data when it ends (passed, failed or stopped) and what earlier
        runs left before it starts; the model and project lists leave test data out. Delete it here at any time (the same as
        <code>eax test clean</code>; Dry run, as <code>eax test clean --dry-run</code>, only lists what would go).</p>
      {dry && !ask && <pre className="small dry-run" aria-label="Dry run">{dry.loading ? "Working out what would be deleted..." : dry.text}</pre>}
      {rows.length === 0 ? <p className="quiet">No test data: nothing to remove.</p> : (
        <table className="grid-table">
          <thead><tr><th><span className="sr-only">Choose</span></th><th>Run</th><th>Kind</th><th>Name</th><th>Made</th><th>Size</th></tr></thead>
          <tbody>
            {rows.map((f) => (
              <tr key={f.id}>
                <td><input type="checkbox" aria-label={`Choose ${f.name}`} checked={sel.has(f.id)} onChange={() => flip(f.id)} /></td>
                <td>{f.run_id} <span className="quiet small">{short(f.run_guid)}</span></td>
                <td className="small">{f.kind.replace("_", " ")}</td>
                <td><code>{f.name}</code></td>
                <td className="nowrap small">{fmtDateTime(f.created_at)}</td>
                <td className="small">{f.kind === "model" ? `${f.entities} entities, ${f.relationships} relationships` : ""}</td>
              </tr>
            ))}
          </tbody>
        </table>)}
      {ask && (
        <Modal title={`Delete ${chosen.length} item(s) of test data for good?`} onClose={() => setAsk(false)}
          actions={<><button onClick={() => setAsk(false)}>Cancel</button>
            <button className="danger" disabled={typed !== "DELETE"} title={(typed !== "DELETE") ? "Type DELETE in the box to confirm." : ""} onClick={purge}>Delete for good</button></>}>
          <p><b>This cannot be undone.</b> The self_test models and everything in them (entities, relationships, history, tags,
            measurements, drawn views), the projects with their documents, and the test accounts and credentials are removed.
            Only fixtures the self-test recorded are touched; the runs' reports stay.</p>
          <p className="small">{[...new Set(chosen.map((f) => f.run_id))].length} run(s): {chosen.slice(0, 6).map((f) => f.name).join(", ")}{chosen.length > 6 ? "…" : ""}</p>
          {dry && <pre className="small dry-run" aria-label="What would be deleted">{dry.loading ? "Working out what would be deleted..." : dry.text}</pre>}
          <label>Type DELETE to confirm <input value={typed} onChange={(e) => setTyped(e.target.value)} autoFocus /></label>
        </Modal>)}
    </section>
  );
}

// ---------------------------------------------------------------- on Health: the last run in one line
export function LastSelfTest() {
  const [r, setR] = useState(null);
  useEffect(() => { if (can("system.operate")) apiFetch("/api/v1/admin/tests?limit=1").then((x) => setR(x.runs[0] || false)).catch(() => {}); }, []);
  if (!can("system.operate") || r === null) return null;
  return (
    <p className="small last-self-test">Self-test: {r ? <><span className={cls(r.state)}>{STATE[r.state]}</span> · {what(r)} · {fmtDateTime(r.finished_at || r.queued_at)}</> : "never run"}
      {" "}· <a href="#/admin/self-test">Self-test</a></p>
  );
}
