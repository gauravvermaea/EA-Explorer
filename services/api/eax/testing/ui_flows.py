"""The self-test's journeys that click, type and save (D576, D583): each a list of plain steps, run the same way headless
(here, Playwright) and watched in the admin's own browser (TestRuns.jsx with selfTestDriver.js runs the same steps in
JavaScript), only inside the run's own fixtures (self_test_<id>_n).

A journey: {name, smoke, roles: [allowed roles], refused: {role, ...} | None, why_no_refusal, headless_only, why_headless,
steps}. Each journey runs as every allowed role (smoke: the first only) and is refused to one role that may not (D583).
Steps (one key says what to do; texts may hold {sid} {m} {p} {other} {other_name} {view} {view_name} {entity} {role},
filled from the run's ids, and {$name}, filled from a "remember" step of the same journey):
  {"open": "#/route", "expect": "text"}     open a page, wait for a text (optional)
  {"click": "text"}                          a button, link, tab or label whose text starts with this (first visible);
                                             "exact": true for the whole text, "optional_alt": another text to try
                                             "opens": css of the pop-up it opens (clicked once more if none came)
  {"click_re": "regex"}                      the same, by a regular expression ("^Merge \\d+ accepted")
  {"choose": "text"}                         a radio or checkbox by its label text (a checkbox's click toggles it;
                                             "checked": true or false sets it to that state instead)
  {"fill": "label", "value": "…"}            the field with this label (or placeholder or aria-label)
  {"select": "label", "option": "…"}         a drop-down with this label: the first option starting with the text
                                             ("*": the first real choice, not "(not set)")
  {"press": "F1"}                            a key
  {"expect": "text"} / {"expect_not": "text"} / {"expect_sel": "css"}   ("timeout": ms to wait longer)
  {"open": "#/…", "expect": "text", "reload": true}   opened again every few seconds until it shows (a background task;
                                             "expect_sel": "css" instead of a text, D1026)
  {"upload": "css of the file input", "data": "deliveries/good.xlsx", "name": "good.xlsx"}
                                             a test data file by its manifest key (testbench/data; EAX_TEST_DATA in the
                                             test runner), or "text": inline contents
  {"download": "text"}                       click it; a file must come (headless) or no error show (in a browser)
  {"as": "role"}                             the next pages open as another test role (sending, then reviewing)
  {"remember": "name", "url": "regex"}       wait until the page's address matches; keep its first group as {$name}
  {"popup": "text", "expect": "text"}       click it and carry on in the tab it opens (headless only; D585), until the
                                             next "open", which closes that tab and goes back
  {"drawio_ready": ms} / {"drawio_drop": "TypeCode"} / {"drawio": "js body", "poll": true}
                                             inside the draw.io frame of a drawn view or a picture opened in draw.io
                                             (headless only): wait until the
                                             plugin has set up, drop a placeholder of a type (as the stencil does), or run
                                             a check returning true or why not (ui, g, m, a, cells, txt as in
                                             deploy/drawio/tests/tests.cjs)
  any step may carry "optional": true (skipped if the control is not there), "wait": ms, "within": "css" (inside the
  last visible match, e.g. the pop-up) or "row": "text" (inside the table row, list item or fieldset holding the text).
  {"answer": "text"}                         what the next window.prompt is answered with (headless only: the story's
                                             sign-off comments, D1026)
  {"absent": "text"}                         no visible button or link with this text ("exact", "row", "within" as a
                                             click's): what a role may not do is not offered to it (D1026)
  {"absent_sel": "css"}                      nothing visible matches (an error box on a screen opened by a How do I
                                             page, D1199); headless only
  {"no_load_error": true}                    the screen read without a refusal: opened again and watched, it fails only
                                             when an API read is answered 400 or more AND a red box shows (a red
                                             box alone is often the screen's own advice, "Target state: at least 1
                                             model", "10 overdue for contact"; full test of 15 Dec 2026); headless only
  "last": true on a fill or select           the last visible field with that label, not the first: a row just added
                                             under others (the project's people, D1026)
A refused check (the role that may not): {"open": route, "disabled_or_absent": "button text"}: the button is missing or
disabled, so the save can never be made from the screen (the API matrix checks the same write is refused)."""

from __future__ import annotations

import base64
import inspect
import os
import re
import time
from collections.abc import Callable
from pathlib import Path

Record = Callable[..., None]

STEP_KINDS = ["open", "click", "click_re", "choose", "fill", "select", "press", "expect", "expect_not", "expect_sel",
              "upload", "download", "as", "remember", "drawio_ready", "drawio_drop", "drawio", "popup", "answer", "absent",
              "absent_sel", "no_load_error"]
DIALOG = "[role=dialog]"

# the drawn-view journey's checks inside draw.io (D583): a shape bound to an entity, found by the name it shows
_SHAPE = "cells().find(c => c.vertex && a(c, 'ea_id') && txt(c).indexOf({n}) >= 0)"
_LINE = "cells().find(c => c.edge && a(c, 'ea_rel_id') && txt(c).indexOf({n}) >= 0)"


def _shape(name: str) -> str:
    return _SHAPE.replace("{n}", repr(name))


def _line(name: str) -> str:
    return _LINE.replace("{n}", repr(name))


