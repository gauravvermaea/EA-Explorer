// System admin > Self-test > Summary (D825; owner, 21 Nov 2026: "Please add them in one summary page for anyone to
// check"): each eax test full kept in the database, newest first, as one card a step: the dev check, the code coverage
// of our code as a ring, the self-test, the security gate, the attack test, the backup and restore test and SonarQube.
// The figures stay once the detailed files are deleted (Keep summary only, or eax test prune); the links then go.
import { useEffect, useState } from "react";
import { apiDownload, apiFetch, apiText } from "./auth";
import { fmtDateTime, fmtNumber } from "./fmt";

const GOOD = "#1a7f37", NEAR = "#b7791f", LOW = "#c62828", GREY = "#8a8f98";

// the bar of the API, the screens and the overall figure (D934; owner, 26 Nov 2026, 11:00: "Ok the target is 85%")
export const BAR = 85;

export function Ring({ percent, goal = BAR, size = 140, label = "our code" }) {
  const r = size / 2 - 12, w = 16, c = 2 * Math.PI * r;
  const p = Math.max(0, Math.min(100, Number(percent) || 0));
  const colour = percent == null ? GREY : p >= goal ? GOOD : p >= goal - 15 ? NEAR : LOW;
  const a = (goal / 100) * 2 * Math.PI - Math.PI / 2;
  const text = percent == null ? "no figure" : `${p.toFixed(1)}%`;
  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} role="img"
      aria-label={`${label}: ${text} of the lines run, goal ${goal}%`}>
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#e3e6ea" strokeWidth={w} />
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={colour} strokeWidth={w}
        strokeDasharray={`${(c * p) / 100} ${c}`} transform={`rotate(-90 ${size / 2} ${size / 2})`} />
      <line x1={size / 2 + r * Math.cos(a)} y1={size / 2 + r * Math.sin(a)} x2={size / 2 + (r - w) * Math.cos(a)}
        y2={size / 2 + (r - w) * Math.sin(a)} stroke="#222" strokeWidth="2" />
      <text x="50%" y="50%" textAnchor="middle" dominantBaseline="middle" fontSize="20" fontWeight="600">{text}</text>
      <text x="50%" y="66%" textAnchor="middle" fontSize="11" fill="#555">{label}</text>
    </svg>
  );
}

// How far a figure is from its bar, as the owner reads it (25 Nov 2026, 16:24: "show the actual measure that you say
// here"): "short by 6.7 points: about 783 more lines to run", or "at or over the bar".
export function toReach(percent, bar, total, done, what) {
  if (percent == null || !total) return "-";
  const p = Number(percent), b = Number(bar) || BAR;
  if (p >= b) return `at or over the ${what === "screens" ? "bar" : "goal"} of ${b}%`;
  const more = Math.max(0, Math.ceil((b * Number(total)) / 100 - Number(done || 0)));
  return `short by ${(b - p).toFixed(1)} points: about ${fmtNumber(more, 0)} more ${what === "screens" ? "screens covered" : "lines to run"}`;
}

// The overall coverage (owner, 25 Nov 2026, 16:34: "can there a an overall coverage ring too, these two can be under it"):
// the API's and the screens' figures counted equally, to one decimal; one alone when only it was measured. Bar 85% (D934). As
// eaxcli/fullreport.overall and coverage_view.overall.
export function overall(api, screens) {
  const got = [api, screens].filter((x) => x != null).map(Number);
  return got.length ? Math.round((got.reduce((a, b) => a + b, 0) / got.length) * 10) / 10 : null;
}

const State = ({ ok }) => (ok == null ? <span className="pill none">not run</span>
  : ok ? <span className="pill good">passed</span> : <span className="pill bad">failed</span>);
const Rows = ({ rows }) => (
  <table className="small"><tbody>{rows.map(([k, v]) => <tr key={k}><th>{k}</th><td>{v ?? "-"}</td></tr>)}</tbody></table>);

