"""The self-test's reports suite (Release 4, R4.1; owner, 13 Nov 2026: "Add detailed report testing in phase 4"; 14 Nov
2026, 18:03: "add more test cases for reports"; 18:05: "Browser with test users").

The run's service accounts cannot sign in to Reports (Superset signs people in through Keycloak), so this suite makes
**Keycloak test users** for the run, one per kind of person Reports tells apart, with the same names as the run's
service accounts (so EA Explorer's model access, rpt.model_access, is theirs too), signs each in to Reports in
Chromium as a person would, and deletes them at the end (and any a stopped run left, older than a day):

  super-admin    eax-super-admin   Superset Admin: every model
  report-viewer  eax-user          Gamma + "EA Explorer reports": only the models they have (the run's test model)
  it-admin       eax-it-admin      Gamma only: no report content (D98)

  every report opens          each dashboard, as the Super Admin and as the Report Viewer: every chart's query answers
                              without an error; slower than 30 seconds a warning, not done after 60 a failure (the
                              owner's decision, 13 Nov 2026: every report is critical)
  every chart is drawn        Superset's error boxes on the page once the charts have answered: a chart the browser
                              could not draw fails its dashboard, named ("Sankey is a DAG, the original data has
                              cycle!": SR-06 had passed on its answers alone; D1308)
  only their own models       the Report Viewer's charts show no model they do not have, and do show the run's model
  committed content only      an element committed in the run shows; one left uncommitted never does
  refused                     the IT Admin sees no report dashboard
  the reports are all there   as many report dashboards as EA Explorer makes (eax.report_defs.REPORTS)
  from the screens            a model's Reports tab (GET /models/{m}/reports, as the Report Viewer) links every report to
                              Reports, and opening one of its links in the browser lands on that report, signed in as
                              the same person (single sign-on), its charts answering
  the files reports make      the model's quality report as PDF and Excel and its tree as Excel, as the Report Viewer:
                              each a file that opens (a PDF, a workbook) with the model's name in the workbooks
  the import at start-up      Reports' log says what the report import did: imported, unchanged, failed (none failed)
  not automated               a report deleted in Reports coming back at the next start: it needs Reports restarted, so
                              the restore suite and the owner's checks cover it (said as a skipped check, with why)

Charts are checked by what Superset answers (every /api/v1/chart/data response), not by its page's markup, so the
check does not depend on Superset's version. The page is tall (4000 pixels) so every chart loads at once (Superset
loads only the charts in view). A failed dashboard keeps its screenshot. One result each: "reports: ..."."""

from __future__ import annotations

import contextlib
import json
import os
import re
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime

from .. import httpopen
from . import browser_memory, watchdog
from .negative import send as _send_part


def failed_count(line: str) -> str | None:
    """The number written before the first "<n> failed" in a line, as written; None when there is none. String work giving
    the same answer as the regular expression it replaces (SonarQube python:S8786, D804)."""
    at = line.find(" failed")
    while at != -1:
        start = at
        while start > 0 and line[start - 1].isdecimal():
            start -= 1
        if start < at:
            return line[start:at]
        at = line.find(" failed", at + 1)
    return None

def _send(base: str, method: str, path: str, token: str, raw: bytes | None) -> tuple[int, str]:
    return _send_part(base, method, path, token, raw, limit=None)   # parsed as JSON: the whole answer (R4.16)

Record = Callable[..., None]
PEOPLE = {"super-admin": "eax-super-admin", "report-viewer": "eax-user", "it-admin": "eax-it-admin"}
# the owner's limits (13 Nov 2026); a report fails at 120 seconds, not 60 (owner, 24 Nov 2026, 06:55: "Make timeout 120");
# slower than 30 is still a warning
WARN_MS, FAIL_MS = 30000, 120000
# how long a dashboard's page itself may take to open, before its charts are timed: 5 minutes (the full test of 24 Nov
# 2026: "Page.goto: Timeout 120000ms exceeded" on a busy laptop ended the suite; D912)
NAV_MS = 300000
QUIET_MS = 2500                          # no chart query for this long: the dashboard has finished loading
DRAWN_WAIT_MS = 1500                     # after the charts' answers, for the browser to draw the last (D1308)
# a fresh page every so many dashboards, in the same signed-in context: one page that opened thirty dashboards grew the
# test runner's browser to 6.7 GB on a laptop already paging, and the next one never loaded (run 17, D936)
PAGE_EVERY = 10
# the maintenance page (HTTP 503 from the front door) is waited out, then the dashboard opens again: the nightly backup put
# it up for 6 minutes at 01:00 during the full test of 12 and 13 Dec 2026, and VP-19, VP-18 and VP-17 as the Report
# Viewer failed with "no chart answered" (D1168); asked again every MAINT_EVERY_MS, for up to MAINT_WAIT_MS
MAINT_WAIT_MS, MAINT_EVERY_MS = 1800000, 15000
PREFIX = "svc-self-test-"
# the checks that read every chart the Report Viewer sees (a repeat of any of them opens every dashboard as them)
VIEWER_WIDE = ("only their own models: the Report Viewer", "the run's own model is in the reports", "committed content shows",
               "uncommitted content never shows")


