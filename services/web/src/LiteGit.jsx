// EA Explorer Lite: a project on GitHub (Release 16, R27.14; D1085). One repository per project; the project (its
// rows, models and documents) taken apart into small JSON files and pushed; got back over the project, or as a project
// on a new installation. The repository's address and branch are kept with the project; the user name and token are
// asked for each push and pull and never kept (they live in this dialog's state only).
import { useState } from "react";
import { apiFetch } from "./auth";
import { Field, Modal } from "./ModelOps";
import { runTask } from "./tasks";
import { fmtStamp } from "./fmt";
import { refreshAll, useApi } from "./ModelViews";

function Credentials({ user, setUser, token, setToken }) {
  return (
    <>
      <Field label="GitHub user name"><input value={user} autoComplete="username" onChange={(e) => setUser(e.target.value)} /></Field>
      <Field label="Token" hint="(a personal access token that may write to the repository; used now, never kept)">
        <input type="password" value={token} autoComplete="off" onChange={(e) => setToken(e.target.value)} /></Field>
    </>
  );
}

// on a Lite project's About tab, under Back up and restore
export function ProjectGitPanel({ p }) {
  const { data } = useApi(`/api/v1/projects/${p.id}/git`);
  const [editing, setEditing] = useState(false);
  const [doing, setDoing] = useState("");          // "push" | "pull"
  const d = data || {};
  return (
    <div className="backup-panel">
      <h3>GitHub</h3>
      <p className="small quiet">The project, its models and its documents, in its own GitHub repository as small JSON files: push it whenever you
        like, and get it back here or on another computer. Your user name and token are asked for each time and never kept.</p>
      {d.repo
        ? <p className="small">Repository: <a href={d.repo} target="_blank" rel="noreferrer">{d.repo}</a>, branch <b>{d.branch || "main"}</b>
          {d.last_push && <> · last pushed {fmtStamp(d.last_push.at)} by {d.last_push.by}</>}
          {d.last_pull && <> · last got back {d.last_pull.at} by {d.last_pull.by}</>}</p>
        : <p className="small">No repository yet: make an empty one on GitHub (private is best), then put its address here.</p>}
      <div className="row-gap">
        <button onClick={() => setEditing(true)}>{d.repo ? "Change the repository…" : "Set the repository…"}</button>
        <button disabled={!d.repo} title={d.repo ? "" : "Set the repository first."} onClick={() => setDoing("push")}>Push to GitHub…</button>
        <button disabled={!d.repo} title={d.repo ? "" : "Set the repository first."} onClick={() => setDoing("pull")}>Get back from GitHub…</button>
      </div>
      {editing && <RepoDialog p={p} d={d} onClose={() => setEditing(false)} />}
      {doing && <PushPullDialog p={p} d={d} what={doing} onClose={() => setDoing("")} />}
    </div>
  );
}

function RepoDialog({ p, d, onClose }) {
  const [repo, setRepo] = useState(d.repo || "");
  const [branch, setBranch] = useState(d.branch || "main");
  const [err, setErr] = useState("");
  async function save() {
    setErr("");
    try { await apiFetch(`/api/v1/projects/${p.id}/git`, { method: "PUT", body: JSON.stringify({ repo, branch }) }); refreshAll(); onClose(); }
    catch (e) { setErr(e.message); }
  }
  return (
    <Modal title={`${p.name}: its GitHub repository`} onClose={onClose}
      actions={<><button onClick={onClose}>Cancel</button><button className="primary" disabled={!repo} title={repo ? "" : "Put the repository's address first."} onClick={save}>Save</button></>}>
      <div className="ed-form">
        <Field label="Repository's address" hint="(https://github.com/you/your-project.git)"><input value={repo} onChange={(e) => setRepo(e.target.value)} /></Field>
        <Field label="Branch"><input value={branch} onChange={(e) => setBranch(e.target.value)} /></Field>
        <p className="small quiet">One repository for this project only. No user name or token here: they are asked for each push.</p>
        {err && <p className="status bad">{err}</p>}
      </div>
    </Modal>
  );
}

