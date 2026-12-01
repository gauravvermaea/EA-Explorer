// System Admin › Tools › Self-test › Story (D1026; owner, 30 Nov 2026, 18:02: "It needs to be a new tab too, where someone
// can see the whole run. This can also be later used for the video we build to show the whole app"). The story of a run
// (services/api/eax/testing/story.py): its parts in order, each scene with who did it, its caption, how it went and its
// picture; Play shows the pictures one after another with their captions; the captions and pictures download as one zip
// and the whole story as one video, the material for the video of the whole app.
import { useEffect, useRef, useState } from "react";
import { apiBlobUrl, apiDownload, apiFetch } from "./auth";
import { fmtDateTime } from "./fmt";

const OUT = { passed: ["ok-text", "✓"], failed: ["bad-text", "✗"], skipped: ["quiet", "–"], planned: ["quiet", "○"] };
const hasStory = (r) => (r.suites || []).includes("story") && r.state !== "queued" && r.state !== "running";

function Shot({ runId, shot, alt }) {
  const [url, setUrl] = useState("");
  useEffect(() => {
    let gone = false;
    let made = "";
    if (shot) apiBlobUrl(`/api/v1/admin/tests/${runId}/files/${shot}`).then((u) => { made = u; if (!gone) setUrl(u); }).catch(() => {});
    return () => { gone = true; if (made) URL.revokeObjectURL(made); };
  }, [runId, shot]);
  if (!shot) return <span className="quiet small">no picture</span>;
  return url ? <img className="story-shot" src={url} alt={alt} /> : <span className="quiet small">Loading the picture…</span>;
}

function Player({ runId, scenes, onClose }) {
  const [i, setI] = useState(0);
  const [playing, setPlaying] = useState(true);
  const timer = useRef(null);
  useEffect(() => {
    if (!playing) return undefined;
    timer.current = setTimeout(() => setI((x) => (x + 1 < scenes.length ? x + 1 : x)), 4000);
    return () => clearTimeout(timer.current);
  }, [i, playing, scenes.length]);
  useEffect(() => { if (i + 1 >= scenes.length) setPlaying(false); }, [i, scenes.length]);
  const e = scenes[i];
  if (!e) return null;
  return (
    <div className="story-player" role="dialog" aria-label="The story, played">
      <div className="row-gap">
        <b>{i + 1} of {scenes.length}</b>
        <button onClick={() => setI(Math.max(0, i - 1))}>‹ Back</button>
        <button onClick={() => setPlaying(!playing)}>{playing ? "❚❚ Pause" : "▶ Play"}</button>
        <button onClick={() => setI(Math.min(scenes.length - 1, i + 1))}>Next ›</button>
        <button className="push-right" onClick={onClose}>Close</button>
      </div>
      <p className="story-caption"><span className="chip">Part {e.part}</span> <b>{e.who_name}</b>: {e.caption}
        {" "}<span className={OUT[e.outcome]?.[0]}>{OUT[e.outcome]?.[1]} {e.outcome}</span></p>
      <Shot runId={runId} shot={e.shot} alt={e.caption} />
    </div>
  );
}

