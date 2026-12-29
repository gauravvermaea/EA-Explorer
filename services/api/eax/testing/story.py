"""The story (D1026; owner, 30 Nov 2026, 17:57 and 18:01: "One big story everyone together in it … Tell me what the story
is and ensure it hits every screen atleast once if possible. We wont make enviornment changes in admin screens"; 18:02:
"It is part of full test. It needs to be a new tab too, where someone can see the whole run. This can also be later used
for the video we build to show the whole app"; 18:34: "Build this").

One connected story through the screens, in one browser, the people taking turns:

    Northwind Insurance modernises claims
      1  the admin sets up the team                    6  the business picture
      2  the model admin builds the current state      7  documents, ADM phases and sign-off
      3  the project lead starts the project           8  Northwind sets up its EA capability (D1262)
      4  the architect explores                        9  wrap-up
      5  the admin looks after the installation (looks only)

The people are the run's own test accounts (svc-self-test-<id>-<role>): no real user with a password is made. The
admin finds them on the admin screens; the project lead adds the architect, the approver and the stakeholder to the
project and makes the approver its signer on the project's About tab. The project, "self_test_<id>_4 Claims
modernisation", is made by the run's set-up (fixtures.story_project): the seventeen-step New project wizard is opened
here and covered by its own journeys. What each person makes is found again later by another person.

Each scene is a person doing a few steps on one or more screens, with a caption; after each scene a screenshot is kept
(story/NNN.jpg) and the whole story is one video (story/story.webm), both in the run's folder, with story.json saying
what happened: System admin > Self-test > Story shows it, and its captions and pictures download as one zip (for the
video of the whole app). A part that fails stops the story: the parts after it are recorded as skipped ("the story
stopped at part N"), so one failure is never a chain of others. One result a part: "story: part N: <title>".

Admin screens (#/admin/...) are only looked at: opened, searched, read, a file downloaded; nothing set, saved, started
or stopped (a unit test checks every step). Model backup and restore are done on the run's own model, as the owner
asked for them in the story (the risky suite's restores, D927, are elsewhere and still need --risky).

Steps are the journeys' step kinds (ui_flows.py) and mostly their very steps, whose words the runs have checked on the
screens; the texts may hold {sp} {sp_name} (the story's project), {user:<role>} (a test account's user name) and the
journeys' own placeholders ({m}, {model_name}, {other}, {sid}, …)."""

from __future__ import annotations

import contextlib
import json
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

SUITE = "story"
TITLE = "Northwind Insurance modernises claims"
FOLDER = "story"                   # in the run's folder: story.json, NNN.jpg and story.webm
FILE = "story.json"

ADMIN, MODEL_ADMIN, LEAD, ARCH, APPROVER, STAKE = ("super-admin", "model-admin", "model-creator", "architect",
                                                   "history-viewer", "report-viewer")
# who plays whom: the run's test account for each role
CAST = {ADMIN: "the admin", MODEL_ADMIN: "the model admin", LEAD: "the project lead", ARCH: "the architect",
        APPROVER: "the approver", STAKE: "the stakeholder"}
NEEDS = ("model", "other_model", "story_project")
DIALOG = "[role=dialog]"
APPS = ("claims portal", "policy ledger", "payments hub")
DOC1, DOC2 = "story-{sid}-vision-draft-1.txt", "story-{sid}-vision-draft-2.txt"
CLASS = "Northwind {sid} architecture vision"
# the EA capability part (D1262): the run's own names, so the end of the run removes the project and its model
EA_PROJECT, EA_MODEL = "self_test_{sid}_9 Northwind EA capability", "self_test_{sid}_9 Northwind EA practice to be"
EA_PRACTICE = 'section.goal-box:has(h3:text-is("The EA practice to be"))'
EA_TEAM = '.kq-card:has-text("How will the EA team be organised")'

# screens the story does not open, each with why (a unit test checks every screen of the web app is opened by the story
# or listed here)
LEFT_OUT = {
    "#/admin/restores": "restores of the installation: eax test backup-restore covers them, and admin screens are only looked at",
    "#/admin/commands/console": "it opens a shell on the server",
    "#/break-glass": "the emergency sign-in, in a browser of its own: the page sweep opens it",
    "#/notifications/requests": "one request's own page, opened from its notification: the story makes no such request",
}


def S(who: str, caption: str, *steps: dict, reaches: tuple[str, ...] = ()) -> dict:
    """A scene: one person, a caption, the steps; reaches: screens a click opens (not by their address)."""
    return {"who": who, "caption": caption, "steps": list(steps), "reaches": list(reaches)}


def look(route: str, expect: str = "", **kw) -> dict:
    """A step that opens a screen, waiting for a text on it when given."""
    return {"open": route, **({"expect": expect} if expect else {}), **kw}


def _app(name: str, msg: str) -> list[dict]:
    """An application entered in the model's form (the model content journey's steps)."""
    return [{"click": "+ In a form", "opens": DIALOG},
            {"fill": "Name", "value": name},
            {"fill": "Commit message", "value": msg, "optional": True},
            {"click": "Save", "exact": True, "optional_alt": "Save and commit", "wait": 1500}]


def _commit_all(msg: str) -> list[dict]:
    """The model's Changes tab: every pending change of the person committed (D1030: a restore puts back the committed
    model; a change saved but not committed stays the person's own and is still shown after it)."""
    return [look("#/metamodel/{m}/changes"),
            {"fill": "Commit message (optional)", "value": msg, "optional": True},
            {"click": "Commit all", "optional": True, "wait": 3000}]


def _entry() -> list[dict]:
    return [look("#/metamodel/{m}/entry", "Entity type"), {"select": "Entity type", "option": "Application Component"}]


def _person(user: str, role_name: str) -> list[dict]:
    """A person added on the project's About tab (PeopleEdit): a new row, the last one."""
    return [{"click": "+ Add a person"},
            {"fill": "Person's user name", "value": user, "last": True},
            {"select": "Project role", "option": role_name, "last": True}]


def _doc(file: str, new_class: bool) -> list[dict]:
    """A deliverable added to phase A, its file uploaded (the Add a document pop-up), once the project's repository is
    built: before, Documents has no folder for it and the pop-up says "not built yet in Documents: try again in a minute"
    (run 12, `eax test story`, 1 Dec 2026: the repository took about 20 minutes on a laptop, D1048)."""
    out = [look("#/projects/{sp}/phases?phase=A", expect_sel=REPO_READY, reload=True, timeout=1800000),
           look("#/projects/{sp}/phases?phase=A", "Architecture Vision")]
    if new_class:
        out += [{"click": "⬆ Add a document", "opens": DIALOG},
                {"select": "Document class", "option": "＋ A new class", "within": DIALOG},
                {"fill": "New class name", "value": CLASS, "within": DIALOG},
                {"select": "The class's kind", "option": "Deliverable", "within": DIALOG}]
    else:
        out += [{"click": "⬆ Add a document", "row": CLASS, "opens": DIALOG}]
    out += [{"select": "This document is", "option": "a Deliverable", "within": DIALOG},
            {"upload": "input[type=file]", "within": DIALOG, "name": file,
             "text": "Northwind Insurance: the architecture vision for claims modernisation ({sid})."},
            {"click": "Add it", "exact": True, "within": DIALOG, "wait": 3000},
            # added: the pop-up closes once Documents has the class's folder and the file (run 9: the class's name was
            # on the page already, in the pop-up's own list, so the step passed while the pop-up still said "Making the
            # class's folder in Documents", and the sign-off had no document to send; up to 10 minutes while the
            # project's repository is still being built, D1046)
            {"expect_not": "Making the class's folder in Documents", "timeout": 600000},
            {"expect_not": "Your version", "timeout": 600000},
            {"expect": CLASS, "timeout": 120000}]
    return out


REPO_READY = 'span.small:has-text("Repository:") .rag.green'   # the project's header: Repository: ready (Projects.jsx)


def _state(file: str, colour: str) -> str:
    """The sign-off request's state on the Sign-off tab: its row (the file's name in bold) and its coloured state
    (red rejected, green approved); the list of what is not signed off yet above it names the file too."""
    return f'tr:has(b:text-is("{file}")) .rag.{colour}'


def _send(file: str) -> list[dict]:
    return [look("#/projects/{sp}/signoff", "Not signed off yet"),
            {"click": "Send for approval", "row": file, "timeout": 60000},
            {"expect": "Sent for approval", "within": DIALOG},
            {"click": "Done", "exact": True, "within": DIALOG}]