JOURNEYS: list[dict] = [
    # 19.5 (D1200; owner, 15 Dec 2026, 10:42: "Do 19.6 tests of all the parts now"; 11:34: "everything in 19.5"): two models compared on the
    # screens, written from Versions.jsx (CompareScreen, Comparison, CompareResult): the run's model against itself, so
    # nothing differs; nothing is saved
    # 19.5 (D1200; owner, 15 Dec 2026, 11:35: "please write missing tests"): the service desk end to end, written from
    # ServiceDesk.jsx (Ask, RequestForm, TicketPage): asked for, taken, answered, done; the request is the run's own
    {"name": "service desk: ask for something, take it, answer it, mark it done", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "everyone may ask the service desk; taking and closing a request is the Super Admins' (the API suite refuses it to others)",
     "steps": [
         {"open": "#/service-desk/ask", "expect": "What is it about?"},
         {"click": "Something else"},
         {"fill": "A short title", "value": "self_test_{sid} desk {role}"},
         {"fill": "What you need", "value": "self_test_{sid} what is needed"},   # the "other" type's required field (0082)
         {"click": "Send to the Super Admins"},
         {"expect": "asked for this", "timeout": 30000},
         {"expect": "self_test_{sid} desk {role}"},
         {"click": "Take it myself"},
         {"fill": "Write a comment", "value": "self_test_{sid} the answer"},
         {"click": "Send the comment"},
         {"expect": "self_test_{sid} the answer"},
         {"click": "Mark it done"},
         {"expect": "set it to Done"},
     ]},
    # 19.5 (D1200): a request, written from Notifications.jsx (NewRequest, RequestPage): a note to yourself (only you
    # see it, nobody is told), started, commented on
    {"name": "requests: a note to yourself, started, commented", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "everyone may send a request or keep a note",
     "steps": [
         {"open": "#/notifications/new", "expect": "New request"},
         {"click": "Note to myself"},
         {"fill": "Subject", "value": "self_test_{sid} request {role}"},
         {"fill": "Details", "value": "self_test_{sid} what is asked"},
         {"click": "Keep the note"},
         {"expect": "self_test_{sid} request {role}", "timeout": 30000},
         {"click": "▶ Start"},
         {"fill": "Add a comment", "value": "self_test_{sid} comment"},
         {"click": "Comment", "exact": True},
         {"expect": "self_test_{sid} comment"},
     ]},
    # 19.5 (D1200): System admin tasks that change nothing of the installation, written from ChangeLog.jsx,
    # SettingsTransfer.jsx, DbIntegrity.jsx and Sizing.jsx: the change log's delete dialog opened on the run's own
    # entries and cancelled; the settings exported to a file; the database checked (no fix); an estimate made, not saved
    {"name": "change log: the run's entries found, the delete dialog opened and cancelled", "smoke": False,
     "roles": ["super-admin"], "why_no_refusal": "System admin screens are offered to the Super Admin and IT Admin only; the API suite refuses their calls to every other role",
     "steps": [
         {"open": "#/change-log", "expect": "Change log"},
         {"fill": "Search item, model, user or value", "value": "self_test_{sid}"},
         {"click": "Delete"},
         {"expect": "Type DELETE to confirm", "within": ".ed-dialog"},
         {"click": "Cancel", "exact": True, "within": ".ed-dialog"},
     ]},
    {"name": "settings export: every part exported to a file", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "System admin screens are offered to the Super Admin and IT Admin only; the API suite refuses their calls to every other role",
     "steps": [
         {"open": "#/admin/settings-transfer", "expect": "Settings import and export"},
         {"click": "All", "exact": True},
         {"download": "Export to a file"},
     ]},
    {"name": "database integrity: checked now, nothing fixed", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "System admin screens are offered to the Super Admin and IT Admin only; the API suite refuses their calls to every other role",
     "steps": [
         {"open": "#/admin/db-maintenance", "expect": "Integrity"},
         {"click": "Check the integrity now"},
         {"expect_sel": ".db-integrity .status[role=status]", "timeout": 180000},
     ]},
    {"name": "sizing: an estimate made, not saved", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "System admin screens are offered to the Super Admin and IT Admin only; the API suite refuses their calls to every other role",
     "steps": [
         {"open": "#/admin/sizing"},
         {"click": "Estimate", "exact": True},
         {"expect": "GB RAM", "timeout": 60000},
     ]},
    {"name": "compare: a model against itself, nothing differs", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "anyone who may read a model may compare it; nothing is saved",
     "steps": [
         {"open": "#/compare?left=model:{m}&right=model:{m}", "expect": "1. What to compare"},
         {"click": "Compare with the defaults"},
         {"expect": "relationship differences", "timeout": 180000},
         {"expect": "0 metamodel differences"},
         {"expect": "Save as a gap analysis..."},
     ]},
    {"name": "model content: create, edit, history", "smoke": True,
     "roles": ["model-admin", "committer", "architect"],
     "refused": {"role": "report-viewer", "open": "#/metamodel/{m}/entry", "select": ("Entity type", "Application Component"),
                 "disabled_or_absent": "+ In a form"},
     "steps": [
         {"open": "#/metamodel/{m}/entry", "expect": "Entity type"},
         {"select": "Entity type", "option": "Application Component"},
         {"click": "+ In a form", "opens": DIALOG},
         {"fill": "Name", "value": "Journey app {sid} {role}"},
         {"fill": "Commit message", "value": "self-test journey", "optional": True},
         {"click": "Save", "exact": True, "optional_alt": "Save and commit"},
         {"fill": "Filter", "value": "Journey app {sid} {role}", "wait": 800},
         {"expect": "Journey app {sid} {role}"},
         {"open": "#/metamodel/{m}/changes", "expect": "Journey app {sid}", "optional": True},
         {"open": "#/metamodel/{m}/history", "optional": True},
     ]},
    # 19.5 (D1200): an entity of the run's own made, retired, restored and deleted, written from DataEntry.jsx
    # (EntityActions, the entry list's rows): its page opened from its id in the list
    {"name": "entity: made, retired, restored, deleted", "smoke": False, "roles": ["super-admin"],
     "refused": {"role": "report-viewer", "open": "#/metamodel/{m}/entry", "select": ("Entity type", "Application Component"),
                 "disabled_or_absent": "+ In a form"},
     "steps": [
         {"open": "#/metamodel/{m}/entry", "expect": "Entity type"},
         {"select": "Entity type", "option": "Application Component"},
         {"click": "+ In a form", "opens": DIALOG},
         {"fill": "Name", "value": "Delete me {sid} {role}"},
         {"fill": "Commit message", "value": "self-test journey", "optional": True},
         {"click": "Save", "exact": True, "optional_alt": "Save and commit"},
         {"fill": "Filter", "value": "Delete me {sid} {role}", "wait": 800},
         {"click_re": "^[A-Z0-9]", "row": "Delete me {sid} {role}"},
         {"expect": "Delete..."},
         {"click": "Retire", "exact": True},
         {"click": "Restore", "exact": True},
         {"click": "Delete...", "exact": True},
         {"click": "Delete", "exact": True, "within": ".ed-dialog"},
         {"expect_not": "Delete me {sid} {role}", "timeout": 15000},
     ]},
    {"name": "quality and duplicates: find and merge", "smoke": True, "roles": ["model-admin"],
     "refused": {"role": "report-viewer", "open": "#/metamodel/{m}/duplicates", "click_first": "Find duplicates",
                 "disabled_or_absent": "Compare and merge"},
     "steps": [
         {"open": "#/metamodel/{m}/quality", "expect": "Quality"},
         {"open": "#/metamodel/{m}/duplicates", "expect": "Find duplicates"},
         {"click": "Find duplicates", "wait": 1500},
         {"expect": "{dup}"},
         {"click": "Compare and merge"},
         {"click": "Merge 1 into the one kept", "wait": 1500},
         {"expect_not": "Merging…", "timeout": 60000},                 # done (the merge is slower on a laptop)
     ]},
    {"name": "project: iteration, frozen phase, back", "smoke": True, "roles": ["super-admin", "architect"],
     "refused": {"role": "no-role", "open": "#/projects/{p}", "disabled_or_absent": "Change…"},
     "steps": [
         {"open": "#/projects/{p}", "expect": "{project_name}"},
         {"click": "Choose…", "optional_alt": "Change…", "within": ".iteration-bar"},
         # R4.17: every step of the dialog inside the dialog: it is drawn at the end of the page, so a plain "Save" could be
         # another Save on the project page, and the dialog stayed open with "Note (optional)" in it
         {"choose": "Transition Planning", "within": "[role=dialog]"},
         {"fill": "Note (optional)", "value": "self-test {sid} {role}", "within": "[role=dialog]"},
         {"click": "Save", "exact": True, "within": "[role=dialog]"},
         # what saving said, in the dialog (it closes after); up to a minute: a laptop busy building the run's repository in
         # Documents answered slower than 20 seconds (the full test of 24 Nov 2026, as architect)
         {"expect": "Now a Transition Planning", "timeout": 60000},
         {"expect_not": "Note (optional)", "timeout": 5000},   # the dialog closed: the iteration was saved
         {"expect": "Transition Planning"},
         {"open": "#/projects/{p}/phases?phase=B", "expect": "isn't part of this", "optional": True},
         {"open": "#/projects/{p}", "expect": "{project_name}"},
         {"click": "Change…", "within": ".iteration-bar"},
         {"choose": "Full cycle", "within": "[role=dialog]"},
         {"click": "Save", "exact": True, "within": "[role=dialog]"},
         {"expect": "Now a Full cycle", "timeout": 60000},   # R4.17: what saving said (or why it did not), not just a wait
         {"expect_not": "Note (optional)", "timeout": 8000},
         {"click": "Iteration history", "optional": True},
         {"expect": "Full cycle"},
     ]},
    # the menu bar (R2.0, D586 to D591): its areas open, a Wizards item goes to the wizards page, / finds a function; the
    # admin areas are not there for a role that may not use them (D588)
    {"name": "the menu bar: areas, wizards and Find", "smoke": True, "roles": ["super-admin"],
     "refused": {"role": "report-viewer", "open": "#/", "disabled_or_absent": "System Admin"},
     "steps": [
         {"open": "#/", "expect": "Architecture Work"},
         {"click": "Architecture Work", "exact": True}, {"expect": "My models"}, {"press": "Escape"},
         {"click": "Model Admin", "exact": True}, {"click": "Wizards", "within": ".tm-area.open"}, {"expect": "Model admin"},
         {"click": "Project Admin", "exact": True}, {"click": "Wizards", "within": ".tm-area.open"}, {"expect": "Project admin"},
         {"click": "System Admin", "exact": True}, {"click": "Tools", "within": ".tm-area.open", "exact": True},   # R13: a group
         {"click": "Wizards", "within": ".tm-area.open", "exact": True}, {"expect": "Wizards"},
         {"click": "Repository & Content Framework", "exact": True}, {"expect": "Content framework"}, {"press": "Escape"},
         {"press": "/"}, {"expect_sel": ".qj"},
         {"fill": "Find", "value": "backups", "wait": 600}, {"expect": "System Admin"}, {"press": "Escape"},
     ]},
    {"name": "the libraries for everyone: Model library and Project library", "smoke": True,
     "roles": ["architect", "report-viewer"], "refused": None,
     "why_no_refusal": "everyone signed in may open the Model library and the Project library (owner, 12 Nov 2026)",
     "steps": [
         {"open": "#/", "expect": "Architecture Work"},
         {"click": "Architecture Work", "exact": True}, {"click": "Model library", "within": ".tm-area.open"},
         {"expect": "Library"},
         {"click": "Architecture Work", "exact": True}, {"click": "Project library", "within": ".tm-area.open"},
         {"expect": "Project library"},
     ]},
    # 19.5 (D1199; owner, 14 Dec 2026: "opening existing viewpoints and creating new viewpoints ... name collision ...
    # Making a copy of the viewpoint and then updating it"): a built-in viewpoint opened in each of its shapes, copied,
    # a taken code refused in the dialog, the copy changed, then deleted
    # written from Views.jsx, the Views tab's Standard views (the full test of 15 Dec 2026: the first version was written
    # from Viewpoints.jsx, which no screen shows; #/metamodel/<m>/viewpoints opens the model with no tab)
    {"name": "viewpoints: open one, copy it, a taken code refused, change the copy, delete it", "smoke": False,
     "roles": ["super-admin"],
     "refused": {"role": "architect", "open": "#/metamodel/{m}/views/standard", "disabled_or_absent": "+ New standard view"},
     "steps": [
         {"open": "#/metamodel/{m}/views/standard", "expect": "VP-01", "timeout": 60000},
         {"click": "VP-01"},
         {"expect": "Copy for everyone"},
         {"click": "Catalog"}, {"click": "Heat map"}, {"click": "Matrix"}, {"click": "Relationships"}, {"click": "Diagram"},
         {"click": "Copy for everyone", "opens": DIALOG},
         {"fill": "Code", "value": "OVP-T{sid}", "within": DIALOG},
         {"fill": "Name", "value": "Self-test viewpoint {sid}", "within": DIALOG},
         {"click": "Save", "exact": True, "within": DIALOG},
         {"expect": "Self-test viewpoint {sid}", "timeout": 30000},
         {"click": "Copy for everyone", "opens": DIALOG},                       # the same code again: refused, said
         {"fill": "Code", "value": "OVP-T{sid}", "within": DIALOG},
         {"click": "Save", "exact": True, "within": DIALOG},
         {"expect_sel": "[role=dialog] .status.bad", "timeout": 30000},
         {"click": "Cancel", "exact": True, "within": DIALOG},
         {"click": "Edit", "exact": True, "opens": DIALOG},
         {"fill": "Name", "value": "Self-test viewpoint {sid} changed", "within": DIALOG},
         {"click": "Save", "exact": True, "within": DIALOG},
         {"expect": "Self-test viewpoint {sid} changed", "timeout": 30000},
         {"click": "Edit", "exact": True, "opens": DIALOG},
         {"click": "Delete", "exact": True, "within": DIALOG},
         {"expect": "Standard views", "timeout": 30000},
         {"expect_not": "Self-test viewpoint {sid}", "timeout": 5000},
     ]},
    # 19.5 (D1199; owner, 15 Dec 2026, 09:52: "In your UI testing also add ability to fetch external industry packs"): the
    # library's packs from GitHub read on the screen: every source checked, each pack's state listed. Nothing installed or
    # removed: the library's packs are not the run's own (a journey changes only what it made)
    {"name": "industry packs from GitHub: every source checked, each pack's state listed", "smoke": False,
     "roles": ["library-admin"],
     "refused": {"role": "architect", "open": "#/library", "disabled_or_absent": "Check for packs"},
     "steps": [
         {"open": "#/library", "expect": "Industry packs from GitHub"},
         {"click": "Check for packs", "exact": True},
         {"expect_sel": "section.packs-github table", "timeout": 180000},
         {"expect_not": "Checking…", "timeout": 180000},
         {"expect": "Version", "within": "section.packs-github"},
     ]},
    {"name": "help and documentation", "smoke": False, "roles": ["architect", "report-viewer"], "refused": None,
     "why_no_refusal": "everyone signed in may read the help and the documentation",
     "steps": [
         {"open": "#/metamodel/{m}", "expect": "{model_name}"},
         {"press": "F1"}, {"expect_sel": ".help-panel"}, {"press": "Escape"},
         {"open": "#/projects/{p}", "expect": "{project_name}", "optional": True},
         {"press": "F1"}, {"expect_sel": ".help-panel"}, {"press": "Escape"},
         {"open": "#/documentation", "expect": "Documentation for"},
         {"fill": "Search", "value": "backup", "wait": 800},
         {"expect": "ackup"},
     ]},
    # Documents' OCR, off unless chosen (D903): the setting on System settings and its step, with its switch, in the
    # first-run setup. Never switched here: on, Documents would read every page of every document during the test.
    {"name": "documents ocr: the setting and its first-run step", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "it only reads; System settings and the first-run setup refuse others on their own pages",
     "steps": [
         {"open": "#/admin/documents", "expect": "Documents: read scanned pages (OCR)"},
         {"expect": "When it runs"}, {"expect": "Any time"}, {"expect": "Progress"},
         {"open": "#/admin/wizards", "expect": "First-run setup"},
         # the card's title is "First-run setup", its button "Start…" (the full test of 24 Nov 2026 clicked the title)
         {"click": "Start", "within": '.wiz-card:has-text("First-run setup")', "opens": ".ed-dialog"},
         {"expect": "Documents: read scanned pages (OCR) (optional)", "within": ".ed-dialog"},
         {"expect": "Read scanned pages (OCR):", "within": ".ed-dialog"},
     ]},
    # System Admin in three levels (R13.1, R13.2, D898): a page shows its group's tabs only and where you are; a
    # sub-tab has its own address; an old address still opens its page. Reads only.
    {"name": "system admin navigation: group tabs, sub-tabs and their addresses", "smoke": False,
     "roles": ["super-admin", "it-admin"],
     "why_no_refusal": "it only moves between pages and saves nothing; who may open each page is the page's own check",
     "steps": [
         {"open": "#/admin/self-test/summary", "expect": "System admin › Tools › Self-test"},
         {"expect_sel": '.admin .nav-groups a[aria-selected="true"]'},                # every group, Tools on
         {"expect": "Backups and recovery"},                                         # another group, there too
         {"expect_sel": '.admin .nav-tabs a[href="#/admin/commands"]'},              # a page of its own group
         {"expect_not": "Branding: logo and themes"},                                # not a page of another group
         {"click": "History", "within": ".tab-panel .tabs.sub", "exact": True},
         {"remember": "sub", "url": r"#/admin/self-test/(history)"},                 # the sub-tab's own address
         {"click": "Infrastructure", "within": ".nav-groups"},
         {"remember": "infra", "url": r"#/admin/(hosts|mounts|databases|db-maintenance|persist|scaling)"},
         {"click": "Tools", "within": ".nav-groups"},
         {"remember": "back", "url": r"#/admin/(self-test)"},                        # back where you were
         {"open": "#/admin/backups", "expect": "System admin › Backups and recovery › Backups"},
         {"expect": "Site pairings: sync and DR sync"},
         {"open": "#/admin/machine-access/areas", "expect": "System admin › People and access › Machine access"},
         {"expect": "Areas and addresses"},
         {"open": "#/admin/health", "expect": "System admin › Health and monitoring › Health"},   # an old address
         {"open": "#/admin/estate/physical", "expect": "System admin › Capacity › Estate"},
         {"expect": "containers"},                                                   # the physical picture's line
     ]},
    # the real banner and schedules are read first and always put back (admin_guard, run.py), D583
    {"name": "admin: banner and a schedule, put back", "smoke": False, "roles": ["super-admin", "it-admin"],
     "refused": {"role": "architect", "open": "#/admin/banner", "disabled_or_absent": "Save the banner"},
     "guard": "admin",
     "steps": [
         {"open": "#/admin/banner", "expect": "Who sees it"},
         {"fill": "Message", "value": "self_test_{sid} banner ({role}): a self-test, please ignore"},
         {"select": "Who sees it", "option": "IT Admins and Super Admins only"},
         {"click": "Save the banner", "wait": 1500},
         {"expect": "The banner is set."},
         {"expect": "self_test_{sid} banner", "optional": True},          # shown at the top, to admins only
         {"click": "Clear the banner", "wait": 1500},
         {"expect": "The banner is cleared"},
         {"open": "#/admin/commands/schedules", "expect": "New schedule"},
         {"click": "+ New schedule"},
         {"fill": "Name", "value": "self_test_{sid} schedule {role}"},
         {"click": "Make the schedule", "wait": 2000},
         {"expect": "Schedule made"},
         {"click": "Turn off", "row": "self_test_{sid} schedule {role}", "wait": 1500},   # off: it never runs
         {"expect": "Turn on", "row": "self_test_{sid} schedule {role}"},
         {"click": "Remove", "exact": True, "row": "self_test_{sid} schedule {role}", "wait": 1500},   # the confirm is accepted
         # the page says so ("<name>: removed.", which holds the name, so the name alone is no test that it went)
         {"expect": "self_test_{sid} schedule {role}: removed."},
     ]},
    {"name": "drawn view: drop, bind, create, line, undo, save", "smoke": False, "roles": ["model-admin", "committer"],
     "refused": {"role": "report-viewer", "open": "#/metamodel/{m}/drawn-views/{view}", "disabled_or_absent": "Save",
                 "exact": True},
     "headless_only": True,
     "why_headless": "the draw.io canvas is a separate site: a page in the admin's browser cannot reach into it",
     "steps": [
         {"open": "#/metamodel/{m}/drawn-views/{view}", "expect": "{view_name}"},
         {"select": "Layout", "option": "Editing", "optional": True},
         {"drawio_ready": 60000},
         # a capability dropped from the stencil, bound to an existing one found with a misspelling (fuzzy, D454)
         {"drawio_drop": "Capability", "x": 640, "y": 380},
         {"expect": "What is this Capability?"},
         {"fill": "Find a Capability", "value": "Self-test capabilty 2", "within": DIALOG, "wait": 1000},
         {"expect": "Self-test capability 2", "within": DIALOG},
         {"click": "Self-test capability 2", "exact": True, "within": DIALOG, "wait": 1500},
         {"drawio": "return !!" + _shape("Self-test capability 2") + " || 'the dropped shape is not bound';", "poll": True},
         # an application created through the pop-up: a near name shows what is already in the model first
         {"drawio_drop": "ApplicationComponent", "x": 380, "y": 560},
         {"expect": "What is this Application Component?"},
         {"click": "Create a new Application Component", "within": DIALOG, "wait": 1200},
         {"fill": "Name", "value": "Self-test application 2x", "within": DIALOG, "wait": 1800},
         {"expect": "Already in the model", "within": DIALOG},
         {"fill": "Name", "value": "Drawn app {sid} {role}", "within": DIALOG, "wait": 800},
         {"fill": "Owner", "value": "Self-test team", "within": DIALOG, "optional": True},     # required in some metamodels
         {"select": "Lifecycle", "option": "*", "within": DIALOG, "optional": True},
         {"click": "Save and commit", "within": DIALOG, "wait": 2500},
         {"drawio": "return !!" + _shape("Drawn app {sid} {role}") + " || 'the new entity is not on the view';", "poll": True},
         # a line drawn between them: the allowed relationship asked for, then named, with a key:value
         {"drawio": "const s = " + _shape("Drawn app {sid} {role}") + ", t = " + _shape("Self-test capability 1") + ";"
                    " if (!s || !t) return 'the two shapes are not on the view';"
                    " g.insertEdge(g.getDefaultParent(), null, '', s, t); return true;"},
         {"expect": "A new relationship"},
         {"fill": "Relationship type", "value": "Association", "within": DIALOG},
         {"press": "Enter"},
         {"fill": "Name (optional)", "value": "feeds {sid} {role}", "within": DIALOG},
         {"click": "Add the relationship", "within": DIALOG, "wait": 2500},
         {"drawio": "return !!" + _line("feeds {sid} {role}") + " || 'the line is not bound to the relationship';", "poll": True},
         {"drawio": "const e = " + _line("feeds {sid} {role}") + "; if (!e) return 'no line'; g.setSelectionCell(e); return true;",
          "wait": 1200},
         {"click": "Properties", "optional": True},
         {"fill": "Relationship name", "value": "serves {sid} {role}"},
         {"fill": "Protocol", "value": "https"},
         {"click": "Save and commit", "wait": 2500},
         {"drawio": "const e = " + _line("serves {sid} {role}") + "; const t = e ? txt(e) : '';"
                    " return t === 'serves {sid} {role} (Association) [Protocol:https]' || ('the line shows ' + JSON.stringify(t));",
          "poll": True},
         # undo and redo of a move
         {"drawio": "const v = " + _shape("Drawn app {sid} {role}") + "; const x = v.geometry.x; g.moveCells([v], 40, 0);"
                    " if (v.geometry.x !== x + 40) return 'it did not move';"
                    " ui.actions.get('undo').funct(); if (v.geometry.x !== x) return 'undo did not put it back';"
                    " ui.actions.get('redo').funct(); return v.geometry.x === x + 40 || 'redo did not move it again';"},
         {"click": "Save", "exact": True, "wait": 3000},
         # opened again: what was saved comes back, the line's label with it
         {"open": "#/metamodel/{m}/views", "optional": True},
         {"open": "#/metamodel/{m}/drawn-views/{view}", "expect": "{view_name}"},
         {"drawio_ready": 60000},
         {"drawio": "const e = " + _line("serves {sid} {role}") + "; const t = e ? txt(e) : '';"
                    " return t === 'serves {sid} {role} (Association) [Protocol:https]' || ('after reopening the line shows ' + JSON.stringify(t));",
          "poll": True},
     ]},
    {"name": "a model's picture in draw.io: its objects and their properties, read only", "smoke": False,
     "roles": ["model-admin"], "refused": None,
     "why_no_refusal": "anyone who may read the model may open its pictures in draw.io; nothing there changes the model",
     "headless_only": True,
     "why_headless": "the picture opens in a new tab with the draw.io canvas, a separate site: a watched run cannot follow it",
     "steps": [                                                         # R2.7 (owner, 11 Nov 2026; read-only panels, 12 Nov)
         {"open": "#/metamodel/{m}/graph", "expect": "Open in draw.io"},
         {"popup": "Open in draw.io", "expect": "not saved", "wait": 1500},
         {"drawio_ready": 60000},
         {"expect": "Objects on this picture"},
         {"click": "Show", "exact": True, "within": ".picture-panels", "wait": 1000},
         {"expect": "Attributes", "within": ".picture-panels"},
         {"drawio": "return !!g.getSelectionCell() || 'Show did not select it on the picture';"},
     ]},
    {"name": "open in draw.io: a picture read only, exported, saved as a drawn view", "smoke": False, "roles": ["model-admin"],
     "refused": {"role": "report-viewer", "open": "#/metamodel/{m}/diagram", "disabled_or_absent": "Save as a drawn view"},
     "headless_only": True,
     "why_headless": "the picture opens in a new tab with the draw.io canvas, a separate site: a watched run cannot follow it",
     "steps": [
         {"open": "#/metamodel/{m}/diagram", "expect": "Open in draw.io"},
         {"popup": "Open in draw.io", "expect": "not saved", "wait": 1500},          # D585: our draw.io, a tab of its own
         {"drawio_ready": 60000},
         {"drawio": "return (!g.isCellsMovable() && !g.isConnectable()) || 'the picture is not read only';"},
         {"drawio": "return !!ui.actions.get('eaxExportDrawio') || 'File > Export as has no .drawio file';"},
         {"download": "Download .drawio"},
         {"click": "Save as a drawn view", "exact": True},
         {"fill": "Name", "value": "self_test_{sid} opened {role}", "within": DIALOG},
         {"click": "Save and open", "within": DIALOG, "wait": 3000},
         {"remember": "opened", "url": r"drawn-views/([^/?]+)"},                      # the tab became the drawn view
         {"drawio_ready": 60000},
     ]},
    {"name": "import: upload a delivery, accept, undo", "smoke": False, "roles": ["model-admin"],
     "refused": {"role": "report-viewer", "open": "#/metamodel/{m}/import/deliveries", "disabled_or_absent": "+ Add a source"},
     "steps": [
         {"open": "#/metamodel/{m}/import/deliveries", "expect": "Sources"},
         {"click": "+ Add a source"},
         {"fill": "Name", "value": "self_test_{sid} source {role}", "within": DIALOG},
         {"click": "Save", "exact": True, "within": DIALOG, "wait": 1500},
         {"expect": "self_test_{sid} source {role}"},
         {"upload": "input[type=file]", "row": "self_test_{sid} source {role}", "data": "deliveries/good.xlsx",
          "name": "good.xlsx", "wait": 3000},
         {"expect": "Accept and commit", "timeout": 240000},            # previewed in the background (a busy job queue)
         {"click": "Accept and commit", "wait": 3000},
         {"expect": "Undo the load", "timeout": 90000},                 # accepted: committed as the load
         {"click": "Undo the load", "wait": 3000},                      # the confirm is accepted
         {"expect_not": "Undo the load", "timeout": 30000},
     ]},
    {"name": "survey: make, send, answer, Excel", "smoke": False, "roles": ["super-admin", "model-creator"],
     "refused": {"role": "architect", "open": "#/surveys", "disabled_or_absent": "＋ New survey"},
     "steps": [
         {"open": "#/surveys", "expect": "Surveys"},
         {"fill": "New survey title", "value": "self_test_{sid} survey {role}"},
         {"click": "＋ New survey", "wait": 1500},
         {"remember": "survey", "url": r"#/surveys/([^/?#]+)"},
         {"expect": "Who it is for"},
         {"click": "＋ Section"},
         {"click": "＋ Question"},
         {"fill": "What do you want to ask?", "value": "Is the self-test working?"},
         {"fill": "Option 1", "value": "Yes"},
         {"fill": "Option 2", "value": "No"},
         {"click": "Save questions", "wait": 1500},
         {"fill": "Person", "value": "svc-self-test-{sid}-architect"},
         {"click": "Add", "exact": True, "wait": 1500},
         {"click": "Send", "exact": True, "wait": 2000},                # the confirm is accepted
         {"expect": "Sent:"},
         {"as": "architect"},                                           # the person asked answers it
         {"open": "#/surveys/{$survey}/answer", "expect": "Is the self-test working?"},
         {"choose": "Yes"},
         {"click": "Send my answers", "wait": 2000},
         {"as": "{role}"},
         {"open": "#/surveys/{$survey}/results", "expect": "Results:"},
         {"download": "⬇ Excel"},
         {"open": "#/surveys/{$survey}", "expect": "self_test_{sid} survey"},
         {"click": "Close", "exact": True, "wait": 1500},               # closed: nobody else is asked
     ]},
    {"name": "child merge: send, accept, refresh", "smoke": False, "roles": ["super-admin"],
     "refused": {"role": "architect", "open": "#/model-admin/{other}/send", "disabled_or_absent": "Preview and send…"},
     "steps": [
         {"open": "#/metamodel/{other}/entry", "expect": "Entity type"},
         {"select": "Entity type", "option": "Application Component"},
         {"click": "+ In a form", "opens": DIALOG},
         {"fill": "Name", "value": "Merged app {sid} {role}"},
         {"click": "Save", "exact": True, "optional_alt": "Save and commit", "wait": 1500},
         {"open": "#/metamodel/{other}/changes", "optional": True},
         {"click": "Commit all", "optional": True, "wait": 2500},
         {"open": "#/model-admin/{other}/send", "expect": "for merge into"},
         {"click": "Preview and send…", "wait": 2000},
         {"click": "Send for merge", "within": DIALOG, "wait": 4000},
         {"click": "Open the request", "within": DIALOG, "wait": 2000, "timeout": 240000},   # once the send is done
         {"remember": "mr", "url": r"#/merge-requests/([^/?#]+)"},
         {"as": "model-admin"},                                         # the parent's Model Admin reviews and merges
         {"open": "#/merge-requests/{$mr}", "expect": "Merge request"},
         {"click_re": r"^Merge \d+ accepted", "wait": 4000},
         {"expect": "Merged", "timeout": 90000},
         {"as": "{role}"},                                              # the child's admin refreshes the child
         # the merge finishes in the background: opened again until it shows (the laptop's full run, 12 Nov 2026)
         {"open": "#/merge-requests/{$mr}", "expect": "What happens to", "reload": True, "timeout": 180000},
         {"click": "Refresh {other_name}", "wait": 4000},
         {"expect": "now holds what", "timeout": 90000},             # the refresh's own message (the task's result)
     ]},
    # ---------------------------------------------------------------- Release 12 (D889 to D891), in the run's own project
    # the Project plan tab: RACI per phase and a gate on B chosen, B planned, a milestone, a status report; a gated phase
    # refused completion while its deliverables wait; then put back (no RACI, no gate) so the other journeys meet the
    # project as it was
    {"name": "project plan: RACI, a gate, a phase planned, a milestone, a status", "smoke": False, "roles": ["super-admin"],
     "refused": {"role": "report-viewer", "open": "#/projects/{p}/projectplan", "disabled_or_absent": "Save the settings"},
     "steps": [
         # a Full cycle first: phase B is frozen in another iteration and has no "Mark the phase complete" (the full test of
         # 24 Nov 2026: the iteration journey failed as architect and left the project in Transition Planning)
         {"open": "#/projects/{p}", "expect": "{project_name}"},
         {"click": "Change…", "optional_alt": "Choose…", "within": ".iteration-bar"},
         {"choose": "Full cycle", "within": "[role=dialog]"},
         {"click": "Save", "exact": True, "within": "[role=dialog]"},
         {"expect": "a Full cycle", "timeout": 60000},              # "Now a Full cycle" or "Already a Full cycle"
         {"expect_not": "Note (optional)", "timeout": 8000},
         {"open": "#/projects/{p}/projectplan", "expect": "The phases"},
         {"click": "Settings", "within": ".project-plan"},
         {"select": "How RACI is recorded", "option": "Per phase"},
         {"choose": "B", "within": ".project-plan details", "checked": True},
         {"click": "Save the settings", "wait": 1500},
         {"expect": "settings are saved"},
         {"expect": "RACI, per phase"},
         {"click": "change", "exact": True, "row": "Business Architecture"},
         {"fill": "Start of B", "value": "2026-01-05"},
         {"fill": "End of B", "value": "2026-02-27"},
         {"click": "Save", "exact": True, "row": "Business Architecture", "wait": 1500},
         {"expect": "Phase B is planned from 2026-01-05 to 2026-02-27"},
         {"expect": "late"},                                            # past its end and not complete
         {"fill": "Milestone name", "value": "self_test_{sid} milestone {role}"},
         {"fill": "Milestone date", "value": "2026-02-27"},
         {"click": "Add", "exact": True, "within": ".project-plan", "wait": 1500},
         {"expect": "self_test_{sid} milestone {role}"},
         {"select": "Status", "option": "Amber", "within": ".project-plan"},
         {"fill": "Status summary", "value": "self_test_{sid} status {role}"},
         {"click": "Report", "exact": True, "wait": 1500},
         {"expect": "Status reported: amber"},
         {"open": "#/projects/{p}/phases?phase=B", "expect": "Business Architecture"},   # the phases tab's own address
         {"click": "Mark the phase complete", "wait": 1500},
         {"expect": "is an approval gate"},                             # refused: its deliverables wait for approval
         {"open": "#/projects/{p}/projectplan", "expect": "The phases"},
         {"click": "Settings", "within": ".project-plan"},
         {"select": "How RACI is recorded", "option": "No RACI"},
         {"choose": "B", "within": ".project-plan details", "checked": False},
         {"click": "Save the settings", "wait": 1500},
         {"expect": "settings are saved"},
         {"expect_not": "RACI, per phase", "timeout": 5000},
     ]},
    # an item's map is always live: its link opens the view on the project's primary working model
    {"name": "live maps: a map item opens its view on the working model", "smoke": False, "roles": ["architect"], "refused": None,
     "why_no_refusal": "reading only",
     "steps": [
         {"open": "#/projects/{p}/phases?phase=B", "expect": "Organization Map"},
         {"click": "live view", "row": "Organization Map"},
         {"remember": "live", "url": r"#/metamodel/[^/]+/views/(VP-01)"},   # the view itself, on the working model
     ]},
    # the Governance log's Risks tab shows the risk register (D890)
    {"name": "risk register: on the Governance log's Risks tab", "smoke": False, "roles": ["architect"], "refused": None,
     "why_no_refusal": "reading only",
     "steps": [
         {"open": "#/projects/{p}/governance", "expect": "governance log"},
         {"click_re": r"^Risks\b"},
         {"expect": "Risk register"},
         {"expect_sel": ".ba-box h4"},
     ]},
    # the ArchiMate version on the New model form (D966): ArchiMate 4.0, the one there is for now; nothing is made
    {"name": "new model: the ArchiMate version is 4.0", "smoke": False, "roles": ["super-admin", "model-creator"],
     "refused": {"role": "report-viewer", "open": "#/metamodel", "disabled_or_absent": "+ New model"},
     "steps": [
         {"open": "#/metamodel", "expect": "New model"},
         {"click": "+ New model"},
         {"expect": "ArchiMate version"},
         {"select": "ArchiMate version", "option": "ArchiMate 4.0"},   # a choice of a drop-down: not text on the page
         {"click": "Cancel", "exact": True},
         {"expect_not": "ArchiMate version"},
     ]},
    # models made every way the New model dialog offers (owner, 29 Nov 2026, 18:35: "Model creation scratch derive from
    # library"; D1007), each named self_test_<id> so the end of the run removes it (fixtures.adopt_named); and what is
    # missing said on top with a red pointer, never a grey Create button alone
    {"name": "new model check: what is missing is said on top, with a red pointer", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "nothing is saved: the check is the form's own",
     "steps": [
         {"open": "#/metamodel", "expect": "New model"},
         {"click": "+ New model"},
         {"click": "Create", "exact": True},
         {"expect": "Before it can be created"},
         {"expect_sel": ".ed-problem"},
         {"expect_sel": ".ed-field.bad .ed-pointer"},
         {"expect": "Give it a name"},
         {"fill": "Name", "value": "self_test_{sid} never made"},
         {"click": "Cancel", "exact": True},
     ]},
    {"name": "new model from scratch: on the ArchiMate 4 root", "smoke": False, "roles": ["super-admin"],
     "refused": {"role": "report-viewer", "open": "#/metamodel", "disabled_or_absent": "+ New model"},
     "steps": [
         {"open": "#/metamodel", "expect": "New model"},
         {"click": "+ New model"},
         {"fill": "Name", "value": "self_test_{sid} ui model from scratch"},
         {"select": "Start from", "option": "ArchiMate 4"},
         {"click": "Create", "exact": True, "wait": 2000},
         {"expect": "self_test_{sid} ui model from scratch", "timeout": 60000},
     ]},
    {"name": "new model from the library: with its content", "smoke": False, "roles": ["super-admin"],
     "refused": {"role": "report-viewer", "open": "#/metamodel", "disabled_or_absent": "+ New model"},
     "steps": [
         {"open": "#/metamodel", "expect": "New model"},
         {"click": "+ New model"},
         {"fill": "Name", "value": "self_test_{sid} ui model from the library"},
         {"select": "Start from", "option": "{library_name}"},
         {"choose": "With the data", "optional": True},
         {"click": "Create", "exact": True, "wait": 2000},
         {"expect": "self_test_{sid} ui model from the library", "timeout": 60000},
     ]},
    {"name": "new model derived: a child of the run's model", "smoke": False, "roles": ["super-admin"],
     "refused": {"role": "report-viewer", "open": "#/metamodel", "disabled_or_absent": "+ New model"},
     # from the model's own page: the New model list leaves the self-test's models out (withoutSelfTest), so the run's
     # model is never in its "Start from" (run 6, D1015)
     "steps": [
         {"open": "#/model-admin/{m}", "expect": "Copy with the parent-child link"},
         # the wizards are cards now, each with its own Start… (run 7, D1027): the card's own button
         {"click": "Start…", "exact": True, "within": ".wiz-card:has(h4:text-is(\"Copy with the parent-child link\"))"},
         {"fill": "Name", "value": "self_test_{sid} ui model derived"},
         {"click": "Create", "exact": True, "wait": 2000},
         {"expect": "self_test_{sid} ui model derived", "timeout": 60000},
     ]},
    # refusals in plain words, on top of the pop-up with a red pointer (owner, 29 Nov 2026, 18:52: "Please build as many
    # tests as needed to check error messages"; D1007): each refused by the server before anything is made
    {"name": "a taken model name refused on top: said in words, with a red box", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "nothing is saved: the server refuses the name",
     "steps": [
         {"open": "#/metamodel", "expect": "New model"},
         {"click": "+ New model"},
         {"fill": "Name", "value": "{model_name}"},
         {"select": "Start from", "option": "ArchiMate 4"},
         {"click": "Create", "exact": True, "wait": 1500},
         {"expect_sel": ".ed-problem"},
         {"expect": "already exists"},
         {"expect_not": "UNPROCESSABLE"},
         {"click": "Cancel", "exact": True},
     ]},
    {"name": "a pairing key that is not one refused on top: said in words", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "nothing is saved: the server refuses the key before it calls anywhere",
     "steps": [
         {"open": "#/admin/pairings", "expect": "Site pairings"},
         {"click": "Pair with a site"},
         {"fill": "Name", "value": "self_test_{sid} never paired"},
         {"fill": "The other site's address", "value": "https://example.invalid"},
         {"fill": "Pairing key", "value": "not-a-key"},
         {"click": "Pair", "exact": True, "wait": 1500},
         {"expect_sel": ".ed-problem"},
         {"expect": "not a pairing key"},
         {"click": "Cancel", "exact": True},
     ]},
    {"name": "a greyed button says why: Pair with no name", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "nothing is saved: the button cannot be pressed",
     "steps": [
         {"open": "#/admin/pairings", "expect": "Site pairings"},
         {"click": "Pair with a site"},
         {"expect_sel": ".ed-why"},
         {"expect": "Give the pairing a name first."},
         {"fill": "Name", "value": "self_test_{sid} never paired"},
         {"expect": "Paste the pairing key made on the other site first."},
         {"click": "Cancel", "exact": True},
     ]},
    # a project's own model made every way the project wizard offers (D1007): from scratch, from the library, derived;
    # each added on the wizard's Models step and seen there, then the wizard left (the project itself is made through the
    # API by the same choices: creation_check.py)
    {"name": "new project's model from scratch: Create empty", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "nothing is saved: the wizard is left before the project is made",
     "steps": [
         {"open": "#/projects/new?template=blank", "expect": "Kind of project"},
         {"click": "+ New model…"},
         {"click": "Create empty"},
         {"select": "Its metamodel comes from", "option": "ArchiMate 4"},
         {"fill": "Name", "value": "self_test_{sid} ui project model from scratch"},
         {"click": "Add the model"},
         {"expect": "self_test_{sid} ui project model from scratch"},
         {"click": "Cancel", "exact": True},
     ]},
    {"name": "new project's model from the library: Copy from the library", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "nothing is saved: the wizard is left before the project is made",
     "steps": [
         {"open": "#/projects/new?template=blank", "expect": "Kind of project"},
         {"click": "+ New model…"},
         {"click": "Copy from the library"},
         {"select": "The library model", "option": "{library_name}"},
         {"fill": "Name", "value": "self_test_{sid} ui project model from the library"},
         {"click": "Add the model"},
         {"expect": "self_test_{sid} ui project model from the library"},
         {"click": "Cancel", "exact": True},
     ]},
    {"name": "new project's model derived: Derive and keep the parent-child link", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": "nothing is saved: the wizard is left before the project is made",
     "steps": [
         {"open": "#/projects/new?template=blank", "expect": "Kind of project"},
         {"click": "+ New model…"},
         {"click": "Derive and keep the parent-child link"},
         {"select": "The parent model", "option": "{model_name}"},
         {"fill": "Name", "value": "self_test_{sid} ui project model derived"},
         {"click": "Add the model"},
         {"expect": "self_test_{sid} ui project model derived"},
         {"click": "Cancel", "exact": True},
     ]},
    # a ready-made survey (D890): a draft made in one step, its questions there, then deleted (nothing left behind)
    {"name": "ready-made survey: start one, then delete the draft", "smoke": False, "roles": ["super-admin", "model-creator"],
     "refused": {"role": "architect", "open": "#/surveys", "disabled_or_absent": "Start a draft"},
     "steps": [
         {"open": "#/surveys", "expect": "Surveys"},
         {"click": "Start from a ready-made survey"},
         {"expect": "Digital technology readiness"},
         {"click": "Start a draft", "row": "Data management", "wait": 2000},
         {"remember": "survey", "url": r"#/surveys/([^/?#]+)"},
         {"expect": "Who it is for"},                                   # the designer, as for any new survey
         {"click": "Delete", "exact": True, "wait": 2000},              # the confirm is accepted
         {"expect": "Surveys"},
     ]},
    # TOGAF roles and skill levels beside one's skills (D890): said on My profile, seen by role in the Skills repository,
    # then cleared again
    {"name": "TOGAF skills: on my profile, then by role", "smoke": False, "roles": ["architect"], "refused": None,
     "why_no_refusal": "everyone keeps their own profile",
     "steps": [
         {"open": "#/my-profile", "expect": "TOGAF roles and skill levels"},
         {"choose": "Data Architect", "checked": True},
         {"select": "My level in Data", "option": "3"},
         {"click": "Save my skills", "wait": 1500},
         {"expect": "Your skills are"},                                 # saved (or cleared: a test account has no tags)
         {"expect_sel": 'label:has-text("Data Architect") input:checked'},   # kept ticked once saved
         {"open": "#/my-profile", "expect": "TOGAF roles and skill levels"},
         {"expect_sel": 'label:has-text("Data Architect") input:checked'},   # and after the page is opened again
         # the repository lists the organisation's people (Keycloak): this run signs in with a token, so it is not
         # among them; the view by TOGAF role is opened and shown
         {"open": "#/repository/skills", "expect": "Skills repository"},
         {"click": "By TOGAF role"},
         {"expect_sel": '.cf-view.on:has-text("By TOGAF role")'},
         {"open": "#/my-profile", "expect": "TOGAF roles and skill levels"},
         {"choose": "Data Architect", "checked": False},
         {"select": "My level in Data", "option": "not said"},
         {"click": "Save my skills", "wait": 1500},
         {"expect": "Your skills are"},                                 # saved (or cleared: a test account has no tags)
     ]},
    # the guides: the TOGAF ones listed with their pages, and the zip upload's dialog (opened and closed: the upload
    # itself would change the organisation's library, so the API tests and the rules' tests cover it)
    {"name": "guides: the TOGAF ones listed, the zip dialog", "smoke": False, "roles": ["super-admin"],
     "refused": {"role": "architect", "open": "#/reference-library", "disabled_or_absent": "⬆ Guides as a zip"},
     "steps": [
         {"open": "#/reference-library", "expect": "The TOGAF guides EA Explorer follows"},
         {"click": "The TOGAF guides EA Explorer follows"},
         {"expect": "Architecture Project Management"},
         {"click": "⬆ Guides as a zip", "opens": DIALOG},
         {"expect": "At most 500 files", "within": DIALOG},
         {"click": "Cancel", "exact": True, "within": DIALOG},
         {"open": "#/reference-library?upload=guides", "expect": "At most 500 files"},
         {"click": "Cancel", "exact": True, "within": DIALOG},
     ]},
]