// the steps as a table with a total and the share passed (owner, 14:11, D1043), as eaxcli/fullreport.step_rows: a row within
// another step (the self-test's story and API scenarios) is shown but not added to the total again
const pct = (f, t) => (t ? `${(((t - f) * 100) / t).toFixed(1)}%` : "-");
const n = (v) => Number(v).toLocaleString("en");
// a summary kept before D1043 has no failed_of: worked out here from what it kept (the self-test's counts, the backup test,
// SonarQube, the DR drill, the dev check's own checks), and the story and API scenarios rows added from its suites
function withCounts(s) {
  const steps = (s.steps || []).map((x) => ({ ...x }));
  if (steps.some((x) => x.failed_of !== undefined)) return steps;
  const sum = (c, ks) => ks.reduce((a, k) => a + (Number(c[k]) || 0), 0);
  for (const x of steps) {
    if (x.kind === "selftest" && s.selftest?.tally) x.failed_of = [Number(s.selftest.tally.failed) || 0, sum(s.selftest.tally, ["passed", "failed", "warning"])];
    else if (x.kind === "backup" && s.backup) x.failed_of = [s.backup.failed, s.backup.checks];
    else if (x.kind === "sonar" && s.sonar?.issues != null) x.failed_of = [Number(s.sonar.to_fix) || 0, Number(s.sonar.issues) + (Number(s.sonar.hotspots) || 0)];
    else if (x.kind === "dr" && s.dr?.steps?.length) x.failed_of = [s.dr.steps.filter((d) => d.state === "FAILED").length, s.dr.steps.length];
    else if (x.kind === "dev" && s.dev?.steps?.length) x.failed_of = [s.dev.steps.filter((d) => !d.passed).length, s.dev.steps.length];
    else if (x.kind === "containers") x.failed_of = [x.passed ? 0 : 1, 1];
  }
  const at = steps.findIndex((x) => x.kind === "selftest"), suites = s.selftest?.by_suite || {};
  if (at >= 0) {
    const add = [["story", "story (the end-to-end story)"], ["api-scenario", "API scenarios (end to end)"]]
      .filter(([k]) => suites[k]).map(([k, title]) => ({ title, kind: k, within: "self-test", passed: !suites[k].failed,
        failed_of: [Number(suites[k].failed) || 0, sum(suites[k], ["passed", "failed", "warning"])] }));
    steps.splice(at + 1, 0, ...add);
  }
  return steps;
}
// minutes in words: "46 min", "3 h 42 min" (as eaxcli/fullreport.took); each step's start, end and time (D1045)
export const took = (m) => (m == null ? "-" : (() => { const v = Math.round(Number(m)); return v >= 60 ? `${Math.floor(v / 60)} h ${v % 60} min` : `${v} min`; })());
export function stepRows(steps, s = {}) {
  let f = 0, t = 0;
  const rows = steps.map((x) => {
    const when = [x.start || "", x.end || "", x.minutes != null ? took(x.minutes) : ""];
    if (x.skipped) return [x.title, "skipped", "", "", ...when];
    if (!x.failed_of) return [x.title, x.passed ? "passed" : "failed", "", "", ...when];
    const [a, b] = x.failed_of;
    if (!x.within) { f += a; t += b; }
    return [x.within ? `${x.title} (within the ${x.within})` : x.title, n(a), n(b), pct(a, b), ...when];
  });
  // a summary kept before D1045 has the run's start and end in UTC only: shown on this browser's clock
  const at = (iso) => (iso ? new Date(iso).toLocaleString("en-GB", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" }) : "");
  const mins = s.minutes ?? (s.started_at && s.finished_at ? (Date.parse(s.finished_at) - Date.parse(s.started_at)) / 60000 : null);
  return { rows, total: ["Total", n(f), n(t), pct(f, t), s.began_local || at(s.started_at), s.ended_local || at(s.finished_at), took(mins)] };
}
export function StepTable({ s }) {
  const { rows, total } = stepRows(withCounts(s), s);
  return (<table className="small full-steps"><thead><tr><th>Step</th><th>Failed</th><th>Total</th><th>% passed</th>
    <th>Start</th><th>End</th><th>Time</th></tr></thead>
    <tbody>{rows.map((r) => <tr key={r[0]}>{r.map((c, i) => <td key={i}>{c}</td>)}</tr>)}
      <tr>{total.map((c, i) => <td key={i}><b>{c}</b></td>)}</tr></tbody></table>);
}

// memory and CPU through the run (D1233): every container on this computer, sampled by eax test full
const gb = (mb) => (mb == null ? "-" : `${(Number(mb) / 1000).toFixed(1)} GB`);
const cpuPct = (v) => (v == null ? "-" : `${v}%`);
const memCells = (x) => [gb(x.app_peak_mb), gb(x.app_average_mb), gb(x.test_peak_mb), gb(x.test_average_mb),
  gb(x.peak_memory_mb), gb(x.average_memory_mb), cpuPct(x.peak_cpu), cpuPct(x.average_cpu)];
// EA Explorer's memory, the test containers' and all containers', and the CPU: each its peak and its average, the whole
// run first, rows shaded in turn (D1325; owner, 28 Dec 2026, 12:04), as eaxcli/fullreport.memory_table
export function Resources({ r }) {
  if (!r?.whole) return null;
  const w = r.whole;
  const rows = [{ title: "The whole run", whole: true, ...w }, ...(r.steps || [])];
  return (<section className="full-resources"><h3>Memory and CPU</h3>
    <p className="small">All containers' peak at {w.peak_memory_at}{w.peak_memory_step ? ` (during ${w.peak_memory_step})` : ""};
      CPU's peak at {w.peak_cpu_at}{w.cpus ? `, of ${w.cpus} CPUs` : ""}.</p>
    <table className="small full-steps full-memory"><thead>
      <tr><th rowSpan={2}>Step</th><th colSpan={2}>EA Explorer memory</th><th colSpan={2}>Test containers' memory</th>
        <th colSpan={2}>All containers' memory</th><th colSpan={2}>CPU</th></tr>
      <tr>{[0, 1, 2, 3].map((k) => [<th key={`p${k}`}>Peak</th>, <th key={`a${k}`}>Average</th>])}</tr></thead>
      <tbody>{rows.map((x) => <tr key={x.title} className={x.whole ? "whole" : ""}><td>{x.title}</td>
        {memCells(x).map((c, i) => <td key={i}>{c}</td>)}</tr>)}</tbody></table>
    <p className="quiet small">EA Explorer: this installation's own containers. The test containers: the test runner,
      SonarQube and the tests' own copies of EA Explorer. All: every container on this computer. Sampled every
      {" "}{w.every_seconds ?? "?"} s: {w.samples} samples; each peak is its own moment.</p>
  </section>);
}

// the line at the top (D1325; owner, 12:05: "On top with passed show percentage, number of tests total, number passed and
// number failed"; "Show release and build number against the test"; "this is bold"), as eaxcli/fullreport.headline
export function Headline({ s, version }) {
  const t = s.totals;
  const b = s.build;
  const build = b?.commit ? ` · build ${b.number ? `${b.number} (${b.commit.slice(0, 7)})` : b.commit.slice(0, 7)}`
    + (b.branch ? ` on ${b.branch}` : "") + (b.changes ? ", with changes not committed" : "") : "";
  return (<p className="full-headline"><b>Release {version || s.version || "?"}{build}</b>
    {t && <><br />{t.percent != null && <b>{t.percent.toFixed(2)}% passed · </b>}{fmtNumber(t.tests)} tests
      · {fmtNumber(t.passed)} passed · {fmtNumber(t.failed)} failed{t.skipped ? ` · ${fmtNumber(t.skipped)} skipped (not counted)` : ""}</>}
  </p>);
}

// the API's response times (D1305; owner, 27 Dec 2026, 16:26: "Yes add api response time to card"): per call, from the times
// the API checks recorded (eaxcli/fullreport.api_times_card draws the same on the summary page)
export function ApiTimes({ a }) {
  if (!a) return null;
  const n = (v) => fmtNumber(Number(v || 0));
  return (<section className="full-card wide"><h3>API response times</h3>
    <p className="big">{a.median_ms} ms typical · {a.mean_ms} ms average · 95% under {n(a.p95_ms)} ms · slowest {n(a.max_ms)} ms</p>
    <Rows rows={[["calls timed", `${n(a.calls)} in ${n(a.checks)} checks, ${a.endpoints} endpoints`],
      ["refused before the work (no token, no role)", `${a.refused_median_ms} ms typical, ${n(a.refused_calls)} checks`],
      ...Object.entries(a.by_method || {}).map(([k, v]) => [k, `${v.median_ms} ms typical (${v.checks} checks)`])]} />
    {(a.slowest || []).length > 0 && <><h4>The ten slowest endpoints (average per call)</h4>
      <Rows rows={a.slowest.map((x) => [x.endpoint, `${n(x.ms)} ms`])} /></>}
    <p className="quiet small">Measured while the full test runs, one call at a time, on the test computer: a guide, not a load test
      (eax test performance is the load test).</p>
  </section>);
}

export function Cards({ s, onOpen }) {
  const steps = Object.fromEntries((s.steps || []).map((x) => [x.kind, x]));
  const run = s.selftest || {}, cov = run.coverage || {}, sec = run.security, att = run.attack;
  const unit = cov.unit ?? s.dev?.coverage?.percent;
  const goal = Number(cov.goal) || BAR;
  const api = cov.api ?? null, scr = run.screens;     // the goal's measure (eax/api) and the screens (D926)
  const whole = api != null && scr ? overall(api, scr.percent) : null;
  const where = [whole != null && `Overall ${whole}% (the API and the screens counted equally), bar ${BAR}%: ${whole >= BAR ? "at or over the bar" : `short by ${(BAR - whole).toFixed(1)} points`}`,
    api != null && `The API ${api}% of ${cov.api_lines} lines, goal ${goal}%: ${toReach(api, goal, cov.api_lines, cov.api_run, "lines")}`,
    cov.jobs != null && `background jobs ${cov.jobs}% (shown, not judged)`,
    scr && `the screens ${scr.percent}% (${scr.covered} of ${scr.screens}), bar ${Number(scr.bar) || BAR}%: ${toReach(scr.percent, scr.bar, scr.screens, scr.covered, "screens")}`]
    .filter(Boolean);
  return (<>
    {where.length > 0 && <p className="full-where"><b>Where it stands:</b> {where.join("; ")}.</p>}
    <div className="full-cards">
      {(s.dev || steps.dev) && (
        <section className="full-card"><h3>Dev check <State ok={(steps.dev || s.dev).passed} /></h3>
          {s.dev ? <Rows rows={(s.dev.steps || []).map((x) => [x.title, `${x.passed ? "ok" : "FAILED"}${x.why ? `: ${x.why}` : ""}`])} />
            : <p className="small">{steps.dev.why}</p>}</section>)}
      {whole != null && (
        <section className="full-card full-overall"><h3>Overall coverage</h3>
          <div className="full-ring"><Ring percent={whole} goal={BAR} size={190} label="overall" /></div>
          <div className="full-pair">
            <Ring percent={api} goal={goal} size={120} label="the API" />
            <Ring percent={scr.percent} goal={Number(scr.bar) || BAR} size={120} label="the screens" />
          </div>
          <p className="quiet small">Overall: the API ({api}%) and the screens ({scr.percent}%) counted equally. Bar {BAR}%:{" "}
            {whole >= BAR ? "at or over it" : `short by ${(BAR - whole).toFixed(1)} points`}. Each is in full in its own card below.</p>
        </section>)}
      <section className="full-card"><h3>Code coverage</h3>
        <div className="full-ring"><Ring percent={api ?? cov.percent} goal={goal} label={api != null ? "the API" : "our code"} /></div>
        <Rows rows={[
          ...(api != null ? [["the API (eax/api), the goal's measure", `${api}% (${cov.api_run || 0} of ${cov.api_lines || 0} lines)`],
            ["to reach the goal", toReach(api, goal, cov.api_lines, cov.api_run, "lines")],
            ...(cov.api_left_out ? [["left out of the goal", `${cov.api_left_out} lines: pairing, the routes that stop, restart, restore or wipe the installation, the self-test's own controls`]] : []),
            ...(cov.jobs != null ? [["the background jobs", `${cov.jobs}% (${cov.jobs_run || 0} of ${cov.jobs_lines || 0} lines)`]] : []),
            ["the risky suite (--risky)", cov.risky ? "on: the routes it runs count" : "off: its routes left out"],
            ["all the server's code", `${cov.percent}%`]] : []),
          ["this run alone", cov.live != null ? `${cov.live}%` : "-"], ["the unit tests alone", unit != null ? `${unit}%` : "-"],
          ["lines", cov.lines ? `${cov.run || 0} of ${cov.lines} run` : "-"], ["goal", `${goal}%`]]} />
        <p className="quiet small">{api != null ? "The goal is measured on the API (eax/api); the rest of our code is shown, not judged."
          : "Our code only: the API, the job runner and the MCP server, joined with the unit tests."}</p></section>
      {scr && (
        <section className="full-card"><h3>Screens covered by journeys</h3>
          <div className="full-ring"><Ring percent={scr.percent} goal={Number(scr.bar) || BAR} label="the screens" /></div>
          <Rows rows={[["screens covered", `${scr.covered} of ${scr.screens}`],
            ["to reach the bar", toReach(scr.percent, scr.bar, scr.screens, scr.covered, "screens")], ["acted on by a journey", scr.acted_on],
            ["read only and opened", scr.read_only], ["controls used", `${scr.controls_used} of ${scr.controls} (${scr.controls_percent}%)`],
            ["risky controls left out", scr.left_out], ["screens left out", scr.screens_left_out], ["bar", `${Number(scr.bar) || BAR}%`]]} />
          <p className="quiet small">A screen is covered when a journey acts on it, or it only shows and opens. The bar: {BAR}% of the screens counted.</p>
        </section>)}
      {(s.selftest || steps.selftest) && (
        <section className="full-card"><h3>Self-test <State ok={steps.selftest ? steps.selftest.passed : run.state === "passed"} /></h3>
          <p><b>{run.tally?.passed || 0}</b> passed · <b>{run.tally?.failed || 0}</b> failed · {run.tally?.warning || 0} warnings · {run.tally?.skipped || 0} skipped</p>
          {run.health && <p className="small">Functional health: <b>{run.health}</b> {run.reason}</p>}
          <Rows rows={Object.entries(run.by_suite || {}).map(([k, v]) => [k, `${v.passed} passed, ${v.failed} failed, ${v.warning} warnings`])} />
          {run.run && <button className="linkish" onClick={() => onOpen(run.run)}>Self-test {run.run}: its results</button>}</section>)}
      {sec && (
        <section className="full-card"><h3>Security gate <State ok={!sec.failing} /></h3>
          <Rows rows={[["findings", sec.findings], ["high or critical, not accepted", sec.failing], ["accepted in writing", sec.accepted],
            ["accepted until a date now past", sec.expired], ["no fix released yet", sec.no_fix], ["new since the run before", sec.new]]} /></section>)}
      {att && (
        <section className="full-card"><h3>Attack test</h3>
          <Rows rows={Object.entries(att.tools || {}).map(([n, t]) => [n, t.pulled ? "the newest" : t.present ? "the last pulled" : "not there: left out"])} />
          <h4>Findings</h4>
          <Rows rows={Object.entries(att.findings || {}).map(([src, by]) => [src, Object.entries(by).map(([k, v]) => `${v} ${k}`).join(", ")])} />
        </section>)}
      {(s.backup || steps.backup) && (
        <section className="full-card"><h3>Backup and restore <State ok={(steps.backup || s.backup).passed} /></h3>
          {s.backup ? <><p><b>{s.backup.checks - s.backup.failed}</b> of {s.backup.checks} checks passed</p>
            {(s.backup.failures || []).length > 0 && <ul className="small">{s.backup.failures.map((f) => <li key={f}>{f}</li>)}</ul>}</>
            : <p className="small">{steps.backup.why}</p>}</section>)}
      {(s.sonar || steps.sonar) && (
        <section className="full-card"><h3>SonarQube <State ok={(steps.sonar || s.sonar).passed} /></h3>
          {s.sonar ? <Rows rows={[["to fix", s.sonar.to_fix], ["issues", s.sonar.issues], ["security hotspots", s.sonar.hotspots],
            ["accepted in writing", s.sonar.accepted], ...Object.entries(s.sonar.by_severity || {}).map(([k, v]) => [`severity ${k.toLowerCase()}`, v])]} />
            : <p className="small">{steps.sonar.why}</p>}</section>)}
      {/* the later parts, a card each (D1042): backup cases, site mirror, commands, OCR, release, upgrade */}
      {(s.more || []).map((m) => {
        const c = m.counts || {}, ok = steps[m.kind] ? steps[m.kind].passed : m.passed;
        return (<section key={m.kind} className="full-card"><h3>{m.title} {m.skipped ? <span className="quiet small">skipped</span>
          : <State ok={ok} />}{!m.skipped && ok && c.warning > 0 ? <span className="small"> with {c.warning} warning(s)</span> : null}</h3>
          {m.skipped ? <p className="small">{m.skipped}</p>
            : <p><b>{c.passed || 0}</b> passed · <b>{c.failed || 0}</b> failed · {c.warning || 0} warnings · {c.skipped || 0} skipped</p>}
          {(m.upgrades || []).length > 0 && <>
            {/* the upgrade test's paths, from the last three releases (D1194; owner, 14 Dec 2026, 17:04: "Ensure both the
                command line and the website tests show that last 3 release upgrades were tested") */}
            <h4>The upgrades proved: to {m.upgraded_to || "this release"}, from {[...new Set(m.upgrades.map((u) => u.from))].join(", ")}</h4>
            <table className="small"><thead><tr><th>From</th><th>How</th><th>Route</th><th>Result</th></tr></thead>
              <tbody>{m.upgrades.map((u) => <tr key={`${u.from} ${u.how}`}><td>{u.from}</td><td>{u.how}</td><td>{u.route}</td>
                <td><State ok={u.passed} /></td></tr>)}</tbody></table></>}
          {(m.failures || []).length > 0 && <><h4>Failed</h4><ul className="small">{m.failures.map((f) => <li key={f}>{f}</li>)}</ul></>}
          {(m.warnings || []).length > 0 && <><h4>Warnings</h4><ul className="small">{m.warnings.map((f) => <li key={f}>{f}</li>)}</ul></>}
          <p className="quiet small"><code>work/tests/{m.folder}/report.md</code></p></section>);
      })}
      {steps.containers && (
        <section className="full-card"><h3>Test containers <State ok={steps.containers.passed} /></h3>
          <p className="small">{steps.containers.passed ? "None left running: every scanner, k6 and the test runner removed when done."
            : steps.containers.why}</p></section>)}
    </div>
    <Gaps g={s.gaps} />
  </>);
}

// What is not covered, a table a kind (owner, 25 Nov 2026, 12:19: "In the coverage clearly call out areas not being covered
// in a table"): the same tables as the summary page (eaxcli/fullreport.gaps_card), from the full test's summary.
const Table = ({ head, rows }) => (!rows.length ? <p className="quiet small">None.</p>
  : <table className="small"><thead><tr>{head.map((h) => <th key={h}>{h}</th>)}</tr></thead>
    <tbody>{rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j}>{c}</td>)}</tr>)}</tbody></table>);