PARTS: list[dict] = [
    {"title": "The admin sets up the team", "scenes": [
        S(ADMIN, "The admin opens System admin to set up the team for the claims modernisation",
          look("#/admin")),
        S(ADMIN, "Users: the admin finds the people of the story, this run's test accounts",
          look("#/admin/users"), {"fill": "Search name, user name or email", "value": "self-test"}),
        S(ADMIN, "How Keycloak roles and directory groups give people their roles in EA Explorer",
          look("#/admin/users/mapping")),
        S(ADMIN, "Machine access: each person's account, with a token for one day",
          look("#/admin/machine-access"), look("#/admin/machine-access/service-accounts"),
          {"expect": "svc-self-test-{sid}", "optional": True}),
        S(ADMIN, "Everyone in EA Explorer and their roles",
          look("#/users")),
        S(MODEL_ADMIN, "The model admin signs in and opens their profile",
          look("#/my-profile", "TOGAF roles and skill levels")),
        S(LEAD, "The project lead signs in", look("#/my-profile", "TOGAF roles and skill levels")),
        S(APPROVER, "The approver signs in", look("#/my-profile", "TOGAF roles and skill levels")),
        S(STAKE, "The stakeholder signs in", look("#/my-profile", "TOGAF roles and skill levels")),
        S(ARCH, "The architect signs in and records their TOGAF skills: Data Architect, level 3",
          look("#/my-profile", "TOGAF roles and skill levels"),
          {"choose": "Data Architect", "checked": True},
          {"select": "My level in Data", "option": "3"},
          {"click": "Save my skills", "wait": 1500},
          {"expect": "Your skills are"}),
        S(ARCH, "The skills repository shows the architect by TOGAF role",
          look("#/repository/skills", "Skills repository"),
          {"click": "By TOGAF role"},
          {"expect_sel": ".cf-view.on:has-text(\"By TOGAF role\")"}),
    ]},
    {"title": "The model admin builds the current state", "scenes": [
        S(MODEL_ADMIN, "The model admin opens the current-state model, {model_name}",
          look("#/metamodel/{m}", "{model_name}")),
        S(MODEL_ADMIN, "Its metamodel: the entity types, the relationship types, the metamodel and its ER diagram",
          look("#/metamodel/{m}/types"), {"fill": "Filter entity types", "value": "Application"},
          look("#/metamodel/{m}/rels"), {"click": "Only types in use"},
          look("#/metamodel/{m}/metamodel"), {"click": "+ Entity type"}, {"press": "Escape", "wait": 600},
          look("#/metamodel/{m}/diagram"), {"click": "Free layout"},
          look("#/metamodel/{m}/hierarchy"), {"click": "Fit", "exact": True}),
        S(MODEL_ADMIN, "Three of Northwind's applications entered in the form",
          *_entry(),
          *[x for a in APPS for x in _app(f"Northwind {{sid}} {a}", "Northwind's current state")]),
        S(MODEL_ADMIN, "The three are found again with the filter",
          *_entry(),
          {"fill": "Filter", "value": "Northwind {sid}", "wait": 800},
          *[{"expect": f"Northwind {{sid}} {a}"} for a in APPS]),
        S(MODEL_ADMIN, "A delivery of applications from Excel taken in and accepted",
          look("#/metamodel/{m}/import"),
          look("#/metamodel/{m}/import/deliveries", "Sources"),
          {"click": "+ Add a source"},
          {"fill": "Name", "value": "Northwind {sid} CMDB", "within": DIALOG},
          {"click": "Save", "exact": True, "within": DIALOG, "wait": 1500},
          {"expect": "Northwind {sid} CMDB"},
          {"upload": "input[type=file]", "row": "Northwind {sid} CMDB", "data": "deliveries/good.xlsx", "name": "good.xlsx",
           "wait": 3000},
          {"expect": "Accept and commit", "timeout": 240000},
          {"click": "Accept and commit", "wait": 3000},
          {"expect": "Undo the load", "timeout": 90000}),
        S(MODEL_ADMIN, "The grid, now with the relationships",
          look("#/metamodel/{m}/grid"), {"select": "Grid of", "option": "Relationships"}),
        S(MODEL_ADMIN, "The graph, and the model's picture opened in draw.io",
          look("#/metamodel/{m}/graph", "Open in draw.io"),
          {"fill": "Put an entity in the middle...", "value": "Northwind"},
          {"popup": "Open in draw.io", "expect": "not saved", "wait": 1500},
          {"drawio_ready": 60000},
          {"expect": "Objects on this picture"},
          reaches=("#/drawio/open",)),
        S(MODEL_ADMIN, "The ER diagram in draw.io, saved as a drawn view",
          look("#/metamodel/{m}/diagram", "Open in draw.io"),
          {"popup": "Open in draw.io", "expect": "not saved", "wait": 1500},
          {"drawio_ready": 60000},
          {"click": "Save as a drawn view", "exact": True},
          {"fill": "Name", "value": "Northwind {sid} context", "within": DIALOG},
          {"click": "Save and open", "within": DIALOG, "wait": 3000},
          {"remember": "context_view", "url": "drawn-views/([^/?]+)"},
          {"drawio_ready": 60000}),
        S(MODEL_ADMIN, "Views: the standard viewpoints and the model's own views",
          look("#/metamodel/{m}/views"), {"fill": "Filter views, concerns or stakeholders", "value": "capability"},
          look("#/metamodel/{m}/views/standard"), {"fill": "Filter views, concerns or stakeholders", "value": "application"},
          look("#/metamodel/{m}/views/custom"), {"fill": "Filter the custom views", "value": "Northwind"},
          look("#/metamodel/{m}/business")),
        S(MODEL_ADMIN, "Quality: the scores, the failing checks and the duplicates",
          look("#/metamodel/{m}/quality", "Quality"), {"click": "Settings, weights and rules"},
          look("#/metamodel/{m}/checks"), {"click": "Application Component"},
          look("#/metamodel/{m}/duplicates", "Find duplicates"), {"click": "Find duplicates", "wait": 1500}),
        S(MODEL_ADMIN, "Reports, the report designer, OData for Power BI and the KPIs",
          look("#/metamodel/{m}/reports"), {"fill": "Find a report", "value": "capability"},
          look("#/metamodel/{m}/designer"), {"click": "Copy the address"},
          look("#/metamodel/{m}/odata"), {"click": "Copy the address"},
          look("#/metamodel/{m}/kpis"), {"click": "Entities by type"}),
        S(MODEL_ADMIN, "The changes, tags, people, change documents and the merge and push-down settings",
          look("#/metamodel/{m}/changes"),
          look("#/metamodel/{m}/tags"), {"fill": "Tag name, e.g. Baseline 2026", "value": "Northwind {sid} not saved"},
          look("#/metamodel/{m}/people"),
          look("#/metamodel/{m}/documents"),
          look("#/metamodel/{m}/merge"), {"choose": "Without data"},
          look("#/metamodel/{m}/pushdown"), {"choose": "Force it", "optional": True},
          look("#/metamodel/{m}/merge-requests")),
        S(ADMIN, "A draft of the model, its child, gets a new application and is sent for merge",
          look("#/metamodel/{other}/entry", "Entity type"),
          {"select": "Entity type", "option": "Application Component"},
          {"click": "+ In a form", "opens": DIALOG},
          {"fill": "Name", "value": "Northwind {sid} fraud checker"},
          {"click": "Save", "exact": True, "optional_alt": "Save and commit", "wait": 1500},
          look("#/metamodel/{other}/changes", optional=True),
          {"click": "Commit all", "optional": True, "wait": 2500},
          look("#/model-admin/{other}/send", "for merge into"),
          {"click": "Preview and send…", "wait": 2000},
          {"click": "Send for merge", "within": DIALOG, "wait": 4000},
          {"click": "Open the request", "within": DIALOG, "wait": 2000, "timeout": 240000},
          {"remember": "mr", "url": "#/merge-requests/([^/?#]+)"}),
        S(MODEL_ADMIN, "The model admin accepts the merge request: the fraud checker joins the current state",
          look("#/merge-requests/{$mr}", "Merge request"),
          {"click_re": "^Merge \\d+ accepted", "wait": 4000},
          {"expect": "Merged", "timeout": 90000}),
        S(ADMIN, "The draft is brought up to date with the model",
          look("#/merge-requests/{$mr}", "What happens to", reload=True, timeout=180000),
          {"click": "Refresh {other_name}", "wait": 4000},
          {"expect": "now holds what", "timeout": 90000}),
        S(MODEL_ADMIN, "Model admin: the models, their hierarchy, the drafts and the wizards",
          look("#/model-admin"),
          look("#/model-admin/list"), {"fill": "Search name, description, owner, industry", "value": "self_test"},
          look("#/model-admin/hierarchy"), {"click": "Fit", "exact": True},
          look("#/model-admin/drafts"), {"click": "Rejected"},
          look("#/model-admin/wizards"), {"click": "Start…"}, {"press": "Escape", "wait": 600},
          look("#/model-admin/{m}/tags"), look("#/model-admin/{m}/metamodel"),
          look("#/model-admin/{m}/merge-requests")),
    ]},
    {"title": "The project lead starts the transformation project", "scenes": [
        S(ADMIN, "The admin shows the project lead the project templates, bases, principles and libraries",
          look("#/project-admin"),
          look("#/project-admin/list"),
          look("#/project-admin/template-setup"), {"fill": "Find by name", "value": "Vision"},
          look("#/project-admin/templates"), {"click": "Open", "exact": True},
          look("#/project-admin/bases"), {"click": "☰ List"},
          look("#/project-admin/principles"), {"fill": "Search principles", "value": "Northwind"},
          look("#/project-admin/libprojects"),
          look("#/project-admin/library"), {"click": "Open", "exact": True}),
        S(LEAD, "New project: the wizard Claims modernisation was set up with, opened",
          look("#/projects/new?template=blank", "Kind of project"),
          {"click": "+ Select existing models"}, {"press": "Escape", "wait": 600}),
        S(LEAD, "Claims modernisation, on the current state and the draft as its target",
          look("#/projects"), {"fill": "Search", "value": "self_test"},
          look("#/projects/{sp}", "{sp_name}")),
        S(LEAD, "The project lead chooses a full TOGAF cycle",
          {"click": "Choose…", "optional_alt": "Change…", "within": ".iteration-bar"},
          {"choose": "Full cycle", "within": DIALOG},
          {"click": "Save", "exact": True, "within": DIALOG},
          {"expect": "a Full cycle", "timeout": 60000},
          {"expect_not": "Note (optional)", "timeout": 8000}),
        S(LEAD, "The team: the architect, the approver and the stakeholder join, and the approver signs off",
          look("#/projects/{sp}/about", "Who signs off"),
          {"click": "Change", "exact": True},
          *_person("{user:architect}", "Architect"),
          *_person("{user:history-viewer}", "Stakeholder"),
          *_person("{user:report-viewer}", "Stakeholder"),
          {"choose": "{user:history-viewer}", "checked": True},
          # the approver alone: the project's maker (the run's Super Admin) signed off too, so an approval needed 2 of 2
          # and part 7's stayed open (run 15, D1054)
          {"choose": "{user:super-admin}", "checked": False, "optional": True},
          {"click": "Save", "exact": True, "wait": 2000},
          {"expect": "Who signs off"},
          {"expect": "{user:history-viewer}"}),
        S(LEAD, "The charter and the base",
          look("#/projects/{sp}/charter"), {"click": "✎ Change"}, {"click": "Cancel", "exact": True, "optional": True},
          look("#/projects/{sp}/base"), {"click": "Fit", "exact": True}),
        S(LEAD, "The plan: phase B's dates, the architecture board as a milestone, and a status report",
          look("#/projects/{sp}/projectplan", "The phases"),
          {"click": "change", "exact": True, "row": "Business Architecture"},
          {"fill": "Start of B", "value": "2026-01-05"},
          {"fill": "End of B", "value": "2026-02-27"},
          {"click": "Save", "exact": True, "row": "Business Architecture", "wait": 1500},
          {"expect": "Phase B is planned from 2026-01-05 to 2026-02-27"},
          {"fill": "Milestone name", "value": "Northwind {sid} architecture board"},
          {"fill": "Milestone date", "value": "2026-02-27"},
          {"click": "Add", "exact": True, "within": ".project-plan", "wait": 1500},
          {"expect": "Northwind {sid} architecture board"},
          {"select": "Status", "option": "Amber", "within": ".project-plan"},
          {"fill": "Status summary", "value": "Northwind {sid}: the current state is in; the target is being drawn"},
          {"click": "Report", "exact": True, "wait": 1500},
          {"expect": "Status reported: amber"}),
        S(LEAD, "A task, a key question and the board's meeting in the calendar",
          look("#/projects/{sp}/tasks", "a scratchpad, not a plan"),
          {"fill": "A new task", "value": "Northwind {sid} review the claims portal"},
          {"click": "＋ Add", "exact": True},
          {"expect": "Northwind {sid} review the claims portal"},
          look("#/projects/{sp}/questions", "Add a key question"),
          {"click": "+ Add a key question"},
          {"fill": "The question", "value": "Northwind {sid}: keep the policy ledger?"},
          {"click": "Add the question"},
          {"expect": "Northwind {sid}: keep the policy ledger?"},
          look("#/projects/{sp}/calendar", "Today"),
          {"click": "＋ Event", "opens": ".ed-dialog"},
          {"fill": "Topic", "value": "Northwind {sid} board meeting", "within": ".ed-dialog"},
          {"click": "Save", "exact": True, "within": ".ed-dialog"},
          {"click": "Month", "exact": True},
          {"expect": "Northwind {sid} board meeting"}),
        S(LEAD, "Standards and principles for the project",
          look("#/projects/{sp}/standards", "Add a standard"),
          {"click": "＋ Add a standard"},
          {"fill": "Name", "value": "Northwind {sid} claims data standard", "within": ".ed-dialog"},
          {"click": "Save", "exact": True, "within": ".ed-dialog"},
          {"fill": "Search standards", "value": "Northwind {sid}"},
          {"expect": "Northwind {sid} claims data standard"},
          look("#/projects/{sp}/principles", "Add a principle"),
          {"click": "＋ Add a principle"},
          {"fill": "Name", "value": "Northwind {sid} one claims record", "within": "article[aria-label=\"A new principle\"]"},
          {"click": "Save", "exact": True, "within": "article[aria-label=\"A new principle\"]"},
          {"expect": "Northwind {sid} one claims record"}),
        S(LEAD, "The organisation and the stakeholders",
          look("#/projects/{sp}/organisation"),
          {"fill": "Name", "value": "Northwind {sid} head of claims"},
          {"fill": "Role on the project", "value": "Sponsor"},
          {"click": "＋ Add", "exact": True},
          {"fill": "Search people and roles", "value": "Northwind {sid}"},
          {"expect": "Northwind {sid} head of claims"},
          {"click": "▦ By role"}, {"click": "☰ List"},
          look("#/projects/{sp}/stakeholders", "Add a stakeholder"),
          {"click": "+ Add a stakeholder", "opens": ".ed-dialog"},
          {"fill": "Name", "value": "Northwind {sid} claims handlers", "within": ".ed-dialog"},
          {"click": "Position", "exact": True, "within": ".ed-dialog"},
          {"select": "Power", "option": "High", "within": ".ed-dialog"},
          {"click": "Save", "exact": True, "within": ".ed-dialog"},
          {"fill": "Search stakeholders", "value": "Northwind {sid}"},
          {"expect": "Northwind {sid} claims handlers"}),
        S(LEAD, "A survey to the architect: is the current state right?",
          look("#/surveys", "Surveys"),
          {"fill": "New survey title", "value": "self_test_{sid} Northwind current state check"},
          {"click": "＋ New survey", "wait": 1500},
          {"remember": "survey", "url": "#/surveys/([^/?#]+)"},
          {"expect": "Who it is for"},
          {"click": "＋ Section"},
          {"click": "＋ Question"},
          {"fill": "What do you want to ask?", "value": "Is the current state right?"},
          {"fill": "Option 1", "value": "Yes"},
          {"fill": "Option 2", "value": "No"},
          {"click": "Save questions", "wait": 1500},
          {"fill": "Person", "value": "{user:architect}"},
          {"click": "Add", "exact": True, "wait": 1500},
          {"click": "Send", "exact": True, "wait": 2000},
          {"expect": "Sent:"}),
        S(ARCH, "The architect answers the survey",
          look("#/surveys/{$survey}/answer", "Is the current state right?"),
          {"choose": "Yes"},
          {"click": "Send my answers", "wait": 2000}),
        S(LEAD, "The project lead reads the answer and closes the survey",
          look("#/surveys/{$survey}/results", "Results:"),
          {"download": "⬇ Excel"},
          look("#/surveys/{$survey}", "self_test_{sid} Northwind current state check"),
          {"click": "Close", "exact": True, "wait": 1500}),
    ]},
    {"title": "The architect explores", "scenes": [
        S(ARCH, "Where the work is: the start page, Architecture Work and the more page",
          look("#/", "Architecture Work"),
          {"click": "Architecture Work", "exact": True}, {"expect": "My models"}, {"press": "Escape"},
          look("#/work"), {"fill": "Search", "value": "Northwind"}, {"click": "☰ List"},
          look("#/more")),
        S(ARCH, "The architect's project: Claims modernisation, with the team in it",
          look("#/projects/{sp}", "{sp_name}"), look("#/projects/{sp}/home"),
          {"click": "Preliminary", "optional": True}),
        S(ARCH, "Search across every model",
          look("#/search"), {"fill": "Name, ID, description, tag or any value", "value": "Northwind"},
          {"click": "Search", "exact": True},
          {"expect": "Northwind {sid} claims portal", "optional": True}),
        S(ARCH, "The model library and the project library",
          look("#/", "Architecture Work"),
          {"click": "Architecture Work", "exact": True},
          {"click": "Model library", "within": ".tm-area.open"}, {"expect": "Library"},
          {"click": "Architecture Work", "exact": True},
          {"click": "Project library", "within": ".tm-area.open"}, {"expect": "Project library"},
          look("#/library"), look("#/project-library")),
        S(ARCH, "The TOGAF guides in the reference library, and the enterprise library",
          look("#/reference-library", "The TOGAF guides EA Explorer follows"),
          {"click": "The TOGAF guides EA Explorer follows"}, {"expect": "Architecture Project Management"},
          look("#/enterprise-library"), {"fill": "Search the library", "value": "claims"}),
        S(ARCH, "The enterprise repository: the board, the calendar, capabilities, compliance and decisions",
          look("#/repository"),
          look("#/repository/board"),
          look("#/repository/calendar"), {"click": "Week", "exact": True, "optional": True},
          look("#/repository/capability"), {"fill": "Find", "value": "claims"},
          look("#/repository/compliance"), {"fill": "Find", "value": "claims"},
          look("#/repository/decisions"), {"fill": "Find", "value": "claims"}),
        S(ARCH, "The repository's measures, people and sheets, and the reference architectures",
          look("#/repository/measures"),
          look("#/repository/people"), {"fill": "Find", "value": "Northwind"},
          look("#/repository/sheets"),
          look("#/repository/reference/common"), look("#/repository/reference/foundation"),
          look("#/repository/reference/industry"), look("#/repository/reference/own")),
        S(ARCH, "The current state beside the draft: gaps and what they have in common",
          look("#/compare"),
          look("#/compare/gaps"), {"fill": "Filter by name", "value": "self_test", "optional": True},
          look("#/compare/gaps/results"),
          look("#/compare/common"), look("#/compare/common/new")),
        S(ARCH, "The models: the list, the hierarchy and the drafts",
          look("#/metamodel"), {"fill": "Search name, description, owner, industry", "value": "self_test"},
          look("#/metamodel/hierarchy"),
          look("#/metamodel/drafts"), {"click": "Sent back", "optional": True}),
        S(ARCH, "The merge requests, the change log and the archive",
          look("#/merge-requests"),
          look("#/change-log"), {"fill": "Search item, model, user or value", "value": "Northwind", "optional": True},
          look("#/archive"), {"click": "Show the deleted ones too", "optional": True}),
        S(ARCH, "The enterprise's principles, governance and maturity",
          look("#/principles"), {"fill": "Search principles", "value": "claims"}, {"click": "Expand all", "optional": True},
          look("#/governance"),
          look("#/maturity")),
        S(ARCH, "Help for any page: F1",
          look("#/metamodel/{m}", "{model_name}"),
          {"press": "F1"}, {"expect_sel": ".help-panel"}, {"press": "Escape"}),
        S(ADMIN, "Discovery projects: an AI reads the sources through MCP, so the story only opens the set-up",
          look("#/discovery-projects"),
          {"click": "＋ Set up a discovery project"}, {"press": "Escape", "wait": 600}),
        S(ADMIN, "How an AI assistant connects through MCP, its tools and what it did",
          look("#/mcp"), look("#/mcp/tools"), {"fill": "Find a tool", "value": "model"},
          look("#/mcp/activity"), {"select": "Last", "option": "30 days"}),
    ]},
    {"title": "The admin looks after the installation (looking only)", "scenes": [
        S(ADMIN, "Health and the system",
          look("#/admin/health"), look("#/admin/system")),
        S(ADMIN, "The containers, the hosts and the jobs",
          look("#/admin/containers"), look("#/admin/hosts"), look("#/admin/jobs")),
        S(ADMIN, "Alerts, quality, sizing and scaling",
          look("#/admin/alerts"), look("#/admin/quality"), look("#/admin/sizing"), look("#/admin/scaling")),
        S(ADMIN, "The estate: how the containers fit together, downloaded as a picture",
          look("#/admin/estate/logical", "Download SVG"), {"download": "Download SVG"}),
        S(ADMIN, "Backups, and the site pairings that replicate the content and keep a DR copy (looked at, not changed)",
          look("#/admin/backups", "Site pairings: sync and DR sync"),
          {"fill": "Search by tag, name or who", "value": "Northwind"}),
        S(ADMIN, "Documents: reading scanned pages (OCR), and the wizards",
          look("#/admin/documents", "Documents: read scanned pages (OCR)"),
          look("#/admin/wizards", "First-run setup")),
        S(ADMIN, "The command centre: its commands, what ran and the schedules",
          look("#/admin/commands"), {"fill": "Find a command", "value": "backup"},
          look("#/admin/commands/history"),
          look("#/admin/commands/schedules")),
        S(ADMIN, "The banner, the branding and the SQL page",
          look("#/admin/banner", "Who sees it"),
          look("#/admin/branding"), {"download": "Download CSS"},
          look("#/admin/sql")),
        S(ADMIN, "The self-test itself, and the farm of installations",
          look("#/admin/self-test"), look("#/admin/self-test/summary"),
          look("#/farm"), look("#/farm/connect"),
          look("#/farm/deploy"), {"click": "Show the plan (runs nothing)"}),
    ]},
    {"title": "The business picture", "scenes": [
        S(ARCH, "The Business Model Canvas for claims, agreed",
          look("#/projects/{sp}/canvas", "New canvas"),
          {"click": "＋ New canvas"},
          {"fill": "Canvas name", "value": "Northwind {sid} claims canvas"},
          {"click": "Make the canvas"},
          {"expect": "Northwind {sid} claims canvas"},
          {"select": "More", "option": "Mark it agreed"}),
        S(ARCH, "A customer journey: making a claim",
          look("#/projects/{sp}/journeys", "New journey"),
          {"click": "＋ New journey"},
          {"fill": "Journey name", "value": "Northwind {sid} making a claim"},
          {"click": "Make the journey"},
          {"expect": "Northwind {sid} making a claim"},
          {"click": "＋ stage"},
          {"fill": "Stage name", "value": "Northwind {sid} first notice of loss"},
          {"click": "Save", "exact": True},
          {"expect": "Northwind {sid} first notice of loss"}),
        S(ARCH, "The business artifacts, the other views and documents, and the project's views",
          look("#/projects/{sp}/business"), {"select": "Model", "option": "*"},
          look("#/projects/{sp}/otherdocs"),
          look("#/projects/{sp}/opmodels", "New operating model"),      # Release 17 (D1109): opened, as the canvas tab is
          look("#/projects/{sp}/views"), {"click": "VP-05", "optional": True}),
        S(ARCH, "A tracking sheet of the applications to retire",
          look("#/projects/{sp}/sheets", "Tracking sheets"),
          {"click": "＋ New sheet", "opens": ".ed-dialog"},
          {"fill": "Name", "value": "Northwind {sid} retirements", "within": ".ed-dialog"},
          {"fill": "Columns", "value": "Application, Owner", "within": ".ed-dialog"},
          {"click": "Make it", "exact": True, "within": ".ed-dialog"},
          {"click": "＋ Row"},
          {"download": "⬇ Excel"},
          {"click": "‹ All sheets"},
          {"expect": "Northwind {sid} retirements"}),
        S(ARCH, "Gaps between the current state and the target, the models and their reports",
          look("#/projects/{sp}/analysis"), {"select": "Source (baseline)", "option": "*"},
          look("#/projects/{sp}/models"), look("#/projects/{sp}/reports"), look("#/projects/{sp}/quality")),
        S(ARCH, "Scenarios and scenario planning (the study itself is made with an AI through MCP)",
          look("#/projects/{sp}/scenarios"),
          look("#/projects/{sp}/planning", "Read only")),
        S(ARCH, "Monte Carlo: how sure is the roadmap?",
          look("#/projects/{sp}/montecarlo", "risk scale"),
          {"click": "+ A new study"},
          {"fill": "Name", "value": "Northwind {sid} roadmap"},
          {"select": "What it answers", "option": "Roadmap confidence"},
          {"click": "Make the study"},
          {"expect": "The inputs"},
          {"click": "+ Add a work package"},
          {"fill": "Work package", "value": "Northwind {sid} new claims portal"},
          {"fill": "Low", "value": "2"}, {"fill": "Most likely", "value": "3"}, {"fill": "High", "value": "6"},
          {"click": "Save", "exact": True},
          {"expect": "is saved"},
          {"click": "▶ Run"},
          {"expect": "Half the runs end by", "timeout": 60000}),
        S(ARCH, "An architecture trade-off: where do claim documents live? (D1263)",
          look("#/projects/{sp}/tradeoffs", "Architecture trade-offs"),
          {"click": "+ New trade-off", "opens": ".ed-dialog"},
          {"fill": "The question being decided", "value": "Northwind {sid} where do claim documents live?", "within": ".ed-dialog"},
          {"click": "Make the trade-off", "within": ".ed-dialog"},
          {"expect": "Criteria for selection", "timeout": 30000},
          {"click": "+ Add a criterion"},
          {"fill": "Criterion 1 name", "value": "Northwind {sid} keeps documents 7 years"},
          {"click": "Next: the options ›"},
          {"click": "+ Add an option"},
          {"fill": "Option A name", "value": "Northwind {sid} cloud document store"},
          {"select": "Option A on Northwind {sid} keeps documents 7 years", "option": "Supports · 4"},
          {"click": "+ Add an option"},
          {"fill": "Option B name", "value": "Northwind {sid} the platform's own storage"},
          {"select": "Option B on Northwind {sid} keeps documents 7 years", "option": "Partly · 3"},
          {"click": "Next: compare ›"},
          {"expect": "· highest"},
          {"click": "Next: decide ›"},
          {"choose": "A · Northwind {sid} cloud document store", "checked": True},
          {"fill": "Why it was selected", "value": "Northwind {sid}: keeps documents and opens them fastest"},
          {"click": "Save the decision"},
          {"expect": "Criteria: 1 met · 0 partly · 0 not met", "timeout": 30000}),
        S(ARCH, "Sprints, the enterprise repository in the project's scope and the content framework",
          look("#/projects/{sp}/sprints"),
          look("#/projects/{sp}/archrepo"), {"click": "Foundation architectures"},
          look("#/projects/{sp}/content"), {"click": "＋", "exact": True}, {"press": "Escape", "wait": 600}),
        S(ARCH, "The project's library and its reference material",
          look("#/projects/{sp}/library"), {"fill": "Search the library", "value": "claims"},
          look("#/projects/{sp}/library/reference")),
        S(LEAD, "A decision in the governance log, and the risk register",
          look("#/projects/{sp}/governance"),
          {"click": "＋ Log a record"},
          {"fill": "Title", "value": "Northwind {sid} keep the policy ledger", "within": ".ed-dialog"},
          {"click": "Save", "exact": True, "within": ".ed-dialog"},
          {"fill": "Search the log", "value": "Northwind {sid}"},
          {"expect": "Northwind {sid} keep the policy ledger"},
          {"click_re": "^Risks\\b"}, {"expect": "Risk register"}),
    ]},
    {"title": "Documents, ADM phases and sign-off", "scenes": [
        S(ARCH, "Phase A: the architect adds the architecture vision, a deliverable",
          *_doc(DOC1, True)),
        S(ARCH, "The architect sends it for approval",
          *_send(DOC1)),
        S(ARCH, "The architect may not approve it: only its signer is offered Approve",
          look("#/projects/{sp}/signoff", "Sent for approval"),
          {"absent": "Approve", "exact": True, "row": DOC1}),
        S(APPROVER, "The approver rejects it: the costs are missing",
          look("#/projects/{sp}/signoff", "Sent for approval"),
          {"answer": "Not yet: add the cost of the new claims portal"},
          {"click": "Reject", "exact": True, "row": DOC1, "wait": 2000},
          {"expect_sel": _state(DOC1, "red")}),
        S(ARCH, "The architect adds the vision again, with the costs, and sends it",
          *_doc(DOC2, False), *_send(DOC2)),
        S(APPROVER, "The approver approves it",
          look("#/projects/{sp}/signoff", "Sent for approval"),
          {"answer": "Approved for the architecture board"},
          {"click": "Approve", "exact": True, "row": DOC2, "wait": 2000},
          {"expect_sel": _state(DOC2, "green")}),
        S(LEAD, "The project lead marks phase A complete",
          look("#/projects/{sp}/phases?phase=A", "Architecture Vision"),
          {"click": "Mark the phase complete", "wait": 1500},
          {"expect": "phase complete"}),
        S(ARCH, "Change documents across the models",
          look("#/change-documents")),
        S(APPROVER, "The approver's notifications and tasks",
          look("#/notifications"), {"fill": "Search", "value": "Northwind"},
          look("#/notifications/tasks"), {"fill": "Search", "value": "Northwind"}),
        S(ARCH, "The architect's notifications: received, sent, and a new one written but not sent",
          look("#/notifications/received"), {"fill": "Search, or a number", "value": "Northwind"},
          look("#/notifications/sent"), {"fill": "Search, or a number", "value": "Northwind"},
          look("#/notifications/new"), {"fill": "Subject", "value": "Northwind {sid} not sent"}),
        S(STAKE, "The stakeholder asks the service desk",
          look("#/service-desk"),
          look("#/service-desk/ask"), {"click": "Something else"},
          look("#/service-desk/mine"), {"fill": "Words or REQ-number", "value": "Northwind"}),
        S(ADMIN, "The admin, who runs the service desk, looks at the queue",
          look("#/service-desk/queue"), {"fill": "Words or REQ-number", "value": "Northwind"}),
        S(LEAD, "The project lead marks the project complete",
          look("#/projects/{sp}", "{sp_name}"),
          {"click": "Mark the project complete", "wait": 2000},
          {"expect": "Reopen the project"}),
    ]},
    # the whole set-up of an EA capability (D1262; owner, 21 Dec 2026, 21:28: "Run one story test in UI for entire
    # architecture capability setup"): the kind of project chosen, its target model, the twelve key questions it
    # suggests, the project made, the home's warning, one question answered and accepted, the warning one shorter
    {"title": "Northwind sets up its EA capability", "scenes": [
        # the kind is chosen on the list of kinds and opens the wizard at #/projects/new?template=<code> (Projects.jsx
        # template-card): opened by its address, as the journey does (the full test of 26 Dec 2026: "step 2 (click
        # Establish or evolve the EA capability)" failed; D1285)
        S(LEAD, "Northwind's own architecture practice: the project lead chooses Establish or evolve the EA capability",
          look("#/projects/new", "Establish or evolve the EA capability"),
          look("#/projects/new?template=ea-capability", "The EA practice to be", timeout=30000)),
        S(LEAD, "The EA practice to be: a new model from the EA capability model template",
          {"click": "+ New model…", "within": EA_PRACTICE},
          {"click": "Create empty", "within": DIALOG},
          {"select": "Its metamodel comes from", "option": "EA capability model template", "within": DIALOG},
          {"fill": "Name", "value": EA_MODEL, "within": DIALOG},
          {"click": "Add the model", "within": DIALOG},
          {"expect": EA_MODEL}),
        # named first: the wizard lets no one past a step still missing something (Projects.jsx blockedAt), and the Key
        # questions step shows each question in a box to edit, found by its value (D1284, D1285)
        S(LEAD, "The kind of project suggests twelve key questions: what the capability supports, its parts, the type of team, "
                "how success is measured",
          {"click_re": r"^\d+\. Basics"}, {"fill": "Name", "value": EA_PROJECT},
          {"fill": "e.g. Regulatory change", "value": "self_test_{sid} purpose"},
          {"click_re": r"^\d+\. Key questions"},
          *[{"expect_sel": f'input[aria-label^="Question "][value^="{q}"]', "timeout": 30000} for q in (
              "Which work will the EA capability support: strategy, portfolio, projects or solutions",
              "Which parts of the EA capability are in place today",
              "How will the EA team be organised: function-centric, strategy-centric or IT-centric?",
              "How will success be measured?")],
          {"expect": "suggested"}),
        S(LEAD, "Reviewed and made",
          {"click_re": r"^\d+\. Review"}, {"click": "Create the project", "exact": True},
          {"remember": "eacap", "url": r"#/projects/([0-9a-f][0-9a-f-]{5,})(?:[/?]|$)", "timeout": 300000},
          {"expect": EA_PROJECT, "timeout": 300000}),
        S(LEAD, "Its home warns: twelve questions this kind of project should settle, and nothing is blocked",
          look("#/projects/{$eacap}", "12 of 12 key questions suggested for this kind of project", timeout=60000),
          {"expect": "nothing is blocked"}),
        S(LEAD, "The type of team is answered: strategy-centric, reporting to the strategy office",
          look("#/projects/{$eacap}/questions", "How will the EA team be organised"),
          {"click": "✎ Answer it", "within": EA_TEAM},
          {"type": "Northwind {sid}: strategy-centric, reporting to the strategy office", "into": ".kq-answer-form .rich-edit", "then": ""},
          # an answer points to a document, a link or a view (KeyQuestions.jsx: "Answer it" waits for one); this question
          # has no view and the project's documents are still being made, so a link: the steering meeting's minutes
          # (the full test of 27 Dec 2026: "Answer it" is disabled; D1289)
          {"click": "+ a link", "within": ".kq-answer-form"},
          {"fill": "Link 1", "value": "#/projects/{$eacap}", "within": ".kq-answer-form"},
          {"fill": "Link 1: what it is", "value": "the steering meeting's minutes", "within": ".kq-answer-form"},
          {"click": "Answer it", "exact": True, "within": ".kq-answer-form"}),
        S(LEAD, "The CIO agreed in the steering meeting: the project lead records the acceptance",
          {"click": "Record the stakeholder's decision…", "within": EA_TEAM},
          {"fill": "Who decided", "value": "Northwind {sid} CIO"},
          {"click": "Record it", "exact": True}),
        S(LEAD, "The home now lists eleven questions left to settle",
          look("#/projects/{$eacap}", "11 of 12 key questions suggested for this kind of project", reload=True, timeout=60000)),
    ]},
    {"title": "Wrap-up", "scenes": [
        S(STAKE, "The stakeholder reads the project: its report, downloaded for Excel",
          look("#/projects/{sp}/report", "CSV"),
          {"click": "⬇ CSV (opens in Excel)", "exact": True}),
        S(STAKE, "The canvas, the key question and the board meeting the team made",
          look("#/projects/{sp}/canvas", "Northwind {sid} claims canvas"),
          look("#/projects/{sp}/questions", "Northwind {sid}: keep the policy ledger?"),
          look("#/projects/{sp}/calendar", "Today"), {"click": "Month", "exact": True},
          {"expect": "Northwind {sid} board meeting"}),
        S(STAKE, "The approved architecture vision",
          look("#/projects/{sp}/signoff", "Sent for approval"),
          {"expect_sel": _state(DOC2, "green")}),
        S(STAKE, "The documentation: searched, and three guides",
          look("#/documentation", "Documentation for"),
          {"fill": "Search", "value": "backup", "wait": 800}, {"expect": "ackup"},
          look("#/documentation/readme", "Print or save as PDF"),
          look("#/documentation/capabilities", "Print or save as PDF"),
          look("#/documentation/command-line-help", "Print or save as PDF")),
        S(STAKE, "The rest of the documentation: setting up, backups, the monthly drill and the sync demo",
          look("#/documentation/setting-up"), look("#/documentation/backup-disaster-recovery"),
          look("#/documentation/backup-drill-monthly"), look("#/documentation/sync-demo")),
        S(STAKE, "How EA Explorer is tested end to end: this story, and each screen's calls as API scenarios",
          look("#/documentation/end-to-end-tests", "End-to-end tests: the story and the API scenarios"),
          look("#/documentation/api-scenarios", "API scenarios")),
        S(ARCH, "The architect puts their TOGAF skills back as they were",
          look("#/my-profile", "TOGAF roles and skill levels"),
          {"choose": "Data Architect", "checked": False},
          {"select": "My level in Data", "option": "not said"},
          {"click": "Save my skills", "wait": 1500},
          {"expect": "Your skills are"}),
        # the backup and restore last, after all the work (owner, 1 Dec 2026, 06:43: "do the backup and restore at the end
        # of the work not in middle"; D1031): the model backed up with everything in it, a mistake, the backup put back
        S(MODEL_ADMIN, "After the work, the model admin commits what is pending and backs the model up",
          *_commit_all("Northwind {sid}: the work so far"),
          look("#/metamodel/{m}/backups", "Back up now"),
          {"fill": "Why, e.g. before reorganising capabilities", "value": "Northwind {sid} after the work"},
          {"click": "Back up now"},
          {"expect": "Backing up in the background"},
          look("#/metamodel/{m}/backups", "Northwind {sid} after the work", reload=True, timeout=180000)),
        S(MODEL_ADMIN, "A mistake: an application added by accident",
          *_entry(), *_app("Northwind {sid} mistake", "a mistake"),
          {"fill": "Filter", "value": "Northwind {sid} mistake", "wait": 800},
          {"expect": "Northwind {sid} mistake"},
          *_commit_all("Northwind {sid}: a mistake")),     # committed, so the backup put back takes it away (D1030)
        S(MODEL_ADMIN, "The backup is put back over the model",
          look("#/metamodel/{m}/backups", "Northwind {sid} after the work"),
          {"click": "Restore...", "row": "Northwind {sid} after the work", "opens": DIALOG},
          {"fill": "Type the model's name", "value": "{model_name}", "within": DIALOG},
          {"click": "Restore", "exact": True, "within": DIALOG, "wait": 2000},
          {"expect": "Restoring in the background"},
          look("#/metamodel/{m}/backups", expect_sel="tr:has-text(\"over the model\") .status.ok", reload=True,
               timeout=300000)),
        S(MODEL_ADMIN, "The mistake is gone and Northwind's applications are still there",
          *_entry(),
          {"fill": "Filter", "value": "Northwind {sid}", "wait": 1500},
          {"expect": "Northwind {sid} claims portal"},
          {"expect_not": "Northwind {sid} mistake", "timeout": 3000}),
    ]},
]


