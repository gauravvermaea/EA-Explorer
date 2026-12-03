// D1078 (Release 16, EA Explorer Lite): what Lite does not offer is frozen, never hidden or removed (owner, 3 Dec 2026,
// 06:42), from one list (src/lite.js); on every other installation nothing is frozen.
// Run: node services/web/tests/lite.test.mjs (the API's tests run it when node is there). Written, not run (D1073).
import test from "node:test";
import assert from "node:assert/strict";

globalThis.window = { EAX_CONFIG: { deployment: "laptop" }, location: { hostname: "localhost", origin: "https://localhost" } };
const L = await import("../src/lite.js");

test("nothing is frozen anywhere but Lite", () => {
  assert.equal(L.LITE, false);
  for (const href of ["#/admin/banner", "#/surveys", "#/farm/deploy", "#/merge-requests"]) {
    assert.equal(L.frozenHref(href), false, href);
  }
  assert.equal(L.liteOk("model.hand-over"), true);
});

test("Lite freezes the pages it does not offer", () => {
  for (const href of ["#/admin/banner", "#/admin/branding", "#/admin/settings-transfer", "#/admin/users/mapping",
    "#/admin/security", "#/admin/secrets", "#/admin/sizing", "#/admin/estate/physical", "#/admin/pairings",
    "#/admin/disaster-recovery", "#/admin/self-test/run", "#/admin/setup", "#/admin/db-maintenance",
    "#/surveys", "#/surveys/12", "#/service-desk/ask", "#/notifications/new", "#/merge-requests", "#/farm/connect"]) {
    assert.equal(L.frozenHref(href, true), true, href);
  }
});

test("Lite keeps what the owner kept", () => {
  for (const href of ["#/admin/sql", "#/admin/health", "#/admin/alerts", "#/admin/containers/logs", "#/admin/backups",
    "#/admin/restores", "#/admin/machine-access/mine", "#/admin/commands", "#/admin/wizards", "#/repository/skills",
    "#/repository/people", "#/notifications", "#/notifications/tasks", "#/mcp", "#/work", "#/project-admin",
    "#/model-admin", "#/surveys-and-more-is-not-a-surveys-page"]) {
    assert.equal(L.frozenHref(href, true), false, href);
  }
  assert.equal(L.frozenHref("#/admin/machine-access/service-accounts", true), true);
  assert.equal(L.frozenHref("#/admin/machine-access/all", true), true);
});

test("single controls say why on Lite", () => {
  for (const key of ["model.hand-over", "project.sign-off-link", "webhooks", "calendar.subscribe"]) {
    assert.equal(L.liteOk(key, true), false, key);
    assert.equal(L.liteWhy(key, "other", true), L.NOT_IN_LITE);
    assert.equal(L.liteWhy(key, "other", false), "other");
  }
  assert.equal(L.liteOk("model.download", true), true);
});