# ---------------------------------------------------------------- Keycloak test users
class Keycloak:
    """Keycloak's admin API with the installation's own administrator (EAX_KC_ADMIN, in the runner's environment)."""

    def __init__(self, base: str | None = None, realm: str | None = None, user: str | None = None, password: str | None = None,
                 opener=urllib.request.urlopen):
        self.base = (base or os.environ.get("EAX_KEYCLOAK_INTERNAL_URL") or "http://keycloak:8080/auth").rstrip("/")
        self.realm = realm or os.environ.get("EAX_KEYCLOAK_REALM", "eaexplorer")
        self.user = user if user is not None else os.environ.get("EAX_KC_ADMIN", "kcadmin")
        self.password = password if password is not None else os.environ.get("EAX_KC_ADMIN_PASSWORD", "")
        self.open, self.token = opener, ""

    def _call(self, method: str, path: str, body=None, form: dict | None = None) -> tuple[int, object, dict]:
        """One call of Keycloak's admin API; signed in again once when Keycloak says the sign-in has run out (401). The
        master realm's admin sign-in lasts about a minute, and the run's users are removed after the reports, twenty
        minutes on: run 17 left all three behind (D934)."""
        got = self._once(method, path, body, form)
        if got[0] == 401 and self.token and not form:
            self.sign_in()
            got = self._once(method, path, body, form)
        return got

    def _once(self, method: str, path: str, body=None, form: dict | None = None) -> tuple[int, object, dict]:
        url = path if path.startswith("http") else f"{self.base}/admin/realms/{self.realm}{path}"
        data = urllib.parse.urlencode(form).encode() if form else json.dumps(body).encode() if body is not None else None
        headers = {"Content-Type": "application/x-www-form-urlencoded" if form else "application/json"}
        if self.token and not form:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            with self.open(urllib.request.Request(url, data=data, method=method, headers=headers), timeout=20) as r:
                raw = r.read().decode() or "null"
                return r.status, json.loads(raw), dict(r.headers)
        except urllib.error.HTTPError as exc:
            return exc.code, {"error": exc.read().decode()[:300]}, dict(exc.headers or {})

    def sign_in(self) -> None:
        """Signs in to Keycloak's admin API (the master realm)."""
        if not self.password:
            raise RuntimeError("EAX_KC_ADMIN_PASSWORD is not in the test runner's settings")
        s, d, _ = self._call("POST", f"{self.base}/realms/master/protocol/openid-connect/token",
                             form={"grant_type": "password", "client_id": "admin-cli", "username": self.user,
                                   "password": self.password})
        if s != 200 or not isinstance(d, dict) or not d.get("access_token"):
            raise RuntimeError(f"Keycloak's administrator could not sign in ({s})")
        self.token = d["access_token"]

    def make(self, username: str, password: str, role: str) -> str:
        """A user with a password that never has to be changed and one realm role; returns its id."""
        s, d, h = self._call("POST", "/users", {
            "username": username, "enabled": True, "emailVerified": True, "email": f"{username}@self-test.invalid",
            "firstName": "Self-test", "lastName": username.rsplit("-", 1)[-1], "requiredActions": [],
            "attributes": {"eax_self_test": [datetime.now(UTC).isoformat(timespec="seconds")]},
            "credentials": [{"type": "password", "value": password, "temporary": False}]})
        if s not in (201, 409):
            raise RuntimeError(f"Keycloak refused the test user {username} ({s}: {d})")
        s, found, _ = self._call("GET", f"/users?exact=true&username={urllib.parse.quote(username)}")
        uid = (found[0] if isinstance(found, list) and found else {}).get("id", "")
        if not uid:
            raise RuntimeError(f"Keycloak did not keep the test user {username}")
        self._call("PUT", f"/users/{uid}/reset-password", {"type": "password", "value": password, "temporary": False})
        s, r, _ = self._call("GET", f"/roles/{urllib.parse.quote(role)}")
        if s != 200:
            raise RuntimeError(f"Keycloak has no realm role {role} ({s})")
        self._call("POST", f"/users/{uid}/role-mappings/realm", [r])
        return uid

    def remove(self, uid: str) -> bool:
        """Deletes a Keycloak user (gone already is fine)."""
        return self._call("DELETE", f"/users/{uid}")[0] in (204, 404)

    def stale(self, sid: str, now: float | None = None) -> list[str]:
        """Test users a stopped run left behind: a self-test name, not this run's, made more than a day ago."""
        s, found, _ = self._call("GET", f"/users?search={PREFIX}&max=200&briefRepresentation=false")
        out = []
        for u in found if s == 200 and isinstance(found, list) else []:
            name = u.get("username", "")
            made = (u.get("attributes") or {}).get("eax_self_test") or []
            if not name.startswith(PREFIX) or name.startswith(f"{PREFIX}{sid}-") or not made:
                continue
            try:
                age = (now or time.time()) - datetime.fromisoformat(made[0]).timestamp()
            except ValueError:
                continue
            if age > 86400:
                out.append(u["id"])
        return out


def password() -> str:
    """A long random password that satisfies the usual realm policies (upper, lower, digit, symbol)."""
    return f"St{secrets.token_urlsafe(18)}9!a"


# ---------------------------------------------------------------- what Superset answered
# Chromium let go of an answer's body before the test read it (owner, 27 Dec 2026, 19:27: GR-02 failed with five times
# "HTTP 0: ... Protocol error (Network.getResponseBody): No resource with given identifier found"; D1310): not the
# report's fault. Its status is kept; the dashboard is opened once more; still gone with HTTP 200, it is counted and said.
BODY_GONE = "(the answer was not kept by the browser)"


def body_gone(said: str) -> bool:
    """Whether reading an answer failed only because the browser no longer had its body."""
    s = (said or "").lower()
    return "no resource with given identifier" in s or "no data found for resource" in s


def unread(answers: list) -> int:
    """How many answers the browser did not keep."""
    return sum(1 for _st, body in answers if body == BODY_GONE)


def chart_answer(status: int, body: str) -> tuple[bool, str, list[dict]]:
    """One /api/v1/chart/data response: (ok, why not, its rows)."""
    if body == BODY_GONE:            # answered, but the browser let go of it before it was read (D1310)
        return (True, "", []) if status == 200 else (False, f"HTTP {status}, its answer not kept by the browser", [])
    if status != 200:
        return False, f"HTTP {status}: {body[:200]}", []
    try:
        data = json.loads(body)
    except ValueError:
        return False, "not JSON", []
    rows: list[dict] = []
    for res in data.get("result") or []:
        if res.get("error") or (res.get("status") not in (None, "success")):
            return False, str(res.get("error") or res.get("status"))[:300], []
        if isinstance(res.get("data"), list):
            rows += [r for r in res["data"] if isinstance(r, dict)]
    return True, "", rows


def models_in(rows: list[dict]) -> set[str]:
    """The model names in a chart's rows."""
    return {str(r["model_name"]) for r in rows if r.get("model_name")}


def names_in(rows: list[dict]) -> set[str]:
    """Every text value in a chart's rows."""
    out = set()
    for r in rows:
        for v in r.values():
            if isinstance(v, str) and v.startswith("Self-test "):
                out.add(v)
    return out


def verdict(ms: int, errors: list[str], charts: int) -> tuple[str, str]:
    """Judges a report dashboard: errors fail, no charts fail, slower than 30 seconds warns."""
    if errors:
        return "failed", "; ".join(errors[:5])
    if charts == 0:
        return "failed", "no chart answered"
    if ms >= FAIL_MS:
        return "failed", f"not loaded after {FAIL_MS // 1000} seconds"
    if ms >= WARN_MS:
        return "warning", f"{charts} charts in {ms / 1000:.0f} seconds (slower than {WARN_MS // 1000})"
    return "passed", f"{charts} charts in {ms / 1000:.1f} seconds"


# what the browser could not draw (owner, 27 Dec 2026, 19:15: SR-06's "Data error ... Sankey is a DAG, the original data has
# cycle!" passed, as only Superset's answers were read; D1308): Superset's error boxes on the dashboard's page, each with
# the title of the chart it is in
DRAWN_JS = """() => Array.from(document.querySelectorAll('[role="alert"], .ant-alert-error, .alert-danger'))
  .filter(e => e.offsetParent !== null)
  .map(e => {
    const h = e.closest('[data-test="dashboard-component-chart-holder"], .dashboard-component-chart-holder, .chart-slice, .dashboard-chart');
    const t = h && h.querySelector('[data-test="editable-title"], .header-title, .editable-title, [data-test="slice-header"]');
    return {chart: t ? t.innerText.trim() : "", text: (e.innerText || "").trim().slice(0, 400)};
  })"""
# an error box, not one of Superset's ordinary notes (no results, a filter still loading)
DRAWN_ERROR = re.compile(r"error|cycle|exception|failed|unexpected|could not|cannot|not supported", re.I)
DRAWN_NOT = re.compile(r"^\s*no (results|data)\b", re.I)


def drawing_errors(found: list) -> list[str]:
    """The charts the browser could not draw, from what DRAWN_JS found: "<chart>: <what it said>", each once."""
    out: list[str] = []
    for f in found or []:
        if not isinstance(f, dict):
            continue
        text = " ".join(str(f.get("text") or "").split())
        if not text or DRAWN_NOT.search(text) or not DRAWN_ERROR.search(text):
            continue
        said = f"{f.get('chart') or 'a chart'}: {text[:300]}"
        if said not in out:
            out.append(said)
    return out


