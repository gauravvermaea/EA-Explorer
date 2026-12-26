"""The tutorials done on the screens (D1138; owner, 9 Dec 2026: "it should have used screens for its work, please fix
this. The tutorials should work via screens"). Every run of the tutorials suite does its loads here, in a browser, as a
learner does them, signed in as the run's Super Admin (the account that made the chain's model). Never through the API:
when the browser cannot start, every load fails and says why.

Filming is only the video (D1133; owner, 8 Dec 2026, 22:03: "I need a tab to run these tests with or wothout folming";
"Fllming is not on by default command line or UI"): `eax test tutorials --film`, or the Self-test page's Tutorials tab
with "Film it" ticked. Filmed, each chain is recorded, one video a chain, tutorials/<chain>.webm in the run's folder,
shown and downloaded on the Tutorials tab, with a pause after each step so it can be followed; not filmed, the same
steps on the same screens, at full speed, with no video.

Each action is noted with the screen it was on and the controls the screen showed (acted), as the journeys note theirs
(ui_flows.run_one): in a full test the browser suite counts them in the screens' coverage (ui_journeys.run_all, extra).

  upload     the model's Data > Download and upload screen (#/metamodel/<m>/import): the file chosen, "Upload and preview"
  map        X-03: the Map the columns form: the entity type, each column as the lesson says, "Use this mapping and preview"
  add        the load's page: "Add N changes to my uncommitted changes"
  commit     the model's Changes tab: a commit message, "Commit all"
  forget     a lesson about mistakes: the preview looked at, then "Forget it"

What the screens did is checked through the API, as when not filmed (tutorials_check.run): the load's state, its
preview, nothing left uncommitted. The words clicked are the screens' own (Sheets.jsx, Changes.jsx); a test checks they
are still there."""

from __future__ import annotations

import contextlib
import os
import re
import time
from pathlib import Path

from .api_writes import call
from .tutorials_check import CMDB_MAPPING

FOLDER = "tutorials"
ROLE = "super-admin"
# the words on the screens this follows (a unit test checks each is still in the screen's code)
UPLOAD_BUTTON = "Upload and preview"           # Sheets.jsx, Upload
MAP_BUTTON = "Use this mapping and preview"    # Sheets.jsx, Mapping
ADD_BUTTON = re.compile(r"^Add \d+ changes? to my uncommitted changes$")   # Sheets.jsx, the load's page
FORGET_BUTTON = "Forget it"                    # Sheets.jsx, the load's page
COMMIT_MESSAGE = "Commit message (optional)"   # Changes.jsx, the placeholder
COMMIT_BUTTON = "Commit all"                   # Changes.jsx
SCREEN_WORDS = {"Sheets.jsx": [UPLOAD_BUTTON, MAP_BUTTON, "to my uncommitted changes", FORGET_BUTTON, "Map the columns"],
                "Changes.jsx": [COMMIT_MESSAGE, COMMIT_BUTTON]}
PAUSE = 1.2                                    # seconds after each step when filmed, so the video can be followed


