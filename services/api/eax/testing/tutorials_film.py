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


# ------------------------------------------------------------ M-07 and M-08 on the screens (owner, 28 Dec 2026, 21:21: "why dont
# M07 and 8 use browser?"; 21:22: "No fix it now"; D1340): the grid (GridPages.jsx, Grid.jsx), the metamodel's + Mapping
# (Metamodel.jsx, MetamodelEditor.jsx) and a drawn view (DrawnView.jsx, the draw.io plugin), as the lessons say
GRID_OF = "Grid of"                            # GridPages.jsx, the type's drop-down
ADD_ROW = "+ Row"                              # Grid.jsx
GRID_SAVE = "Save"                             # Grid.jsx
MAPPING_BUTTON = "+ Mapping"                   # Metamodel.jsx
NEW_VIEW = "+ New drawn view"                  # DrawnView.jsx, Custom views
CREATE_VIEW = "Create and open"                # DrawnView.jsx, NewDrawnView
FIND_TAB = "Find in the model"                 # DrawnView.jsx, the panel's tab
ADD_LINE = "Add the relationship"              # DrawnView.jsx, RelationshipDialog
SCREEN_WORDS.update({"GridPages.jsx": [GRID_OF], "Grid.jsx": [ADD_ROW, "Filter ", "Columns ("],
                     "Metamodel.jsx": [MAPPING_BUTTON],
                     "DrawnView.jsx": [NEW_VIEW, CREATE_VIEW, FIND_TAB, ADD_LINE, 'aria-label="Find an entity"', "Place"]})
_GRID_COLS_JS = (r"() => [...document.querySelectorAll('.grid-box thead th')].map((th) => (th.innerText || '')"
                 r".replace(/[*\u{1F512}\u25b2\u25bc]/gu, '').trim())")
_PASTE_JS = ("(tsv) => { const box = document.querySelector('.grid-box'); if (!box) return 'no grid on the screen';"
             " const dt = new DataTransfer(); dt.setData('text/plain', tsv);"
             " box.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true }));"
             " return ''; }")


