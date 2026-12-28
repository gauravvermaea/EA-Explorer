// Uncommitted changes and commits (D1329), in the shapes of commits.py: what was changed waits as "my uncommitted
// changes" until it is committed; commits are numbered and listed, newest first.
import { on, fail, model, S } from "./server.js";

const changeOut = (m, c) => ({ id: c.id, op: c.op, label: c.item, target: null, entities: [], entity: null, change_set: `set-${m.id}`, target_kind: c.op.split(".")[0],
  status: "pending", created_at: c.at, note: "", source: "", author: c.by, rows: [{ field: c.what, code: "", before: null, after: c.item }], warnings: [] });
function page(m) {
  const mine = m.changes.length ? [{ id: `set-${m.id}`, author: S.ME, status: "open", request_note: null, reply_note: null, replied_by: null, requested_at: null,
    modified_at: m.changes[m.changes.length - 1].at, changes: m.changes.map((c) => changeOut(m, c)) }] : [];
  return { model: { id: m.id, name: m.name }, uses_commits: true, may_commit: true, sees_history: true, mine, requests: [], decided: [], pending_count: m.changes.length };
}
function commit(m, ids, message) {
  const take = ids && ids.length ? m.changes.filter((c) => ids.includes(c.id)) : m.changes.slice();
  if (!take.length) fail(400, "Nothing to commit.");
  const number = (m.commits.length ? Math.max(...m.commits.map((c) => c.number || 0)) : 0) + 1;
  m.commits.push({ id: S.guid(), number, kind: "commit", message: message || "Changes", at: S.now(), by: S.ME, committed_at: S.now(), committed_by: S.ME, authors: [S.ME],
    items: take.map((c) => ({ id: c.id, label: c.item, op: c.op, changes: [{ field: c.what, before: null, after: c.item }] })), changes: take.length });
  m.changes = m.changes.filter((c) => !take.includes(c));
  return { committed: take.length, number, message: `Commit ${number}: ${take.length} change${take.length === 1 ? "" : "s"} committed.` };
}
const numbered = (m) => m.commits.map((c, i) => ({ ...c, number: c.number || i + 1, committed_at: c.committed_at || c.at, committed_by: c.committed_by || c.by, authors: c.authors || [c.by] }));
on("GET", "/api/v1/models/([^/]+)/changes", ({ params }) => page(model(params[0])));
on("POST", "/api/v1/models/([^/]+)/changes/commit", ({ params, body }) => commit(model(params[0]), body && body.changes, body && body.message));
on("POST", "/api/v1/models/([^/]+)/changes/(discard|throw-away|drop)", ({ params, body }) => { const m = model(params[0]); const ids = body && body.changes;
  const n = ids && ids.length ? ids.length : m.changes.length; m.changes = ids && ids.length ? m.changes.filter((c) => !ids.includes(c.id)) : []; return { discarded: n }; });
on("POST", "/api/v1/models/([^/]+)/changes/(request|withdraw)", ({ params }) => { const m = model(params[0]); return { requested: `set-${m.id}`, changes: m.changes.length }; });
on("GET", "/api/v1/models/([^/]+)/commits", ({ params }) => { const m = model(params[0]);
  return { commits: numbered(m).slice().reverse().map((c) => ({ id: c.id, number: c.number, kind: c.kind || "commit", message: c.message, committed_by: c.committed_by, committed_at: c.committed_at,
    authors: c.authors, rolls_back: null, items: c.items ? c.items.length : c.changes, rolled_back: 0 })), everyone: true, people: [...new Set(m.commits.map((c) => c.by))], may_commit: true }; });
on("GET", "/api/v1/models/([^/]+)/commits/latest", ({ params }) => { const c = numbered(model(params[0])).slice(-1)[0];
  return { number: c ? c.number : 0, committed_by: c ? c.committed_by : null, committed_at: c ? c.committed_at : null, message: c ? c.message : "" }; });
on("GET", "/api/v1/models/([^/]+)/commits/([^/]+)", ({ params }) => { const m = model(params[0]); const c = numbered(m).find((x) => x.id === params[1] || String(x.number) === params[1]) || fail(404, "No such commit.");
  return { id: c.id, number: c.number, kind: c.kind || "commit", message: c.message, committed_by: c.committed_by, committed_at: c.committed_at, authors: c.authors, rolls_back: null,
    items: (c.items || []).map((i) => ({ ...i, kind: "entity", rolled_back_by: null })), may_roll_back: true }; });
on("GET", "/api/v1/drafts/waiting", () => []);