def expected_dashboards() -> set[str]:
    """The slugs of the report dashboards EA Explorer makes (one per standard report, eax.report_defs)."""
    from ..report_defs import REPORTS
    return {r["slug"] for r in REPORTS}


def reports_url() -> str:
    """The address of Reports for the test's browser."""
    host, port = os.environ.get("EAX_HOSTNAME", "localhost"), os.environ.get("EAX_HTTPS_PORT", "443")
    return f"https://reports.{host}" + ("" if port == "443" else f":{port}")


# ---------------------------------------------------------------- the browser
# a call made by the page itself, on its own origin (Reports), with its cookies: [status, text]
# a call to Reports from inside the page, given up after CALL_MS: Playwright's evaluate waits for ever, and self-test 18
# hung for hours on its last calls (deleting the Superset test users) when the browser and Reports were starved (D940)
CALL_MS = 60000
FETCH_JS = """async ([method, path, headers, wait]) => {
  const ctl = new AbortController(); const stop = setTimeout(() => ctl.abort(), wait);
  try {
    const r = await fetch(path, {method, headers, credentials: "same-origin", signal: ctl.signal});
    return [r.status, await r.text()];
  } catch (e) { return [0, `no answer in ${Math.round(wait / 1000)} s (${e.name})`]; }
  finally { clearTimeout(stop); }
}"""


class Session:
    """One person signed in to Reports in their own browser context."""

    def __init__(self, browser, who: str, user: str, pw: str, base: str):
        self.who, self.base, self.browser = who, base, browser
        self.ctx = browser.new_context(ignore_https_errors=True, viewport={"width": 1600, "height": 4000})
        self.user, self.pw = user, pw
        self.pending: set = set()
        self.answers: list[tuple[int, str]] = []
        self.last = time.time()
        self.gen = 0                    # which dashboard a chart request belongs to (R5.47)
        self.of: dict[int, int] = {}    # id(request) -> its dashboard
        self.waited_ms = 0              # how long the last dashboard waited for the maintenance page to go (D1168)
        self.page = self._new_page()

    def _new_page(self):
        """A page in this person's context (signed in: the context keeps the cookies), watching chart requests."""
        page = self.ctx.new_page()
        page.on("request", self._sent)
        page.on("requestfinished", self._done)
        page.on("requestfailed", self._failed)
        return page

    @staticmethod
    def _is_chart(req) -> bool:
        return "/api/v1/chart/data" in req.url

    def _sent(self, req) -> None:
        if self._is_chart(req):
            self.of[id(req)] = self.gen
            self.pending.add(req)
            self.last = time.time()

    def _mine(self, req) -> bool:
        """A chart request of the dashboard open now (R5.47: requests the previous dashboard still had in flight were
        aborted by the next page load and counted against the next dashboard: "HTTP 0: net::ERR_ABORTED")."""
        return self._is_chart(req) and self.of.pop(id(req), -1) == self.gen

    def _done(self, req) -> None:
        if self._mine(req):
            self.pending.discard(req)
            self.last = time.time()
            status = 0
            try:
                resp = req.response()
                if resp is None:
                    self.answers.append((0, "no response"))
                    return
                status = resp.status
                self.answers.append((status, resp.text()))
            except Exception as exc:  # noqa: BLE001 - kept as a failed chart, unless only its body was let go (D1310)
                said = str(exc)
                self.answers.append((status, BODY_GONE) if body_gone(said) else (0, said))

    def _failed(self, req) -> None:
        if not self._mine(req):
            return
        self.pending.discard(req)
        self.last = time.time()
        if "ERR_ABORTED" in str(req.failure or ""):
            return          # Reports itself cancelled it (a filter applied asks again): its replacement is what counts
        self.answers.append((0, f"request failed: {req.failure}"))

    def sign_in(self) -> None:
        """Signs in to Reports through Keycloak in the test's browser."""
        self.page.goto(f"{self.base}/login/keycloak?next=%2Fdashboard%2Flist%2F", wait_until="domcontentloaded", timeout=NAV_MS)
        self.page.wait_for_selector("#username", timeout=NAV_MS)
        self.page.fill("#username", self.user)
        self.page.fill("#password", self.pw)
        self.page.click("#kc-login")
        self.page.wait_for_url(lambda u: u.startswith(self.base) and "/login" not in u, timeout=NAV_MS)

    def call(self, method: str, path: str, headers: dict | None = None) -> tuple[int, str]:
        """A call to Superset's API from inside the signed-in page (its own fetch, its cookies). Never page.request:
        that does not take the browser's --host-resolver-rules, so reports.<host> went to 127.0.0.1:443 inside the
        runner (the full self-test, 14 Nov 2026: "every report opens" failed with ECONNREFUSED 127.0.0.1:443)."""
        status, text = self.page.evaluate(FETCH_JS, [method, path, headers or {}, CALL_MS])
        return int(status), str(text or "")

    def api(self, path: str) -> tuple[int, dict]:
        """A call to Reports' own API as the signed-in person."""
        status, text = self.call("GET", path)
        try:
            return status, json.loads(text)
        except ValueError:
            return status, {}

    def dashboards(self) -> list[dict]:
        """The dashboards the signed-in person sees in Reports, page by page: Reports gives at most 100 a page whatever
        is asked (R5.47: with 145 report dashboards the first 100 came back and 45 were called missing)."""
        out: list[dict] = []
        for page in range(50):
            s, d = self.api(f"/api/v1/dashboard/?q=(page:{page},page_size:100)")
            rows = [x for x in (d.get("result") or []) if isinstance(x, dict)] if s == 200 else []
            out += rows
            if len(rows) < 100 or len(out) >= int(d.get("count") or 0):
                break
        return out

    def _fresh_page(self) -> None:
        with contextlib.suppress(Exception):  # noqa: BLE001 - a crashed or stuck page may not close
            self.page.close()
        self.page = self._new_page()
        self.pending.clear()

    def _fresh_context(self) -> None:
        """The person's browser context made afresh, still signed in (its cookies carried over): what Chromium kept for
        every dashboard opened so far is given back. The full test of 26 Dec 2026: the runner grew from 0.9 to 5.8 GB
        in 17 minutes of dashboards with only the page renewed (D1287)."""
        try:
            state = self.ctx.storage_state()
        except Exception:  # noqa: BLE001 - the context gone: a fresh page in it is all that can be done
            self._fresh_page()
            return
        with contextlib.suppress(Exception):  # noqa: BLE001 - already closed
            self.ctx.close()
        self.ctx = self.browser.new_context(ignore_https_errors=True, viewport={"width": 1600, "height": 4000},
                                            storage_state=state)
        self.page = self._new_page()
        self.pending.clear()

    def _goto(self, url: str):
        """Opens a page; while the front door answers with the maintenance page (503), waits and opens it again (D1168).
        The time waited is kept in waited_ms; it is not the dashboard's own time."""
        resp = self.page.goto(url, wait_until="domcontentloaded", timeout=NAV_MS)
        while resp is not None and resp.status == 503 and self.waited_ms < MAINT_WAIT_MS:
            self.page.wait_for_timeout(MAINT_EVERY_MS)
            self.waited_ms += MAINT_EVERY_MS
            resp = self.page.goto(url, wait_until="domcontentloaded", timeout=NAV_MS)
        return resp

    def open(self, dash: dict) -> tuple[int, list[tuple[int, str]]]:
        """Opens a dashboard and waits until its charts have answered (quiet for QUIET_MS) or FAIL_MS has passed."""
        self.gen += 1
        self.waited_ms = 0
        if self.gen > 1 and browser_memory.high():
            self._fresh_context()          # the runner holds too much: Chromium's memory for this person given back
        elif self.gen > 1 and (self.gen - 1) % PAGE_EVERY == 0:
            self._fresh_page()
        self.pending.clear()
        self.answers = []
        t0 = time.time()
        self.last = t0
        url = dash.get("url") or f"/superset/dashboard/{dash.get('slug') or dash.get('id')}/"
        try:
            try:
                self._goto(f"{self.base}{url}")
                if self.waited_ms:                  # timed from when the maintenance page went, as if opened then
                    self.pending.clear()
                    self.answers = []
                    t0 = self.last = time.time()
            except Exception as exc:  # noqa: BLE001 - only a page that never opened is tried again
                if "timeout" not in str(exc).lower():
                    raise
                # the page was still busy drawing the dashboard before (DR-02's matrix as the Super Admin, then DR-01
                # never opened: the full tests of 3 and 4 Dec 2026, D1097): once more, in a new page
                self._fresh_page()
                self.answers = []
                t0 = self.last = time.time()
                self._goto(f"{self.base}{url}")
                if self.waited_ms:
                    self.pending.clear()
                    self.answers = []
                    t0 = self.last = time.time()
            while (time.time() - t0) * 1000 < FAIL_MS + 5000:
                quiet = (time.time() - self.last) * 1000
                if self.answers and not self.pending and quiet >= QUIET_MS:
                    break
                if not self.answers and (time.time() - t0) * 1000 > FAIL_MS:
                    break
                self.page.wait_for_timeout(250)
        except Exception as exc:  # noqa: BLE001 - a crash or a page that never opened is kept; anything else goes on up
            # the browser's page crashed (the full test of 24 Nov 2026: "Page.goto: Page crashed" ended the whole suite),
            # or the page never opened (run 17: "Page.goto: Timeout 300000ms exceeded" ended it too, with four dashboards
            # and every Report Viewer check not yet run, D936): this dashboard counts as failed and the next one opens in
            # a new page of the same signed-in context
            said = str(exc).lower()
            if "crash" not in said and "timeout" not in said:
                raise
            self._fresh_page()
            what = "the browser's page crashed" if "crash" in said else "the dashboard's page did not open"
            return int((time.time() - t0) * 1000), list(self.answers) + [(0, f"{what}: {str(exc).splitlines()[0][:200]}")]
        ms = int((self.last - t0) * 1000) if self.answers else int((time.time() - t0) * 1000)
        return ms, list(self.answers)

    def drawn(self) -> list[str]:
        """What the browser could not draw on the dashboard open now (D1308): read once its charts have answered, after a
        moment for the last of them to be drawn."""
        t0 = time.time()
        try:
            self.page.wait_for_timeout(DRAWN_WAIT_MS)
            found = drawing_errors(self.page.evaluate(DRAWN_JS))
        except Exception as exc:  # noqa: BLE001 - a page that cannot be read is not a chart that failed, unless it froze
            # the browser froze drawing the charts, and was closed under it (the stall watch, D942, or the guard): the
            # server's full test, 30 Dec 2026: DR-02's matrix as the Super Admin hung here 15 minutes, and passed (D1367)
            return [frozen(int(time.time() - t0), str(exc))] if browser_gone(str(exc)) else []
        took = int(time.time() - t0)
        return found + ([frozen(took, "")] if took * 1000 >= FAIL_MS else [])

    def shot(self) -> bytes | None:
        """A screenshot of the page now (None when it cannot be taken)."""
        try:
            return self.page.screenshot(full_page=False)
        except Exception:  # noqa: BLE001
            return None

    def keep(self) -> dict | None:
        """This person's sign-in (cookies and storage), to carry to a new Chromium (D1291); None: nothing to keep."""
        try:
            return self.ctx.storage_state()
        except Exception:  # noqa: BLE001 - the context is gone: the person signs in again
            return None

    def rebind(self, browser, state: dict | None) -> None:
        """This person's session in a new Chromium, still signed in (their cookies carried over), on Reports' list of
        dashboards so its own API calls (same origin) work at once. Without the cookies: signed in again."""
        self.browser = browser
        self.ctx = browser.new_context(ignore_https_errors=True, viewport={"width": 1600, "height": 4000},
                                       **({"storage_state": state} if state else {}))
        self.page = self._new_page()
        self.pending.clear()
        if state:
            self._goto(f"{self.base}/dashboard/list/")
        else:
            self.sign_in()

    def close(self) -> None:
        """Closes the browser session."""
        with contextlib.suppress(Exception):  # noqa: BLE001
            self.ctx.close()