# The project's workspace, a journey a tab (R14.5, batch 1; owner, 25 Nov 2026, 12:12: "Please build both API and screens").
# Each works in the run's own project ({p}, self_test_<id>_3) as its Architect, takes out what it made where the screen
# can, and is refused for the Report Viewer, the project's Stakeholder (the button that would add is not offered).
# A tracking sheet has no delete on its screen: it goes with the run's project. window.confirm is accepted headless.
_RV = "report-viewer"
PROJECT_JOURNEYS: list[dict] = [
    # 19.5 (D1200): the project's own uploads, written from OtherDocs.jsx (ProjectUploads, UploadDialog,
    # ReplaceDialog, VersionsDialog): uploaded, replaced (version 2, the first kept), its versions read, deleted
    {"name": "project uploads: upload a file, replace it, read its versions, delete it", "smoke": False,
     "roles": ["super-admin"],
     "why_no_refusal": "anyone on the project uploads, Stakeholders too (D461, other_uploads.py); replacing and deleting are the uploader's, the Project Admin's, the Lead Architect's or a Super Admin's (the API suite)",
     "steps": [
         {"open": "#/projects/{p}/otherdocs", "expect": "Uploaded by the project"},
         {"click": "⬆ Upload files"},
         {"upload": "input[type=file]", "within": ".ed-dialog", "text": "self-test notes, version 1",
          "name": "self_test_{sid}_{role}.txt"},
         {"fill": "Title", "value": "self_test_{sid} upload {role}", "within": ".ed-dialog"},
         {"click": "Upload", "exact": True, "within": ".ed-dialog"},
         {"expect": "self_test_{sid} upload {role}"},
         {"click": "Replace…", "row": "self_test_{sid} upload {role}"},
         {"upload": "input[type=file]", "within": ".ed-dialog", "text": "self-test notes, version 2",
          "name": "self_test_{sid}_{role}.txt"},
         {"fill": "What changed", "value": "self_test_{sid} v2 {role}", "within": ".ed-dialog"},
         {"click": "Replace", "exact": True, "within": ".ed-dialog"},
         {"click_re": "^2 versions$", "row": "self_test_{sid} upload {role}"},   # {u.versions} versions
         {"expect": "self_test_{sid} v2 {role}", "within": ".ed-dialog"},
         {"click": "Close", "exact": True, "within": ".ed-dialog"},
         {"click": "Delete", "exact": True, "row": "self_test_{sid} upload {role}"},
         {"click": "Delete", "exact": True, "within": ".ed-dialog"},
         {"expect": "self_test_{sid} upload {role} deleted.", "timeout": 15000},   # the screen's own message (it names it)
     ]},
    {"name": "project tasks: add one, change its status, delete it", "smoke": False, "roles": ["architect"],
     "refused": {"role": _RV, "open": "#/projects/{p}/tasks", "disabled_or_absent": "＋ Add", "exact": True},
     "steps": [
         {"open": "#/projects/{p}/tasks", "expect": "a scratchpad, not a plan"},
         {"fill": "A new task", "value": "self_test_{sid} task {role}"},
         {"click": "＋ Add", "exact": True},
         {"expect": "self_test_{sid} task {role}"},
         {"select": "Status of self_test_{sid} task {role}", "option": "Open"},      # Done would leave the active list
         {"click": "🗑", "row": "self_test_{sid} task {role}"},
         {"expect": "Task deleted: self_test_{sid} task {role}"},          # the screen's own message
     ]},
    {"name": "project key questions: ask one, take it out", "smoke": False, "roles": ["architect"],
     "refused": {"role": _RV, "open": "#/projects/{p}/questions", "disabled_or_absent": "+ Add a key question"},
     "steps": [
         {"open": "#/projects/{p}/questions", "expect": "Add a key question"},
         {"click": "+ Add a key question"},
         {"fill": "The question", "value": "self_test_{sid} question {role}"},
         {"click": "Add the question"},
         {"expect": "self_test_{sid} question {role}"},
         {"click": "Remove", "within": '.kq-card:has-text("self_test_{sid} question {role}")'},
         {"expect": "Key question removed"},
     ]},
    {"name": "project standards: add one, find it, take it out", "smoke": False, "roles": ["architect"],
     "refused": {"role": _RV, "open": "#/projects/{p}/standards", "disabled_or_absent": "＋ Add a standard"},
     "steps": [
         {"open": "#/projects/{p}/standards", "expect": "Add a standard"},
         {"click": "＋ Add a standard"},
         {"fill": "Name", "value": "self_test_{sid} standard {role}", "within": ".ed-dialog"},
         {"click": "Save", "exact": True, "within": ".ed-dialog"},
         {"fill": "Search standards", "value": "self_test_{sid} standard"},
         {"expect": "self_test_{sid} standard {role}"},
         {"click": "Take out", "row": "self_test_{sid} standard {role}"},
         {"expect": "Standard self_test_{sid} standard {role} taken out."},
     ]},
    {"name": "project principles: add one, take it out", "smoke": False, "roles": ["architect"],
     "headless_only": True, "why_headless": "taking it out asks window.confirm, which the watched browser leaves to a person",
     "refused": {"role": _RV, "open": "#/projects/{p}/principles", "disabled_or_absent": "＋ Add a principle"},
     "steps": [
         {"open": "#/projects/{p}/principles", "expect": "Add a principle"},
         {"click": "＋ Add a principle"},
         {"fill": "Name", "value": "self_test_{sid} principle {role}", "within": 'article[aria-label="A new principle"]'},
         {"click": "Save", "exact": True, "within": 'article[aria-label="A new principle"]'},
         {"expect": "self_test_{sid} principle {role}"},
         {"click": "Take out", "within": 'article[aria-label="Principle self_test_{sid} principle {role}"]'},
         {"expect": "Principle self_test_{sid} principle {role} taken out of the project."},
     ]},
    {"name": "project organisation: add a person, find them, take them out", "smoke": False, "roles": ["architect"],
     "refused": {"role": _RV, "open": "#/projects/{p}/organisation", "disabled_or_absent": "＋ Add", "exact": True},
     "steps": [
         {"open": "#/projects/{p}/organisation"},
         {"fill": "Name", "value": "self_test_{sid} person {role}"},
         {"fill": "Role on the project", "value": "Reviewer"},
         {"click": "＋ Add", "exact": True},
         {"fill": "Search people and roles", "value": "self_test_{sid} person"},
         {"expect": "self_test_{sid} person {role}"},
         {"click": "▦ By role"}, {"click": "☰ List"},
         {"click": "🗑", "row": "self_test_{sid} person {role}"},
         {"expect": "self_test_{sid} person {role} taken out of the project's organisation."},
     ]},
    # taking a record out is for the project's admins: the Super Admin does it all
    {"name": "project governance: log a decision, open it, take it out", "smoke": False, "roles": ["super-admin"],
     "refused": {"role": _RV, "open": "#/projects/{p}/governance", "disabled_or_absent": "＋ Log a record"},
     "steps": [
         {"open": "#/projects/{p}/governance"},
         {"click": "＋ Log a record"},
         {"fill": "Title", "value": "self_test_{sid} decision {role}", "within": ".ed-dialog"},
         {"click": "Save", "exact": True, "within": ".ed-dialog"},
         {"fill": "Search the log", "value": "self_test_{sid} decision"},
         {"click": "self_test_{sid} decision {role}", "opens": ".ed-dialog"},
         {"click": "Take out", "within": ".ed-dialog"},
         {"expect": "taken out of the governance log."},
     ]},
    {"name": "project stakeholders: add one, open it, take it out", "smoke": False, "roles": ["architect"],
     "headless_only": True, "why_headless": "taking it out asks window.confirm, which the watched browser leaves to a person",
     "refused": {"role": _RV, "open": "#/projects/{p}/stakeholders", "disabled_or_absent": "+ Add a stakeholder"},
     "steps": [
         {"open": "#/projects/{p}/stakeholders", "expect": "Add a stakeholder"},
         {"click": "+ Add a stakeholder", "opens": ".ed-dialog"},
         {"fill": "Name", "value": "self_test_{sid} stakeholder {role}", "within": ".ed-dialog"},
         {"click": "Position", "exact": True, "within": ".ed-dialog"},
         {"select": "Power", "option": "High", "within": ".ed-dialog"},
         {"click": "Save", "exact": True, "within": ".ed-dialog"},
         {"fill": "Search stakeholders", "value": "self_test_{sid} stakeholder"},
         {"click": "self_test_{sid} stakeholder {role}", "opens": ".ed-dialog"},
         {"click": "Take out…", "within": ".ed-dialog"},
         {"expect": "self_test_{sid} stakeholder {role} taken out of the stakeholders"},
     ]},
    {"name": "project canvas: make one, mark it agreed, remove it", "smoke": False, "roles": ["architect"],
     "refused": {"role": _RV, "open": "#/projects/{p}/canvas", "disabled_or_absent": "＋ New canvas"},
     "steps": [
         {"open": "#/projects/{p}/canvas", "expect": "New canvas"},
         {"click": "＋ New canvas"},
         {"fill": "Canvas name", "value": "self_test_{sid} canvas {role}"},
         {"click": "Make the canvas"},
         {"expect": "self_test_{sid} canvas {role}"},
         {"select": "More", "option": "Mark it agreed"},
         {"select": "More", "option": "Remove this canvas"},
         {"expect": "Canvas self_test_{sid} canvas {role} removed."},
     ]},
    {"name": "project journeys: make a journey with a stage, remove it", "smoke": False, "roles": ["architect"],
     "headless_only": True, "why_headless": "taking it out asks window.confirm, which the watched browser leaves to a person",
     "refused": {"role": _RV, "open": "#/projects/{p}/journeys", "disabled_or_absent": "＋ New journey"},
     "steps": [
         {"open": "#/projects/{p}/journeys", "expect": "New journey"},
         {"click": "＋ New journey"},
         {"fill": "Journey name", "value": "self_test_{sid} journey {role}"},
         {"click": "Make the journey"},
         {"expect": "self_test_{sid} journey {role}"},
         {"click": "＋ stage"},
         {"fill": "Stage name", "value": "self_test_{sid} stage {role}"},
         {"click": "Save", "exact": True},
         {"expect": "self_test_{sid} stage {role}"},
         {"select": "More", "option": "Remove this journey"},
         {"expect": "Journey self_test_{sid} journey {role} removed."},
     ]},
    # operating models (Release 17, D1109): one made blank, an item added on the picture, a target state copied from the
    # current one and changed, the two compared, the gap made a task, the operating model removed
    {"name": "project operating models: make one, add an item, a target state, compare, a gap made a task, remove it",
     "smoke": False, "roles": ["architect"],
     "headless_only": True, "why_headless": "taking it out asks window.confirm, which the watched browser leaves to a person",
     "refused": {"role": _RV, "open": "#/projects/{p}/opmodels", "disabled_or_absent": "＋ New operating model"},
     "steps": [
         {"open": "#/projects/{p}/opmodels", "expect": "New operating model"},
         {"click": "＋ New operating model"},
         {"fill": "Operating model name", "value": "self_test_{sid} om {role}"},
         {"select": "Start from", "option": "Blank"},
         {"click": "Make the operating model"},
         {"expect": "self_test_{sid} om {role}"},
         {"click": "＋ add", "exact": True},
         {"fill": "What we promise", "value": "self_test_{sid} promise {role}"},
         {"click": "Save", "exact": True},
         {"expect": "self_test_{sid} promise {role}"},
         {"click": "＋ state", "exact": True},
         {"click": "Add the state"},
         {"expect": "Target state"},
         {"click": "＋ add", "exact": True},
         {"fill": "What we promise", "value": "self_test_{sid} target {role}"},
         {"click": "Save", "exact": True},
         {"expect": "self_test_{sid} target {role}"},
         {"select": "Compare with", "option": "Current state"},
         {"expect": "Make tasks of the chosen gaps"},
         {"choose": "every gap", "checked": True},
         {"click": "Make tasks of the chosen gaps"},
         {"expect": "made from the gaps"},
         {"select": "More", "option": "Remove this operating model"},
         {"expect": "Operating model self_test_{sid} om {role} removed."},
     ]},
    # Monte Carlo (Release 14.7, D962, MC-U10): a study made, a range typed, saved, run (EA Explorer's engine), deleted
    {"name": "project Monte Carlo: make a study, add a range, run it, delete it", "smoke": False, "roles": ["architect"],
     "headless_only": True, "why_headless": "deleting the study asks window.confirm, which the watched browser leaves to a person",
     "refused": {"role": _RV, "open": "#/projects/{p}/montecarlo", "disabled_or_absent": "+ A new study"},
     "steps": [
         {"open": "#/projects/{p}/montecarlo", "expect": "risk scale"},
         {"click": "+ A new study"},
         {"fill": "Name", "value": "self_test_{sid} mc {role}"},
         {"select": "What it answers", "option": "Roadmap confidence"},
         {"click": "Make the study"},
         {"expect": "The inputs"},
         {"click": "+ Add a work package"},
         {"fill": "Work package", "value": "self_test_{sid} package {role}"},
         {"fill": "Low", "value": "2"},
         {"fill": "Most likely", "value": "3"},
         {"fill": "High", "value": "6"},
         {"click": "Save", "exact": True},
         {"expect": "is saved"},
         {"click": "▶ Run"},
         {"expect": "Half the runs end by", "timeout": 60000},
         {"expect": "The figures as CSV"},
         {"click": "Delete the study…"},
         {"open": "#/projects/{p}/montecarlo", "expect": "A new study"},
         {"expect_not": "self_test_{sid} mc {role}"},
     ]},
    {"name": "project calendar: add an event, open it, delete it", "smoke": False, "roles": ["architect"],
     "refused": {"role": _RV, "open": "#/projects/{p}/calendar", "disabled_or_absent": "＋ Event"},
     "steps": [
         {"open": "#/projects/{p}/calendar", "expect": "Today"},
         {"click": "＋ Event", "opens": ".ed-dialog"},
         {"fill": "Topic", "value": "self_test_{sid} event {role}", "within": ".ed-dialog"},
         {"click": "Save", "exact": True, "within": ".ed-dialog"},
         {"click": "self_test_{sid} event {role}", "opens": ".ed-dialog"},
         {"click": "Delete", "exact": True, "within": ".ed-dialog"},
         {"expect": "self_test_{sid} event {role} deleted."},
         {"click": "Week", "exact": True}, {"click": "Month", "exact": True},
     ]},
    {"name": "project tracking sheet: make one, add a row, download it", "smoke": False, "roles": ["architect"],
     "refused": {"role": _RV, "open": "#/projects/{p}/sheets", "disabled_or_absent": "＋ New sheet"},
     "steps": [
         {"open": "#/projects/{p}/sheets", "expect": "Tracking sheets"},
         {"click": "＋ New sheet", "opens": ".ed-dialog"},
         {"fill": "Name", "value": "self_test_{sid} sheet {role}", "within": ".ed-dialog"},
         {"fill": "Columns", "value": "Name, Owner", "within": ".ed-dialog"},
         {"click": "Make it", "exact": True, "within": ".ed-dialog"},
         {"click": "＋ Row"},                                                # the new sheet opens by itself
         {"download": "⬇ Excel"},
         {"click": "‹ All sheets"},
         {"expect": "self_test_{sid} sheet {role}"},
     ]},
    # tabs that show and download: a light action each, as any member does
    {"name": "project tabs that show: the report's CSV, the library's search, a phase opened",
     "smoke": False, "roles": ["architect", "report-viewer"],
     "why_no_refusal": "each only reads or downloads; the project's members may all read it",
     "steps": [
         {"open": "#/projects/{p}/report", "expect": "CSV"},
         {"click": "⬇ CSV (opens in Excel)", "exact": True},   # made in the page (run 14: no download event headless)
         # "Search the library" is the search box's placeholder, never text on the page: the open waited 60 s for it
         # (runs 15 and 16); the fill below waits for the box
         {"open": "#/projects/{p}/library"},
         {"fill": "Search the library", "value": "self_test"},
         {"open": "#/projects/{p}", "expect": "Preliminary"},
         {"click": "Preliminary", "optional": True},
         {"open": "#/projects/{p}/base"}, {"click": "Fit", "exact": True},
         {"open": "#/projects/{p}/archrepo"}, {"click": "Foundation architectures"},
         {"open": "#/projects/{p}/business"}, {"select": "Model", "option": "*"},
         # a Report Viewer has no "Add a link" (run 15): it is clicked where it is there
         {"open": "#/projects/{p}/library/reference"}, {"click": "🔗 Add a link", "optional": True}, {"press": "Escape", "wait": 600},
     ]},
]
# a project's tabs no journey opened in run 12 (owner, 25 Nov 2026, 17:01: "Yes please build 1 and 2"): a choice made, a
# section opened for a change and cancelled, a phase opened, the other documents downloaded; nothing saved
# the charter's sections are changed by the Project Admin or the Lead Architect (governance.charter: may_edit is "admin"):
# an Architect sees no "✎ Change" (runs 15 and 16), so the Super Admin opens one and cancels it
PROJECT_JOURNEYS.append(
    {"name": "project tabs that show the charter: a section opened for a change and cancelled", "smoke": False,
     "roles": ["super-admin"],
     "why_no_refusal": "it opens and cancels: nothing is saved; who may change the charter is the API's check",
     "steps": [{"open": "#/projects/{p}/charter"}, {"click": "✎ Change"}, {"click": "Cancel", "exact": True, "optional": True}]})
