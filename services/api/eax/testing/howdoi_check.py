"""The How do I test (Release 19.5, D1199, D1200; owner, 14 Dec 2026: "let's also add a how do I testing each how do I gets
tested"; 15 Dec 2026, 10:22: "do this now"): every How do I page of the website (docs/site/how-do-i) has an entry here,
saying how its task is tested, and the self-test's browser suite runs the ones done on the screens.

Each page is one of:
  journey   an existing journey of ui_flows.JOURNEYS does the page's task on the screens: the page passes when every run
            of that journey passed (its result is read, the journey is not run twice in a full test; `eax test howdoi`
            runs it)
  steps     the page's own steps, in the journeys' language (ui_flows.step): the task done on the screens, as its roles
  view      a page whose task is to look: its screen opened as its role, showing its content with no script error and no
            server error (weaker than a task done: said so in the report)
  suite     tested by another suite or command (the API, MCP, the tutorials, the backup cases, the DR drill, the
            lifecycle, upgrade and release pack tests, the site mirror): named, so the coverage list says where
  manual    needs something no automated test has (an AI assistant, a Codespace, a second machine, a certificate from a
            real authority): said why
  not yet   not tested yet: the area it belongs to, worked down release by release (the coverage list's honest number)

A unit test (test_d1199_howdoi.py) fails when a How do I page has no entry here, or an entry names a page or a journey
that is not there, so a new page cannot be forgotten.

Results: "how do i: <page>" in the browser suite ("ui"), and one line "coverage: the How do I pages", with how many are
done on the screens, opened, tested elsewhere, manual and not yet.
"""

from __future__ import annotations

from collections.abc import Callable

Record = Callable[..., None]

# the How do I pages' roles as the self-test's test roles (the page's first role is the one it runs as)
ROLE = {"user": "architect", "executive": "report-viewer", "project-admin": "super-admin", "model-admin": "model-admin",
        "system-admin": "super-admin", "developer": "super-admin", "platform-developer": "super-admin",
    "industry-modeller": "library-admin"}


def _view(route: str, role: str = "architect") -> dict:   # noqa: ARG001 - the page's role, kept to read; run as the Super Admin
    """A page whose task is to look: its screen opens as the role, with its heading; outside System admin (whose screens
    show the installation's own problems in red, which are not the screen's) no read refused and said in red (a red
    box alone is often the screen's advice: full test of 15 Dec 2026)."""
    steps = [{"open": route}, {"expect_sel": "main h1, main h2, main [role=tablist]"}]
    if not route.startswith("#/admin/"):
        steps.append({"no_load_error": True})
    return {"how": "view", "role": "super-admin", "steps": steps}


def _screen(route: str, role: str) -> dict:   # noqa: ARG001 - the page's role, kept to read; run as the Super Admin
    """The page's task screen (its "screen:" line, the route its pictures are taken on), opened as its role (the first
    of its roles as a test role; since 15 Dec 2026, 11:34, every page runs as the Super Admin: "Do all the tests as
    super admin. If tested elsewhere skip them"): the screen shows something (a heading, tabs, a form or a table) and, outside System
    admin, no read refused and said in red (D1200; owner, 15 Dec 2026, 10:57: "There should be nothing left in how do i tests"). Reported as
    opened: the task itself is done on the screens only by the pages marked journey or steps."""
    steps = [{"open": route}, {"expect_sel": "main h1, main h2, main h3, main [role=tablist], main form, main table"}]
    if not route.startswith("#/admin/"):
        steps.append({"no_load_error": True})
    return {"how": "view", "role": "super-admin", "steps": steps}


def _suite(what: str) -> dict:
    return {"how": "suite", "where": what}


def _not_yet(area: str) -> dict:
    return {"how": "not yet", "area": area}


def _manual(why: str) -> dict:
    return {"how": "manual", "why": why}


def _by_hand(step: str) -> dict:
    """Done by hand, in the manual test pack (D1210; owner, 16 Dec 2026, 09:46 and 09:47: what needs a person or cannot be
    done unattended, and what changes the installation for everyone, is a manual test, never an automated one)."""
    why = (PEOPLE if step.startswith(("12-", "13-")) else EVERYONE)
    return _manual(f"manual test {step} (manual-tests/cases.py, System admin > Self-test > Manual tests): {why}")


PEOPLE = "it needs a second person, a command on the machine, another site or a file written by hand"
EVERYONE = "it changes the installation, or what every project or model starts from, for everyone"