# ---------------------------------------------------------------- the suite
def run(base: str, tokens: dict[str, str], ids: dict[str, str], record: Record, log: Callable[[str], None] = print,
        send=_send, keycloak: Keycloak | None = None, playwright=None) -> dict[str, int]:
    """The reports suite: test users sign in to Reports, every dashboard opens with its charts, and each sees only what
    is theirs."""
    counts = {"passed": 0, "failed": 0, "warning": 0, "skipped": 0}

    def rec(name: str, outcome: str, detail: str, ms: int = 0, **kw) -> None:
        counts[outcome] = counts.get(outcome, 0) + 1
        record(f"reports: {name}", outcome, detail, ms, **kw)

    def wanted(name: str) -> bool:
        """A repeat (R2.36) opens only the dashboards whose checks it repeats: run 19 opened every one of them as two
        people (90 minutes in run 18) to record six (D944)."""
        wants = getattr(record, "wants", None)
        return wants is None or bool(wants(f"reports: {name}"))

    def _checks() -> None:
        # the checks, each early stop a plain return; run() has one way out (SonarQube S3516)
        nonlocal playwright
        sid, model = ids.get("sid", ""), ids.get("model", "")
        if not sid or not model:
            rec("Keycloak test users", "skipped", "no test model in this run", 0)
            return
        if playwright is None:
            try:
                from playwright.sync_api import sync_playwright
            except ImportError:
                rec("every report opens", "skipped", "Playwright is not in this image (the test runner image has it)", 0)
                return
            playwright = sync_playwright
        # what the run itself puts in its model: one element committed, one left uncommitted
        tag = f"Self-test reports {sid}"
        committed, uncommitted = f"{tag} committed", f"{tag} uncommitted"
        _content(base, tokens, model, committed, uncommitted, send, log)
        allowed = _readable(base, tokens.get("report-viewer", ""), send)
        kc = keycloak or Keycloak()
        made: dict[str, str] = {}
        t0 = time.time()
        try:
            kc.sign_in()
            for uid in kc.stale(sid):
                kc.remove(uid)
            secret = {}
            for who, role in PEOPLE.items():
                name, pw = f"{PREFIX}{sid}-{who}", password()
                made[who] = kc.make(name, pw, role)
                secret[who] = (name, pw)
        except Exception as exc:  # noqa: BLE001 - nothing else of this suite can run without them
            rec("Keycloak test users", "failed", str(exc)[:300], int((time.time() - t0) * 1000))
            _remove(kc, made, log)
            return
        rec("Keycloak test users", "passed", f"{len(made)} made for this run: {', '.join(PEOPLE)}", int((time.time() - t0) * 1000))
        base_r = reports_url()
        host = base_r.split("//", 1)[1].split("/")[0].split(":")[0].removeprefix("reports.")
        proxy = os.environ.get("EAX_TEST_PROXY_HOST", "proxy")
        try:
            with playwright() as pw:
                def launch(p):
                    return p.chromium.launch(args=[f"--host-resolver-rules=MAP {host} {proxy}, MAP *.{host} {proxy}",
                                                   "--disable-dev-shm-usage", *heap_args()])
                browser = launch(pw)
                opened, every, limit = 0, restart_every(), restart_mb()
                sessions: dict[str, Session] = {}
                for who in PEOPLE:
                    t1 = time.time()
                    s = Session(browser, who, *secret[who], base_r)
                    try:
                        s.sign_in()
                        sessions[who] = s
                        rec(f"{who} signs in to Reports through Keycloak", "passed", "single sign-on", int((time.time() - t1) * 1000))
                    except Exception as exc:  # noqa: BLE001
                        rec(f"{who} signs in to Reports through Keycloak", "failed", str(exc).splitlines()[0][:300],
                            int((time.time() - t1) * 1000), screenshot=s.shot())
                        s.close()
                admin, viewer, it = sessions.get("super-admin"), sessions.get("report-viewer"), sessions.get("it-admin")
                dashboards = admin.dashboards() if admin else []
                want = expected_dashboards()
                if admin:
                    slugs = {d.get("slug") for d in dashboards}
                    missing = sorted(want - slugs)
                    rec("the reports are all there", "failed" if missing else "passed",
                        f"missing: {', '.join(missing[:20])}" if missing else f"{len(want)} report dashboards in Reports")
                if it:
                    seen = it.dashboards()
                    rec("refused: an IT Admin sees no report", "failed" if seen else "passed",
                        f"sees {len(seen)}: {', '.join(str(d.get('dashboard_title')) for d in seen[:5])}" if seen
                        else "no report dashboard (IT Admins see no content, D98)")
                ours = [d for d in dashboards if d.get("slug") in want] or dashboards
                # what the Report Viewer's charts showed, kept as the models and names only: every chart's rows of every
                # dashboard were kept to the end and held the runner at 5.8 GB until it ended (26 Dec 2026, D1288)
                seen_models: set[str] = set()
                found: set[str] = set()
                # the Report Viewer's checks across every chart need every dashboard opened as them
                every_one = any(wanted(n) for n in VIEWER_WIDE)
                for who, s in (("super-admin", admin), ("report-viewer", viewer)):
                    if s is None:
                        continue
                    for d in ours:
                        if not (who == "report-viewer" and every_one) and not wanted(f"{d.get('dashboard_title') or d.get('slug')} as {who}"):
                            continue
                        if restart_due(opened, every, browser_memory.used_mb(), limit):    # every 5, or above 1.5 GB (D1309)
                            browser = restart_chromium(pw, browser, sessions, launch, log)
                        opened += 1
                        title = d.get("dashboard_title") or d.get("slug")
                        log(f"reports: opening {title} as {who}")   # the step names it, should it stall (D1314)
                        # watched as it opens: Chromium closed at once when it grows too big or takes too long, and
                        # the dashboard opened once more in a new Chromium; it fails only if it stops again (D1345)
                        fired: list[str] = []
                        got = None
                        for attempt in (1, 2):
                            try:
                                ms, answers = open_dashboard(s, d, log, fired=fired)
                                got = (ms, answers)
                                break
                            except Exception as exc:  # noqa: BLE001 - only a browser that went away; anything else goes on up
                                if not browser_gone(str(exc)):
                                    raise
                                said = str(exc).splitlines()[0][:200]
                                browser = restart_chromium(pw, browser, sessions, launch, log)
                                if attempt == 1:
                                    log(f"reports: opening {title} as {who} once more, in a new Chromium")
                                    continue
                                # stopped twice (the stall watch, D942, or the guard): this one fails, named (D1314)
                                rec(f"{title} as {who}", "failed",
                                    f"the browser stopped answering while this dashboard opened, twice, and was closed: {said}"
                                    + (f" ({'; '.join(fired)})" if fired else ""))
                        if got is None:
                            continue
                        ms, answers = got
                        errors, rows = read_answers(s, answers)
                        if busy_drawn(errors):    # a chart drew the front door's busy answer: asked again (D1381)
                            log(f"reports: a chart of {title} drew a busy answer (HTTP 503 or the like): it opens again")
                            try:
                                s.page.wait_for_timeout(MAINT_EVERY_MS)
                                ms, answers = open_dashboard(s, d, log, fired=fired)
                                errors, rows = read_answers(s, answers)
                            except Exception as exc:  # noqa: BLE001 - the first try's answers are kept
                                if not browser_gone(str(exc)):
                                    raise
                        if who == "report-viewer":
                            seen_models |= models_in(rows)
                            found |= names_in(rows)
                        s.answers = []                # the charts' answers given back: each was read above
                        outcome, detail = verdict(ms, errors, len(answers))
                        lost = unread(answers)
                        if lost and not errors:
                            detail += f"; {lost} answer(s) not kept by the browser to read (HTTP 200: answered)"
                        if fired:                 # opened at the second try, after the guard closed Chromium (D1345)
                            detail = (detail + "; " if detail else "") + f"opened at the second try ({fired[0]} at the first)"
                        waited = getattr(s, "waited_ms", 0)
                        if waited:
                            detail = (detail + "; " if detail else "") + \
                                f"waited {waited // 1000} s for the maintenance page (a backup) to go first"
                        rec(f"{d.get('dashboard_title') or d.get('slug')} as {who}", outcome, detail, ms,
                            screenshot=s.shot() if outcome != "passed" else None)
                if viewer is not None and ours:
                    other = sorted(seen_models - allowed) if allowed else []
                    rec("only their own models: the Report Viewer", "failed" if other else "passed",
                        f"shows models they do not have: {', '.join(other[:10])}" if other
                        else f"{len(seen_models)} model(s) shown, all theirs")
                    name = ids.get("model_name", "")
                    rec("the run's own model is in the reports", "passed" if name in seen_models else "failed",
                        f"{name} shown" if name in seen_models else f"{name} in no chart (shown: {', '.join(sorted(seen_models)[:10])})")
                    rec("committed content shows", "passed" if committed in found else "failed",
                        f"{committed} shown" if committed in found else f"{committed} in no chart")
                    rec("uncommitted content never shows", "failed" if uncommitted in found else "passed",
                        f"{uncommitted} shown" if uncommitted in found else "not in any chart")
                if viewer is not None:
                    _from_screens(base, tokens, model, viewer, want, rec, send)
                for s in sessions.values():           # the other people's browsers first: their dashboard pages can
                    if s is not admin:                # hold the browser up (run 7 waited 15 minutes, D1027)
                        s.close()
                _remove_superset_users(admin, [secret[w][0] for w in PEOPLE if w != "super-admin"], log)
                for s in sessions.values():
                    s.close()
                browser.close()
        except Exception as exc:  # noqa: BLE001 - the rest of the run goes on
            rec("every report opens", "failed", str(exc).splitlines()[0][:300], 0)
        finally:
            _remove(kc, made, log)
        files(base, tokens, ids, rec)
        import_log(base, tokens.get("super-admin", ""), rec, send)
        rec("a report deleted in Reports comes back at the next start", "skipped",
            "needs Reports restarted, which a run never does; checked by hand after a restart (fixed 13 Nov 2026)")

    _checks()
    return counts                     # the counts the checks filled in