PROJECT_JOURNEYS.append(
    {"name": "project tabs that show more: choose, open a change and cancel, a phase, download", "smoke": False,
     "roles": ["architect"], "why_no_refusal": "it chooses, opens and cancels: nothing is saved; who may open each tab is the "
                                               "page sweep's check",
     "steps": [
         {"open": "#/projects/{p}/analysis"}, {"select": "Source (baseline)", "option": "*"},
         {"open": "#/projects/{p}/home"}, {"click": "Preliminary", "optional": True},
         {"open": "#/projects/{p}/otherdocs"}, {"download": "Download", "exact": True, "optional": True},
         {"open": "#/projects/{p}/content"}, {"click": "＋", "exact": True}, {"press": "Escape", "wait": 600},
         {"open": "#/projects/{p}/views"}, {"click": "VP-05", "optional": True},
     ]})
JOURNEYS += PROJECT_JOURNEYS


# The rest of the screens (R14.5.7 to R14.5.18; owner, 25 Nov 2026, 14:12: "build all i will test everything in one go"):
# a journey an area that does at least one real thing on each screen a person may do there without changing what others
# see: search, filter, switch a view, open a part, open a dialog and close it unsaved (Escape), download. Nothing is
# saved; nothing that stops, restarts, restores, deletes or switches is pressed (those are listed, D924). The labels are
# the controls the run of 25 Nov 2026 11:25 recorded on each screen.
def _look(route: str, *acts: dict) -> list[dict]:
    """Opens a screen and does what it is given there."""
    return [{"open": route}, *acts]