# ---------------------------------------------------------------- what the story covers
def scenes() -> list[tuple[int, dict]]:
    """Every scene with its part's number (1-based)."""
    return [(n, sc) for n, part in enumerate(PARTS, 1) for sc in part["scenes"]]


def _canon(route: str) -> str:
    """A screen, as screen_coverage counts it, with the story's placeholders as ids."""
    from .screen_coverage import screen
    return screen(route)


def planned_screens() -> list[str]:
    """The screens the story opens (by address, or by a click: reaches), in the order it first opens them."""
    out: list[str] = []
    for _n, sc in scenes():
        for r in [s["open"] for s in sc["steps"] if "open" in s] + sc["reaches"]:
            c = _canon(r)
            if c not in out:
                out.append(c)
    return out


def admin_route(route: str) -> bool:
    """An admin screen: only looked at in the story."""
    return route.split("?", 1)[0].rstrip("/").startswith("#/admin")


# what a step may do on an admin screen: look, search, download (the owner, 30 Nov 2026, 18:01)
LOOKS = ("open", "expect", "expect_not", "expect_sel", "download", "remember", "absent")
SEARCHES = re.compile(r"search|find|words|filter", re.I)


def changes_on_admin_screens() -> list[str]:
    """Each step that would act on an admin screen beyond looking, searching or downloading ([] is right)."""
    out = []
    for n, sc in scenes():
        here = ""
        for s in sc["steps"]:
            if "open" in s:
                here = s["open"]
            if not admin_route(here) or "open" in s:
                continue
            kind = next(iter(s))
            if kind in LOOKS or (kind == "fill" and SEARCHES.search(s["fill"])) or (kind == "press" and s["press"] == "Escape"):
                continue
            out.append(f"part {n}, {sc['caption']}: {kind} {s[kind]} on {here}")
    return out