function PushPullDialog({ p, d, what, onClose }) {
  const [user, setUser] = useState("");
  const [token, setToken] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [said, setSaid] = useState("");
  const push = what === "push";
  async function go() {
    setBusy(true); setSaid("");
    try {
      if (push) {
        const r = await apiFetch(`/api/v1/projects/${p.id}/git/push`, { method: "POST", body: JSON.stringify({ username: user, token, message }) });
        setToken(""); setSaid(r?.message || "Pushed."); refreshAll();
      } else {
        const r = await runTask(apiFetch(`/api/v1/projects/${p.id}/git/pull`, { method: "POST", body: JSON.stringify({ username: user, token }) }),
          `#/projects/${p.id}/about`);
        setToken(""); setSaid(r?.message || "Got back from GitHub."); refreshAll();
      }
    } catch (e) { setSaid(e.message); }
    setBusy(false);
  }
  return (
    <Modal title={push ? `Push ${p.name} to GitHub` : `Get ${p.name} back from GitHub`} onClose={onClose}
      actions={<><button onClick={onClose}>Close</button><button className="primary" disabled={busy || !token}
        title={token ? "" : "Type the token first."} onClick={go}>{busy ? (push ? "Pushing…" : "Getting it…") : (push ? "Push" : "Get it back")}</button></>}>
      <div className="ed-form">
        <p className="small">{push
          ? <>The project as it is now, with its models and documents, goes to <b>{d.repo}</b> ({d.branch || "main"}) as one commit.</>
          : <>The project here is put back as <b>{d.repo}</b> ({d.branch || "main"}) has it: what changed here since the last push is replaced.
            Back it up first if you may want today's version.</>}</p>
        <Credentials user={user} setUser={setUser} token={token} setToken={setToken} />
        {push && <Field label="What changed" hint="(optional, the commit's message)"><input value={message} onChange={(e) => setMessage(e.target.value)} /></Field>}
        {said && <p className="small status">{said}</p>}
      </div>
    </Modal>
  );
}

// Projects › Restore a project: a project from its GitHub repository (a new installation, or a project not here)
export function GetProjectFromGit({ onClose }) {
  const [repo, setRepo] = useState("");
  const [branch, setBranch] = useState("main");
  const [user, setUser] = useState("");
  const [token, setToken] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  async function go() {
    setBusy(true); setErr("");
    try {
      const r = await runTask(apiFetch("/api/v1/projects/git/pull", { method: "POST", body: JSON.stringify({ repo, branch, username: user, token }) }), "#/work");
      setToken(""); refreshAll(); onClose();
      if (r?.project) window.location.hash = `#/projects/${r.project}`;
    } catch (e) { setErr(e.message); setBusy(false); }
  }
  return (
    <Modal title="Get a project from GitHub" onClose={onClose}
      actions={<><button onClick={onClose}>Cancel</button><button className="primary" disabled={busy || !repo || !token}
        title={!repo ? "Put the repository's address first." : !token ? "Type the token first." : ""} onClick={go}>{busy ? "Getting it…" : "Get it"}</button></>}>
      <div className="ed-form">
        <p className="small">A project pushed from EA Explorer Lite comes here with its models and documents, as its repository has it. Its
          repository stays with it, for its next push.</p>
        <Field label="Repository's address" hint="(https://github.com/you/your-project.git)"><input value={repo} onChange={(e) => setRepo(e.target.value)} /></Field>
        <Field label="Branch"><input value={branch} onChange={(e) => setBranch(e.target.value)} /></Field>
        <Credentials user={user} setUser={setUser} token={token} setToken={setToken} />
        {err && <p className="status bad">{err}</p>}
      </div>
    </Modal>
  );
}