def _dialog(words: str) -> list[dict]:
    """Opens a dialog with a button and closes it unsaved."""
    return [{"click": words}, {"press": "Escape", "wait": 600}]


_READS = "it searches, filters, opens and closes without saving: nothing another person sees changes; who may open each " \
         "page is the page sweep's check"
AREA_JOURNEYS: list[dict] = [
    {"name": "system admin, people and access: find, filter, open and close", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": _READS,
     "steps": [
         *_look("#/admin/users", {"fill": "Search name, user name or email", "value": "self-test"}),
         *_look("#/admin/users/people", {"fill": "Search name, user name or email", "value": "self-test"}),
         *_look("#/admin/users/mapping", {"select": "Map a Keycloak role or a directory group", "option": "Directory group"}),
         *_look("#/admin/machine-access", {"click": "Show revoked and expired"}),
         *_look("#/admin/machine-access/all", {"click": "Show revoked and expired"}),
         *_look("#/admin/machine-access/mine", {"click": "Show revoked and expired"}),
         *_look("#/admin/machine-access/service-accounts"), *_dialog("New service account"),
         *_look("#/admin/self-test/fixtures", {"click": "All runs"}),
         *_look("#/admin/self-test/harness", {"click": "architect", "exact": True}),
     ]},
    {"name": "system admin, running the installation: look, measure, filter", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": _READS,
     "steps": [
         *_look("#/admin/containers", {"click": "Show stopped"}),
         *_look("#/admin/containers/properties", {"click": "Show stopped"}),
         *_look("#/admin/containers/logs", {"click": "Show stopped"}),
         *_look("#/admin/containers/files", {"click": "Show stopped"}),
         *_look("#/admin/containers/terminal", {"click": "Show stopped"}),
         *_look("#/admin/jobs", {"click": "Priorities"}),
         *_look("#/admin/health", {"click": "Check again"}),
         *_look("#/admin/logs", {"fill": "Words or a request id", "value": "self_test"}),
         *_look("#/admin/db-maintenance", {"click": "What a tidy would do"}),
         *_look("#/admin/optimisation", {"click": "Measure now"}),
         *_look("#/admin/quality", {"click": "Which models are measured"}),
         *_look("#/admin/footprint", {"fill": "Label", "value": "self_test_{sid}"}),
         *_look("#/admin/sizing", {"fill": "People at once", "value": "20"}),
         {"open": "#/admin/estate/logical", "expect": "Download SVG"}, {"download": "Download SVG"},
         {"open": "#/admin/estate/physical", "expect": "Download SVG"}, {"download": "Download SVG"},
         *_look("#/admin/alerts"), *_dialog("Plan a downtime…"),
         *_look("#/admin/updates"), *_dialog("Change…"),
     ]},
    {"name": "system admin, settings and tools: find, choose, download", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": _READS,
     "steps": [
         *_look("#/admin"), *_dialog("Start…"),
         *_look("#/admin/commands", {"fill": "Find a command", "value": "backup"}),
         *_look("#/admin/commands/commands", {"fill": "Find a command", "value": "test"}),
         *_look("#/admin/commands/history", {"click": "Transcript"}),
         *_look("#/admin/backups", {"fill": "Search by tag, name or who", "value": "self_test"}),
         *_look("#/admin/branding", {"download": "Download CSS"}),
         *_look("#/admin/settings-transfer", {"choose": "System settings"}),
         # Setup shows the deploy page in a frame (D1028): its own tests are services/web/tests/deploy_page.test.mjs
         # (opened, then the page itself opened in a tab of its own: something done there, as every screen here, D1030)
         {"open": "#/admin/setup"}, {"click": "in a tab of its own", "wait": 800},
         {"expect_sel": "iframe.setup-deploy-frame"},
         *_look("#/admin/sql", {"fill": "SQL", "value": "SELECT 1"}),
         {"open": "#/documentation/readme", "expect": "Print or save as PDF"}, {"download": "⬇ Download"},
         {"open": "#/documentation/capabilities", "expect": "Print or save as PDF"}, {"download": "⬇ Download"},
         {"open": "#/documentation/command-line-help", "expect": "Print or save as PDF"}, {"download": "⬇ Download"},
         *_look("#/farm"), *_dialog("Add a site"),
         *_look("#/farm/connect"), *_dialog("+ Add an instance"),
     ]},
    {"name": "a model's tabs: filter, find, switch the view", "smoke": False, "roles": ["model-admin"],
     "why_no_refusal": _READS,
     "steps": [
         *_look("#/metamodel/{m}/types", {"fill": "Filter entity types", "value": "Application"}),
         *_look("#/metamodel/{m}/rels", {"click": "Only types in use"}),
         *_look("#/metamodel/{m}/reports", {"fill": "Find a report", "value": "capability"}),
         *_look("#/metamodel/{m}/views", {"fill": "Filter views, concerns or stakeholders", "value": "capability"}),
         *_look("#/metamodel/{m}/views/standard", {"fill": "Filter views, concerns or stakeholders", "value": "application"}),
         *_look("#/metamodel/{m}/views/custom", {"fill": "Filter the custom views", "value": "self_test"}),
         *_look("#/metamodel/{m}/tags", {"fill": "Tag name, e.g. Baseline 2026", "value": "self_test_{sid} not saved"}),
         *_look("#/metamodel/{m}/backups", {"fill": "Why, e.g. before reorganising capabilities", "value": "not saved"}),
         *_look("#/metamodel/{m}/graph", {"fill": "Put an entity in the middle...", "value": "Self-test"}),
         *_look("#/metamodel/{m}/hierarchy", {"click": "Fit", "exact": True}),
         *_look("#/metamodel/{m}/diagram", {"click": "Free layout"}),
         *_look("#/metamodel/{m}/designer", {"click": "Copy the address"}),
         *_look("#/metamodel/{m}/odata", {"click": "Copy the address"}),
         *_look("#/metamodel/{m}/import", {"click": "⬆ Take data out"}),
         *_look("#/metamodel/{m}/quality", {"click": "Settings, weights and rules"}),
         *_look("#/metamodel/{m}/kpis", {"click": "Entities by type"}),
         *_look("#/metamodel/{m}/merge", {"choose": "Without data"}),
         # "Force it" shows only with a version to push, as on the model's own pushdown (run 17: none to push)
         *_look("#/metamodel/{m}/pushdown", {"choose": "Force it", "optional": True}),
         *_look("#/metamodel/{m}/metamodel"), *_dialog("+ Entity type"),
         *_look("#/metamodel/{m}/checks", {"click": "Application Component"}),
         *_look("#/metamodel/{m}/grid", {"select": "Grid of", "option": "Relationships"}),
     ]},
    {"name": "model admin and the model lists: find, filter, open and close", "smoke": False, "roles": ["model-admin"],
     "why_no_refusal": _READS,
     "steps": [
         *_look("#/metamodel", {"fill": "Search name, description, owner, industry", "value": "self_test"}),
         *_look("#/metamodel/hierarchy", {"fill": "Search name, description, owner, industry", "value": "self_test"}),
         *_look("#/metamodel/drafts", {"click": "Sent back"}),
         *_look("#/model-admin/list", {"fill": "Search name, description, owner, industry", "value": "self_test"}),
         *_look("#/model-admin/hierarchy", {"click": "Fit", "exact": True}),
         *_look("#/model-admin/drafts", {"click": "Rejected"}),
         *_look("#/model-admin/wizards"), *_dialog("Start…"),
         *_look("#/model-admin/{m}"), *_dialog("Start…"),
         *_look("#/model-admin/{m}/wizards"), *_dialog("Start…"),
         *_look("#/model-admin/{m}/tags", {"fill": "Tag name, e.g. Baseline 2026", "value": "self_test_{sid} not saved"}),
         *_look("#/model-admin/{m}/backups", {"fill": "Why, e.g. before reorganising capabilities", "value": "not saved"}),
         *_look("#/model-admin/{m}/merge", {"choose": "Without data"}),
         *_look("#/model-admin/{m}/pushdown", {"choose": "Force it", "optional": True}),   # only with a version to push
         *_look("#/model-admin/{m}/metamodel", {"fill": "Find an entity by name", "value": "Self-test"}),
     ]},
    {"name": "the repository, search, governance, notifications and the service desk: find and filter", "smoke": False,
     "roles": ["super-admin"], "why_no_refusal": _READS,
     "steps": [
         *_look("#/search", {"fill": "Name, ID, description, tag or any value", "value": "self_test"}, {"click": "Search", "exact": True}),
         *_look("#/work", {"fill": "Search", "value": "self_test"}, {"click": "☰ List"}),
         *_look("#/archive", {"click": "Show the deleted ones too"}),
         *_look("#/change-log", {"fill": "Search item, model, user or value", "value": "self_test"}),
         *_look("#/compare/gaps", {"fill": "Filter by name", "value": "self_test"}),
         *_look("#/enterprise-library", {"fill": "Search the library", "value": "self_test"}),
         *_look("#/principles", {"fill": "Search principles", "value": "self_test"}, {"click": "Expand all"}),
         *_look("#/governance"), *_dialog("＋ Log an ADR"),
         *_look("#/discovery-projects"), *_dialog("＋ Set up a discovery project"),
         *_look("#/mcp", {"click": "Copy", "exact": True}),
         *_look("#/mcp/connect", {"click": "Copy", "exact": True}),
         *_look("#/mcp/tools", {"fill": "Find a tool", "value": "model"}),
         *_look("#/repository/calendar", {"click": "Week", "exact": True}),
         *_look("#/repository/capability", {"fill": "Find", "value": "self_test"}),
         *_look("#/repository/compliance", {"fill": "Find", "value": "self_test"}),
         *_look("#/repository/decisions", {"fill": "Find", "value": "self_test"}),
         *_look("#/repository/people", {"fill": "Find", "value": "self_test"}),
         *_look("#/repository/sheets", {"click": "Vendor contracts", "optional": True}),
         *_look("#/notifications", {"fill": "Search", "value": "self_test"}),
         *_look("#/notifications/tasks", {"fill": "Search", "value": "self_test"}),
         *_look("#/notifications/received", {"fill": "Search, or a number", "value": "self_test"}),
         *_look("#/notifications/sent", {"fill": "Search, or a number", "value": "self_test"}),
         *_look("#/notifications/new", {"fill": "Subject", "value": "self_test_{sid} not sent"}),
         *_look("#/service-desk/all", {"fill": "Words or REQ-number", "value": "self_test"}),
         *_look("#/service-desk/mine", {"fill": "Words or REQ-number", "value": "self_test"}),
         *_look("#/service-desk/queue", {"fill": "Words or REQ-number", "value": "self_test"}),
         *_look("#/project-admin/principles", {"fill": "Search principles", "value": "self_test"}),
         *_look("#/project-admin/bases", {"click": "☰ List"}),
         *_look("#/project-admin/template-setup", {"fill": "Find by name", "value": "Vision"}),
         *_look("#/project-admin/libprojects"), *_dialog("＋ Make a project a library project…"),
         *_look("#/project-library"), *_dialog("＋ Make a project a library project…"),
         *_look("#/project-admin/templates", {"click": "Open", "exact": True}),
         # the models step opened (run 15: no "Kind of project" drop-down found on the new project's page)
         # #/projects/new is the gallery of kinds of project; the wizard is a kind's (run 16: no "+ Select existing models")
         {"open": "#/projects/new?template=blank", "expect": "Kind of project"}, {"click": "+ Select existing models"},
         {"press": "Escape", "wait": 600},
         *_look("#/projects", {"fill": "Search", "value": "self_test"}, {"click": "☰ List"}),
         *_look("#/admin/operations", {"click": "People", "exact": True}),
         *_look("#/admin/mounts", {"click": "Look into"}),
         *_look("#/mcp/activity", {"select": "Last", "option": "30 days"}),
         *_look("#/repository/board", {"fill": "User name", "value": "self-test not added"}),
         *_look("#/service-desk/ask", {"click": "Something else"}),
     ]},
]