# ---------------------------------------------------------------- filling in and running
def fill(o: Any, ids: dict[str, str], who: str) -> Any:
    """A scene's texts with the run's ids, the story's project and the test accounts' user names filled in."""
    from .ui_flows import _fill_obj
    sid = ids.get("sid", "")
    if isinstance(o, str):
        o = o.replace("{sp_name}", ids.get("story_project_name", "")).replace("{sp}", ids.get("story_project", ""))
        o = re.sub(r"\{user:([a-z-]+)\}", lambda m: f"svc-self-test-{sid}-{m.group(1)}", o)
        return _fill_obj(o, ids, who)
    if isinstance(o, dict):
        return {k: fill(v, ids, who) for k, v in o.items()}
    if isinstance(o, list):
        return [fill(v, ids, who) for v in o]
    return o


def missing(ids: dict[str, str]) -> list[str]:
    """What the story needs from the run's set-up and has not got (its models and its own project)."""
    return [k for k in NEEDS if not ids.get(k)]


def skipped_parts(record: Callable[..., None], why: str, start: int = 1) -> int:
    """Every part from start recorded as skipped, with why."""
    for n, part in enumerate(PARTS[start - 1:], start):
        record(f"story: part {n}: {part['title']}", "skipped", why, 0)
    return len(PARTS) - start + 1


