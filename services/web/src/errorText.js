// Plain words for a refused request (owner, 29 Nov 2026, 18:31: "ensure error messages are more user friendly. Today I
// had no idea that I had to select an icon"; D1007). The API now says them itself (eax/friendly_errors.py); these are
// the same words for an answer that comes without them (an older server, a proxy, a status alone), checked against the
// same cases (services/web/tests/error_cases.json) by services/web/tests/error_text.test.mjs.

const PLACES = { json: "", form: "", files: "", query: " (in the address)", headers: " (in the request's headers)", cookies: "", path: " (in the address)" };
const LABELS = {
  url: "Address", every_minutes: "Every (minutes)", send_mode: "When", commit_mode: "Commit", version_label: "Version",
  source: "Start from", parent: "Derive from", copy: "Copy", _schema: "",
  icon: "Icon", email: "Email", guid: "Id", id: "Id", app_role: "Global role", store_in: "Stored in",
};
const KINDS = {
  string: "text", integer: "a whole number", number: "a number", float: "a number", decimal: "a number", boolean: "yes or no",
  "email address": "an email address", uuid: "an id (a guid)", datetime: "a date and time", date: "a date (YYYY-MM-DD)",
  time: "a time", url: "a web address", list: "a list", "mapping type": "a set of values", tuple: "a list",
};

export function label(path) {
  const out = [];
  for (const raw of path) {
    const part = String(raw);
    if (/^\d+$/.test(part)) {
      if (out.length) out[out.length - 1] += `, item ${Number(part) + 1}`;
      else out.push(`Item ${Number(part) + 1}`);
      continue;
    }
    let name = Object.prototype.hasOwnProperty.call(LABELS, part) ? LABELS[part] : null;
    if (name === null) {
      name = part.replaceAll("_", " ").trim();
      name = name.slice(0, 1).toUpperCase() + name.slice(1);
    }
    if (name) out.push(name);
  }
  return out.join(" › ");
}

export function phrase(field, msg) {
  const m = String(msg).trim();
  const who = field || "What was sent";
  let k;
  if (m === "Missing data for required field.") return `${who} is needed: fill it in`;
  if (m === "Unknown field.") return `${who} is not something this form takes. The screen may be newer or older than the server: reload the page (Ctrl+F5) and try again`;
  if (m === "Field may not be null.") return `${who} cannot be left empty`;
  if (["Invalid input type.", "Invalid JSON body.", "Invalid type."].includes(m)) return `${who} is not in the form expected`;
  if ((k = /^Not a valid (.+?)\.$/.exec(m))) return `${who} must be ${KINDS[k[1].toLowerCase()] || k[1].toLowerCase()}`;
  if ((k = /^Must be one of: (.+?)\.$/.exec(m))) return `${who} must be one of: ${k[1]}`;
  if ((k = /^Must be greater than or equal to (\S+) and less than or equal to (\S+?)\.$/.exec(m))) return `${who} must be from ${k[1]} to ${k[2]}`;
  if ((k = /^Must be greater than or equal to (\S+?)\.$/.exec(m))) return `${who} must be ${k[1]} or more`;
  if ((k = /^Must be less than or equal to (\S+?)\.$/.exec(m))) return `${who} must be ${k[1]} or less`;
  if ((k = /^Length must be between (\d+) and (\d+)\.$/.exec(m))) return `${who} must be ${k[1]} to ${k[2]} characters long`;
  if ((k = /^Shorter than minimum length (\d+)\.$/.exec(m))) return `${who} must be at least ${k[1]} characters long`;
  if ((k = /^Longer than maximum length (\d+)\.$/.exec(m))) return `${who} must be at most ${k[1]} characters long`;
  if ((k = /^Length must be (\d+)\.$/.exec(m))) return `${who} must be exactly ${k[1]} characters long`;
  let end = m.length;                                     // the full stops at the end taken off (no backtracking, S8786)
  while (end > 0 && m[end - 1] === ".") end -= 1;
  const bare = m.slice(0, end);
  return field ? `${who}: ${bare}` : bare;
}

function walk(node, path, out) {
  if (node && typeof node === "object" && !Array.isArray(node)) {
    for (const [k, v] of Object.entries(node)) walk(v, [...path, k], out);
  } else if (Array.isArray(node)) {
    if (node.every((x) => typeof x === "string")) node.forEach((x) => out.push([path, x]));
    else node.forEach((v, i) => walk(v, [...path, String(i)], out));
  } else if (node !== null && node !== undefined) {
    out.push([path, String(node)]);
  }
}

export function fields(errors) {
  const found = [];
  walk(errors || {}, [], found);
  return found.map(([path, msg]) => {
    let where = "";
    let rest = path;
    if (path.length && Object.prototype.hasOwnProperty.call(PLACES, path[0])) { where = PLACES[path[0]]; rest = path.slice(1); }
    const name = label(rest);
    return { field: rest.join("."), label: name, problem: phrase(name, msg) + where };
  });
}

export function explain(errors) {
  const items = fields(errors);
  if (!items.length) return "Some of what was sent could not be taken. Check the form and try again.";
  if (items.length === 1) return `${items[0].problem}.`;
  return `Please check these: ${items.map((i) => i.problem).join("; ")}.`;
}

// an answer with no message of its own: what its status means, in words a person can act on
const BY_STATUS = {
  400: "The request was not valid. Check the form and try again.",
  401: "Your sign-in has ended. Sign in again.",
  403: "Your role does not allow this. Ask a Super Admin for the role it needs.",
  404: "It is not there: it may have been deleted, or you may not have access to it.",
  405: "This cannot be done here.",
  409: "Someone changed it first, or the name is already taken. Load it again and make the change again.",
  413: "The file is bigger than the largest upload allowed.",
  422: "Some of what was sent could not be taken. Check the form and try again.",
  429: "Too many requests in a short time. Wait a minute and try again.",
  500: "Something went wrong on the server; it was not something you did. Try again, and if it happens again tell your System Admin.",
  502: "The server is not answering; it may be starting. Try again in a minute.",
  503: "This is not available right now; it may be starting. Try again in a minute.",
  504: "The answer took too long. Try again in a minute.",
};

export function errorText(body, status, statusText = "") {
  const b = body && typeof body === "object" ? body : {};
  if (typeof b.message === "string" && b.message.trim() && !/^(unprocessable entity|bad request)$/i.test(b.message.trim())) return b.message;
  if (b.errors && typeof b.errors === "object" && !b.errors.accept_maintenance) return explain(b.errors);
  return BY_STATUS[status] || (status >= 500 ? BY_STATUS[500] : `${status} ${statusText}`.trim());
}