class LessonScreens:
    """M-07 and M-08 done on the screens: mixed into ScreenDoer (its page, open, _click, _why, _seen, _note, commit).
    Every method answers "" when the screen did it, else why not (with what the screen said and a picture)."""

    # ---------------------------------------------------------------- the grid (M-07)
    def grid_open(self, mid: str, type_name: str, keep: list[str]) -> str:
        """The model's Data entry > Grid, the type chosen in Grid of, and only the lesson's columns shown."""
        try:
            self.open(f"#/metamodel/{mid}/grid")
            box = self.page.locator("label", has_text=GRID_OF).locator("select").first
            box.wait_for(state="visible", timeout=60000)
            value = box.evaluate("(s, n) => { const o = [...s.options].find((x) => x.text.trim().startsWith(n + ' (')"
                                 " || x.text.trim() === n); return o ? o.value : ''; }", type_name)
            if not value:
                return f"{type_name} is not in Grid of"
            seen = self._seen()
            box.select_option(value)
            self._note(seen, {"select": GRID_OF, "option": type_name})
            self.page.get_by_role("button", name=ADD_ROW, exact=True).first.wait_for(state="visible", timeout=60000)
            chooser = self.page.locator("details.col-chooser").first
            chooser.locator("summary").click()
            for lab in chooser.locator(".col-list label").all():
                words = " ".join((lab.inner_text() or "").split())
                tick = lab.locator("input[type=checkbox]")
                if tick.is_checked() != (words in keep):
                    seen = self._seen()
                    tick.click()
                    self._note(seen, {"check": words})
            chooser.locator("summary").click()
            time.sleep(self.pause)
            got = [c for c in self.page.evaluate(_GRID_COLS_JS) if c and c != "#"]
            return "" if got == keep else f"the grid shows the columns {got}, not {keep}"
        except Exception as exc:  # noqa: BLE001
            return self._why("opening the grid", exc, "grid")

    def _grid_cell(self, name: str, column: str):
        """The cell of a row (found by its Name) under a column (found by its heading)."""
        cols = [c for c in self.page.evaluate(_GRID_COLS_JS)]
        if column not in cols or "Name" not in cols:
            raise ValueError(f"no column {column} among {cols}")
        ci, ni = cols.index(column), cols.index("Name")
        row = self.page.locator(".grid-box tbody tr").filter(
            has=self.page.locator(f"td:nth-child({ni + 1})", has_text=re.compile(f"^{re.escape(name)}$"))).first
        row.wait_for(state="visible", timeout=30000)
        return row.locator(f"td:nth-child({ci + 1})")

    def grid_paste(self, rows: list[list[str]]) -> str:
        """+ Row pressed, then the rows pasted into it as from Excel (tab-separated, one line each)."""
        try:
            self._click(ADD_ROW)
            time.sleep(0.5)
            seen = self._seen()
            why = self.page.evaluate(_PASTE_JS, "\n".join("\t".join(str(v) for v in r) for r in rows))
            self._note(seen, {"paste": f"{len(rows)} rows"})
            if why:
                return why
            self.page.locator("p.status", has_text="Pasted").first.wait_for(timeout=15000)
            time.sleep(self.pause)
            return ""
        except Exception as exc:  # noqa: BLE001
            return self._why("pasting the rows", exc, "paste")

    def grid_set(self, name: str, column: str, value: str) -> str:
        """A cell changed in place: double-clicked, typed or picked, and Enter."""
        try:
            cell = self._grid_cell(name, column)
            seen = self._seen()
            cell.dblclick()
            editor = cell.locator("select, input, textarea").first
            editor.wait_for(state="visible", timeout=15000)
            if editor.evaluate("(e) => e.tagName") == "SELECT":
                editor.select_option(value)
            else:
                editor.fill(value)
                editor.press("Enter")
            self._note(seen, {"fill": column, "text": value})
            time.sleep(self.pause)
            return ""
        except Exception as exc:  # noqa: BLE001
            return self._why(f"changing {name}'s {column}", exc, f"{name}-{column}")

    def grid_value(self, name: str, column: str) -> str:
        """What a cell shows now."""
        return " ".join((self._grid_cell(name, column).inner_text() or "").split())

    def grid_save(self) -> tuple[str, str]:
        """Save pressed (the grid's own, in its toolbar): what the grid then said, or why not."""
        try:
            status = self.page.locator(".grid-wrap p.status").first
            old = ""
            with contextlib.suppress(Exception):
                old = " ".join((status.inner_text(timeout=500) or "").split())
            button = self.page.locator(".grid-wrap .toolbar button.ed-btn", has_text=re.compile(f"^{GRID_SAVE}$")).first
            button.wait_for(state="visible", timeout=30000)
            seen = self._seen()
            button.click()
            self._note(seen, {"click": GRID_SAVE})
            end = time.time() + 120
            while time.time() < end:
                said = ""
                with contextlib.suppress(Exception):
                    said = " ".join((status.inner_text(timeout=1000) or "").split())
                if said and said != old and not said.startswith(("Pasted", "Copied")):
                    time.sleep(self.pause)
                    return said, ""
                time.sleep(0.5)
            return "", "the grid said nothing within 2 minutes of Save"
        except Exception as exc:  # noqa: BLE001
            return "", self._why("saving the grid", exc, "grid-save")

    def grid_filter(self, text: str) -> tuple[list[str], str]:
        """The grid's filter typed in: the names of the rows it then shows (and the filter cleared again)."""
        try:
            box = self.page.get_by_placeholder(re.compile(r"^Filter ")).first
            seen = self._seen()
            box.fill(text)
            self._note(seen, {"fill": "Filter", "text": text})
            time.sleep(0.5 + self.pause)
            cols = self.page.evaluate(_GRID_COLS_JS)
            ni = cols.index("Name") + 1
            names = [" ".join((t or "").split()) for t in
                     self.page.locator(f".grid-box tbody tr td:nth-child({ni})").all_inner_texts()]
            box.fill("")
            time.sleep(0.3)
            return [n for n in names if n], ""
        except Exception as exc:  # noqa: BLE001
            return [], self._why("filtering the grid", exc, "grid-filter")

    def grid_undo(self) -> str:
        """Ctrl+Z on the grid."""
        try:
            box = self.page.locator(".grid-box").first
            box.focus()
            seen = self._seen()
            box.press("Control+z")
            self._note(seen, {"press": "Control+z"})
            time.sleep(0.3 + self.pause)
            return ""
        except Exception as exc:  # noqa: BLE001
            return self._why("undoing", exc, "grid-undo")

    # ---------------------------------------------------------------- the metamodel and a drawn view (M-08)
    def add_mapping(self, mid: str, source: str, relationship: str, target: str) -> str:
        """The metamodel's + Mapping: the source type, the relationship and the target chosen, Save."""
        try:
            self.open(f"#/metamodel/{mid}/metamodel")
            self._click(MAPPING_BUTTON)
            dlg = self.page.locator(".ed-dialog").last
            dlg.wait_for(state="visible", timeout=30000)
            for fid, words in (("f-source_type", source), ("f-relationship_type", relationship), ("f-target_type", target)):
                box = dlg.locator(f"select#{fid}")
                value = box.evaluate("(s, n) => { const o = [...s.options].find((x) => x.text.trim() === n ||"
                                     " x.text.trim().startsWith(n + ' (')); return o ? o.value : ''; }", words)
                if not value:
                    return f"{words} is not offered in the mapping's {fid.split('-', 1)[1].replace('_', ' ')}"
                seen = self._seen()
                box.select_option(value)
                self._note(seen, {"select": fid, "option": words})
                time.sleep(self.pause / 3)
            seen = self._seen()
            dlg.locator("button.primary", has_text="Save").first.click()
            self._note(seen, {"click": "Save"})
            dlg.locator(".all-pass", has_text="Saved as metamodel version").first.wait_for(timeout=60000)
            time.sleep(self.pause)
            dlg.get_by_role("button", name="Close").last.click()
            return ""
        except Exception as exc:  # noqa: BLE001
            return self._why("adding the mapping", exc, "mapping")

    def _frame(self):
        for fr in self.page.frames:
            if fr is self.page.main_frame:
                continue
            with contextlib.suppress(Exception):
                if fr.evaluate("() => !!(window.eaxEditorUi && window.eaxEditorUi.eax)"):
                    return fr
        return None

    def _in_drawio(self, body: str, wait_s: int = 60, until_true: bool = True):
        """A script run inside draw.io (as the plugin's own tests do, ui_flows._DRAWIO): retried until it answers true
        (until_true), else its first answer."""
        from .ui_flows import _DRAWIO
        end = time.time() + wait_s
        out = "the draw.io frame is not there"
        while True:
            fr = self._frame()
            if fr is not None:
                try:
                    out = fr.evaluate("() => { " + _DRAWIO + " " + body + " }")
                    if out is True or not until_true:
                        return out
                except Exception as exc:  # noqa: BLE001 - not set up yet
                    out = str(exc).splitlines()[0][:200]
            if time.time() > end:
                return out
            time.sleep(0.4)

    def new_view(self, mid: str, name: str) -> str:
        """Views > Custom views: + New drawn view, its name, Create and open (it opens in a tab of its own, whose address
        is then opened on the chain's page), and draw.io ready on it."""
        try:
            self.open(f"#/metamodel/{mid}/views/custom")
            self._click(NEW_VIEW)
            dlg = self.page.get_by_role("dialog").last
            box = dlg.locator("label", has_text="Name").locator("input").first
            box.wait_for(state="visible", timeout=30000)
            seen = self._seen()
            box.fill(name)
            self._note(seen, {"fill": "Name", "text": name})
            with self.ctx.expect_page(timeout=60000) as info:
                self._click(CREATE_VIEW)
            tab = info.value                           # the view opens in a tab of its own: its address taken, and opened
            tab.wait_for_url(re.compile(r"/drawn-views/"), timeout=60000)   # here, signed in as the run's Super Admin
            route = "#" + tab.url.split("#", 1)[1]
            with contextlib.suppress(Exception):
                tab.close()
            self.page.goto(f"{self.web}/?eaxselftest={self.ticket}&eaxrole={ROLE}{route}", wait_until="domcontentloaded",
                           timeout=60000)              # not networkidle: draw.io keeps talking to its page
            with contextlib.suppress(Exception):     # the panel pinned below the drawing, as the lesson shows it
                self.page.get_by_label("Layout").select_option("Editing")
            ready = self._in_drawio("return !!ui.eax || 'not set up yet';", 120)
            if ready is not True:
                return f"draw.io did not open on the new view: {ready}"
            self.page.get_by_role("button", name="Save", exact=True).first.wait_for(state="visible", timeout=60000)
            time.sleep(self.pause)
            return ""
        except Exception as exc:  # noqa: BLE001
            return self._why("making the drawn view", exc, "new-view")

    def place(self, entities: list[tuple[str, str]]) -> str:
        """Find in the model: each entity found by its name and Place pressed; on the drawing once placed."""
        try:
            self.page.get_by_role("tab", name=FIND_TAB).first.click()
            box = self.page.get_by_label("Find an entity").first
            box.wait_for(state="visible", timeout=30000)
            for name, eid in entities:
                seen = self._seen()
                box.fill(name)
                self._note(seen, {"fill": "Find an entity", "text": name})
                item = self.page.locator("ul.drawn-results li").filter(
                    has=self.page.locator(".drawn-name", has_text=re.compile(f"^{re.escape(name)}"))).first
                item.wait_for(state="visible", timeout=30000)
                seen = self._seen()
                item.get_by_role("button", name="Place").click()
                self._note(seen, {"click": "Place"})
                on = self._in_drawio(f"return !!F({eid!r}) || 'not on the drawing yet';", 30)
                if on is not True:
                    return f"{name} was not placed: {on}"
                time.sleep(self.pause)
            return ""
        except Exception as exc:  # noqa: BLE001
            return self._why("placing from Find in the model", exc, "place")

    def draw_line(self, source: str, target: str, refused: bool = False) -> str:
        """A line drawn from one object to the other, as the canvas makes one (the plugin then checks it). Allowed: the
        relationship asked for and added (Add the relationship), the line bound to it. refused: the screen says the
        metamodel allows none, and the line is gone."""
        try:
            n0 = self._in_drawio("return cells().filter((c) => c.edge).length;", 10, until_true=False)
            made = self._in_drawio(f"const s = F({source!r}), t = F({target!r}); if (!s || !t) return 'not both on the drawing';"
                                   " g.insertEdge(g.getDefaultParent(), null, '', s, t); return true;", 10)
            self._note(self._seen(), {"draw": "line"})
            if made is not True:
                return f"the line was not drawn: {made}"
            if refused:
                self.page.get_by_text(re.compile("allows no relationship")).first.wait_for(timeout=15000)
                gone = self._in_drawio(f"return cells().filter((c) => c.edge).length === {int(n0) if isinstance(n0, int) else 0}"
                                       " || 'the refused line is still on the drawing';", 10)
                return "" if gone is True else str(gone)
            dlg = self.page.get_by_role("dialog").last
            dlg.get_by_text("A new relationship").first.wait_for(timeout=30000)
            time.sleep(self.pause)
            seen = self._seen()
            dlg.get_by_role("button", name=ADD_LINE).first.click()
            self._note(seen, {"click": ADD_LINE})
            bound = self._in_drawio(f"return cells().some((c) => c.edge && a(c, 'ea_rel_id') && c.source === F({source!r})"
                                    f" && c.target === F({target!r})) || 'the line is not bound to a relationship';", 30)
            time.sleep(self.pause)
            return "" if bound is True else str(bound)
        except Exception as exc:  # noqa: BLE001
            return self._why("drawing a line", exc, "line")

    def save_view(self) -> str:
        """The drawn view's Save, and back to the page the chain started on."""
        try:
            self._click(re.compile("^Save$"), words="Save")
            self.page.get_by_role("button", name="Save", exact=True).first.wait_for(state="visible", timeout=60000)
            end = time.time() + 60
            while time.time() < end and self.page.get_by_role("button", name="Saving...").count():
                time.sleep(0.5)
            time.sleep(1 + self.pause)
            return ""
        except Exception as exc:  # noqa: BLE001
            return self._why("saving the drawn view", exc, "save-view")
        finally:
            self.back()

    def back(self) -> None:
        """The drawn view's own page closed, and the chain's page used again."""
        back = getattr(self, "list_page", None)
        if back is not None:
            with contextlib.suppress(Exception):
                self.page.close()
            self.page, self.list_page = back, None