def summary(entries: list[dict], reached: list[str], started: float, video: str = "") -> dict:
    """story.json: the title, the cast, each part and scene with its picture, and the screens reached."""
    planned = planned_screens()
    parts = []
    for n, part in enumerate(PARTS, 1):
        mine = [e for e in entries if e["part"] == n]
        outcome = ("failed" if any(e["outcome"] == "failed" for e in mine)
                   else "skipped" if not mine or all(e["outcome"] == "skipped" for e in mine) else "passed")
        parts.append({"n": n, "title": part["title"], "outcome": outcome, "scenes": mine})
    return {"title": TITLE, "cast": {r: CAST[r] for r in CAST}, "started": started, "finished": time.time(),
            "parts": parts, "video": video,
            "screens": {"reached": sorted(set(reached)), "planned": planned,
                        "not_reached": [s for s in planned if s not in set(reached)],
                        "left_out": [{"screen": k, "why": v} for k, v in LEFT_OUT.items()]}}


PLAN_NAMES = {"{model_name}": "the run's test model"}


def plan() -> dict:
    """The story as it will be told, before any run (D1029): the same shape as story.json, every scene "planned", so the
    Story tab can show it with or without a run."""
    parts, n = [], 0
    for p, part in enumerate(PARTS, 1):
        mine = []
        for sc in part["scenes"]:
            n += 1
            caption = sc["caption"]
            for k, v in PLAN_NAMES.items():
                caption = caption.replace(k, v)
            screens = list(dict.fromkeys(_canon(s["open"]) for s in sc["steps"] if "open" in s))
            mine.append({"n": n, "part": p, "who": sc["who"], "who_name": CAST[sc["who"]], "caption": caption,
                         "outcome": "planned", "screen": ", ".join(screens), "ms": 0, "shot": "", "detail": ""})
        parts.append({"n": p, "title": part["title"], "outcome": "planned", "scenes": mine})
    return {"title": TITLE, "cast": {r: CAST[r] for r in CAST}, "parts": parts, "video": "", "planned": True,
            "screens": {"reached": [], "planned": planned_screens(), "not_reached": [],
                        "left_out": [{"screen": k, "why": v} for k, v in LEFT_OUT.items()]}}


