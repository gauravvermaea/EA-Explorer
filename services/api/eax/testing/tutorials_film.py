"""The tutorials filmed (D1133; owner, 8 Dec 2026, 22:03: "I need a tab to run these tests with or wothout folming";
"Fllming is not on by default command line or UI"). Only when asked: `eax test tutorials --film`, or the Self-test
page's Tutorials tab with "Film it" ticked. Never in an ordinary full test.

Filmed, each chain of the tutorials' loads is done on the screens in a browser, as a learner does them, signed in as the
run's Super Admin (the account that made the chain's model), and recorded: one video a chain, tutorials/<chain>.webm in
the run's folder, shown and downloaded on the Tutorials tab.

  upload     the model's Data > Download and upload screen (#/metamodel/<m>/import): the file chosen, "Upload and preview"
  map        X-03: the Map the columns form: the entity type, each column as the lesson says, "Use this mapping and preview"
  add        the load's page: "Add N changes to my uncommitted changes"
  commit     the model's Changes tab: a commit message, "Commit all"
  forget     a lesson about mistakes: the preview looked at, then "Forget it"

What the screens did is checked through the API, as when not filmed (tutorials_check.run): the load's state, its
preview, nothing left uncommitted. The words clicked are the screens' own (Sheets.jsx, Changes.jsx); a test checks they
are still there."""

from __future__ import annotations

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
PAUSE = 1.2                                    # seconds after each step, so the video can be followed