# ------------------------------------------------------------ I-01 to I-04 on the screens (owner, 28 Dec 2026, 21:33: "fix
# them too please"; D1341): the Model library (Library.jsx, IndustryPack.jsx), the upload (ModelOps.jsx UploadWizard),
# Actions > Create a model from this (ModelOps.jsx NewModelDialog) and Compare (Versions.jsx), as the lessons say
CHECK_PACKS = "Check for packs"                # IndustryPack.jsx
UPLOAD_PACKAGE = "Upload a model package"      # Library.jsx ("⬆ Upload a model package")
UPLOAD = "Upload"                              # ModelOps.jsx, UploadWizard
CREATE_FROM = "Create a model from this"       # ModelOps.jsx, ModelActions
COMPARE_DEFAULTS = "Compare with the defaults"  # Versions.jsx
SCREEN_WORDS.update({"IndustryPack.jsx": [CHECK_PACKS], "Library.jsx": [UPLOAD_PACKAGE],
                     "ModelOps.jsx": ["3. Name", "With the data (", "Upload it as", "A project model (you become its Model Admin)",
                                      CREATE_FROM, "Actions ▾", "Independent model"],
                     "Versions.jsx": [COMPARE_DEFAULTS, "Baseline (left)", "Target (right)", "cmp-${i.status}"]})