# Chromium itself started again every RESTART_EVERY dashboards opened (owner, 27 Dec 2026, 06:41: "I had assumed you are
# restarting chromium, if you are not please do it every 10 reports"; D1291): the full test of 27 Dec held the runner at
# 5.5 GB for 45 minutes of dashboards with only a page or a context made afresh. Every person stays signed in (their
# cookies carried over). EAX_TEST_REPORTS_RESTART_EVERY changes it (0: never).
# Every 5 and by memory (owner, 27 Dec 2026, 19:22: "reports take a lot of memory ensure that browser is restarted";
# D1309): the full test of 27 Dec held the runner at up to 2.8 GB with Chromium started again every 10 dashboards
# (2,414 MB before one restart, 823 MB after). Now every RESTART_EVERY dashboards, and before any dashboard once the
# runner holds more than RESTART_MB (EAX_TEST_REPORTS_RESTART_MB; 0: never by memory).
RESTART_EVERY = 5
RESTART_MB = 1500


# a page's JavaScript held to this much memory (owner, 27 Dec 2026, 21:16: "yes please look into it", the reports suite
# stalled with the runner at 5.46 GB: one dashboard's page grew without end, and the check between dashboards could not
# stop it; D1314): such a page now runs out of its own memory and crashes, which fails that dashboard only and the next
# opens in a new page (Session.open). EAX_TEST_REPORTS_JS_HEAP_MB changes it (0: no limit).
JS_HEAP_MB = 1536