def in_parts(journeys: list[dict], screens: int = 4) -> list[dict]:
    """Each journey cut into parts of a few screens each (owner, 25 Nov 2026, 16:20: "add more test cases to acheive
    this goal"): a step that fails ends only its own part, so the screens after it are still opened and counted (run 12
    lost most of its 48 uncovered screens that way). A part starts at an open step; it keeps the journey's roles, smoke
    and why_no_refusal, and its name says which part it is."""
    out: list[dict] = []
    for j in journeys:
        parts: list[list[dict]] = []
        for st in j["steps"]:
            if "open" in st and (not parts or sum("open" in x for x in parts[-1]) >= screens):
                parts.append([])
            if not parts:
                parts.append([])
            parts[-1].append(st)
        for i, steps in enumerate(parts, start=1):
            name = j["name"] if len(parts) == 1 else f"{j['name']} (part {i} of {len(parts)})"
            out.append({**j, "name": name, "steps": steps})
    return out


# the screens no journey opened in run 12 (25 Nov 2026, 13:42; owner, 17:01: "Yes please build 1 and 2"), each with one
# thing done that saves nothing: a plan shown that runs nothing, a form opened and cancelled, a row added unsaved, a choice
# made in a drop-down (a project's tabs: PROJECT_JOURNEYS). Left for later: the people tabs (a role ticked saves at once), the console (it opens a
# shell), sign-off (it sends for approval), the settings forms whose fields have no label of their own.
AREA_JOURNEYS += [
    {"name": "system admin, the rest: plan, add unsaved, open and cancel", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": _READS,
     "steps": [
         *_look("#/admin/security", {"click": "Add an address"}),
         *_look("#/farm/deploy", {"click": "Show the plan (runs nothing)"}),
         *_look("#/maturity", {"click": "＋ New assessment"}, {"click": "Cancel", "exact": True}),
         *_look("#/service-desk/catalogue", {"click": "Change", "exact": True}, {"press": "Escape", "wait": 600}),
     ]},
    # the project library's page, which no journey opened in run 16 (owner, 26 Nov 2026: "add more cases to get to 90%"):
    # a library opened. Not here: system, application, scaling, secrets and the console, whose every control changes a
    # setting, restarts, rotates or opens a shell (a screen with controls counts only when one is used, R14.5.1)
    {"name": "the project content library: a library opened", "smoke": False, "roles": ["super-admin"],
     "why_no_refusal": _READS,
     "steps": [*_look("#/project-admin/library", {"click": "Open", "exact": True})]},
]
AREA_JOURNEYS = in_parts(AREA_JOURNEYS)
JOURNEYS += AREA_JOURNEYS
# the project journeys that only look are cut into parts too (run 14: the report's CSV failed and the six tabs after it in the
# same journey were never opened)
JOURNEYS[:] = [x for j in JOURNEYS for x in (in_parts([j]) if j["name"].startswith("project tabs that show") else [j])]


# every wizard of Model admin and Project admin offers the run's model or project in its "Run it on" list (owner, 4 Dec
# 2026, 15:42: "are there tests for every project and model wizard like imprive data quality, right now model list is
# coming empty in drop down"; D1098): each its own journey, so one empty list fails only its own wizard, named with the
# wizard's title first so each has its own key (D1100). Opened and closed: nothing runs. MODEL_WIZARD_TITLES and PROJECT_WIZARD_TITLES are kept in step with services/web/src/wizardLists.js by a
# test (the wizards a project model may run; the library's own and the drafts' are on library models, not the run's)
MODEL_WIZARD_TITLES = ['Copy without the link', 'Copy with the parent-child link', 'Split part of a model into a new one', 'Send for merge into the parent', 'Review merge requests', 'Propagate changes from the parent', 'Propagate to a child', 'Improve data quality', 'Load data into a model', 'Collect data from people', 'Plan the migration from gaps', 'Extend from another model', 'Upgrade to another framework', 'Lock or unlock', 'Freeze or unfreeze', 'Tag a model now', 'Restore a tag', 'Archive or reactivate', 'Delete a model', 'Promote to the library', 'Hand over a model', 'Detach or reparent', 'Download a model', 'Download a metamodel']
PROJECT_WIZARD_TITLES = ['✎ Edit a project', 'Finish a project', 'Derive a new project', 'Make a project a library project', 'Save a project as a template', 'Architecture compliance review', "Build a project's repository now"]
for _t in MODEL_WIZARD_TITLES:
    JOURNEYS.append({"name": f"{_t}: the model admin wizard offers the run's model", "smoke": False, "roles": ["super-admin"],
                     "why_no_refusal": _READS, "steps": [
                         {"open": "#/model-admin/wizards", "expect": _t},
                         {"click": "Start…", "exact": True, "within": f'.wiz-card:has(h4:text-is("{_t}"))'},
                         {"select": "Run it on", "option": "{model_name}"},
                         {"press": "Escape", "wait": 600}]})
for _t in PROJECT_WIZARD_TITLES:
    JOURNEYS.append({"name": f"{_t}: the project admin wizard offers the run's project", "smoke": False, "roles": ["super-admin"],
                     "why_no_refusal": _READS, "steps": [
                         {"open": "#/project-admin", "expect": _t},
                         {"click": "Start…", "exact": True, "within": f'.wiz-card:has(h4:text-is("{_t}"))'},
                         {"select": "Run it on", "option": "{project_name}"},
                         {"press": "Escape", "wait": 600}]})

# The risky suite's journeys (D927; owner, 25 Nov 2026, 16:37: "they will run if and only if someone in full test enables
# risky option. This will be for both UI and api"): only in a run with --risky (journeys() leaves them out otherwise).
# They press what the other journeys never press (Delete, the restores page), on the run's own model or on what is older
# than ten years; never a restart, a full restore or the secrets. Each asks window.confirm, so headless only.
_RISKY_WHY = "it deletes, after a confirm the watched browser leaves to a person"
RISKY_JOURNEYS: list[dict] = [
    {"name": "risky model backup: made, pinned, unpinned and deleted on its page", "smoke": False, "risky": True,
     "roles": ["model-admin"], "why_no_refusal": "the API's risky suite checks the same deletion refused",
     "headless_only": True, "why_headless": _RISKY_WHY,
     "steps": [
         {"open": "#/metamodel/{m}/backups", "expect": "Back up now"},
         {"fill": "Why, e.g. before reorganising capabilities", "value": "self_test_{sid} risky"},
         {"click": "Back up now"},
         {"expect": "self_test_{sid} risky", "wait": 2000},
         {"click": "Pin", "exact": True, "row": "self_test_{sid} risky"},
         {"click": "Unpin", "exact": True, "row": "self_test_{sid} risky"},
         {"click": "Delete", "exact": True, "row": "self_test_{sid} risky"},
         {"expect_not": "self_test_{sid} risky", "wait": 1500},
     ]},
    {"name": "risky logs clean-up: those older than ten years deleted from the command centre", "smoke": False, "risky": True,
     "roles": ["super-admin"], "why_no_refusal": "the API's risky suite checks the same deletion refused",
     "headless_only": True, "why_headless": _RISKY_WHY,
     "steps": [
         {"open": "#/admin/commands/schedules", "expect": "Clean up now"},
         {"fill": "days", "value": "3650", "row": "Logs older than"},
         {"click": "Delete", "exact": True, "row": "Logs older than"},
         {"expect": "Logs:", "wait": 3000},
     ]},
    {"name": "risky restores page: opened", "smoke": False, "risky": True, "roles": ["super-admin"],
     "why_no_refusal": _READS,
     "steps": [{"open": "#/admin/restores"}]},
]
JOURNEYS += RISKY_JOURNEYS

# what a journey needs from the run's fixtures, by the placeholders its steps use: left out when the run has none
NEEDS = {"project": ("{p}", "{project_name}"), "view": ("{view}", "{view_name}"), "other_model": ("{other}", "{other_name}"),
         "library_name": ("{library_name}",)}


def data_folder() -> Path:
    """The test data (testbench/data, D580): EAX_TEST_DATA in the test runner (/testdata), else this checkout's."""
    env = os.environ.get("EAX_TEST_DATA", "").strip()
    if env:
        return Path(env)
    if Path("/testdata/manifest.json").is_file():
        return Path("/testdata")
    here = Path(__file__).resolve().parents
    return here[4] / "testbench" / "data" if len(here) > 4 else Path("/testdata")   # in a container: /app/eax/testing


def data_bytes(name: str) -> bytes:
    """A test data file by its manifest key ("deliveries/good.xlsx")."""
    p = (data_folder() / name).resolve()
    if data_folder().resolve() not in p.parents:
        raise ValueError(f"{name}: not in the test data folder")
    return p.read_bytes()


def fill_text(s: str, ids: dict[str, str], role: str) -> str:
    """A journey's text with the run's ids filled in."""
    vals = {"sid": ids.get("sid", ""), "m": ids.get("model", ""), "p": ids.get("project", ""), "other": ids.get("other_model", ""),
            "other_name": ids.get("other_name", ""), "view": ids.get("view", ""), "view_name": ids.get("view_name", ""),
            "entity": ids.get("entity", ""), "model_name": ids.get("model_name", ""), "project_name": ids.get("project_name", ""),
            "role": role, "dup": ids.get("dup", "Self-test duplicate"), "library_name": ids.get("library_name", "")}
    for k, v in vals.items():
        s = s.replace("{" + k + "}", v)
    return s


def key(j: dict) -> str:
    """What --journey takes for a journey: its name up to the colon ("model content", "drawn view"). Unique (unit tested)."""
    head = j["name"].split(":")[0].strip()
    part = re.search(r" \(part \d+ of \d+\)$", j["name"])          # an area journey's parts (in_parts): each its own key
    return head + (part.group(0) if part else "")


def missing(j: dict, ids: dict[str, str]) -> list[str]:
    """The fixtures a journey needs that this run has not got (a project, a drawn view, the child model)."""
    text = str(j["steps"]) + str(j.get("refused") or "")
    return [k for k, marks in NEEDS.items() if any(x in text for x in marks) and not ids.get(k)]


def role_plan(j: dict, role: str = "", smoke: bool = False) -> list[tuple[str, bool]]:
    """Who a journey runs as (D583): [(role, refused)]. Every allowed role and then the one refused; smoke the first
    allowed role only; with --role, that role (refused when it may not, skipped when the journey refuses nobody)."""
    if role:
        if role in j["roles"] or (role == "super-admin" and not j.get("refused")):
            return [(role, False)]
        ref = j.get("refused")
        return [(role, True)] if ref else []
    if smoke:
        return [(j["roles"][0], False)]
    out = [(r, False) for r in j["roles"]]
    if j.get("refused"):
        out.append((j["refused"]["role"], True))
    return out


def journeys(ids: dict[str, str], role: str = "", only: list[str] | None = None, smoke: bool = False,
             watch: bool = False) -> list[dict]:
    """The journeys to run: [{name, role, steps, refused, headless_only, …}], one per role of role_plan, filled.
    Journeys needing a fixture the run has not got are left out. watch=True leaves out the headless ones and puts the
    data files in (base64), as the admin's browser cannot read them."""
    out = []
    for j in JOURNEYS:
        if smoke and not j["smoke"]:
            continue
        if j.get("risky") and not ids.get("risky"):  # the risky suite only when the run asks for it (D927)
            continue
        if only and not any(o.lower() in j["name"].lower() for o in only):
            continue
        if watch and j.get("headless_only"):
            continue
        if missing(j, ids):
            continue
        plan = role_plan(j, role, smoke)
        allowed = [r for r, refused in plan if not refused]
        for r, refused in plan:
            if refused:
                ref = dict(j["refused"], role=r)
                name = f"{j['name']} (refused)" if role else f"{j['name']}: refused to {r}"
                out.append({"name": name, "role": r, "refusal": _fill_obj(ref, ids, r), "steps": []})
                continue
            steps = [_fill_obj(s, ids, r) for s in j["steps"]]
            if watch:
                steps = [_with_data(s) for s in steps]
            out.append({"name": j["name"] + ("" if len(allowed) == 1 else f" as {r}"), "role": r, "steps": steps,
                        "headless_only": j.get("headless_only", False), "guard": j.get("guard", "")})
    return out


def _with_data(s: dict) -> dict:
    if "upload" in s and s.get("data"):
        try:
            return {**s, "b64": base64.b64encode(data_bytes(s["data"])).decode()}
        except (OSError, ValueError, IndexError):      # no test data folder: the step then says the file is missing
            return s
    return s


def _fill_obj(o, ids, role):
    if isinstance(o, str):
        return fill_text(o, ids, role)
    if isinstance(o, dict):
        return {k: _fill_obj(v, ids, role) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_fill_obj(v, ids, role) for v in o]
    return o


def skipped_in_browser() -> list[str]:
    """The journeys the watched-in-your-browser mode leaves out, with why (shown on the report)."""
    return [f"{j['name']}: {j['why_headless']}" for j in JOURNEYS if j.get("headless_only")]