def prune(folder: Path) -> list[str]:
    """Only the newest story's pictures and video are kept (owner, 1 Dec 2026, 07:39: "Play the story should only keep last
    story video and screens", D1036): the story folder of every other run beside this one removed, and in this one only
    story.webm of the videos (a tab the story opened records one of its own). Returns the runs whose story went."""
    import shutil
    gone = []
    for other in sorted(folder.parent.iterdir()) if folder.parent.is_dir() else []:
        if other.is_symlink() or other.resolve() == folder.resolve() or not (other / FOLDER).is_dir():
            continue                                     # this run, also through a link to it, is kept
        shutil.rmtree(other / FOLDER, ignore_errors=True)
        gone.append(other.name)
    for v in (folder / FOLDER).glob("*.webm") if (folder / FOLDER).is_dir() else []:
        if v.name != "story.webm":
            v.unlink(missing_ok=True)
    return gone


def save(folder: Path, data: dict) -> None:
    """story.json in the run's folder, written after each scene so the Story tab can follow a run as it goes."""
    (folder / FOLDER).mkdir(parents=True, exist_ok=True)
    (folder / FOLDER / FILE).write_text(json.dumps(data, indent=1), encoding="utf-8")


def captions(data: dict) -> str:
    """The captions, one a picture, for the video of the whole app (in the story's zip)."""
    lines = [data.get("title", TITLE), ""]
    for p in data.get("parts", []):
        lines.append(f"Part {p['n']}: {p['title']}")
        for e in p.get("scenes", []):
            lines.append(f"  {e['n']:03d}  {e.get('who_name', '')}: {e['caption']}  [{e['outcome']}]"
                         + (f"  {e['shot']}" if e.get("shot") else ""))
        lines.append("")
    return "\n".join(lines)