def heap_args() -> list[str]:
    """Chromium's switch holding each page's JavaScript memory (EAX_TEST_REPORTS_JS_HEAP_MB; 0: none)."""
    try:
        mb = max(0, int(os.environ.get("EAX_TEST_REPORTS_JS_HEAP_MB") or JS_HEAP_MB))
    except ValueError:
        mb = JS_HEAP_MB
    return [f"--js-flags=--max-old-space-size={mb}"] if mb else []


# A dashboard watched while it opens (owner, 29 Dec 2026, 07:33: "add report fix now"; D1345): the full test of 28 to
# 29 Dec stalled twice for 15 minutes on one dashboard (DR-02 as the Super Admin, the runner at 3,663 MB; the
# Application architect dashboard), the laptop paging, until the run's stall watch (D942) closed Chromium. Now, while a
# dashboard opens, a thread looks every GUARD_EVERY seconds: above GUARD_MB (EAX_TEST_REPORTS_GUARD_MB; 0: never by
# memory), or open longer than GUARD_S (EAX_TEST_REPORTS_GUARD_S; the time waited for the maintenance page not counted),
# it closes Chromium at once; that dashboard then opens once more in a new Chromium, and fails only if it stops again.
GUARD_MB, GUARD_S, GUARD_EVERY = 3000, 600, 5
# Reports' own answers lost to a busy laptop (the same run, the Data steward dashboard: its charts answered "HTTP 503"
# with the maintenance page and a chart's code did not load, "ChunkLoadError"): the dashboard opens again after
# MAINT_EVERY_MS, at most BUSY_TRIES times more, and fails only if Reports still answers so
BUSY_TRIES = 3
BUSY = (502, 503, 504)


def _env_int(name: str, default: int) -> int:
    try:
        return max(0, int(os.environ.get(name) or default))
    except ValueError:
        return default


class DashboardGuard:
    """Watches one dashboard as it opens, in a thread of its own; closes Chromium when the runner holds more than its
    memory limit or the dashboard takes longer than its time. why: what it did ("" when nothing)."""

    def __init__(self, session, log: Callable[[str], None], mb: int | None = None, seconds: int | None = None,
                 used: Callable[[], float | None] = browser_memory.used_mb, close: Callable[[], int] = watchdog.close_browsers,
                 clock: Callable[[], float] = time.time, every: float = GUARD_EVERY):
        self.session, self.log, self.used, self.close, self.clock, self.every = session, log, used, close, clock, every
        self.mb = _env_int("EAX_TEST_REPORTS_GUARD_MB", GUARD_MB) if mb is None else mb
        self.seconds = _env_int("EAX_TEST_REPORTS_GUARD_S", GUARD_S) if seconds is None else seconds
        self.why = ""
        self._stop = None

    def look(self, t0: float) -> str:
        """One look: why Chromium must be closed now, or ""."""
        waited = getattr(self.session, "waited_ms", 0) / 1000
        took = self.clock() - t0 - waited
        if self.seconds and took > self.seconds:
            return f"open for {int(took)} s, past the {self.seconds} s allowed"
        used = self.used() if self.mb else None
        if used is not None and used > self.mb:
            return f"the runner held {round(used)} MB, past the {self.mb} MB allowed"
        return ""

    def __enter__(self):
        import threading
        self._stop = threading.Event()
        t0 = self.clock()

        def loop() -> None:
            while not self._stop.wait(self.every):
                why = self.look(t0)
                if why:
                    self.why = why
                    with contextlib.suppress(Exception):  # noqa: BLE001 - the guard never breaks the run
                        self.log(f"reports: Chromium closed while a dashboard opened: {why}")
                    with contextlib.suppress(Exception):  # noqa: BLE001
                        self.close()
                    return
        threading.Thread(target=loop, daemon=True, name="reports-dashboard-guard").start()
        return self

    def __exit__(self, *exc) -> bool:
        if self._stop is not None:
            self._stop.set()
        return False


def read_answers(s, answers: list[tuple[int, str]]) -> tuple[list[str], list]:
    """A dashboard's charts read: what went wrong (the answers, then what the browser could not draw though Superset
    answered, D1308) and the rows they gave."""
    errors, rows = [], []
    for status, body in answers:
        ok, why, got = chart_answer(status, body)
        if not ok:
            errors.append(why)
        rows += got
    errors += s.drawn() if hasattr(s, "drawn") else []
    return errors, rows


BUSY_SAID = re.compile(r"\b50[234]\b.*(service (temporarily )?unavailable|bad gateway|gateway time-?out)", re.IGNORECASE)


def busy_drawn(errors: list[str]) -> bool:
    """Whether everything that went wrong was a chart drawing the front door's busy answer (502, 503, 504; the server's
    full test, 1 Jan 2027, SR-07: "SupersetApiError: 503 Service Temporarily Unavailable"), as busy() for the answers
    (pure)."""
    return bool(errors) and all(BUSY_SAID.search(e or "") for e in errors)


def busy(answers: list[tuple[int, str]]) -> bool:
    """Whether Reports answered as a busy installation does, not as a report that is wrong: a chart's answer was the front
    door's 502, 503 (the maintenance page) or 504."""
    return any(status in BUSY for status, _ in answers)