class ScreenDoer:
    """The loads done on the screens. Opens one browser for the run and one page a chain, recorded only when filmed."""

    def __init__(self, base: str, token: str, ticket: str, folder: Path, log=print, film: bool = False):
        from playwright.sync_api import (
            sync_playwright,  # the test runner image has it; ImportError: the loads cannot be done
        )

        from .ui_journeys import base_url
        self.api, self.token, self.ticket, self.log = base, token, ticket, log
        self.filmed = bool(film)
        self.pause = PAUSE if self.filmed else 0.0
        self.acted: list[tuple[str, list[dict], dict]] = []   # (screen, its controls, the step): for the screens' coverage
        self.out = Path(folder) / FOLDER
        self.out.mkdir(parents=True, exist_ok=True)
        self.web = base_url()
        host = self.web.split("//", 1)[1].split("/")[0].split(":")[0]
        proxy = os.environ.get("EAX_TEST_PROXY_HOST", "proxy")
        self.pw = sync_playwright().start()
        self._args = [f"--host-resolver-rules=MAP {host} {proxy}, MAP *.{host} {proxy}", "--disable-dev-shm-usage"]
        self.browser = self.pw.chromium.launch(args=self._args)
        self.ctx = self.page = None
        self.chains = self.restarts = 0

    # ------------------------------------------------------------ a chain: one recorded page
    def start_chain(self, chain: str, mid: str) -> None:
        """A new page for a chain (recorded when filmed), opened on its model's Download and upload screen."""
        video = ({"record_video_dir": str(self.out), "record_video_size": {"width": 1400, "height": 900}}
                 if self.filmed else {})
        from .ui_journeys import browser_every
        every = browser_every()
        from . import browser_memory
        if self.chains and self.ctx is None and ((every and self.chains % every == 0) or browser_memory.high()):
            # Chromium afresh every BROWSER_EVERY chains (D1231), and when the runner holds too much (D1278, D1288)
            with contextlib.suppress(Exception):  # noqa: BLE001 - already gone
                self.browser.close()
            self.browser = self.pw.chromium.launch(args=self._args)
            self.restarts += 1
        self.chains += 1
        self.ctx = self.browser.new_context(ignore_https_errors=True, viewport={"width": 1400, "height": 900}, **video)
        self.page = self.ctx.new_page()
        self.page.on("dialog", lambda d: d.accept())   # "Forget it" asks to be sure
        self.mid = mid
        self.open(f"#/metamodel/{mid}/import")

    def end_chain(self, chain: str) -> str:
        """The chain's page closed and, filmed, its video kept as tutorials/<chain>.webm; its path, or nothing."""
        if not self.page:
            return ""
        time.sleep(self.pause)
        path = None
        try:
            path = self.page.video.path() if self.page.video else None
        except Exception:  # noqa: BLE001 - no video
            path = None
        self.ctx.close()                               # the video is written when its page closes
        self.ctx = self.page = None
        if not path or not Path(path).exists():
            return ""
        dest = self.out / f"{chain}.webm"
        Path(path).replace(dest)
        return f"{FOLDER}/{chain}.webm"

    def close(self) -> None:
        """The browser and Playwright closed at the end of the run, whatever is still open."""
        for done in (lambda: self.ctx and self.ctx.close(), self.browser.close, self.pw.stop):
            with contextlib.suppress(Exception):  # noqa: BLE001 - already closed
                done()

    # ------------------------------------------------------------ the screens' coverage
    def _seen(self) -> tuple[str, list[dict]]:
        """The screen the page shows now and the controls on it, before an action (as ui_flows.run_one reads them)."""
        from .screen_coverage import CONTROLS_JS
        try:
            here = str(self.page.evaluate("() => location.hash || '#/'"))
            got = self.page.evaluate(CONTROLS_JS)
        except Exception:  # noqa: BLE001 - nothing counted; the load's own result is unchanged
            return "", []
        return here, (got if isinstance(got, list) else [])

    def _note(self, seen: tuple[str, list[dict]], step: dict) -> None:
        """An action done: noted with its screen, for the screens' coverage (a journey step's own shape)."""
        if seen[0]:
            self.acted.append((seen[0], seen[1], step))

    # ------------------------------------------------------------ when a step fails
    def _why(self, step: str, exc: BaseException, name: str = "") -> str:
        """Why a step failed on the screen, with what the screen said and a picture of it (D1153; the full test of 11 Dec
        2026: A-08's "on the screen: Locator.wait_for: Timeout 60000ms exceeded" said neither the step nor the screen)."""
        said = shot = ""
        try:
            said = " ".join((self.page.locator("p.status").first.inner_text(timeout=2000) or "").split())[:200]
        except Exception:  # noqa: BLE001 - no status line on this screen
            said = ""
        try:
            pic = self.out / f"failed-{re.sub(r'[^A-Za-z0-9._-]+', '-', name or step)}.png"
            self.page.screenshot(path=str(pic), full_page=True)
            shot = f"{FOLDER}/{pic.name}"
        except Exception:  # noqa: BLE001 - no picture
            shot = ""
        where = ""
        try:
            where = self.page.url.split("#", 1)[1] if "#" in self.page.url else ""
        except Exception:  # noqa: BLE001
            where = ""
        return (f"{step} on the screen: {str(exc).splitlines()[0][:200]}" + (f"; at #{where}" if where else "")
                + (f"; the screen said: {said}" if said else "") + (f"; picture: {shot}" if shot else ""))

    # ------------------------------------------------------------ the steps
    def open(self, route: str) -> None:
        """A screen of EA Explorer opened as the run's Super Admin (then a pause, when filmed)."""
        self.page.goto(f"{self.web}/?eaxselftest={self.ticket}&eaxrole={ROLE}{route}", wait_until="domcontentloaded",
                       timeout=60000)
        self.page.wait_for_load_state("networkidle", timeout=60000)
        time.sleep(self.pause)

    def _click(self, name, timeout: int = 60000, words: str = "") -> None:
        b = self.page.get_by_role("button", name=name).first
        b.wait_for(state="visible", timeout=timeout)
        b.scroll_into_view_if_needed()
        time.sleep(self.pause / 2)
        seen = self._seen()
        label = words or (name if isinstance(name, str) else "")
        if not label:
            try:
                label = (b.inner_text() or "").strip()
            except Exception:  # noqa: BLE001
                label = ""
        b.click()
        self._note(seen, {"click": label})
        time.sleep(self.pause)

    def upload(self, mid: str, file: str, content: bytes) -> tuple[str, str]:
        """The lesson's file chosen and uploaded on the screen; the new load's id, or why not."""
        try:
            # always opened, and once more when something moved the page on (D1161: the full test of 11 Dec 2026, A-08
            # "uploading on the screen: Locator.wait_for: Timeout 60000ms" at #/metamodel/<model>/import/loads: the lesson
            # before clicked Forget it, and the page went on to Loads after this one had opened Download and upload)
            box = self.page.locator("input[type=file]").first
            for left in (1, 0):
                self.open(f"#/metamodel/{mid}/import")
                try:
                    box.wait_for(state="attached", timeout=60000 if not left else 30000)
                    break
                except Exception:  # noqa: BLE001 - not on the upload tab: open it again, then fail with why
                    if not left:
                        raise
            seen = self._seen()
            box.set_input_files(files=[{"name": file, "buffer": content,
                                        "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}])
            self._note(seen, {"upload": "input[type=file]", "name": file})
            time.sleep(self.pause)
            self._click(re.compile(re.escape(UPLOAD_BUTTON)), words=UPLOAD_BUTTON)
            self.page.wait_for_url(re.compile(r"/import/load/[^/?#]+"), timeout=120000)
            load = self.page.url.rsplit("/import/load/", 1)[1].split("?")[0].split("#")[0].split("/")[0]
            return load, ""
        except Exception as exc:  # noqa: BLE001 - the screen did not do it: a failed check, with why
            return "", self._why("uploading", exc, file)

    def map(self, load: str) -> str:
        """The Map the columns form filled in as tutorial X-03 says, then the preview asked for."""
        try:
            self.page.get_by_text("Map the columns").first.wait_for(timeout=120000)
            for sheet, m in CMDB_MAPPING.items():
                box = self.page.locator("fieldset", has_text=sheet).first
                seen = self._seen()
                box.locator("select").first.select_option(m["entity_type"])
                self._note(seen, {"select": _words(box.locator("select").first), "option": m["entity_type"]})
                time.sleep(self.pause)
                for header, code in m["columns"].items():
                    row = box.locator("tr", has=self.page.locator("td", has_text=re.compile(f"^{re.escape(header)}$"))).first
                    seen = self._seen()
                    row.locator("select").first.select_option(code)
                    self._note(seen, {"select": _words(row.locator("select").first) or header, "option": code})
                    time.sleep(self.pause / 3)
            self._click(MAP_BUTTON)
        except Exception as exc:  # noqa: BLE001
            return self._why("mapping its columns", exc, load)
        # the click only sends the mapping: wait until the load has taken it (D1153; the full test of 11 Dec 2026: the
        # load was read at once, still "mapping", and X-03 failed though the screen had done its part)
        end = time.time() + 180
        while time.time() < end:
            st, got = call(self.api, "GET", f"/api/v1/loads/{load}", self.token)
            if st == 200 and isinstance(got, dict) and got.get("status") != "mapping":
                time.sleep(self.pause)
                return ""
            time.sleep(2)
        bad = ""
        try:
            bad = " ".join((self.page.locator("p.status.bad").first.inner_text(timeout=2000) or "").split())[:300]
        except Exception:  # noqa: BLE001 - no error shown
            bad = ""
        return "the mapping was not taken within 3 minutes" + (f": the screen said: {bad}" if bad else "")

    def forget(self, load: str) -> str:
        """A lesson about mistakes: its preview shown on the screen, then Forget it clicked; why not, or nothing. Not
        forgotten on the screen: a failed check, and the load removed through the API only so nothing is left behind."""
        try:
            self.page.reload(wait_until="domcontentloaded")
            self.page.wait_for_load_state("networkidle", timeout=60000)
            time.sleep(self.pause * 2)                 # the mistakes in view, for the video
            self._click(FORGET_BUTTON, 30000)
            # the screen goes on to Loads once the load is removed: waited for, so the next lesson's page is not moved on
            # under it (D1161)
            self.page.wait_for_url(re.compile(r"/import/loads(?:$|[?#])"), timeout=60000)
            self.page.wait_for_load_state("networkidle", timeout=60000)
            return ""
        except Exception as exc:  # noqa: BLE001
            call(self.api, "DELETE", f"/api/v1/loads/{load}", self.token)
            return f"forgetting it on the screen: {str(exc).splitlines()[0][:300]}"

    def add(self, load: str) -> str:
        """The Add button clicked on the load's page, then waits until the load says it is added."""
        why = ""
        for _ in range(2):                             # once more after a reload: the page can show the load before its preview
            try:
                if f"/import/load/{load}" not in self.page.url:
                    self.open(f"#/metamodel/{self.mid}/import/load/{load}")
                else:
                    self.page.reload(wait_until="domcontentloaded")   # the preview, finished
                    self.page.wait_for_load_state("networkidle", timeout=60000)
                self._click(ADD_BUTTON, 90000)
                why = ""
                break
            except Exception as exc:  # noqa: BLE001
                why = self._why("adding the rows", exc, load)
        if why:
            return why
        end = time.time() + 900
        while time.time() < end:                       # added in the background: the load says so when done
            st, got = call(self.api, "GET", f"/api/v1/loads/{load}", self.token)
            if st == 200 and isinstance(got, dict) and got.get("status") == "added":
                time.sleep(self.pause)
                return ""
            time.sleep(3)
        return "the rows were not added within 15 minutes"

    def commit(self, mid: str, message: str) -> str:
        """The Changes tab: a commit message typed and Commit all clicked, then waits until nothing is left."""
        try:
            self.open(f"#/metamodel/{mid}/changes")
            box = self.page.get_by_placeholder(COMMIT_MESSAGE).first
            box.wait_for(state="visible", timeout=60000)
            seen = self._seen()
            box.fill(message)
            self._note(seen, {"fill": COMMIT_MESSAGE, "text": message})
            time.sleep(self.pause)
            self._click(COMMIT_BUTTON)
        except Exception as exc:  # noqa: BLE001
            return self._why("committing", exc, mid)
        end = time.time() + 600
        while time.time() < end:                       # the commit done: nothing of the run's left uncommitted
            st, page = call(self.api, "GET", f"/api/v1/models/{mid}/changes", self.token)
            if st == 200 and isinstance(page, dict) and not page.get("pending_count"):
                time.sleep(self.pause)
                return ""
            time.sleep(3)
        return "the changes were still uncommitted after 10 minutes"


def _words(el) -> str:
    """A drop-down's words as the screens' coverage reads them (its aria-label, its label, its name); "" if none."""
    try:
        return str(el.evaluate("(e) => { const l = e.id && document.querySelector(`label[for=\"${CSS.escape(e.id)}\"]`);"
                               " return (e.getAttribute('aria-label') || (l && l.innerText) ||"
                               " (e.closest('label') && e.closest('label').innerText) || e.name || e.title || '')"
                               ".split(/\\s+/).join(' ').trim().slice(0, 80); }"))
    except Exception:  # noqa: BLE001
        return ""


class NoScreens:
    """The browser did not start: every load fails and says why (D1138: never done through the API instead)."""
    filmed = False

    def __init__(self, why: str):
        self.why = why
        self.acted = []

    def start_chain(self, chain: str, mid: str) -> None:
        """Nothing to open: there is no browser."""

    def end_chain(self, chain: str) -> str:
        """No page, so no video."""
        return ""

    def upload(self, mid: str, file: str, content: bytes) -> tuple[str, str]:
        """Not uploaded: the screens could not be used."""
        return "", f"not done: the tutorials work on the screens and {self.why}"

    def map(self, load: str) -> str:
        """Never reached: nothing is uploaded."""
        return self.why

    def forget(self, load: str) -> str:
        """Never reached: nothing is uploaded."""
        return self.why

    def add(self, load: str) -> str:
        """Never reached: nothing is uploaded."""
        return self.why

    def commit(self, mid: str, message: str) -> str:
        """Never reached: nothing is uploaded."""
        return self.why

    def close(self) -> None:
        """Nothing to close."""


def doer(base: str, token: str, ticket: str, folder: Path, log=print, film: bool = False):
    """The screen doer, or None (and why) when the browser cannot start."""
    try:
        return ScreenDoer(base, token, ticket, folder, log, film=film), ""
    except ImportError:
        return None, "Playwright is not in this image (the test runner image has it)"
    except Exception as exc:  # noqa: BLE001
        return None, f"the browser did not start: {str(exc).splitlines()[0][:300]}"