export default function StoryTab({ runs }) {
  // only the newest story is kept, its pictures and video (D1036): the older runs' are removed when a story ends
  const withStory = (runs || []).filter(hasStory).slice(0, 1);
  const [runId, setRunId] = useState(null);
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  const [play, setPlay] = useState(false);
  const [open, setOpen] = useState({});
  // runId 0 is the plan: the story as it will be told, shown with no run too (D1029)
  const id = runId === 0 ? 0 : (runId || withStory[0]?.id || 0);
  useEffect(() => {
    setData(null); setErr("");
    apiFetch(id ? `/api/v1/admin/tests/${id}/story` : "/api/v1/admin/tests/story/plan").then(setData).catch((e) => setErr(e.message));
  }, [id]);
  const scenes = (data?.parts || []).flatMap((p) => p.scenes);
  const shown = scenes.filter((e) => e.shot);
  const counts = scenes.reduce((o, e) => ({ ...o, [e.outcome]: (o[e.outcome] || 0) + 1 }), {});
  const dl = (path) => apiDownload(path).catch((e) => setErr(e.message));
  return (
    <div className="story-tab">
      <p className="quiet small">One connected story through the screens: the people take turns in one browser, each scene's picture is kept,
        and a part that fails stops the story (the parts after it show as skipped). Admin screens are only looked at. The captions and
        pictures, and the whole story as one video, are the material for a video of the whole app. Only the newest
        story is kept: when a story ends, the older runs' pictures and video are removed.</p>
      <div className="row-gap filters">
        <label>Run <select value={id} onChange={(e) => setRunId(Number(e.target.value))}>
          {withStory.map((r) => <option key={r.id} value={r.id}>{`${r.id} · ${fmtDateTime(r.finished_at || r.started_at)} · ${r.state}`}</option>)}
          <option value={0}>The plan: the story as it will be told</option>
        </select></label>
        {shown.length > 0 && <button className="primary" onClick={() => setPlay(true)}>▶ Play the story</button>}
        {data && id > 0 && <button onClick={() => dl(`/api/v1/admin/tests/${id}/story?format=zip`)}>⬇ Captions and pictures (zip)</button>}
        {data?.video && <button onClick={() => dl(`/api/v1/admin/tests/${id}/files/${data.video}`)}>⬇ The whole story as a video</button>}
      </div>
      {!withStory.length && <p className="quiet">No run with the story yet: below is the plan. The story runs in the Full test (or
        <code> eax test story</code>); every signed-in person can read it under Documentation › End-to-end tests.</p>}
      {err && <p className="status bad">{err}</p>}
      {!data && !err && <p className="quiet">Loading the story…</p>}
      {data && <>
        <h3>{data.title}</h3>
        <p className="small">{Object.values(data.cast || {}).map((c) => <span key={c} className="chip">{c}</span>)}</p>
        {data.planned ? <p className="small">{scenes.length} scenes in {data.parts.length} parts, {data.screens?.planned?.length || 0} screens opened. Open a part to read its scenes.</p>
        : <p className="small">{scenes.length} scenes: <span className="ok-text">{counts.passed || 0} passed</span>, <span className="bad-text">{counts.failed || 0} failed</span>,
          {" "}<span className="quiet">{counts.skipped || 0} skipped</span> · {data.screens?.reached?.length || 0} screens reached
          {(data.screens?.not_reached || []).length > 0 && <> · not reached: {data.screens.not_reached.join(", ")}</>}</p>}
        {data.parts.map((p) => (
          <div key={p.n} className="story-part">
            <h4><button className="linkish" onClick={() => setOpen({ ...open, [p.n]: !open[p.n] })}>{open[p.n] ? "▾" : "▸"} Part {p.n}: {p.title}</button>
              {" "}<span className={OUT[p.outcome]?.[0]}>{OUT[p.outcome]?.[1]} {p.outcome}</span> <span className="small quiet">{p.scenes.length} scenes</span></h4>
            {open[p.n] && (
              <table className="grid-table small">
                <thead><tr><th>#</th><th>Who</th><th>What happened</th><th>How it went</th><th>Picture</th></tr></thead>
                <tbody>{p.scenes.map((e) => (
                  <tr key={e.n}><td>{e.n}</td><td className="nowrap">{e.who_name}</td>
                    <td>{e.caption}{e.screen && <div className="quiet">{e.screen}</div>}{e.detail && <div className="bad-text">{e.detail}</div>}</td>
                    <td className={OUT[e.outcome]?.[0]}>{OUT[e.outcome]?.[1]} {e.outcome}{e.ms ? <div className="quiet">{Math.round(e.ms / 1000)} s</div> : null}</td>
                    <td>{e.shot ? <Shot runId={id} shot={e.shot} alt={e.caption} /> : <span className="quiet">–</span>}</td></tr>
                ))}</tbody>
              </table>
            )}
          </div>
        ))}
        <details className="small"><summary>Screens left out of the story, and why</summary>
          <ul>{(data.screens?.left_out || []).map((x) => <li key={x.screen}><code>{x.screen}</code>: {x.why}</li>)}</ul></details>
      </>}
      {play && <Player runId={id} scenes={shown} onClose={() => setPlay(false)} />}
    </div>
  );
}
