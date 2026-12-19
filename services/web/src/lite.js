// EA Explorer Lite (Release 16, D1078; owner, 3 Dec 2026, 06:42: "You can freeze screen or hide them do what is
// easiest, I think freezing will make lay out changes easy"): what Lite does not offer stays in its place, greyed out,
// saying "Not available in Lite" when pointed at or opened. Nothing is removed and the API is unchanged: this one list
// says what is frozen, and the menu (menu.js, TopMenu.jsx), the tabs (PageNav.jsx), the pages (App.jsx, Admin.jsx) and
// single buttons (liteOk) read it. Every other installation sees everything, as before.
import { config } from "./config";

export const LITE = config.deployment === "lite";
// the Lab (Release 19, D1171): Lite in a codespace, for one person who comes to try EA Explorer (config.lab); it freezes
// what Lite does and also what a lab has no use for (owner, 13 Dec 2026, 11:36: "Just disable screen and say its not
// available in Lab, but let them see it"); the API refuses the same (eax/lab.py, EAX-LAB-001)
export const LAB = LITE && config.lab === true;
export const NOT_IN_LITE = LAB ? "Not available in the Lab" : "Not available in Lite";

// System Admin pages (adminNav.js keys) Lite does not offer (owner, 2 Dec 2026, 23:01 and 23:05; 3 Dec 2026, 06:34)
export const LITE_FROZEN_ADMIN = [
  "banner", "branding", "settings-transfer",                       // banner, branding, settings import and export
  "users", "security", "secrets",                                  // people and access, sign-in and security, secrets
  "sizing", "optimisation", "footprint", "estate",                 // the capacity tab (tuning and sizing)
  "hosts", "mounts", "databases", "db-maintenance", "persist", "scaling",   // running the platform (SQL is kept)
  "disaster-recovery", "pairings",                                 // DR and site pairing
  "setup", "self-test", "jenkins",                                 // deploying, self-test and its runner
  "antivirus",                                                     // the computer's own antivirus checks files (D1236, D1242)
];

// System Admin pages the Lab also does not offer: backups and restores, updates and upgrades (D1171)
export const LAB_FROZEN_ADMIN = ["backups", "restores", "updates"];

// a frozen page's sub-pages, where the rest of the page stays (machine access: your own keys stay, for your own AI)
export const LITE_FROZEN_SUBS = { "machine-access": ["all", "service-accounts"] };

// any other address Lite does not offer (its start: every address under it is frozen too)
export const LITE_FROZEN_ROUTES = [
  "#/surveys",                                                     // surveys
  "#/service-desk",                                                // the service desk
  "#/notifications/new", "#/notifications/sent", "#/notifications/received",   // requests to and from others
  "#/merge-requests",                                              // review and merge requests
  "#/farm",                                                        // other sites, connecting to one, deploying one
];

// single controls on pages that stay (each page asks liteOk(key)): handing a model over, sign-off links, webhooks,
// calendar subscriptions
export const LITE_FROZEN_CONTROLS = ["model.hand-over", "project.sign-off-link", "webhooks", "calendar.subscribe"];
// and the Lab's: a project's GitHub backup, and backing up or restoring a model or project from its own page (D1171)
export const LAB_FROZEN_CONTROLS = ["project.git", "project.backup", "model.backup"];

const adminKey = (href) => {
  const m = /^#\/admin\/([a-z0-9-]+)(?:\/([a-z0-9-]+))?/.exec(href || "");
  return m ? { page: m[1], sub: m[2] || null } : null;
};

// whether an address is frozen on this installation (never on anything but Lite)
export function frozenHref(href, lite = LITE, lab = LAB) {
  if (!lite || !href) return false;
  const a = adminKey(href);
  if (a) return LITE_FROZEN_ADMIN.includes(a.page) || (lab && LAB_FROZEN_ADMIN.includes(a.page))
    || (LITE_FROZEN_SUBS[a.page] || []).includes(a.sub);
  const bare = href.split("?")[0];
  return LITE_FROZEN_ROUTES.some((r) => bare === r || bare.startsWith(`${r}/`));
}

// a single control: true when it may be used here (always, except a frozen control on Lite)
export function liteOk(key, lite = LITE, lab = LAB) {
  return !(lite && (LITE_FROZEN_CONTROLS.includes(key) || (lab && LAB_FROZEN_CONTROLS.includes(key))));
}

// the reason shown on a frozen control
export const liteWhy = (key, otherwise, lite = LITE, lab = LAB) => (liteOk(key, lite, lab) ? otherwise : NOT_IN_LITE);