MAINTENANCE_WAIT = 600     # how long a scene waits for EA Explorer to come out of a short maintenance (s)


def _scene_entry(n: int, part: int, sc: dict, ids: dict[str, str], outcome: str, detail: str = "", **kw) -> dict:
    """One scene in story.json."""
    return {"n": n, "part": part, "who": sc["who"], "who_name": CAST[sc["who"]], "caption": fill(sc["caption"], ids, sc["who"]),
            "outcome": outcome, "screen": kw.get("screen", ""), "ms": kw.get("ms", 0), "shot": kw.get("shot", ""),
            "detail": detail}


class _Teller:
    """The story told in one page: each scene's steps as its person, a picture after it, what it reached."""

    def __init__(self, page, ids: dict[str, str], folder: Path, base: str, ticket: str):
        from . import ui_flows
        self.uf, self.page, self.ids, self.folder = ui_flows, page, ids, folder
        self.base, self.ticket = base, ticket
        self.state: dict = {"vars": {}, "answer": "", "role": ADMIN}
        self.errors: list[str] = []
        self.reached: list[str] = []
        page.on("dialog", self.on_dialog)
        page.on("pageerror", lambda e: self.errors.append(ui_flows._script_error(e, page)))
        page.on("response", lambda r: self.errors.append(f"{r.request.method} {r.url.split('?')[0]}: {r.status}")
                if "/api/" in r.url and r.status >= 500 else None)

    def on_dialog(self, d) -> None:
        """A prompt (a sign-off's comment) is answered with the scene's "answer"; a confirm is accepted."""
        with contextlib.suppress(Exception):  # noqa: BLE001 - already answered
            if d.type == "prompt":
                d.accept(self.state.get("answer") or getattr(self.page, "_eax_answer", "") or "")
            else:
                d.accept()

    def open_route(self, route: str, role: str | None = None) -> None:
        """Opens a screen as the scene's person (or the role given), signed in with the run's own token for it."""
        self.page.goto(f"{self.base}/?eaxselftest={self.ticket}&eaxrole={role or self.state['role']}{route}",
                       wait_until="domcontentloaded", timeout=60000)

    def wait_out_maintenance(self, seconds: int = MAINTENANCE_WAIT) -> bool:
        """True when the page showed the maintenance page and EA Explorer answers again within `seconds` (its health
        asked every 10 s); False when it was not under maintenance, or still is."""
        page = self.state.get("tab") or self.page
        try:
            shown = page.locator("text=Under maintenance >> visible=true").count() > 0
        except Exception:  # noqa: BLE001 - no page to look at
            shown = False
        if not shown:
            return False
        end = time.time() + seconds
        while time.time() < end:
            time.sleep(10)
            if self.uf._api_answers(page).startswith(" · the API answered its health check in"):
                return True
        return False

    def _steps(self, steps: list[dict]) -> tuple[str, int]:
        """Runs the steps; ("", 0) when done, else why and the step's number. An optional step that fails is passed."""
        for i, s in enumerate(steps, 1):
            try:
                why = self.uf.step(self.page, s, self.open_route, self.state)
            except Exception as exc:  # noqa: BLE001 - a step that times out is a failed step
                why = str(exc).splitlines()[0][:300]
            where = self.uf._here(self.state.get("tab") or self.page)
            if where and not why:
                self.reached.append(_canon(where))
            if why and not s.get("optional"):
                return why, i
        return "", 0

    def scene(self, n: int, part: int, k: int, sc: dict) -> tuple[dict, bytes | None]:
        """Plays one scene; its entry, and its picture when it failed."""
        who = sc["who"]
        self.state["role"] = who
        self.state.pop("tab", None)
        self.errors.clear()
        t0 = time.time()
        steps = fill(sc["steps"], self.ids, who)
        why, at = self._steps(steps)
        if why and self.wait_out_maintenance():
            # EA Explorer was briefly under maintenance (the full test of 26 Dec 2026: the Users screen showed "Under
            # maintenance", the API's health 503, for a moment): the scene again, once it answers, rather than a failure
            self.state.pop("tab", None)
            self.errors.clear()
            why, at = self._steps(steps)
        if not why and self.errors:
            why = "; ".join(self.errors[:5])
        detail = ""
        if why:
            tab = self.state.get("tab") or self.page
            said = self.uf._page_says(tab) + self.uf._api_answers(tab) + self.uf._db_says()
            step = f", step {at} ({self.uf._say(steps[at - 1])})" if at else ""
            detail = f"scene {k} ({who}: {fill(sc['caption'], self.ids, who)}){step}: {why}{said}"
        shot, png = f"{FOLDER}/{n:03d}.jpg", None
        try:
            png = (self.state.get("tab") or self.page).screenshot(full_page=False, type="jpeg", quality=70)
            (self.folder / shot).write_bytes(png)
        except Exception:  # noqa: BLE001 - no picture: the story goes on
            shot, png = "", None
        self.uf._close_tab(self.state)
        entry = _scene_entry(n, part, sc, self.ids, "failed" if why else "passed", detail, shot=shot,
                       screen=_canon(self.uf._here(self.page) or ""), ms=int((time.time() - t0) * 1000))
        return entry, (png if why else None)