export function Gaps({ g }) {
  if (!g) return null;
  const missed = (f) => (Number(f.lines) || 0) - (Number(f.run) || 0);
  const api = g.api_files || [], out = g.api_left_out || [], jobs = g.jobs_files || [];
  const nc = g.screens_not_covered || [], sl = g.screens_left_out || [];
  return (
    <section className="full-card full-wide"><h3>Not covered yet</h3>
      <h4>The API: files under the goal of {Number(g.api_goal) || BAR}% ({api.length})</h4>
      <Table head={["file", "covered", "lines not run"]} rows={api.map((f) => [f.file, `${f.percent}%`, missed(f)])} />
      <h4>The API: left out of the goal ({out.length})</h4>
      <Table head={["file", "route", "methods", "why"]}
        rows={out.map((x) => [x.file, x.route, Array.isArray(x.methods) ? x.methods.join(", ") : (x.methods || "all"), x.why])} />
      <h4>Background jobs (shown, not judged)</h4>
      <Table head={["file", "covered", "lines not run"]} rows={jobs.map((f) => [f.file, `${f.percent}%`, missed(f)])} />
      <h4>Screens not covered yet, by area ({nc.reduce((n, x) => n + x.screens.length, 0)})</h4>
      <Table head={["area", "screens", "which"]} rows={nc.map((x) => [x.area, x.screens.length, x.screens.join(", ")])} />
      <h4>Screens left out of the bar ({sl.length})</h4>
      <Table head={["screen", "why"]} rows={sl.map((x) => [x.screen, x.why])} />
      <p className="quiet small">{Number(g.controls_left_out) || 0} risky controls (stop, restart, restore, delete, ...) are not pressed and not
        counted; they are listed in screens-coverage.json.</p>
    </section>
  );
}