# ---------------------------------------------------------------- the real settings an admin journey changes (D583)
def admin_snapshot(call: Callable[..., tuple]) -> dict:
    """The banner and the schedules as they are, before the admin journey changes them. call(method, path, body=None)
    gives (status, answer) as a Super Admin."""
    _st, b = call("GET", "/api/v1/admin/banner")
    _st2, sc = call("GET", "/api/v1/admin/commands/schedules")
    return {"banner": (b or {}).get("banner") if isinstance(b, dict) else None,
            "schedules": [x.get("id") for x in ((sc or {}).get("schedules") or [])] if isinstance(sc, dict) else []}


BANNER_FIELDS = ("text", "link", "link_text", "level", "audience", "dismissible", "starts", "ends")


def admin_restore(call: Callable[..., tuple], before: dict, sid: str) -> list[str]:
    """Puts the banner back as it was and removes any schedule the journey made (named self_test_<id>). Returns what
    it did, for the log. Never touches a schedule that was there before."""
    done: list[str] = []
    _st, b = call("GET", "/api/v1/admin/banner")
    now = (b or {}).get("banner") if isinstance(b, dict) else None
    was = before.get("banner")
    if was and (not now or {k: now.get(k) for k in BANNER_FIELDS} != {k: was.get(k) for k in BANNER_FIELDS}):
        call("PUT", "/api/v1/admin/banner", {k: was.get(k) for k in BANNER_FIELDS if was.get(k) is not None})
        done.append("banner put back")
    elif not was and now and str(now.get("text", "")).startswith(f"self_test_{sid}"):
        call("DELETE", "/api/v1/admin/banner")
        done.append("the self-test banner cleared")
    _st2, sc = call("GET", "/api/v1/admin/commands/schedules")
    for x in ((sc or {}).get("schedules") or []) if isinstance(sc, dict) else []:
        if x.get("id") not in before.get("schedules", []) and str(x.get("name", "")).startswith(f"self_test_{sid}"):
            call("POST", f"/api/v1/admin/commands/schedules/{x['id']}/remove", {})
            done.append(f"schedule {x.get('name')} removed")
    return done


# ---------------------------------------------------------------- running a journey with Playwright (headless)

_CLICKABLE = "button, a, [role=tab], [role=button], [role=option], summary, label"
_ROWS = "tr, li, fieldset, .chip"
_DRAWIO = ("const ui = window.eaxEditorUi, g = ui.editor.graph, m = g.getModel();"
           " const a = (c, n) => c && c.value && c.value.getAttribute ? c.value.getAttribute(n) : null;"
           " const F = (id) => ui.eax.findEntity(id), R = (id) => ui.eax.findRelationship(id);"
           " const cells = () => Object.values(m.cells);"
           " const txt = (c) => String(g.convertValueToString(c) || '').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').trim();")


def _visible(loc):
    try:
        return loc.is_visible()
    except Exception:  # noqa: BLE001
        return False


def _root(page, s: dict):
    """Where a step looks: the page, the last visible pop-up ("within"), or the row holding a text ("row"). A pop-up or
    a row is waited for, as a click waits for its button (R3.14: "Schedule made" showed, but the new row was not in the
    list yet, and the step gave up at once): up to the step's timeout, 3 seconds for an optional step."""
    if not (s.get("within") or s.get("row")):
        return page
    end = time.time() + (3 if s.get("optional") else int(s.get("timeout", 20000)) / 1000)
    while True:
        if s.get("within"):
            loc = page.locator(s["within"])
            for i in reversed(range(min(loc.count(), 10))):
                if _visible(loc.nth(i)):
                    return loc.nth(i)
        else:
            loc = page.locator(_ROWS).filter(has_text=s["row"])
            for i in range(min(loc.count(), 20)):
                if _visible(loc.nth(i)):
                    return loc.nth(i)
        if time.time() > end:
            return None
        page.wait_for_timeout(300)


def _modal(page):
    """The open pop-up dialog (EA Explorer's Modal, drawn last on the page), or None. While one is open the page behind
    it cannot be clicked, so a step's button, choice or field is looked for in it first (the laptop's full run, 12 Nov
    2026: a project page's own Save or a label with the same words came before the iteration dialog's)."""
    try:
        loc = page.locator(".ed-dialog[role=dialog]")
        for i in reversed(range(min(loc.count(), 5))):
            if _visible(loc.nth(i)):
                return loc.nth(i)
    except Exception:  # noqa: BLE001 - a page still loading has none
        return None
    return None


def _in_modal_first(page, root, s: dict, find):
    """find(where) in the open dialog when the step names no "within" or "row", else (and when not there) in root."""
    if root is page and not s.get("within") and not s.get("row"):
        m = _modal(page)
        if m is not None:
            got = find(m)
            if got is not None:
                return got
    return find(root)


def text_pattern(text: str, exact: bool = False, pattern: str = ""):
    """What a control's text must match to be the one named: it starts with the name (is it, exact), after any icon in
    front (System Admin's group tabs read "▦ Infrastructure", R13; the full test of 24 Nov 2026 found none of them)."""
    if pattern:
        return re.compile(pattern)
    # an icon only (geometric shapes, symbols, dingbats: U+2300 to U+2BFF), not any punctuation: "› System Admin" in a
    # path on the start page is not the System Admin menu (the full test of 24 Nov 2026 took it for one)
    lead = r"^\s*(?:[\u2300-\u2bff]\ufe0f?\s*)?" if re.match(r"\w", text or "") else r"^\s*"
    # exact: the name and nothing after it but the arrow a menu item with a sub-menu shows ("Tools›", TopMenu.jsx)
    return re.compile(rf"{lead}{re.escape(text)}\s*(?:›\s*)?$" if exact else rf"{lead}{re.escape(text)}", re.I)


def _clickable(page, text: str, exact: bool = False, pattern: str = ""):
    loc = page.locator(_CLICKABLE).filter(has_text=text_pattern(text, exact, pattern))
    for i in range(min(loc.count(), 20)):
        el = loc.nth(i)
        if _visible(el):
            return el
    return None


def _enabled(el, wait_ms: int = 30000) -> bool:
    """True once the control is enabled, waiting up to wait_ms: some are enabled only when their page has loaded or laid
    out what they act on (Open in draw.io on a picture, R2.0.1)."""
    end = time.time() + wait_ms / 1000
    while True:
        try:
            if not el.is_disabled():
                return True
        except Exception:  # noqa: BLE001 - gone from the page: let the step say so
            return False
        if time.time() > end:
            return False
        time.sleep(0.25)


def _field(page, label: str, last: bool = False):
    """The first visible field to type into with this label or placeholder: an exact label first, and never a checkbox,
    radio or button whose label merely starts the same ("Person" is not "Personal details", R2.0.1)."""
    def fillable(el) -> bool:
        try:
            return el.evaluate("e => e.isContentEditable || e.tagName === 'TEXTAREA' || e.tagName === 'SELECT' || "
                               "(e.tagName === 'INPUT' && !/^(checkbox|radio|button|submit|hidden|file)$/i.test(e.type))")
        except Exception:  # noqa: BLE001
            return False
    # last, a field inside a <label> that starts with the words ("<label>Kind of project <select>"): the label's name
    # then holds the options too, and run 14 found no "Kind of project" and no "Source (baseline)" that way
    inside = page.locator("label").filter(has_text=label).locator("select, input, textarea")
    for loc in (page.get_by_label(label, exact=True), page.get_by_label(label, exact=False),
                page.get_by_placeholder(label, exact=False), inside):
        n = min(loc.count(), 30 if last else 10)
        for i in (reversed(range(n)) if last else range(n)):    # last: a row just added under the others (D1026)
            if _visible(loc.nth(i)) and fillable(loc.nth(i)):
                return loc.nth(i)
    return None


def _shows(root, text: str, timeout: int) -> None:
    """Waits for the text to show somewhere visible (the same words in a hidden menu option do not count)."""
    root.locator(f"text={text} >> visible=true").first.wait_for(state="visible", timeout=timeout)


def _drawio_frame(page):
    for fr in page.frames:
        if fr is page.main_frame:
            continue
        try:
            if fr.evaluate("() => !!window.eaxEditorUi"):
                return fr
        except Exception:  # noqa: BLE001 - a frame still loading
            continue
    return None


def _drawio(page, body: str, poll: bool, timeout: int):
    """Runs a check inside draw.io: true when done, else why not (retried until the time is up when poll)."""
    end = time.time() + timeout / 1000
    why = "the draw.io frame is not there"
    while True:
        fr = _drawio_frame(page)
        if fr is not None:
            try:
                out = fr.evaluate("() => { " + _DRAWIO + " " + body + " }")
                if out is True:
                    return ""
                why = str(out) if out else "false"
            except Exception as exc:  # noqa: BLE001 - not set up yet
                why = str(exc).splitlines()[0][:200]
        if not poll or time.time() >= end:
            return why
        page.wait_for_timeout(400)


def drop_script(type_code: str, x: int = 600, y: int = 400) -> str:
    """A placeholder of a type put on the canvas the way the stencil drops one (the plugin then asks what it is)."""
    t = repr(type_code)
    return ("const o = mxUtils.createXmlDocument().createElement('object');"
            f" o.setAttribute('label', {t}); o.setAttribute('ea_type', {t}); o.setAttribute('ea_placeholder', '1');"
            f" const v = new mxCell(o, new mxGeometry({int(x)}, {int(y)}, 120, 60), 'dashed=1;'); v.vertex = true;"
            " g.importCells([v], 0, 0, g.getDefaultParent()); return true;")


def with_vars(o, vars_: dict[str, str]):
    """{$name} filled from what a "remember" step kept."""
    if isinstance(o, str):
        for k, v in vars_.items():
            o = o.replace("{$" + k + "}", v)
        return o
    if isinstance(o, dict):
        return {k: with_vars(v, vars_) for k, v in o.items()}
    if isinstance(o, list):
        return [with_vars(v, vars_) for v in o]
    return o


def step(page, s: dict, open_route: Callable[..., None], state: dict | None = None) -> str:
    """Runs one step; returns "" when done, or why it could not be done (an optional step is then skipped). state keeps
    the role pages open as ("as") and what was remembered."""
    state = state if state is not None else {}
    s = with_vars(s, state.setdefault("vars", {}))
    if re.search(r"\{\$[a-z_]+\}", str(s)):
        return "a {$name} no earlier step remembered"
    timeout = int(s.get("timeout", 20000))
    if state.get("tab") is not None and "open" in s:   # back from a tab a "popup" step opened
        _close_tab(state)
    page = state.get("tab") or page
    root = _root(page, s)
    if root is None:
        return f"nothing shows {s.get('within') or s.get('row')}"
    if "as" in s:
        state["role"] = s["as"]
    elif "open" in s:
        if state.get("role"):
            open_route(s["open"], state["role"])
        else:
            open_route(s["open"])
        if (s.get("expect") or s.get("expect_sel")) and s.get("reload"):   # what a background task changes: opened
            end = time.time() + max(timeout, 60000) / 1000                # again until it shows (a text, or a css: D1026)
            while True:
                try:
                    if s.get("expect_sel"):
                        page.wait_for_selector(s["expect_sel"], timeout=8000)
                    else:
                        _shows(page, s["expect"], 8000)
                    break
                except Exception:  # noqa: BLE001
                    if time.time() > end:
                        raise
                    # a real reload: opening the same address again only moves to its #fragment in the same page, which
                    # fetches nothing, so the page never saw the background task finish (the full self-test, 13 Nov
                    # 2026: child merge, step 18, 180 seconds on the request as it was before the merge)
                    page.reload(wait_until="domcontentloaded", timeout=60000)
        elif s.get("expect"):                          # a full-page screen (a drawn view) has no EA Explorer header
            _shows(page, s["expect"], max(timeout, 60000))
        else:
            page.wait_for_selector("text=EA Explorer", timeout=60000)
    elif "popup" in s:                                # before "expect": it carries one too
        el = _clickable(root, s["popup"])
        if el is None:
            return f"no button or link \"{s['popup']}\""
        if not _enabled(el):
            return f"\"{s['popup']}\" is disabled"
        with page.context.expect_page(timeout=timeout) as pg:
            el.click()
        tab = pg.value
        tab.wait_for_load_state()
        state["tab"] = tab
        if s.get("expect"):
            _shows(tab, s["expect"], max(timeout, 60000))
    elif "click" in s or "click_re" in s:
        what = s.get("click") or s.get("click_re")
        # wait for it to appear: a button that comes with what a step loads (+ In a form once the entity type's rows
        # are in) is later on a slower machine (R2.0.1, the laptop's smoke run); an optional step waits less
        end = time.time() + (3 if s.get("optional") else timeout / 1000)
        while True:
            el = _in_modal_first(page, root, s, lambda w: _clickable(w, s.get("click", ""), s.get("exact", False), s.get("click_re", "")))
            if el is None and s.get("optional_alt"):
                el = _in_modal_first(page, root, s, lambda w: _clickable(w, s["optional_alt"]))
            if el is not None or time.time() > end:
                break
            page.wait_for_timeout(300)
        if el is None:
            return f"no button or link \"{what}\""
        if not _enabled(el):
            return f"\"{what}\" is disabled"
        el.click()
        if s.get("opens"):                             # a click that opens a pop-up: once more if the page was still
            try:                                       # settling and the first click was lost (the laptop's full run)
                page.wait_for_selector(s["opens"], timeout=5000)
            except Exception:  # noqa: BLE001
                el = _clickable(root, s.get("click", ""), s.get("exact", False), s.get("click_re", ""))
                if el is None or not _enabled(el):
                    return f"\"{what}\" opened nothing"
                el.click()
                page.wait_for_selector(s["opens"], timeout=timeout)
    elif "choose" in s:
        def label(w):
            # the label that says exactly that first, then one that holds it: a bare "B" (the approval gate on phase B)
            # matched the RACI field's label first, whose list holds "Per deliverable", and the gate was never ticked
            # (the full test of 24 Nov 2026: phase B completed where the gate should have refused it, D912)
            for lab in (w.locator("label").filter(has_text=re.compile(rf"^\s*{re.escape(s['choose'])}\s*$")),
                        w.locator("label").filter(has_text=s["choose"])):
                for i in range(min(lab.count(), 10)):
                    if _visible(lab.nth(i)):
                        return lab.nth(i)
            return None
        loc = _in_modal_first(page, root, s, label)
        end = time.time() + (3 if s.get("optional") else timeout / 1000)
        while loc is None and time.time() < end:       # choices that come with the page's data, as a field's do (fill)
            page.wait_for_timeout(300)                 # (run 18: the merge page's "Without data" looked for at once)
            loc = _in_modal_first(page, root, s, label)
        if loc is None:
            return f"no choice \"{s['choose']}\""
        box = loc.locator("input[type=radio], input[type=checkbox]")
        # "checked": a checkbox set to that state, not toggled: a run stopped half-way can leave one ticked, and the
        # next run's click then unticked it (the full test of 24 Nov 2026: TOGAF skills, Data Architect)
        want = s.get("checked")
        is_box = box.count() and box.first.get_attribute("type") == "checkbox"
        if not (is_box and want is not None and box.first.is_checked() == bool(want)):
            loc.click()
        if is_box and want is not None and box.first.is_checked() != bool(want):
            return f"\"{s['choose']}\" is still {'not ' if want else ''}ticked"
        if box.count() and box.first.get_attribute("type") == "radio" and not box.first.is_checked():
            box.first.check()                          # the click landed on the label's text but not its radio
        if box.count() and box.first.get_attribute("type") == "radio" and not box.first.is_checked():
            return f"\"{s['choose']}\" was not chosen"
    elif "fill" in s:
        end = time.time() + (3 if s.get("optional") else timeout / 1000)
        el = _in_modal_first(page, root, s, lambda w: _field(w, s["fill"], bool(s.get("last"))))
        while el is None and time.time() < end:        # a field that comes with a pop-up or the page's data
            page.wait_for_timeout(300)
            el = _in_modal_first(page, root, s, lambda w: _field(w, s["fill"], bool(s.get("last"))))
        if el is None:
            return f"no field \"{s['fill']}\""
        el.fill(s["value"])
    elif "select" in s:
        # wait for the drop-down and its choices: they come with what the page loads (the entity types of the model's
        # metamodel), later on a slower machine (R2.0.1, the laptop's smoke run)
        end = time.time() + timeout / 1000
        while True:
            el = _field(root, s["select"], bool(s.get("last")))
            pick = None
            if el is not None:
                opts = el.locator("option").all_inner_texts()
                if s["option"] == "*":                 # any real choice: the first that is not "(not set)"
                    pick = next((o for o in opts if o.strip() and not o.strip().startswith(("(", "Choose"))), None)
                else:
                    pick = next((o for o in opts if o.strip().lower().startswith(s["option"].lower())), None)
            if pick is not None or time.time() > end:
                break
            page.wait_for_timeout(300)
        if el is None:
            return f"no drop-down \"{s['select']}\""
        if pick is None:
            return f"\"{s['select']}\" has no option \"{s['option']}\""
        el.select_option(label=pick)
    elif "press" in s:
        page.keyboard.press(s["press"])
    elif "answer" in s:                               # the next window.prompt's answer (the story's dialog handler)
        state["answer"] = str(s["answer"])
        try:
            page._eax_answer = state["answer"]
        except Exception:  # noqa: BLE001 - a page that takes no attribute: the handler reads state instead
            pass
    elif "absent" in s:                               # not offered to this role: no visible control with these words
        page.wait_for_timeout(int(s.get("wait", 1500)))
        el = _clickable(root, s["absent"], bool(s.get("exact")))
        if el is not None and _visible(el):
            return f"\"{s['absent']}\" is offered, where it should not be"
    elif "absent_sel" in s:                           # nothing visible matches: no error box (D1199)
        page.wait_for_timeout(int(s.get("wait", 1500)))
        loc = root.locator(f"{s['absent_sel']} >> visible=true")
        if loc.count():
            return f"{s['absent_sel']} shows: {loc.first.inner_text()[:200]}"
    elif "no_load_error" in s:                        # a read refused and said in red (not the screen's own advice)
        bad: list[str] = []

        def _bad(r, out=bad):
            if "/api/" in r.url and r.status >= 400:
                out.append(f"{r.request.method} {r.url.split('?')[0]}: {r.status}")
        page.on("response", _bad)
        try:
            page.reload()
            page.wait_for_timeout(int(s.get("wait", 3000)))
        finally:
            page.remove_listener("response", _bad)
        loc = root.locator("main .status.bad >> visible=true")
        if bad and loc.count():
            return f"{'; '.join(bad[:3])}, and the screen says: {loc.first.inner_text()[:200]}"
    elif "expect" in s:
        _shows(root, s["expect"], timeout)
    elif "expect_not" in s:
        end = time.time() + int(s.get("timeout", 500)) / 1000
        while True:
            page.wait_for_timeout(500)
            if not page.locator(f"text={s['expect_not']} >> visible=true").count():
                break
            if time.time() >= end:
                return f"\"{s['expect_not']}\" still shows"
    elif "expect_sel" in s:
        page.wait_for_selector(s["expect_sel"], timeout=timeout)
    elif "upload" in s:
        try:
            content = data_bytes(s["data"]) if s.get("data") else str(s.get("text", "")).encode()
        except OSError as exc:
            return f"no test data file {s.get('data')}: {exc}"
        root.locator(s["upload"]).first.set_input_files(files=[{"name": s.get("name") or Path(s.get("data", "file")).name,
                                                                "mimeType": "application/octet-stream", "buffer": content}])
    elif "download" in s:
        el = _clickable(root, s["download"], bool(s.get("exact")))     # exact: the whole words, as a click's
        if el is None:
            return f"no button or link \"{s['download']}\""
        with page.expect_download(timeout=timeout) as d:
            el.click()
        path = d.value.path()
        if not path or Path(path).stat().st_size == 0:
            return f"\"{s['download']}\" gave an empty file"
    elif "remember" in s:
        end = time.time() + timeout / 1000
        while True:
            hit = re.search(s["url"], page.url)
            if hit:
                state["vars"][s["remember"]] = hit.group(1)
                break
            if time.time() >= end:
                return f"the address never matched {s['url']} (it is {page.url})"
            page.wait_for_timeout(300)
    elif "drawio_ready" in s:
        why = _drawio(page, "return !!(ui.eax && cells().some(c => a(c, 'ea_id'))) || 'not set up yet';", True,
                      int(s["drawio_ready"]) or 60000)
        if why:
            return f"draw.io did not set up: {why}"
        page.wait_for_timeout(1000)
    elif "drawio_drop" in s:
        why = _drawio(page, drop_script(s["drawio_drop"], s.get("x", 600), s.get("y", 400)), False, timeout)
        if why:
            return f"could not drop a {s['drawio_drop']}: {why}"
    elif "drawio" in s:
        why = _drawio(page, s["drawio"], bool(s.get("poll")), timeout)
        if why:
            return why
    page.wait_for_timeout(s.get("wait", 400))
    return ""


