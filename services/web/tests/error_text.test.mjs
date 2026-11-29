// D1007: the screens' plain words for a refused request (src/errorText.js) are the API's (eax/friendly_errors.py), case
// by case (error_cases.json), and an answer with no message never shows a status alone ("422 UNPROCESSABLE ENTITY").
// Run: node services/web/tests/error_text.test.mjs (the API's tests run it when node is there).
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { explain, fields, errorText } from "../src/errorText.js";

const here = dirname(fileURLToPath(import.meta.url));
const { cases } = JSON.parse(readFileSync(join(here, "error_cases.json"), "utf8"));
let failed = 0, checked = 0;
const same = (what, got, want) => {
  checked += 1;
  if (JSON.stringify(got) !== JSON.stringify(want)) { failed += 1; console.log(`DIFFERENT ${what}:\n  got  ${JSON.stringify(got)}\n  want ${JSON.stringify(want)}`); }
};
for (const c of cases) {
  same(`message: ${c.what}`, explain(c.errors), c.message);
  same(`fields: ${c.what}`, fields(c.errors), c.fields);
  same(`errorText with no message: ${c.what}`, errorText({ code: 422, status: "Unprocessable Entity", errors: c.errors }, 422, "UNPROCESSABLE ENTITY"), c.message);
}
// the API's own message wins; a status alone becomes words; never "422 UNPROCESSABLE ENTITY"
same("the API's message", errorText({ message: "Give the project a name." }, 400, "BAD REQUEST"), "Give the project a name.");
same("a bare status word is not a message", errorText({ message: "Unprocessable Entity" }, 422, "UNPROCESSABLE ENTITY"), "Some of what was sent could not be taken. Check the form and try again.");
for (const s of [400, 401, 403, 404, 409, 413, 422, 429, 500, 502, 503, 504, 507]) {
  const t = errorText({}, s, "WHATEVER");
  checked += 1;
  if (/^\d{3}\b/.test(t) || /WHATEVER/.test(t)) { failed += 1; console.log(`STATUS ALONE for ${s}: ${t}`); }
}
console.log(`${checked} checked, ${failed} different`);
if (failed) process.exit(1);