class ScreenDoer:
    """The loads done on the screens, filmed. Opens one browser for the run and one recorded page a chain."""
    filmed = True

    def __init__(self, base: str, token: str, ticket: str, folder: Path, log=print):
        from playwright.sync_api import (
            sync_playwright,  # the test runner image has it; ImportError: not filmed
        )

        from .ui_journeys import base_url
        self.api, self.token, self.ticket, self.log = base, token, ticket, log
        self.out = Path(folder) / FOLDER
        self.out.mkdir(parents=True, exist_ok=True)
        self.web = base_url()
        host = self.web.split("//", 1)[1].split("/")[0].split(":")[0]
        proxy = os.environ.get("EAX_TEST_PROXY_HOST", "proxy")
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(args=[f"--host-resolver-rules=MAP {host} {proxy}, MAP *.{host} {proxy}",
                                                     "--disable-dev-shm-usage"])
        self.ctx = self.page = None

    # ------------------------------------------------------------ a chain: one recorded page
    def start_chain(self, chain: str, mid: str) -> None:
        self.ctx = self.browser.new_context(ignore_https_errors=True, viewport={"width": 1400, "height": 900},
                                            record_video_dir=str(self.out), record_video_size={"width": 1400, "height": 900})
        self.page = self.ctx.new_page()
        self.page.on("dialog", lambda d: d.accept())   # "Forget it" asks to be sure
        self.mid = mid
        self.open(f"#/metamodel/{mid}/import")

    def end_chain(self, chain: str) -> str:
        if not self.page:
            return ""
        time.sleep(PAUSE)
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
        for done in (lambda: self.ctx and self.ctx.close(), self.browser.close, self.pw.stop):
            try:
                done()
            except Exception:  # noqa: BLE001 - already closed
                pass

    # ------------------------------------------------------------ the steps
    def open(self, route: str) -> None:
        self.page.goto(f"{self.web}/?eaxselftest={self.ticket}&eaxrole={ROLE}{route}", wait_until="domcontentloaded",
                       timeout=60000)
        self.page.wait_for_load_state("networkidle", timeout=60000)
        time.sleep(PAUSE)

    def _click(self, name, timeout: int = 60000) -> None:
        b = self.page.get_by_role("button", name=name).first
        b.wait_for(state="visible", timeout=timeout)
        b.scroll_into_view_if_needed()
        time.sleep(PAUSE / 2)
        b.click()
        time.sleep(PAUSE)

    def upload(self, mid: str, file: str, content: bytes) -> tuple[str, str]:
        try:
            if f"/metamodel/{mid}/import" not in self.page.url or "/import/" in self.page.url:
                self.open(f"#/metamodel/{mid}/import")
            box = self.page.locator("input[type=file]").first
            box.wait_for(state="attached", timeout=60000)
            box.set_input_files(files=[{"name": file, "buffer": content,
                                        "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}])
            time.sleep(PAUSE)
            self._click(re.compile(re.escape(UPLOAD_BUTTON)))
            self.page.wait_for_url(re.compile(r"/import/load/[^/?#]+"), timeout=120000)
            load = self.page.url.rsplit("/import/load/", 1)[1].split("?")[0].split("#")[0].split("/")[0]
            return load, ""
        except Exception as exc:  # noqa: BLE001 - the screen did not do it: a failed check, with why
            return "", f"on the screen: {str(exc).splitlines()[0][:300]}"

    def map(self, load: str) -> str:
        try:
            self.page.get_by_text("Map the columns").first.wait_for(timeout=120000)
            for sheet, m in CMDB_MAPPING.items():
                box = self.page.locator("fieldset", has_text=sheet).first
                box.locator("select").first.select_option(m["entity_type"])
                time.sleep(PAUSE)
                for header, code in m["columns"].items():
                    row = box.locator("tr", has=self.page.locator("td", has_text=re.compile(f"^{re.escape(header)}$"))).first
                    row.locator("select").first.select_option(code)
                    time.sleep(PAUSE / 3)
            self._click(MAP_BUTTON)
            return ""
        except Exception as exc:  # noqa: BLE001
            return f"mapping its columns on the screen: {str(exc).splitlines()[0][:300]}"

    def forget(self, load: str) -> None:
        try:
            self.page.reload(wait_until="domcontentloaded")
            self.page.wait_for_load_state("networkidle", timeout=60000)
            time.sleep(PAUSE * 2)                      # the mistakes in view, for the video
            self._click(FORGET_BUTTON, 30000)
        except Exception:  # noqa: BLE001 - not forgotten on the screen: through the API, so nothing is left
            call(self.api, "DELETE", f"/api/v1/loads/{load}", self.token)

    def add(self, load: str) -> str:
        try:
            self.page.reload(wait_until="domcontentloaded")   # the preview, finished
            self.page.wait_for_load_state("networkidle", timeout=60000)
            self._click(ADD_BUTTON)
        except Exception as exc:  # noqa: BLE001
            return f"on the screen: {str(exc).splitlines()[0][:300]}"
        end = time.time() + 900
        while time.time() < end:                       # added in the background: the load says so when done
            st, got = call(self.api, "GET", f"/api/v1/loads/{load}", self.token)
            if st == 200 and isinstance(got, dict) and got.get("status") == "added":
                time.sleep(PAUSE)
                return ""
            time.sleep(3)
        return "the rows were not added within 15 minutes"

    def commit(self, mid: str, message: str) -> str:
        try:
            self.open(f"#/metamodel/{mid}/changes")
            box = self.page.get_by_placeholder(COMMIT_MESSAGE).first
            box.wait_for(state="visible", timeout=60000)
            box.fill(message)
            time.sleep(PAUSE)
            self._click(COMMIT_BUTTON)
        except Exception as exc:  # noqa: BLE001
            return f"committing on the screen: {str(exc).splitlines()[0][:300]}"
        end = time.time() + 600
        while time.time() < end:                       # the commit done: nothing of the run's left uncommitted
            st, page = call(self.api, "GET", f"/api/v1/models/{mid}/changes", self.token)
            if st == 200 and isinstance(page, dict) and not page.get("pending_count"):
                time.sleep(PAUSE)
                return ""
            time.sleep(3)
        return "the changes were still uncommitted after 10 minutes"


def doer(base: str, token: str, ticket: str, folder: Path, log=print):
    """The screen doer, or None (and why) when the browser cannot start."""
    try:
        return ScreenDoer(base, token, ticket, folder, log), ""
    except ImportError:
        return None, "Playwright is not in this image (the test runner image has it)"
    except Exception as exc:  # noqa: BLE001
        return None, f"the browser did not start: {str(exc).splitlines()[0][:300]}"