def open_dashboard(s, d: dict, log: Callable[[str], None], guard=DashboardGuard, wait=None,
                   fired: list[str] | None = None) -> tuple[int, list]:
    """Opens one dashboard in the session, watched by the guard: asked once more after Superset's own passing error or
    answers the browser did not keep (D1289, D1310), and up to BUSY_TRIES times more while Reports answers busy (D1345).
    The time and the answers; a browser closed under it raises. Why the guard closed Chromium, when it did, goes in fired."""
    g = guard(s, log)
    if fired and getattr(g, "mb", 0):        # the second try, in a new Chromium (D1381)
        used = g.used()
        if used is not None and used > g.mb:
            # the runner itself is still above the limit with Chromium new: closing it again would not bring it down, and
            # closed the page as its charts were drawn (the server's full test, 1 Jan 2027); only the time is watched
            g.mb = 0
            log(f"reports: the runner holds {round(used)} MB with Chromium new: this try is watched for its time only")
    try:
        with g:
            return _open_watched(s, d, log, wait)
    finally:
        if g.why and fired is not None:
            fired.append(g.why)


def _open_watched(s, d: dict, log: Callable[[str], None], wait) -> tuple[int, list]:
    """open_dashboard's own tries, inside its guard."""
    ms, answers = s.open(d)
    if any(_superset_hiccup(st, body) for st, body in answers) or unread(answers):
        ms, answers = s.open(d)
    tries = 0
    while busy(answers) and tries < BUSY_TRIES:
        tries += 1
        log(f"reports: Reports answered busy (HTTP 503 or the like): {d.get('dashboard_title') or d.get('slug')} opens again")
        (wait or s.page.wait_for_timeout)(MAINT_EVERY_MS)
        ms, answers = s.open(d)
    return ms, answers


def frozen(seconds: int, said: str) -> str:
    """A dashboard whose page stopped answering while its charts were drawn, said as a failure (D1367)."""
    first = (said or "").splitlines()[0][:160] if said else ""
    return (f"the page stopped answering while its charts were drawn ({seconds} s"
            + (f", then closed: {first})" if first else ")"))


def browser_gone(said: str) -> bool:
    """Whether a call failed because the browser, its context or the page was closed under it (the stall watch closes
    the run's browsers, D942) or crashed."""
    s = (said or "").lower()
    return ("has been closed" in s or "target closed" in s or "browser closed" in s or "connection closed" in s
            or "crash" in s)


def restart_every() -> int:
    """How many dashboards are opened before Chromium is started again (EAX_TEST_REPORTS_RESTART_EVERY; 0: never)."""
    try:
        return max(0, int(os.environ.get("EAX_TEST_REPORTS_RESTART_EVERY") or RESTART_EVERY))
    except ValueError:
        return RESTART_EVERY


def restart_mb() -> int:
    """The runner's memory above which Chromium is started again before the next dashboard (EAX_TEST_REPORTS_RESTART_MB;
    0: never by memory)."""
    try:
        return max(0, int(os.environ.get("EAX_TEST_REPORTS_RESTART_MB") or RESTART_MB))
    except ValueError:
        return RESTART_MB


def restart_due(opened: int, every: int, used_mb: float | None, limit_mb: int) -> bool:
    """Whether Chromium is started again before the next dashboard: never before the first; after every `every`
    dashboards; or when the runner holds more than the limit (its memory not known: by count only)."""
    if not opened:
        return False
    if every and opened % every == 0:
        return True
    return bool(limit_mb) and used_mb is not None and used_mb > limit_mb


def restart_chromium(pw, browser, sessions: dict, launch, log: Callable[[str], None]):
    """Every person's sign-in kept, their sessions and Chromium closed, Chromium started again and each person's session
    made in it, signed in; the new browser. The runner's memory before and after goes in the log."""
    before = browser_memory.used_mb()
    states = {who: s.keep() for who, s in sessions.items()}
    for s in sessions.values():
        s.close()
    with contextlib.suppress(Exception):  # noqa: BLE001 - already gone: a new one is started all the same
        browser.close()
    browser = launch(pw)
    for who, s in sessions.items():
        s.rebind(browser, states.get(who))
    after = browser_memory.used_mb()
    shown = [f"{round(x)} MB" if x is not None else "not known" for x in (before, after)]
    log(f"reports: Chromium started again (the runner: {shown[0]} before, {shown[1]} after)")
    return browser


def _superset_hiccup(status: int, body: str) -> bool:
    """Superset's own passing error, not the report's (the full test of 27 Dec 2026, GR-04: "HTTP 500 ... threads can only
    be started once"): a chart asked again then answers."""
    return status >= 500 and "threads can only be started once" in (body or "")


def _from_screens(base: str, tokens: dict[str, str], model: str, viewer: Session, want: set[str], rec, send) -> None:
    """A model's Reports tab links every report to Reports; one link opened lands on that report, single sign-on."""
    status, text_ = send(base, "get", f"/api/v1/models/{model}/reports", tokens.get("report-viewer", ""), None)
    try:
        data = json.loads(text_) if status == 200 else {}
    except ValueError:
        data = {}
    links = [r.get("url", "") for r in data.get("reports") or []]
    slugs = {u.split("/superset/dashboard/", 1)[1].strip("/") for u in links if "/superset/dashboard/" in u}
    bad = sorted(slugs - want) + ([] if links and all(u.startswith(reports_url()) for u in links) else ["a link not to Reports"])
    rec("from the screens: a model's Reports tab links every report", "failed" if bad or not links else "passed",
        f"{len(links)} links" if links and not bad else f"HTTP {status}; wrong: {', '.join(bad[:5]) or 'none listed'}")
    if not links:
        return
    t0 = time.time()
    first = links[0]
    ms, answers = viewer.open({"url": first[len(reports_url()):]})
    landed = viewer.page.url
    errors = [why for ok, why, _ in (chart_answer(s, b) for s, b in answers) if not ok]
    ok = "/superset/dashboard/" in landed and "/login" not in landed and not errors and answers
    rec("from the screens: a report's link opens it, signed in as the same person", "passed" if ok else "failed",
        f"{len(answers)} charts, no second sign-in" if ok else f"landed on {landed[:120]}; {'; '.join(errors[:3])}",
        int((time.time() - t0) * 1000), screenshot=None if ok else viewer.shot())


def fetch(base: str, path: str, token: str, timeout: int = 120) -> tuple[int, bytes]:
    """A call to the API as a test user, its status and body."""
    from ..service_split import route
    req = urllib.request.Request(route(base, path) + path, headers={"Authorization": f"Bearer {token}"})
    try:
        with httpopen.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()[:500]
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return 599, str(exc).encode()


def opens_as(data: bytes, kind: str, name: str = "") -> tuple[bool, str]:
    """Whether the bytes are a file of this kind that opens: a PDF (header and end), a workbook (a zip with its sheets,
    the model's name in it)."""
    if kind == "pdf":
        ok = data.startswith(b"%PDF") and b"%%EOF" in data[-2048:]
        return ok, f"a PDF of {len(data):,} bytes" if ok else "not a PDF"
    import io
    import zipfile
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names = z.namelist()
            if "xl/workbook.xml" not in names:
                return False, "a zip, but not a workbook"
            text_ = " ".join(z.read(n).decode("utf-8", "replace") for n in names if n.startswith("xl/") and n.endswith(".xml"))
    except zipfile.BadZipFile:
        return False, "not a workbook"
    sheets = len([n for n in names if n.startswith("xl/worksheets/sheet")])
    if name and name not in text_:
        return False, f"a workbook of {sheets} sheets without the model's name"
    return True, f"a workbook of {sheets} sheets with the model's name"