def refusal(page, r: dict, open_route: Callable[..., None]) -> tuple[str, str]:
    """The role that may not: the button that would save is missing or disabled."""
    open_route(r["open"])
    try:                                             # a page that fills the window (a drawn view) has no header to wait for
        page.wait_for_selector("text=EA Explorer", timeout=30000)
    except Exception:  # noqa: BLE001
        page.wait_for_load_state("domcontentloaded")
    page.wait_for_timeout(1500)
    if r.get("select"):                              # its choices come with the page's data: wait for them (20 s)
        end, pick, el = time.time() + 20, None, None
        while pick is None and time.time() < end:
            el = _field(page, r["select"][0])
            if el is not None:
                opts = el.locator("option").all_inner_texts()
                pick = next((o for o in opts if o.strip().lower().startswith(r["select"][1].lower())), None)
            if pick is None:
                page.wait_for_timeout(300)
        if el is not None and pick:
            el.select_option(label=pick)
            page.wait_for_timeout(3000)
    if r.get("click_first"):
        el = _clickable(page, r["click_first"])
        if el is not None and not el.is_disabled():
            el.click()
            page.wait_for_timeout(1500)
    el = _clickable(page, r["disabled_or_absent"], bool(r.get("exact")))
    if el is None:
        return "passed", f"\"{r['disabled_or_absent']}\" not offered to {r.get('role', 'this role')}"
    if el.is_disabled():
        return "passed", f"\"{r['disabled_or_absent']}\" disabled for {r.get('role', 'this role')}"
    return "failed", f"\"{r['disabled_or_absent']}\" is offered to {r.get('role', 'this role')}, who may not do it"


def _close_tab(state: dict) -> None:
    tab = state.pop("tab", None)
    try:
        if tab is not None and not tab.is_closed():
            tab.close()
    except Exception:  # noqa: BLE001 - already gone
        pass


_LAST_SHOT: dict = {}


def acts(s: dict) -> bool:
    """A step that acts on the screen (a click, typing, a choice, a key): what the screens' coverage counts (R14.5.1)."""
    from . import screen_coverage
    return screen_coverage.acted(s) is not None


def _here(page) -> str:
    """The screen the page shows now (its address); "" when the page cannot say."""
    try:
        return str(page.evaluate("() => location.hash || '#/'"))
    except Exception:  # noqa: BLE001
        return ""


def _controls_now(page) -> list[dict]:
    """The controls the screen shows before a journey acts on it, the open dialog's too (R14.5.1); none when it cannot say."""
    from . import screen_coverage
    try:
        got = page.evaluate(screen_coverage.CONTROLS_JS)
    except Exception:  # noqa: BLE001 - nothing counted; the journey's own result is unchanged
        return []
    return got if isinstance(got, list) else []


def run_one(page, j: dict, open_route: Callable[..., None]) -> tuple[str, str]:
    """Runs one journey on a page; returns (outcome, detail)."""
    if j.get("refusal"):
        return refusal(page, j["refusal"], open_route)
    done, skipped = 0, []
    state: dict = {"vars": {}}
    try:
        caster = getattr(page, "_eax_caster", None)     # the live view (R5.20): streamed only while watched
        for s in j["steps"]:
            if caster is not None:
                caster.tick(f"step {done + len(skipped) + 1}: {_say(s)}")
            screens = getattr(page, "_eax_screens", None)    # the screens' coverage (R14.5.1, D924)
            here = _here(state.get("tab") or page) if screens is not None and acts(s) else ""
            seen = _controls_now(state.get("tab") or page) if here else []
            try:
                why = step(page, s, open_route, state)
            except Exception as exc:  # noqa: BLE001 - a step that times out is a failed step
                why = str(exc).splitlines()[0][:200]
            if here and not why:
                screens.page(here, seen, True)           # what the screen showed then (a dialog, a later state)
                screens.action(here, s)                  # the screen the action was on, before it moved on
            if caster is not None and not why:
                caster.hold()                          # paused after each step, when asked (a run started to be watched)
            if why:
                if s.get("optional"):
                    skipped.append(why)
                    continue
                try:   # the tab the step failed in, before it is closed (a "popup" step's tab), for the report
                    _LAST_SHOT["png"] = (state.get("tab") or page).screenshot(full_page=False)
                except Exception:  # noqa: BLE001
                    _LAST_SHOT["png"] = None
                return "failed", (f"step {done + len(skipped) + 1} ({_say(s)}): {why}{_page_says(state.get('tab') or page)}"
                                  f"{_api_answers(state.get('tab') or page)}{_db_says()}")
            done += 1
    finally:
        _close_tab(state)                              # a tab a "popup" step opened
    return "passed", f"{done} steps as {j['role']}" + (f"; {len(skipped)} optional skipped" if skipped else "")


def _script_error(exc, page) -> str:
    """A script error, with the page it happened on: run 18's "s.map is not a function" (minified names) said nothing of
    which of the journey's four tabs threw it (D939)."""
    try:
        at = "#" + page.url.split("#", 1)[1] if "#" in page.url else page.url
    except Exception:  # noqa: BLE001 - a closed page: the error alone
        at = ""
    return f"script error{f' at {at}' if at else ''}: {str(exc)[:200]}"


API_WAIT_MS = 20000
# what the database was doing as a step failed (D947), set by the run (run.db_waits): run 20's project page stayed on
# "Loading..." for 25 s while the API answered its health check (no database) at once
DB_LOOK: Callable[[], str] | None = None


def _db_says() -> str:
    try:
        return DB_LOOK() if DB_LOOK is not None else ""
    except Exception:  # noqa: BLE001 - only a hint for the report
        return ""


def _api_answers(page) -> str:
    """How fast the API answered the page's browser just as a step failed: its liveness (no database), so a slow
    answer means its workers were all busy. Run 17: nine project tabs failed in twelve minutes, the library's saying
    "EA Explorer's API does not answer (timed out)", while the journeys either side passed (D933)."""
    try:
        ms = page.evaluate("""async (wait) => {
            const ctl = new AbortController(); const t0 = performance.now();
            const stop = setTimeout(() => ctl.abort(), wait);
            try { const r = await fetch("/api/health", {signal: ctl.signal, cache: "no-store"});
                  return r.ok ? Math.round(performance.now() - t0) : -r.status; }
            catch (e) { return null; } finally { clearTimeout(stop); }
        }""", API_WAIT_MS)
    except Exception:  # noqa: BLE001 - the page could not ask: nothing said
        return ""
    if ms is None:
        return f" · the API did not answer its health check in {API_WAIT_MS // 1000} s"
    if ms < 0:
        return f" · the API answered its health check with HTTP {-ms}"
    return f" · the API answered its health check in {ms / 1000:.1f} s"


def _page_says(page) -> str:
    """What the page showed when a step failed (its address, heading, and status lines), so the report says what was
    there instead of only what was missing."""
    try:
        said = page.evaluate("""() => {
            const t = (sel) => [...document.querySelectorAll(sel)].map((e) => (e.innerText || "").trim()).filter(Boolean);
            return { at: location.hash || location.pathname, h1: t("h1").slice(0, 1),
                     status: t(".status, .rag, .error, [role=alert]").slice(0, 3),
                     dialog: [...document.querySelectorAll("[role=dialog]")].filter((e) => e.offsetParent !== null)
                       .map((e) => (e.innerText || "").split(/\\s+/).join(" ").trim().slice(0, 200)).pop() || "",
                     // what the open pop-up answered (its status or error line): drawn last, after the page's own status
                     // lines, so the three above never reached it (the full test of 24 Nov 2026: the iteration's save)
                     dialog_said: [...document.querySelectorAll("[role=dialog]")].filter((e) => e.offsetParent !== null)
                       .flatMap((e) => [...e.querySelectorAll(".status, .error, [role=alert]")])
                       .map((e) => (e.innerText || "").trim()).filter(Boolean).slice(-2),
                     // the page's first words when it has no heading or status line (run 16: the organisation tab
                     // said nothing at all, so the report could not tell a blank page from one still loading)
                     // the open tab's own content first: in run 17 "main" was found after the header's words
                     // ("● Local EA Explorer 14…"), which said nothing of the tab
                     text: (([".tab-panel", ".wizard-body", "main .page", "main", "#root"].map((q) => document.querySelector(q))
                       .find(Boolean) || document.body).innerText || "")
                       .split(/\\s+/).join(" ").trim().slice(0, 160) };
        }""")
        parts = [f"at {said['at']}"] + [f"heading \"{x[:80]}\"" for x in said["h1"]] + [f"\"{x[:100]}\"" for x in said["status"]]
        if not said["h1"] and not said["status"]:
            parts.append(f"its first words \"{said.get('text') or ''}\"" if said.get("text") else "a blank page")
        if said.get("dialog"):                         # what an open pop-up said (R3.14: "Sending…", an error, nothing)
            parts.append(f"the open dialog: \"{said['dialog']}\"")
        parts += [f"the dialog answered: \"{x[:200]}\"" for x in said.get("dialog_said") or []]
        return " · the page showed: " + ", ".join(parts)
    except Exception:  # noqa: BLE001 - the page is gone
        return ""


def _say(s: dict) -> str:
    k = next(iter(s))
    v = str(s[k])
    return f"{k} {v[:80]}{'…' if len(v) > 80 else ''}"


def run(page_factory: Callable[[str], tuple], js: list[dict], record: Record) -> dict[str, int]:
    """Runs the journeys; page_factory(role) gives (page, open_route, close) for that role's browser context;
    open_route(route, role=None) opens a route, as another test role when given."""
    counts = {"journeys": 0, "passed": 0, "failed": 0}
    for j in js:
        t0 = time.time()
        _LAST_SHOT.clear()
        named = len(inspect.signature(page_factory).parameters) > 1   # named for the live view (R5.20)
        page, open_route, close = page_factory(j["role"], j["name"]) if named else page_factory(j["role"])
        errors: list[str] = []
        page.on("pageerror", lambda e, errs=errors, pg=page: errs.append(_script_error(e, pg)))
        page.on("response", lambda r, errs=errors: errs.append(f"{r.request.method} {r.url.split('?')[0]}: {r.status}")
                if "/api/" in r.url and r.status >= 500 else None)
        try:
            outcome, detail = run_one(page, j, open_route)
        except Exception as exc:  # noqa: BLE001
            outcome, detail = "failed", str(exc).splitlines()[0][:300]
        if outcome == "passed" and errors:
            outcome, detail = "failed", "; ".join(errors[:5])
        shot = _LAST_SHOT.pop("png", None) if outcome == "failed" else None   # the tab the failing step was in
        if outcome == "failed" and shot is None:
            try:
                shot = page.screenshot(full_page=False)
            except Exception:  # noqa: BLE001
                shot = None
        video = close(outcome)
        counts["journeys"] += 1
        counts[outcome] = counts.get(outcome, 0) + 1
        record(f"journey: {j['name']}", outcome, detail, int((time.time() - t0) * 1000), screenshot=shot, video=video or "")
    return counts