def run(ids: dict[str, str], ticket: str, folder: Path, record: Callable[..., None], log: Callable[[str], None] = print,
        touch: Callable[[], None] = lambda: None) -> dict[str, int]:
    """Runs the story headless in one browser; returns its counts. A part that fails stops it: the rest are skipped."""
    from .ui_journeys import base_url
    gone = missing(ids)
    if gone:
        n = skipped_parts(record, f"the run has no {', '.join(gone)} (the story needs the run's models and its own project)")
        return {"parts": n, "skipped": n}
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        n = skipped_parts(record, "Playwright is not in this image (the test runner image has it)")
        return {"parts": n, "skipped": n}
    import os
    base = base_url()
    host = base.split("//", 1)[1].split("/")[0].split(":")[0]
    proxy = os.environ.get("EAX_TEST_PROXY_HOST", "proxy")
    out = folder / FOLDER
    out.mkdir(parents=True, exist_ok=True)
    counts = {"parts": 0, "passed": 0, "failed": 0, "skipped": 0, "scenes": 0}
    entries: list[dict] = []
    started, video, stopped_at, n_scene = time.time(), "", 0, 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=[f"--host-resolver-rules=MAP {host} {proxy}, MAP *.{host} {proxy}",
                                           "--disable-dev-shm-usage"])
        version = f"Chromium {browser.version} (headless, on the server)"
        ctx = browser.new_context(ignore_https_errors=True, viewport={"width": 1400, "height": 900},
                                  record_video_dir=str(out))
        from .ui_pages import quiet
        quiet(ctx)                                  # the What's new note read as seen (D1348)
        if hasattr(ctx, "grant_permissions"):
            ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
        page = ctx.new_page()
        teller = _Teller(page, ids, folder, base, ticket)
        for n, part in enumerate(PARTS, 1):
            counts["parts"] += 1
            name = f"story: part {n}: {part['title']}"
            if stopped_at:
                why = f"the story stopped at part {stopped_at}"
                for sc in part["scenes"]:
                    n_scene += 1
                    entries.append(_scene_entry(n_scene, n, sc, ids, "skipped", why))
                record(name, "skipped", why, 0)
                counts["skipped"] += 1
                continue
            log(f"story, part {n}: {part['title']}")
            t_part, failed, failed_png = time.time(), "", None
            for k, sc in enumerate(part["scenes"], 1):
                n_scene += 1
                if failed:                               # this part's scenes after the one that failed
                    entries.append(_scene_entry(n_scene, n, sc, ids, "skipped", "after the scene that failed"))
                    continue
                entry, png = teller.scene(n_scene, n, k, sc)
                entries.append(entry)
                counts["scenes"] += 1
                if entry["outcome"] == "failed":
                    failed, failed_png = entry["detail"], png
                touch()
                try:
                    save(folder, summary(entries, teller.reached, started))
                except OSError:
                    pass
            ms = int((time.time() - t_part) * 1000)
            if failed:
                stopped_at = n
                counts["failed"] += 1
                record(name, "failed", failed, ms, screenshot=failed_png, browser=version)
            else:
                counts["passed"] += 1
                record(name, "passed", f"{len(part['scenes'])} scenes, as "
                       + ", ".join(dict.fromkeys(CAST[sc["who"]] for sc in part["scenes"])), ms, browser=version)
        try:
            path = page.video.path() if page.video else None
        except Exception:  # noqa: BLE001 - the browser closed by the stall watch: no video, the run goes on (D1052)
            path = None
        for close in (ctx.close, browser.close):
            with contextlib.suppress(Exception):  # noqa: BLE001 - already closed (the stall watch, D942): the results are still kept
                close()
        if path:
            try:
                Path(path).rename(out / "story.webm")
                video = f"{FOLDER}/story.webm"
            except OSError:
                video = ""
    data = summary(entries, teller.reached, started, video)
    try:
        save(folder, data)
        (out / "captions.txt").write_text(captions(data), encoding="utf-8")
        gone = prune(folder)                             # only this, the newest story, is kept (D1036)
        if gone:
            log(f"story: the older stories' pictures and video removed ({len(gone)} run(s))")
    except OSError:
        pass
    left = data["screens"]["not_reached"]
    outcome = "skipped" if stopped_at else "passed"     # a screen a click went past (a redirect) is listed, not failed
    record("story: the screens it reached", outcome,
           f"{len(set(teller.reached))} screens reached of the {len(data['screens']['planned'])} the story opens"
           + (f"; not reached: {', '.join(left[:20])}" if left else "")
           + f"; {len(LEFT_OUT)} left out with why (story.json)", 0, video=video, browser=version)
    return counts


# ---------------------------------------------------------------- docs/story.md
def doc_markdown() -> str:
    """docs/story.md: the story as it is told, part by part, made from PARTS (a test keeps it in step)."""
    out = [f"# The story: {TITLE}", "",
           "Generated by `cd services/api && python -m eax.testing.story` from `services/api/eax/testing/story.py` "
           "(D1026); do not edit by hand. Part of the full test (`eax test story` alone); System admin > Self-test > Story "
           "shows each run's story, its pictures and its video.", "",
           "The people are the run's own test accounts: " + ", ".join(f"{v} (`{k}`)" for k, v in CAST.items()) + ". "
           "Admin screens are only looked at. A part that fails stops the story; the parts after it are skipped.", ""]
    for n, part in enumerate(PARTS, 1):
        out += [f"## Part {n}: {part['title']}", ""]
        for k, sc in enumerate(part["scenes"], 1):
            screens = list(dict.fromkeys(_canon(s["open"]) for s in sc["steps"] if "open" in s))
            out.append(f"{k}. **{CAST[sc['who']].capitalize()}**: {sc['caption']}"
                       + (f" ({', '.join(f'`{x}`' for x in screens)})" if screens else ""))
        out.append("")
    out += ["## Screens left out, and why", ""] + [f"- `{k}`: {v}" for k, v in LEFT_OUT.items()] + [""]
    out += [f"{len(scenes())} scenes in {len(PARTS)} parts; {len(planned_screens())} screens opened.", ""]
    return "\n".join(out)


def main() -> int:
    """Writes docs/story.md (CRLF, as the repository's Markdown is), from a checkout (services/api)."""
    here = Path(__file__).resolve().parents
    if len(here) < 5:
        print("Run this from a checkout of the repository: cd services/api && python -m eax.testing.story")
        return 2
    doc = here[4] / "docs" / "story.md"
    doc.write_bytes(doc_markdown().replace("\n", "\r\n").encode("utf-8"))
    print(f"Wrote {doc}: {len(scenes())} scenes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