def _j(name: str) -> dict:
    return {"how": "journey", "journey": name}


BACKUPS = "eax test backup-cases (C0 to C15), eax test backup-restore and eax test lifecycle (D1198), all from the command line"
DR = "the DR drill in eax test full, and eax test lifecycle's DR pack and drill (D1198)"
UPDATES = "eax test upgrade, eax test release-pack and eax test lifecycle (D1194 to D1198)"
MIRROR = "eax test site-mirror (the site pairing both ways, with the simulator)"
MCP = "the MCP suite: every tool an AI assistant calls, called over HTTP with the run's data"
API = "the API suite: every endpoint as every role, allowed and refused"
COMMANDS = "the commands suite (eax test commands, D1208): eax status, eax status problems, eax errors <code> and eax access admins run for real, their words checked"
SELF = "the self-test itself: this run"

PAGES: dict[str, dict] = {
    # ---------------------------------------------------------------- models: content
    "add-an-entity": _j("model content: create, edit, history"),
    "see-an-entitys-history": _j("model content: create, edit, history"),
    "edit-entities-in-the-grid": _j("grid: a cell of the journey's own row typed into and saved, a column hidden, the layout saved as a view"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "delete-an-entity": _j("entity: made, retired, restored, deleted"),
    "add-a-relationship": _j("relationships: one entity related to two, a relationship's attributes, one removed"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "relate-an-entity-to-many": _screen("#/search?q=Claims%20Platform", "architect"),
    "comment-on-an-entity": _j("requests: a note to yourself, started, commented"),   # done on the screens by its batch's journey, as its video shows (D1306); was: no comments on entities: a request (D1207)
    "tag-entities-with-labels": _screen("#/metamodel/{m}/entry", "architect"),   # the Tags field, not the Tags tab (D1207)
    "roll-an-entity-back": _screen("#/search?q=Claims%20Platform", "architect"),
    "see-an-entitys-network": _view("#/metamodel/{m}/graph"),
    "find-and-merge-duplicates": _j("quality and duplicates: find and merge"),
    "commit-your-changes": _j("commits: what the journey made committed, then that commit rolled back"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "resolve-a-clash-when-committing": _screen("#/metamodel/{m}/changes", "architect"),
    "review-someone-elses-changes": _screen("#/metamodel/{m}/changes", "architect"),
    "roll-back-a-commit": _screen("#/metamodel/{m}/changes/history", "model-admin"),
    "go-back-to-a-tag": _screen("#/model-admin/wizards?wizard=restore", "model-admin"),
    "tag-a-model": _screen("#/model-admin/wizards?wizard=tag", "model-admin"),
    "see-the-change-log": _view("#/change-log"),
    "delete-old-change-log-entries": _j("change log: the run's entries found, the delete dialog opened and cancelled"),
    # ---------------------------------------------------------------- models: the metamodel and quality
    "add-an-entity-type": _j("metamodel: a type of the run's own, an attribute, an allowed relationship, a rule"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "add-an-attribute": _j("metamodel: a type of the run's own, an attribute, an allowed relationship, a rule"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "allow-a-relationship": _j("metamodel: a type of the run's own, an attribute, an allowed relationship, a rule"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "set-relationship-attributes": _screen("#/search?q=Claims%20Platform", "architect"),
    "set-up-a-grid-column": _screen("#/metamodel/{m}/grid", "architect"),
    "start-a-metamodel-draft": _screen("#/model-admin/drafts", "model-admin"),
    "review-a-metamodel-draft": _screen("#/model-admin/drafts", "model-admin"),
    "build-a-metamodel-in-excel": _by_hand("13-20"),
    "download-a-metamodel": _j("metamodel download and the model family: the run's model's metamodel downloaded, its child in the hierarchy"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "make-a-model-from-a-metamodel-workbook": _by_hand("13-20"),
    "upgrade-to-another-framework": _screen("#/model-admin/wizards?wizard=upgrade", "model-admin"),
    "add-a-quality-rule": _j("quality: measured, how it is measured, a quality rule made and deleted, the failing checks"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "set-how-quality-is-measured": _screen("#/metamodel/{m}/quality", "model-admin"),
    "run-the-data-quality-wizard": _screen("#/model-admin/wizards?wizard=quality", "model-admin"),
    "see-a-models-quality-score": _view("#/metamodel/{m}/quality", "model-admin"),
    "see-failing-checks": _view("#/metamodel/{m}/checks", "model-admin"),
    "silence-a-check": _by_hand("14-05"),
    "see-quality-across-models": _view("#/admin/quality", "super-admin"),
    "add-your-own-kpi": _j("model KPIs: one of the run's own added, read, stopped"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "see-the-model-kpis": _view("#/metamodel/{m}/kpis"),
    # ---------------------------------------------------------------- models: making, families and the model's life
    "make-a-blank-model": _j("new model from scratch: on the ArchiMate 4 root"),
    "copy-a-model-from-the-library": _j("new model from the library: with its content"),
    "make-a-child-model": _j("new model derived: a child of the run's model"),
    "make-a-model-of-common-elements": _screen("#/compare/common", "model-admin"),
    "extend-from-another-model": _j("link attribute and extend: a type of the run's own with a link, an entity linked, the child extended with it"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "give-a-model-a-new-parent": _screen("#/model-admin/wizards?wizard=family", "model-admin"),
    "detach-a-model-from-its-parent": _j("model family: the run's child detached, then given its parent again"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "push-changes-to-a-child": _screen("#/model-admin/wizards?wizard=to-child", "model-admin"),
    "take-changes-from-the-parent": _screen("#/model-admin/wizards?wizard=down", "model-admin"),
    "send-a-child-for-merge": _j("child merge: send, accept, refresh"),
    "review-a-merge-request": _j("child merge: send, accept, refresh"),
    "split-part-of-a-model": _screen("#/model-admin/wizards?wizard=split", "model-admin"),
    "make-a-separate-copy": _screen("#/model-admin/wizards?wizard=copy", "model-admin"),
    "compare-two-models": _j("compare: a model against itself, nothing differs"),
    "run-a-gap-analysis-between-models": _screen("#/compare/gaps", "architect"),
    "see-the-model-hierarchy": _view("#/model-admin/hierarchy", "model-admin"),
    "see-the-hierarchy": _view("#/metamodel/{m}/hierarchy"),
    "see-every-model": _view("#/model-admin/list", "model-admin"),
    "lock-a-model": _screen("#/model-admin/wizards?wizard=lock", "model-admin"),
    "unlock-a-model": _screen("#/model-admin/wizards?wizard=lock", "model-admin"),
    "freeze-a-model": _screen("#/model-admin/wizards?wizard=freeze", "model-admin"),
    "unfreeze-a-model": _screen("#/model-admin/wizards?wizard=freeze", "model-admin"),
    "archive-a-model": _j("archive: the run's second model archived and reactivated"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "bring-a-model-back-from-the-archive": _j("model copies: a separate copy made, moved to the archive and back, split, the split deleted"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "move-a-model-to-the-archive-database": _screen("#/archive", "model-admin"),
    "reactivate-a-model": _screen("#/model-admin/wizards?wizard=archive", "model-admin"),
    "delete-a-model": _j("model copies: a separate copy made, moved to the archive and back, split, the split deleted"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "hand-over-a-model": _by_hand("13-06"),
    "give-people-roles-on-a-model": _by_hand("13-04"),
    "set-a-models-architecture-level": _screen("#/projects/{p}/edit", "super-admin"),   # the project's Depth (D1207)
    "set-a-models-icon": _screen("#/metamodel/{m}", "model-admin"),
    "pin-a-model-or-project": _screen("#/work?tab=models", "architect"),
    "download-a-model-package": _j("model package: the run's model downloaded as a zip"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "upload-a-model-package": _screen("#/model-admin/wizards?wizard=upload", "model-admin"),
    "add-documents-to-a-model": _j("project uploads: upload a file, replace it, read its versions, delete it"),   # done on the screens by its batch's journey, as its video shows (D1306); was: kept in the project (D1207)
    # ---------------------------------------------------------------- views, drawing and reports
    "make-a-view": _screen("#/metamodel/{m}/views/custom", "architect"),
    "open-a-standard-view": _view("#/metamodel/{m}/views/standard"),
    "copy-a-view-into-your-model": _j("standard view: every way of showing it, copied as the run's model's own view, the copy deleted"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "colour-a-view-as-a-heat-map": _j("viewpoints: open one, copy it, a taken code refused, change the copy, delete it"),
    "see-the-business-view": _view("#/metamodel/{m}/business"),
    "see-the-impact-of-a-change": _view("#/metamodel/{m}/graph", "report-viewer"),
    "draw-a-view": _j("drawn view: drop, bind, create, line, undo, save"),
    "bind-a-drawn-shape": _j("drawn view: drop, bind, create, line, undo, save"),
    "choose-the-stencil": _j("own drawn view: made, its stencil chosen, deleted"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "save-a-picture-as-a-drawn-view": _j("open in draw.io: a picture read only, exported, saved as a drawn view"),
    "export-a-drawn-view": _j("open in draw.io: a picture read only, exported, saved as a drawn view"),
    "open-a-standard-report": _by_hand("13-16"),
    "read-a-dashboard": _by_hand("13-16"),
    "build-your-own-report": _j("report designer: a design of the run's own made, saved and deleted"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "use-a-view-as-project-evidence": _screen("#/metamodel/{m}/views/VP-01", "architect"),
    # ---------------------------------------------------------------- loading and taking data out
    "load-data-from-excel": _suite("the tutorials suite: every lesson's load done on the screens (D1131, D1133)"),
    "correct-a-row-that-failed-to-load": _suite("the tutorials suite: the loads with mistakes (A-02, M-04) on the screens"),
    "bring-data-in-with-the-guide": _j("data in: the bring-in guide, a workbook uploaded and previewed, then forgotten"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "take-data-out-with-the-guide": _screen("#/metamodel/{m}/import", "architect"),
    "download-an-empty-template": _j("data out: the take-out guide, an empty template of the run's model built and downloaded"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "accept-a-delivery": _j("import: upload a delivery, accept, undo"),
    "undo-a-load": _j("import: upload a delivery, accept, undo"),
    "decline-a-delivery": _j("delivery declined: a source of the run's own, a delivery to it declined, the source switched off"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "fill-in-a-delivery-template": _by_hand("13-18"),
    "set-up-a-delivery-source": _screen("#/metamodel/{m}/import/deliveries", "model-admin"),
    "drop-a-file-in-the-import-folder": _by_hand("13-19"),
    "read-a-model-in-excel": _suite("the OData check: the feed read as Excel and Power BI read it (D972)"),
    "read-a-model-in-power-bi": _suite("the OData check: the feed read as Excel and Power BI read it (D972)"),
    "read-an-odata-feed-from-another-system": _suite("the OData check (D972) and the API's discovery checks"),
    "push-data-with-python": _suite(API + "; the API's discovery push source"),
    "receive-webhooks": _suite(API),
    "call-the-rest-api": _suite(API),
    "try-the-api-in-the-browser": _not_yet("the API in the browser"),
    "get-a-token-or-api-key": _suite(API + " (the run's own service accounts and tokens)"),
    "make-a-service-account": _suite(API + " (the run's own service accounts)"),
    "revoke-a-token": _suite(API + " (the run's tokens revoked at its end)"),
    # ---------------------------------------------------------------- projects
    "start-a-blank-project": _screen("#/projects/new?template=blank", "super-admin"),
    "start-a-project-from-a-template": _screen("#/project-admin", "super-admin"),
    "derive-a-new-project": _j("derived project: from the run's project, with a target model of its own, its base read"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "edit-a-project": _j("blank project: made with the run's two models, its gaps and scenarios read, its scope changed, finished"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "finish-a-project": _screen("#/project-admin?wizard=finish", "super-admin"),
    "choose-a-projects-base": _j("derived project: from the run's project, with a target model of its own, its base read"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "choose-the-adm-cycle": _j("project: iteration, frozen phase, back"),
    "follow-the-adm-phases": _view("#/projects/{p}/phases", "super-admin"),
    "tailor-the-adm-steps": _screen("#/projects/{p}/steps", "super-admin"),
    "repeat-a-step": _screen("#/projects/{p}/steps", "super-admin"),
    "set-the-projects-scope": _screen("#/projects/{p}/charter", "super-admin"),
    "add-models-to-a-project": _j("new project's model from scratch: Create empty"),
    "give-people-roles-on-a-project": _by_hand("13-05"),
    "run-a-project-as-its-project-manager": _j("project tasks as the Project Manager: add one, delete it"),   # D1247
    "add-a-task": _j("project tasks: add one, change its status, delete it"),
    "set-task-statuses": _screen("#/projects/{p}/tasks", "super-admin"),
    "add-key-questions": _j("project key questions: ask one, take it out"),
    "answer-a-key-question": _j("key question answered: asked, answered with a link, the stakeholder's acceptance recorded, taken out"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "add-a-standard": _j("project standards: add one, find it, take it out"),
    "add-a-principle-to-a-project": _j("project principles: add one, take it out"),
    "refine-a-principle": _screen("#/projects/{p}/principles", "super-admin"),
    "principles-library": _by_hand("14-15"),
    "add-a-stakeholder": _j("project stakeholders: add one, open it, take it out"),
    "map-stakeholders": _screen("#/projects/{p}/stakeholders", "super-admin"),
    "see-the-projects-organisation": _j("project organisation: add a person, find them, take them out"),
    "add-a-calendar-event": _j("project calendar: add an event, open it, delete it"),
    "subscribe-to-a-project-calendar": _screen("#/projects/{p}/calendar", "super-admin"),
    "make-a-tracking-sheet": _j("project tracking sheet: make one, add a row, download it"),
    "fill-in-the-business-model-canvas": _j("project canvas: make one, mark it agreed, remove it"),
    "map-a-customer-journey": _j("project journeys: make a journey with a stage, remove it"),
    "design-an-operating-model": _j("project operating models: make one, add an item, a target state, compare, a gap made "
                                    "a task, remove it"),
    "compare-business-scenarios": _j("blank project: made with the run's two models, its gaps and scenarios read, its scope changed, finished"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "make-a-gap-analysis": _screen("#/projects/{p}/gaps", "super-admin"),
    "make-a-work-package-from-a-gap": _screen("#/projects/{p}/gaps", "super-admin"),
    "plan-a-migration-from-gaps": _screen("#/model-admin/wizards?wizard=migration", "model-admin"),
    "make-a-migration-plan": _screen("#/projects/{p}/gaps", "super-admin"),
    "track-performance-measures": _screen("#/repository/measures", "super-admin"),
    "assess-ea-capability-maturity": _j("maturity assessment: a draft of the run's own made, then deleted"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "write-the-project-charter": _screen("#/projects/{p}/charter", "super-admin"),
    "approve-a-project-charter": _j("project charter: its scope written, the charter approved"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "see-the-project-report": _j("project tabs that show: the report's CSV, the library's search, a phase opened"),
    "see-the-project-portfolio": _view("#/work?tab=projects", "super-admin"),
    "save-a-project-as-a-template": _by_hand("14-18"),
    "change-a-project-template": _by_hand("14-17"),
    "make-a-library-project": _by_hand("14-18"),
    "build-a-projects-repository": _j("blank project: made with the run's two models, its gaps and scenarios read, its scope changed, finished"),   # done on the screens by its batch's journey, as its video shows (D1306)
    # ---------------------------------------------------------------- documents and deliverables
    "add-a-document-from-a-template": _j("document from a template: a class of the run's own given a template, a document made from it"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "add-a-link-to-a-document": _j("link attribute and extend: a type of the run's own with a link, an entity linked, the child extended with it"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "check-a-document-out": _j("phase documents: a class and a document of the run's own, checked out and in, its history, not needed and back"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "check-a-document-in": _j("phase documents: a class and a document of the run's own, checked out and in, its history, not needed and back"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "see-earlier-versions-of-a-document": _screen("#/projects/{p}/content", "super-admin"),
    "organise-project-documents-in-folders": _screen("#/projects/{p}/otherdocs", "super-admin"),
    "upload-project-files": _j("project uploads: upload a file, replace it, read its versions, delete it"),
    "upload-a-document-template": _by_hand("14-16"),
    "mark-a-template-not-needed": _screen("#/projects/{p}/library", "super-admin"),
    "see-the-content-framework": _view("#/projects/{p}/content", "super-admin"),
    "open-a-deliverable": _view("#/projects/{p}/phases", "super-admin"),
    "approve-a-deliverable": _by_hand("13-09"),
    "record-a-sign-off": _by_hand("13-10"),
    "send-a-sign-off-link": _by_hand("13-08"),
    "request-publishing": _by_hand("14-20"),
    "approve-and-publish": _by_hand("14-20"),
    # ---------------------------------------------------------------- governance, the repository and the board
    "log-a-governance-record": _j("project governance: log a decision, open it, take it out"),
    "add-a-kind-of-governance-record": _j("content framework and a kind of record: the framework read, a kind of the run's own added and removed"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "read-the-governance-log": _view("#/governance", "report-viewer"),
    "accept-a-record-as-the-board": _by_hand("12-13"),
    "run-a-compliance-review": _screen("#/project-admin?wizard=compliance", "super-admin"),
    "see-the-architecture-board": _view("#/repository/board", "report-viewer"),
    "use-the-architecture-repository": _view("#/repository"),
    "see-the-skills-repository": _j("TOGAF skills: on my profile, then by role"),
    "change-your-profile-and-skills": _j("TOGAF skills: on my profile, then by role"),
    "add-to-the-reference-library": _by_hand("14-19"),
    "make-an-architecture-trade-off": _j("project trade-off: question, criterion, two options, compare, decide and record the sign-off"),
    "upload-books-and-reference-material": _j("reference library: TOGAF and ArchiMate books, other material, as a zip or a folder"),
    "promote-a-model-to-the-library": _by_hand("14-20"),
    "withdraw-a-library-model": _by_hand("14-20"),
    "use-an-industry-pack": _j("industry packs from GitHub: every source checked, each pack's state listed"),
    # ---------------------------------------------------------------- surveys, requests and notifications
    "design-a-survey": _j("survey: make, send, answer, Excel"),
    "send-a-survey": _j("survey: make, send, answer, Excel"),
    "answer-a-survey": _j("survey: make, send, answer, Excel"),
    "read-survey-results": _j("survey: make, send, answer, Excel"),
    "collect-data-from-people": _by_hand("13-11"),
    "send-a-request-to-someone": _j("requests: a note to yourself, started, commented"),
    "see-your-requests-and-notifications": _view("#/notifications"),
    "see-what-waits-for-your-approval": _view("#/notifications/received", "report-viewer"),
    "see-background-tasks": _view("#/notifications/tasks"),
    "ask-the-service-desk": _j("service desk: ask for something, take it, answer it, mark it done"),
    "accept-an-answer": _j("key question answered: asked, answered with a link, the stakeholder's acceptance recorded, taken out"),   # done on the screens by its batch's journey, as its video shows (D1306)
    "work-the-service-desk-queue": _j("service desk: ask for something, take it, answer it, mark it done"),
    # ---------------------------------------------------------------- finding and help
    "find-anything": _j("the menu bar: areas, wizards and Find"),
    "search-everything": _screen("#/search", "architect"),
    "get-help-on-any-screen": _j("help and documentation"),
    "read-the-documentation": _j("help and documentation"),
    "see-whats-new": _view("#/documentation?group=Release%20notes"),
    "use-the-standard-look": _screen("#/my-profile?look=standard", "architect"),
    # ---------------------------------------------------------------- discovery and AI
    "set-up-a-discovery-project": _j("enterprise discovery: a discovery project set up, a source added and removed, the project deleted"),   # on the screens since D1345 (the API's discovery checks too)
    "add-a-discovery-source": _j("enterprise discovery: a discovery project set up, a source added and removed, the project deleted"),   # on the screens since D1345
    "read-a-discovery-report": _suite("the API's discovery checks: decision records and dispensations"),
    "connect-your-ai-assistant": _manual("needs an AI assistant of your own; " + MCP),
    "explore-a-model-with-ai": _manual("needs an AI assistant; " + MCP),
    "change-content-with-ai": _manual("needs an AI assistant; " + MCP),
    "analyse-with-ai": _manual("needs an AI assistant; " + MCP),
    "write-a-report-with-ai": _manual("needs an AI assistant; " + MCP),
    "plan-a-project-with-ai": _manual("needs an AI assistant; " + MCP),
    "discover-the-enterprise-with-ai": _manual("needs an AI assistant; " + MCP),
    "use-ai-for-surveys": _manual("needs an AI assistant; " + MCP),
    "look-after-the-installation-with-ai": _manual("needs an AI assistant; " + MCP),
    "see-your-ai-activity": _view("#/mcp/activity?who=me"),
    # ---------------------------------------------------------------- running the installation
    "put-up-a-banner": _j("admin: banner and a schedule, put back"),
    "schedule-a-command": _j("admin: banner and a schedule, put back"),
    "use-the-command-centre": _view("#/admin/commands", "super-admin"),
    "see-the-health-of-every-part": _view("#/admin/health", "super-admin"),
    "see-every-problem-from-the-machine": _suite(COMMANDS),   # a command on the machine (D1208)
    "find-what-an-error-code-means": _suite(COMMANDS),   # a command on the machine (D1208)
    "acknowledge-an-alert": _by_hand("13-21"),
    "set-up-alerts": _by_hand("14-05"),
    "see-the-containers": _view("#/admin/containers", "super-admin"),
    "see-the-databases": _view("#/admin/databases", "super-admin"),
    "see-the-estate": _view("#/admin/estate", "super-admin"),
    "see-the-job-queue": _view("#/admin/jobs", "super-admin"),
    "see-the-licences": _view("#/admin/licences", "super-admin"),
    "see-what-ea-explorer-uses": _view("#/admin/footprint", "super-admin"),
    "read-the-logs": _view("#/admin/logs", "super-admin"),
    "check-database-integrity": _j("database integrity: checked now, nothing fixed"),
    "run-sql": _by_hand("13-15"),
    "size-the-installation": _j("sizing: an estimate made, not saved"),
    "tune-the-installation": _by_hand("14-07"),
    "switch-a-service-on-or-off": _by_hand("14-11"),
    "restart-everything": _suite("eax test commands (every safe eax command) and the full test's clean restart"),
    "set-application-settings": _by_hand("14-04"),
    "export-settings": _j("settings export: every part exported to a file"),
    "import-settings": _by_hand("14-09"),
    "set-what-survives-a-reset": _by_hand("14-08"),
    "set-the-branding": _by_hand("14-03"),
    "follow-a-setup-guide": _by_hand("13-17"),
    "list-the-administrators": _suite(COMMANDS),   # a command on the machine (D1208)
    "finish-the-first-run-setup": _manual("only on a new installation's first start; the release test's basic install "
                                          "goes through it"),
    # ---------------------------------------------------------------- people, access and security
    "see-who-has-a-role": _view("#/admin/users", "super-admin"),
    "give-someone-an-installation-role": _by_hand("13-03"),
    "add-a-person-in-keycloak": _by_hand("13-02"),
    "map-a-keycloak-role": _by_hand("13-07"),
    "map-directory-groups-to-roles": _manual("needs a directory (Entra ID, LDAP) to map from"),
    "unlock-an-administrator": _by_hand("13-12"),
    "reset-an-administrators-password": _by_hand("13-13"),
    "remove-a-lost-authenticator": _by_hand("13-14"),
    "turn-on-multi-factor-sign-in": _manual("needs an authenticator app on a phone"),
    "sign-in-with-break-glass": _suite("the browser suite's break-glass page, in a browser of its own (R3.13)"),
    "set-the-ip-allow-list": _by_hand("14-10"),
    "limit-who-can-reach-ea-explorer": _by_hand("14-10"),
    "put-in-your-certificate": _manual("needs a certificate from a real authority"),
    "upload-your-certificate": _manual("needs a certificate from a real authority"),
    "rotate-everything": _by_hand("14-14"),
    "rotate-one-secret": _by_hand("14-13"),
    "schedule-rotation": _by_hand("14-12"),
    # ---------------------------------------------------------------- backups, DR, sites and updates
    "back-up-now": _suite(BACKUPS),
    "back-up-a-project": _suite(BACKUPS),
    "pin-a-backup": _suite(BACKUPS),
    "set-a-backup-schedule": _suite(BACKUPS + " (C11, the scheduled backup)"),
    "check-a-backup-restores": _suite(BACKUPS),
    "restore-everything": _suite(BACKUPS),
    "restore-part-of-the-installation": _suite(BACKUPS),
    "restore-one-model": _suite(BACKUPS),
    "restore-a-project": _suite(BACKUPS),
    "restore-a-project-from-a-file": _suite(BACKUPS),
    "make-a-dr-pack": _suite(DR),
    "run-a-restore-drill": _suite(DR),
    "switch-to-the-dr-site": _suite(DR),
    "pair-two-sites": _suite(MIRROR),
    "make-a-pairing-key": _suite(MIRROR),
    "accept-a-pairing": _suite(MIRROR),
    "connect-to-another-site": _suite(MIRROR),
    "update-to-a-new-release": _suite(UPDATES),
    "roll-back-an-update": _suite("eax test lifecycle: the way back from a DR pack (D1198)"),
    "choose-update-channels": _by_hand("14-06"),
    "update-on-windows": _suite(UPDATES + " (on Windows)"),
    "make-a-release-pack": _suite("eax test release-pack (D1196)"),
    "install-from-a-release-pack": _suite("eax test release-pack (D1196)"),
    "upgrade-from-a-release-pack": _suite("eax test release-pack (D1196)"),
    "test-upgrades-from-older-releases": _suite(SELF + ": eax test upgrade"),
    "run-the-self-test": _suite(SELF),
    "run-the-quick-test": _suite(SELF + ": eax test quick"),
    "run-the-lifecycle-test": _suite(SELF + ": eax test lifecycle"),
    "watch-a-self-test": _screen("#/admin/self-test", "super-admin"),
    "clear-test-data": _suite(SELF + ": every run removes its own test data at its end"),
    "try-ea-explorer-in-the-lab": _manual("needs a GitHub account and a Codespace (filmed for the Lab's video)"),
}


def counts(pages: dict[str, dict] | None = None) -> dict[str, int]:
    """How many pages of each kind (pure)."""
    out: dict[str, int] = {}
    for e in (pages or PAGES).values():
        out[e["how"]] = out.get(e["how"], 0) + 1
    return out


def journeys(ids: dict[str, str], fill: Callable[[str, dict, str], str]) -> list[dict]:
    """The pages done on the screens by their own steps or opened (steps, view), as journeys ui_flows.run runs: one each,
    as the page's role, named "how do i: <page>"; a page needing a fixture the run has not got (a project) is left out."""
    out = []
    for page, e in sorted(PAGES.items()):
        if e["how"] not in ("steps", "view"):
            continue
        if ("{p}" in str(e["steps"]) and not ids.get("project")) or ("{m}" in str(e["steps"]) and not ids.get("model")):
            continue
        role = e.get("role", "architect")
        steps = [{k: (fill(v, ids, role) if isinstance(v, str) else v) for k, v in s.items()} for s in e["steps"]]
        out.append({"name": f"how do i: {page}", "role": role, "steps": steps, "headless_only": False, "guard": ""})
    return out


def record_the_rest(results: dict[str, str], record: Record) -> dict[str, int]:
    """The pages not run here, each recorded with how it is tested; a page done by a journey takes that journey's result
    (results: journey name without " as <role>" -> passed or failed, from this run). The coverage line last."""
    tally = {"on the screens": 0, "opened": 0, "elsewhere": 0, "manual": 0, "not yet": 0, "failed": 0}
    for page, e in sorted(PAGES.items()):
        how = e["how"]
        if how == "journey":
            got = of_journey(results, e["journey"])
            if got:
                record(f"how do i: {page}", got, f"done on the screens by the journey \"{e['journey']}\"", 0)
                tally["on the screens" if got == "passed" else "failed"] += 1
            else:
                record(f"how do i: {page}", "skipped", f"the journey \"{e['journey']}\" did not run here", 0)
                tally["not yet"] += 1
        elif how == "suite":
            record(f"how do i: {page}", "skipped", f"tested by {e['where']}", 0)
            tally["elsewhere"] += 1
        elif how == "manual":
            record(f"how do i: {page}", "skipped", f"by hand: {e['why']}", 0)
            tally["manual"] += 1
        elif how == "not yet":
            record(f"how do i: {page}", "skipped", f"not tested yet ({e['area']})", 0)
            tally["not yet"] += 1
    return tally


def of_journey(results: dict[str, str], name: str) -> str:
    """A journey's result, its parts' together when it runs in parts ("<name> (part 1 of 2)", ui_flows.in_parts): failed
    when one failed, passed when every one passed, "" when none ran (pure)."""
    got = [o for k, o in results.items() if k == name or k.startswith(name + " (part ")]
    return "" if not got else "failed" if "failed" in got else "passed"


def journey_results(rows: list[tuple[str, str]]) -> dict[str, str]:
    """A journey's result from this run's "journey: <name>[ as <role>]" lines: passed when every run of it passed (pure)."""
    out: dict[str, str] = {}
    for name, outcome in rows:
        if not name.startswith("journey: ") or ": refused to " in name:
            continue
        base = name[len("journey: "):].rsplit(" as ", 1)[0]
        if outcome not in ("passed", "failed"):
            continue
        out[base] = "failed" if outcome == "failed" or out.get(base) == "failed" else "passed"
    return out


def coverage_line(tally: dict[str, int], ran: dict[str, int]) -> tuple[str, str]:
    """The coverage result: the pages done on the screens (by a journey or their own steps), opened, tested elsewhere,
    by hand and not yet (pure)."""
    total = len(PAGES)
    done = tally.get("on the screens", 0) + ran.get("steps passed", 0)
    opened = ran.get("view passed", 0)
    failed = tally.get("failed", 0) + ran.get("failed", 0)
    detail = (f"{done} of {total} How do I pages done on the screens, {opened} opened, {tally.get('elsewhere', 0)} tested by "
              f"another suite or command, {tally.get('manual', 0)} by hand, {tally.get('not yet', 0)} not yet"
              + (f"; {failed} failed" if failed else ""))
    return ("failed" if failed else "passed"), detail
