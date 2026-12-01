// D1007: the screens' plain words for a refused request (src/errorText.js) are the API's (eax/friendly_errors.py), case
// by case (error_cases.json), and an answer with no message never shows a status alone ("422 UNPROCESSABLE ENTITY").
// D1039: written as node:test tests (Sonar javascript:S2187 saw no tests in it); node runs them as before.
// Run: node services/web/tests/error_text.test.mjs (the API's tests run it when node is there).
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { explain, fields, errorText } from "../src/errorText.js";

const here = dirname(fileURLToPath(import.meta.url));
const { cases } = JSON.parse(readFileSync(join(here, "error_cases.json"), "utf8"));

test("every case: the API's words, its fields, and no status alone", () => {
  assert.ok(cases.length > 0, "error_cases.json has cases");
  for (const c of cases) {
    assert.deepEqual(explain(c.errors), c.message, `message: ${c.what}`);
    assert.deepEqual(fields(c.errors), c.fields, `fields: ${c.what}`);
    assert.deepEqual(errorText({ code: 422, status: "Unprocessable Entity", errors: c.errors }, 422, "UNPROCESSABLE ENTITY"),
      c.message, `errorText with no message: ${c.what}`);
  }
});

test("the API's own message wins", () => {
  assert.equal(errorText({ message: "Give the project a name." }, 400, "BAD REQUEST"), "Give the project a name.");
});

test("a bare status word is not a message", () => {
  assert.equal(errorText({ message: "Unprocessable Entity" }, 422, "UNPROCESSABLE ENTITY"),
    "Some of what was sent could not be taken. Check the form and try again.");
});

test("a status alone becomes words, never \"422 UNPROCESSABLE ENTITY\"", () => {
  for (const s of [400, 401, 403, 404, 409, 413, 422, 429, 500, 502, 503, 504, 507]) {
    const t = errorText({}, s, "WHATEVER");
    assert.ok(!/^\d{3}\b/.test(t) && !/WHATEVER/.test(t), `status alone for ${s}: ${t}`);
  }
});