// the summary page in a tab of its own, printed from here (D1325; owner, 28 Dec 2026, 12:05: "allow to print and download
// as pdf"): to keep a PDF, Save as PDF is the printer. The tab opened first, so no pop-up blocker stops it; the page's
// own button is a script this app's Content-Security-Policy does not run, so this app calls print on it
export async function printPage(id, setMsg) {
  const w = window.open("", "_blank");
  if (!w) { setMsg("Your browser blocked the new tab: download the summary page and print it."); return; }
  try {
    const page = await apiText(`/api/v1/admin/tests/full/${id}/page`);
    w.document.open();
    w.document.write(page);
    w.document.close();
    w.focus();
    setTimeout(() => w.print(), 300);
  } catch (e) { w.close(); setMsg(e.message); }
}

export default function FullSummary({ onOpen }) {
  const [list, setList] = useState(null);
  const [pick, setPick] = useState(null);
  const [one, setOne] = useState(null);
  const [msg, setMsg] = useState("");
  const load = () => apiFetch("/api/v1/admin/tests/full").then((r) => {
    setList(r.full_tests || []);
    setPick((p) => p ?? (r.full_tests || [])[0]?.id ?? null);
  }).catch((e) => setMsg(e.message));
  useEffect(() => { void load(); }, []);
  useEffect(() => {
    if (pick == null) return;
    setOne(null);
    apiFetch(`/api/v1/admin/tests/full/${pick}`).then(setOne).catch((e) => setMsg(e.message));
  }, [pick]);
  const prune = async () => {
    // eslint-disable-next-line no-alert
    if (!window.confirm("Delete this full test's detailed files (its steps' reports, logs, videos, scanners' reports and screenshots)? Its summary stays.")) return;
    try {
      const r = await apiFetch("/api/v1/admin/tests/prune", { method: "POST", body: JSON.stringify({ fulls: [one.id] }) });
      setMsg(r.message); void load();
      setOne(await apiFetch(`/api/v1/admin/tests/full/${one.id}`));
    } catch (e) { setMsg(e.message); }
  };
  if (!list) return <p className="quiet"><span className="spinner" aria-hidden="true" /> Reading the full tests...</p>;
  if (!list.length) return <p className="quiet">No full test yet. <code>eax test full</code> runs everything but the benchmark and
    ends with one summary page; it shows here.</p>;
  const s = one?.summary || {};
  return (
    <div className="full-summary">
      <div className="row-gap filters">
        <label className="small">Full test <select value={pick ?? ""} onChange={(e) => setPick(Number(e.target.value))}>
          {list.map((f) => <option key={f.id} value={f.id}>{f.id}: {fmtDateTime(f.finished_at)} · {f.passed ? "passed" : "failed"}
            {f.files_deleted_at ? " · summary only" : ""}</option>)}</select></label>
        {one?.page && <button className="linkish" onClick={() => apiDownload(`/api/v1/admin/tests/full/${one.id}/page`, `full-test-${one.id}.html`)
          .catch((e) => setMsg(e.message))}>Download the summary page</button>}
        {one?.page && <button className="linkish" onClick={() => printPage(one.id, setMsg)}>Print or save as PDF</button>}
        {one && !one.files_deleted_at && <button onClick={prune}>Keep the summary only...</button>}
        {msg && <span className="small">{msg}</span>}
      </div>
      {!one ? <p className="quiet"><span className="spinner" aria-hidden="true" /> Reading...</p> : <>
        <h3>Full test {one.id} <State ok={one.passed} /></h3>
        <Headline s={s} version={one.version} />
        <p className="quiet small">Version {one.version || "?"} · began {fmtDateTime(one.started_at)} · ended {fmtDateTime(one.finished_at)}
          {one.started_by ? ` · by ${one.started_by}` : ""} · <code>work/tests/{one.folder}/index.html</code>
          {one.files_deleted_at ? ` · detailed files deleted ${fmtDateTime(one.files_deleted_at)} by ${one.files_deleted_by}` : ""}</p>
        <StepTable s={s} />
        <Resources r={s.resources} />
        <ApiTimes a={s.selftest?.api_times} />
        <Cards s={s} onOpen={onOpen} />
      </>}
    </div>
  );
}