_MODEL_IN_URL = re.compile(r"#/metamodel/([0-9a-fA-F-]{36})")


class PackScreens:
    """I-01 to I-04 done on the screens: mixed into ScreenDoer. Every method answers what the screen showed and "" when
    it was done, else why not."""

    def packs_check(self) -> tuple[list[dict], list[str], str]:
        """Model library: Check for packs. The packs listed (name and state) and the sources it could not read."""
        try:
            self.open("#/library")
            self._click(CHECK_PACKS, 60000)
            sec = self.page.locator("section.packs-github").first
            time.sleep(1)
            end = time.time() + 180
            while time.time() < end and sec.get_by_role("button", name=re.compile("^Checking")).count():
                time.sleep(1)                          # "Checking…" until every source is read
            time.sleep(0.5 + self.pause)
            rows = []
            for tr in sec.locator("table tbody tr").all():
                tds = tr.locator("td")
                if tds.count() >= 5:
                    rows.append({"name": " ".join((tds.nth(0).locator("b").first.inner_text() or "").split()),
                                 "state": " ".join((tds.nth(4).inner_text() or "").split())})
            problems = [" ".join(t.split()) for t in sec.locator("td.status.error").all_inner_texts()]
            said = ""
            with contextlib.suppress(Exception):
                said = " ".join((sec.locator("p.quiet.small").last.inner_text(timeout=1000) or "").split())
            if not rows and not problems and said and not said.startswith("More industry packs"):
                problems = [said]
            return rows, problems, ""
        except Exception as exc:  # noqa: BLE001
            return [], [], self._why("checking for packs", exc, "check-packs")

    def package_read(self, file: str, content: bytes) -> tuple[str, bool, str]:
        """Model library: ⬆ Upload a model package, the file chosen under 1. The package: what the dialog says the
        package holds, whether it shows errors, and why not. The dialog stays open for package_upload."""
        try:
            self.open("#/library")
            self._click(re.compile(re.escape(UPLOAD_PACKAGE)), words=UPLOAD_PACKAGE)
            dlg = self.page.get_by_role("dialog").last
            box = dlg.locator("input[type=file]").first
            box.wait_for(state="attached", timeout=30000)
            seen = self._seen()
            box.set_input_files(files=[{"name": file, "buffer": content, "mimeType": "application/zip"}])
            self._note(seen, {"upload": "1. The package", "name": file})
            facts = dlg.locator(".impact").first
            facts.wait_for(state="visible", timeout=300000)
            time.sleep(self.pause)
            said = " ".join((facts.inner_text() or "").split())
            errors = dlg.locator(".removals").count() > 0
            return said, errors, ""
        except Exception as exc:  # noqa: BLE001
            return "", False, self._why("reading the package", exc, "package-read")

    def package_upload(self, name: str) -> tuple[str, str]:
        """The open upload dialog: 3. Name, Load With the data, Upload it as a project model, Upload. The new model's
        id (the page opens it), or why not."""
        try:
            dlg = self.page.get_by_role("dialog").last
            box = dlg.locator("label", has_text="3. Name").locator("input").first
            seen = self._seen()
            box.fill(name)
            self._note(seen, {"fill": "3. Name", "text": name})
            seen = self._seen()
            dlg.locator("label", has_text="With the data (").locator("input[type=radio]").first.check()
            self._note(seen, {"check": "With the data"})
            seen = self._seen()
            dlg.locator("label", has_text="Upload it as").locator("select").first.select_option("project")
            self._note(seen, {"select": "Upload it as", "option": "A project model"})
            time.sleep(self.pause)
            seen = self._seen()
            dlg.locator("button.primary", has_text=re.compile(f"^{UPLOAD}$")).first.click()
            self._note(seen, {"click": UPLOAD})
            self.page.wait_for_url(_MODEL_IN_URL, timeout=900000)
            time.sleep(self.pause)
            return _MODEL_IN_URL.search(self.page.url).group(1), ""
        except Exception as exc:  # noqa: BLE001
            bad = ""
            with contextlib.suppress(Exception):
                bad = " ".join((self.page.get_by_role("dialog").last.locator("p.status.bad").first.inner_text(timeout=1000) or "").split())
            return "", self._why("uploading the package", exc, "package-upload") + (f"; the dialog said: {bad}" if bad else "")

    def create_from(self, mid: str, name: str) -> tuple[str, str]:
        """The model's Actions > Create a model from this: a project model, its name, With the data, an independent
        model, Create. The new model's id (the page opens it), or why not."""
        try:
            self.open(f"#/metamodel/{mid}")
            self._click(re.compile(r"^Actions"), words="Actions")
            self._click(CREATE_FROM)
            dlg = self.page.get_by_role("dialog").last
            dlg.wait_for(state="visible", timeout=30000)
            with contextlib.suppress(Exception):
                dlg.get_by_role("button", name=re.compile("^Project model")).first.click(timeout=5000)
            box = dlg.get_by_label("Name", exact=True).first
            seen = self._seen()
            box.fill(name)
            self._note(seen, {"fill": "Name", "text": name})
            for words in ("With the data", "Independent model"):
                seen = self._seen()
                dlg.locator("label.lock-opt", has_text=words).locator("input[type=radio]").first.check()
                self._note(seen, {"check": words})
            time.sleep(self.pause)
            seen = self._seen()
            dlg.locator("button.primary", has_text=re.compile("^Create$")).first.click()
            self._note(seen, {"click": "Create"})
            end = time.time() + 600
            while time.time() < end:
                got = _MODEL_IN_URL.search(self.page.url)
                if got and got.group(1) != mid:
                    time.sleep(self.pause)
                    return got.group(1), ""
                time.sleep(1)
            return "", "the new model did not open within 10 minutes of Create"
        except Exception as exc:  # noqa: BLE001
            return "", self._why("creating a model from it", exc, "create-from")

    def compare(self, left: str, right: str) -> tuple[dict[str, int], list[str], str]:
        """Compare models: Baseline (left) and Target (right) chosen by name, Compare with the defaults. The totals the
        screen shows and the names of the new entities."""
        try:
            self.open("#/compare")
            for label, name in (("Baseline (left)", left), ("Target (right)", right)):
                box = self.page.locator(".side-picker", has_text=label).locator("select").first
                box.wait_for(state="visible", timeout=30000)
                value = box.evaluate("(s, n) => { const o = [...s.options].find((x) => x.text.trim() === n"
                                     " || x.text.trim().startsWith(n + ' ')); return o ? o.value : ''; }", name)
                if not value:
                    return {}, [], f"{name} is not offered under {label}"
                seen = self._seen()
                box.select_option(value)
                self._note(seen, {"select": label, "option": name})
                time.sleep(self.pause / 2)
            self._click(COMPARE_DEFAULTS, 60000)
            stats = self.page.locator(".merge-stats").first
            stats.wait_for(state="visible", timeout=600000)
            time.sleep(self.pause)
            totals = {}
            for b in stats.locator("button").all():
                words = " ".join((b.inner_text() or "").split())
                m = re.match(r"^(\d+) (changed|new|eliminated|kept)$", words)
                if m:
                    totals[m.group(2)] = int(m.group(1))
            new = [" ".join(str(t or "").split()) for t in self.page.locator("tr.cmp-new td:nth-child(4)").evaluate_all(
                "(cells) => cells.map((c) => (c.firstChild && c.firstChild.nodeType === 3 ? c.firstChild.textContent : c.innerText))")]
            return totals, new, ""
        except Exception as exc:  # noqa: BLE001
            return {}, [], self._why("comparing the models", exc, "compare")


class ScreenDoer(LessonScreens, PackScreens):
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
        from .ui_pages import quiet
        quiet(self.ctx)                                  # the What's new note read as seen (D1348)
        self.page = self.ctx.new_page()
        self.page.on("dialog", lambda d: d.accept())   # "Forget it" asks to be sure
        self.mid = mid
        self.open(f"#/metamodel/{mid}/import" if mid else "#/library")   # no model yet: the Model library (I-01 to I-04)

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