def files(base: str, tokens: dict[str, str], ids: dict[str, str], rec) -> None:
    """The files a model's reports make, as the Report Viewer (the person who reads them)."""
    m, name, token = ids.get("model", ""), ids.get("model_name", ""), tokens.get("report-viewer", "")
    if not m or not token:
        rec("the files reports make", "skipped", "no test model or Report Viewer in this run")
        return
    for what, path, kind in (("the quality report as PDF", f"/api/v1/models/{m}/quality/pdf", "pdf"),
                             ("the quality report as Excel", f"/api/v1/models/{m}/quality/xlsx", "xlsx"),
                             ("the model's tree as Excel", f"/api/v1/models/{m}/tree/xlsx?scope=entities", "xlsx")):
        t0 = time.time()
        status, data = fetch(base, path, token)
        ok, why = opens_as(data, kind, name) if status == 200 else (False, f"HTTP {status}: {data[:200]!r}")
        rec(f"files: {what}", "passed" if ok else "failed", why, int((time.time() - t0) * 1000))


def import_log(base: str, token: str, rec, send) -> None:
    """What the report import at Reports' start said (eax_import_reports.py): imported, unchanged and failed."""
    # the import lines from Reports' whole log, not its last 5,000 lines: after hours of tests the line at its start was
    # no longer in them (the full test of 24 Nov 2026, D912)
    status, text_ = send(base, "get", "/api/v1/admin/containers/reports/logs?tail=20&match=report%20dashboards%20imported%3A",
                         token, None)
    try:
        lines = json.loads(text_).get("lines") or [] if status == 200 else []
    except ValueError:
        lines = []
    said = [ln for ln in lines if "report dashboards imported:" in ln]
    if not said:
        # Docker keeps 500 KB of a container's log (EAX_DOCKER_LOG_KB x 5 files): hours into a run, Reports' start has
        # gone from it (run 17: up seven hours, its oldest line 07:44, the import at 06:08). Not a fault of Reports; the
        # dashboards the import brings are opened one by one below ("every report opens"), so nothing goes unchecked (D936)
        rec("the import at start-up says what it did", "skipped" if status == 200 else "warning",
            "the line Reports' import wrote at its start is no longer in its log (Docker keeps its last 500 KB); the "
            "dashboards it imported are opened below" if status == 200 else f"HTTP {status}: Reports' log could not be read")
        return
    last = said[-1].split("report dashboards imported:", 1)[1].strip()
    none_failed = failed_count(last) == "0"
    rec("the import at start-up says what it did", "passed" if none_failed else "failed", last[:200])


def loop_flows(committed: str) -> tuple[list[str], list[tuple[int, int, str]]]:
    """Two applications with a flow each way and one to itself (D1308): real interfaces go both ways, and a chart that can
    only draw one-way flows (a Sankey) fails on them. The names begin as the committed element's, so the Report Viewer's
    checks find them as the run's own. (applications, flows as (source index, target index, what flows))."""
    a, b = f"{committed} loop A", f"{committed} loop B"
    return [a, b], [(0, 1, "orders"), (1, 0, "confirmations"), (0, 0, "retries")]


def _json(body) -> dict:
    try:
        got = json.loads(body)
    except (TypeError, ValueError):
        return {}
    return got if isinstance(got, dict) else {}


def _content(base: str, tokens: dict[str, str], model: str, committed: str, uncommitted: str, send, log) -> None:
    """An element committed by the Super Admin, and one the Model Admin leaves uncommitted; two applications with flows
    both ways and to itself, committed (D1308)."""
    admin, owner = tokens.get("super-admin", ""), tokens.get("model-admin", "")
    path = f"/api/v1/models/{model}/content/entities"
    try:
        _st, made = send(base, "post", path, admin, json.dumps({"entity_type": "ApplicationComponent", "name": committed}).encode())
        got = _json(made)
        changes = [got["change"]] if got.get("change") else []
        apps, flows = loop_flows(committed)
        ids = []
        for name in apps:
            _st, made = send(base, "post", path, admin, json.dumps({"entity_type": "ApplicationComponent", "name": name}).encode())
            got = _json(made)
            ids.append(str(got.get("id") or got.get("guid") or ""))
            changes += [got["change"]] if got.get("change") else []
        if all(ids):
            for src, tgt, what in flows:
                _st, made = send(base, "post", f"/api/v1/models/{model}/content/relationships", admin, json.dumps(
                    {"relationship_type": "Flow", "source": ids[src], "target": ids[tgt], "name": what}).encode())
                got = _json(made)
                changes += [got["change"]] if got.get("change") else []
        # these changes alone: the run's account has others pending (the browser journeys'), and one that clashes held
        # the whole commit back, so the element was never committed (D1223, the full test of 17 Dec 2026)
        send(base, "post", f"/api/v1/models/{model}/changes/commit", admin,
             json.dumps({"message": "self-test reports: committed content", **({"changes": changes} if changes else {})}).encode())
        if owner:
            send(base, "post", path, owner, json.dumps({"entity_type": "ApplicationComponent", "name": uncommitted}).encode())
    except Exception as exc:  # noqa: BLE001 - the checks then say what is missing
        log(f"reports: the run's content was not made ({exc})")


def _readable(base: str, token: str, send) -> set[str]:
    """The names of the models a person may read, as EA Explorer says (the same name signs in to Reports)."""
    if not token:
        return set()
    status, text_ = send(base, "get", "/api/v1/models", token, None)
    try:
        data = json.loads(text_)
    except ValueError:
        return set()
    items = data if isinstance(data, list) else data.get("items") or data.get("models") or []
    return {str(m.get("name")) for m in items if isinstance(m, dict) and m.get("name")} if status == 200 else set()


def _remove(kc: Keycloak, made: dict[str, str], log) -> None:
    for who, uid in made.items():
        try:
            if not kc.remove(uid):
                log(f"reports: the Keycloak test user {who} was not deleted")
        except Exception as exc:  # noqa: BLE001
            log(f"reports: the Keycloak test user {who} was not deleted ({exc})")


def _remove_superset_users(admin: Session | None, names: list[str], log) -> None:
    """The Superset users the sign-ins made (Superset keeps a user after their first sign-in), but the Super Admin's own,
    who is signed in; deleted through Superset's security API (FAB_ADD_SECURITY_API)."""
    if admin is None:
        return
    try:
        # a new, quiet page on Reports' own address: the last dashboard's page may be too busy to run a script at all,
        # and Playwright waits for ever for one (run 7: 15 minutes, then the watchdog; D1027)
        admin._fresh_page()
        admin.page.goto(f"{admin.base}/api/v1/security/csrf_token/", wait_until="domcontentloaded", timeout=NAV_MS)
        s, d = admin.api("/api/v1/security/csrf_token/")
        token = (d or {}).get("result", "")
        for name in names:
            q = urllib.parse.quote(json.dumps({"filters": [{"col": "username", "opr": "eq", "value": name}]}))
            s, d = admin.api(f"/api/v1/security/users/?q={q}")
            for u in (d or {}).get("result") or []:
                admin.call("DELETE", f"/api/v1/security/users/{u.get('id')}", {"X-CSRFToken": token, "Referer": admin.base})
    except Exception as exc:  # noqa: BLE001 - a user left in Superset has no role once Keycloak no longer has them
        log(f"reports: the Superset test users were not deleted ({exc})")
