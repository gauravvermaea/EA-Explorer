"""Architecture projects (phase 13, D258 to D262).

GET    /projects                                   the projects you are on (a Super Admin: all)
POST   /projects                                   create one from the wizard's choices (any user with a global role)
GET    /projects/library                           what the wizard offers: purposes, phases, steps, deliverables and
                                                   artifacts, folders, templates, principles, views, roles
GET    /projects/<p>                               the project: people, sign-off, models, views, principles, steps,
                                                   items, documents, repository state
PUT    /projects/<p>/people                        {members: [{username, role}], signoff: {phase: [usernames]}}
POST   /projects/<p>/items/<i>/choose              {chosen: true|false}: bring a not_for_use item in, or put one out
POST   /projects/<p>/repository                    build the repository in Documents again
POST   /projects/<p>/items/<i>/documents           upload a document (multipart "file")
GET    /projects/<p>/documents/<d>                 download its latest version
GET    /projects/<p>/documents/<d>/history         who did what to it
GET    /projects/<p>/templates/<t>                 a template of the project's libraries, straight from the library
POST   /projects/<p>/steps/<s>/done                {done: true|false}: mark a step done or take the last completion back (contributors)
POST   /projects/<p>/documents/<d>/checkout        check it out to yourself
POST   /projects/<p>/documents/<d>/checkin         check in the new file (multipart "file", "comment" (required), "user_version")
POST   /projects/<p>/documents/<d>/undo-checkout   end a check-out without a new version
POST   /projects/library/templates/<id>/file       a TOGAF template's file (Super Admins; multipart "file"); GET downloads it
GET    /projects/library/templates/<id>/outline    what it holds, as text, to see it in the browser
POST   /projects/library/templates/load            store every matching file of the TOGAF folder (Super Admins)
POST   /projects/library/setup                     {shared: [library ids]}: the template library setup (Super Admins, D264)
POST   /projects/library/libraries                 a new template library from a zip (multipart "file", "name", "description")
GET    /projects/library/libraries/<l>/zip         the library as one zip in its folder layout
POST   /projects/library/libraries/<l>/share       {shared: true|false} (Super Admins)
POST   /projects/library/libraries/<l>/zip         the TOGAF templates as one zip, the I094 download as it is (Super Admins)

Phase 13.0.1 (D274 to D279):
PUT    /projects/<p>                               the edit workflow: the wizard's choices for a live project (background task)
POST   /projects/<p>/files                         a file of the project's own (a contract...; multipart "file")
POST   /projects/<p>/documents/<d>/kind            {kind: Deliverable|Artifact}
POST   /projects/<p>/documents/<d>/signoff         {note}: ask its signers to sign the current version off
POST   /projects/<p>/signoffs/<r>/decide           {decision: approved|rejected, comment}: a signer's own decision
POST   /projects/<p>/signoffs/<r>/record           a signer's decision given outside, with the evidence (multipart)
POST   /projects/<p>/views                    {name, purpose, concerns, stakeholders, element_types}: one of its own
POST   /projects/<p>/finish                        {mode: freeze|merge, target, models: {guid: keep|merge}, note} (background)

Phase 13.0.3 (D281, D282):
GET    /projects/templates                         the project templates (?all=true with retired ones)
POST   /projects/templates                         a new one; PUT /projects/templates/<code> changes or retires one
POST   /projects/<p>/as-template                   {name, description}: save a project's decisions as a template

The content framework (D299):
GET    /projects/<p>/content-framework             the areas and their numbers; GET .../<area> one area as a tree
GET    /repository/summary|governance/<kind>|people|model-levels|project-landscape   the organisation's repository views (D318)
GET    /repository/board|measures/<what>|reference/<part>      the board, performance measures, reference parts (D324)
GET    /tracking-sheets/<org|project>[/<sheet>]   tracking sheets (D325); POST new or upload; PUT/DELETE; /upload; /xlsx
GET    /calendars/<org|project>  events; POST adds; PUT/DELETE /events/<e>; GET /ics; POST /feed; GET /calendar-feed/<token>.ics
GET    /projects/library/template-setup            the defaults: deliverables and artifacts, templates, their areas (D317)
GET    /projects/<p>/cf-tags                       tag items: rows of one kind with their areas; PUT places several at once
PUT    /projects/<p>/items/<i>/content-area        {area}: where a document type sits; .../documents/<d>/content-area: a document
PUT    /projects/library/items/<n>/content-area    {area}: a library document type (Super and Library Admins)

Phase 13.1 (D303-D307):
GET    /projects/bases                             the project hierarchy (bases, library projects, projects below each)
GET    /projects/<p>/base                          its bases and what its base offers; POST {kind, id, take} | {base}
GET    /projects/<p>/standards                     standards by area; POST adds; PUT/DELETE /standards/<s>
GET    /projects/<p>/governance                    the governance log; POST a record | {new_kind} | {remove_kind}; PUT/DELETE /governance/<r>
POST   /projects/<p>/governance/<r>/approval|evidence   send for approval, decide; approve with evidence (D321); GET .../history
GET    /projects/<p>/charter                       the architecture charter; PUT {sections, approve}

The project's organisation (D302): flat, no hierarchy
GET    /projects/<p>/organisation                  people and their role on the project; POST {name, role, username} | {members: true}
PUT    /projects/<p>/organisation/<id>             change one; DELETE takes one out

The organisation's reference library (phase 13.0.8, D300): everyone reads, Super Admins change
GET    /reference-library                          folders, tags, entries (?folder, q searches inside documents, tag, kind)
GET    /reference-library/guides                   the TOGAF guides EA Explorer follows (Release 12, R12.9)
POST   /reference-library/guides-zip               the organisation's own guides as a zip, folders kept (R12.12)
POST   /reference-library/collections/<c>          TOGAF books, ArchiMate books, guides or other reference material: a zip
                                                    ("file") or a folder ("files" with "paths"), folders kept (D1269)
POST   /reference-library/folders | /links | /files  add; GET/PUT/DELETE /reference-library/<e>; POST .../versions; GET .../file

Operating models (Release 17, D1109): states (current, transitions, target), every area a list, gaps to tasks
GET    /projects/<p>/operating-models              the operating models and what one is made of; POST {name, description, template}
GET    /projects/<p>/operating-models/<m>          one with its states; PUT {name, description, status}; DELETE removes it
POST   /projects/<p>/operating-models/<m>/states | tasks | copy | template   a state; gaps made tasks; a copy; a template
GET    /projects/<p>/operating-models/<m>/gaps | export   ?from=&to=; ?format=pdf|png|pptx&state=&compare=
PUT    /projects/<p>/operating-model-states/<s>    a state's name, kind or place; DELETE; POST an item {area, lane, fields}
PUT    /projects/<p>/operating-model-states/<s>/<area>/<i>   an item's fields or place; DELETE removes it
GET    /operating-model-templates                  the templates; DELETE /operating-model-templates/<t> (who saved it, a Super Admin)

Tasks (D298): a scratchpad, no dates
GET    /projects/<p>/tasks                         tasks, statuses, people, steps; POST {title, notes_html, status, assigned_to, step_id}
PUT    /projects/<p>/tasks/<t>                     change one; DELETE deletes it
POST   /projects/<p>/task-statuses                 {name}: a status of the project's own; DELETE ?name= removes it

The stakeholder matrix (D294):
GET    /projects/<p>/stakeholders                  the matrix (?format=csv); POST adds one; POST .../order reorders
PUT    /projects/<p>/stakeholders/<s>              change one (the fields sent); DELETE takes it out
GET    /projects/<p>/stakeholders/<s>/notes        its discussion notes; POST {held_on, title, html} adds one
PUT    /projects/<p>/stakeholder-notes/<n>         change a discussion note; DELETE removes it

The project's own uploads on Other views and documents (D461): anyone on the project uploads and downloads; the uploader,
the Project Admin or Lead Architect, or a Super Admin replaces and deletes
GET    /projects/<p>/other-uploads                 the uploads; POST multipart "file" (one or more), title, description
PUT    /projects/<p>/other-uploads/<d>             {title, description}; DELETE deletes it
POST   /projects/<p>/other-uploads/<d>/replace     multipart "file" (and note): the earlier file stays as an earlier version
GET    /projects/<p>/other-uploads/<d>/versions    its files, newest first; GET .../download (?version=n)
"""

from __future__ import annotations

import logging

from flask import Response, g, request
from flask.views import MethodView
from flask_smorest import Blueprint, abort

from .. import audit
from .. import model_ops as mo
from .. import permissions as perms
from .. import project_work as pw
from .. import projects as pj
from .. import repository as repo
from ..auth import require_auth
from ..db import get_projects_engine
from ..mayan import MayanError
from ..metamodel_edit import EditError
from .models import Free, FreeIn
from .personal import blp as personal_blp

log = logging.getLogger(__name__)
blp = Blueprint("projects", __name__, url_prefix="/api/v1", description="Architecture projects")
SECURITY = [{"bearerAuth": []}]
MAX_UPLOAD = 200 * 1024 * 1024


def _run(fn, write=False, action: str | None = None, obj: str | None = None):
    """fn gets the projects' connection; the repository's is beside it in conn.info["core"] (the same connection while
    proj is in the repository's database, D266)."""
    try:
        with pj.connections(write) as conn:
            out = fn(conn)
            if action:
                audit.record(pj.core(conn), actor=g.user.username, action=action, object_type="project", object_id=str(obj or ""))
            return out
    except (repo.NotFound, EditError) as exc:
        abort(getattr(exc, "status", 404) if isinstance(exc, EditError) else 404, message=str(exc))
    except MayanError as exc:
        abort(exc.status, message=str(exc))


def _file():
    f = request.files.get("file")
    if not f:
        abort(400, message="Send the file as multipart \"file\".")
    data = f.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        abort(413, message="The file is larger than 200 MB.")
    return f.filename or "document", data


def _queue_repository(project_guid: str) -> None:
    """The repository is built in the background (the minute job also picks it up)."""
    try:
        with get_projects_engine().connect() as conn:
            pid = pj.project_row(conn, project_guid)["id"]
        from ..jobs import app as jobs_app
        from ..jobs import project_repository
        with jobs_app.open():
            project_repository.defer(project_id=pid)
    except Exception as exc:  # noqa: BLE001 - no job runner, or one already queued: the minute job builds it
        log.info("project repository not queued now (%s); the minute job builds it", exc)


@blp.route("/projects")
class Projects(MethodView):
    """/api/v1/projects: GET the architecture projects you are on (a Super Admin sees all); ?test_data=1 adds the
    self-test's (R2.11); POST create a project from the wizard: name, purpose, description, parent (a rerun),
    libraries [template library ids, in order; default: every library offered to projects]…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The architecture projects you are on (a Super Admin sees all); ?test_data=1 adds the self-test's (R2.11)"""
        td = request.args.get("test_data") in ("1", "true", "yes")
        return _run(lambda c: {"projects": pj.listing(c, g.user, td), "may_create": pj.may_create(g.user), "setup": pj.setup_state(c),
                               "may_manage": perms.allowed(g.user.roles, "projects.library")})

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data):
        """Create a project from the wizard: name, purpose, description, parent (a rerun), libraries [template library
        ids, in order; default: every library offered to projects], models [{how: added|derived|
        created, model | from, name, copy}], views, principles [{library_id} | {name, statement, rationale,
        implications}], removed_steps [{library_id, reason}], own_steps [{phase, name}], items [library ids chosen; the
        rest come in as not_for_use], kinds {library id: Deliverable|Artifact}, own_items [{phase, name, kind}], members
        [{username, role}], signoff {phase or "": [usernames]}"""
        from .tasks import start, waiting
        if not waiting():   # D273, D267: the project, its model copies and its repository in the background
            def check(c):   # the quick checks now, so the wizard says at once what is wrong
                if not pj.may_create(g.user):
                    raise EditError("Creating a project needs a global role (User, Model Creator or Super Admin).", 403)
                if not pj.setup_state(c)["done"]:
                    raise EditError("A Super Admin finishes the template library setup first (Administration > Project library).", 409)
                pj._check_payload(c, data or {})
            _run(check)
            return start("project.created", None, f"Create the project '{(data or {}).get('name')}'", {"data": data or {}},
                         "#/project-admin")
        out = _run(lambda c: pj.create(c, g.user, data or {}), write=True, action="project.created", obj=(data or {}).get("name"))
        roles = list(g.user.roles)
        for c in out.pop("copies", []):          # model content copies, as for a new model
            try:
                from ..jobs import app as jobs_app
                from ..jobs import copy_model
                with jobs_app.open():
                    copy_model.defer(source=c["source"], target=c["target"], actor=g.user.username, roles=roles, publish=False)
            except Exception:  # noqa: BLE001 - no job runner: copy now
                _run(lambda conn, c=c: mo.run_copy(conn, c["source"], c["target"], g.user.username), write=True)
        _queue_repository(out["project"]["id"])
        return out


@blp.route("/projects/library")
class Library(MethodView):
    """/api/v1/projects/library: GET the project library: what the wizard offers."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The project library: what the wizard offers"""
        def read(c):
            out = pj.library(c)
            out["libraries"] = pj.libraries(c, g.user)
            out["setup"] = pj.setup_state(c)
            return out
        out = _run(read)
        out["may_manage"] = perms.allowed(g.user.roles, "projects.library")
        out["folder_files"] = [str(p.relative_to(pj.LIBRARY_DIR)) for p in pj.templates_in_folder()]
        out["download"] = {"togaf": "https://publications.opengroup.org/i094",
                           "togaf_title": "The TOGAF Standard, 10th Edition: Template Deliverables (The Open Group I094)"}
        return out


@blp.route("/projects/library/templates/<int:template_id>/file")
class TemplateFile(MethodView):
    """/api/v1/projects/library/templates/{template_id}/file: GET download a library template's file (anyone the
    library is offered to); POST store a library template's file in Documents (Super Admins); TOGAF's: your licensed
    copy, unchanged."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, template_id):
        """Download a library template's file (anyone the library is offered to)"""
        data, ctype, name = _run(lambda c: pj.library_template_file(c, g.user, template_id))
        from urllib.parse import quote
        return Response(data, mimetype=ctype or "application/octet-stream",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, template_id):
        """Store a library template's file in Documents (Super Admins); TOGAF's: your licensed copy, unchanged"""
        name, data = _file()
        return _run(lambda c: pj.upload_template(c, g.user, template_id, name, data), write=True,
                    action="project.library.template", obj=template_id)


@blp.route("/projects/library/templates/<int:template_id>/outline")
class TemplateOutline(MethodView):
    """/api/v1/projects/library/templates/{template_id}/outline: GET what a library template holds, to see it without
    downloading it (Template setup's View): Word's headings and paragraphs, PowerPoint's slides, Excel's sheets and
    first rows, a text file's lines; a PDF or a picture is shown as it is (its /file)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, template_id):
        """What a library template holds, as text (anyone the library is offered to)"""
        from .. import file_outline
        data, _ctype, name = _run(lambda c: pj.library_template_file(c, g.user, template_id))
        return file_outline.outline(name, data)


@blp.route("/repository/summary")
class OrgRepository(MethodView):
    """/api/v1/repository/summary: GET the organisation's Architecture Repository map (D318): the Organisation base
    its links open."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The organisation's Architecture Repository map (D318): the Organisation base its links open"""
        from .. import org_repository as orp
        return _run(lambda c: orp.summary(c, g.user))


@blp.route("/repository/governance/<string:kind>")
class OrgGovernance(MethodView):
    """/api/v1/repository/governance/{kind}: GET read only, across the projects you are on: decisions, compliance or
    capability assessments (changed in each project)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, kind):
        """Read only, across the projects you are on: decisions, compliance or capability assessments (changed in each project)"""
        from .. import org_repository as orp
        return _run(lambda c: orp.governance(c, g.user, kind))


@blp.route("/repository/people")
class OrgPeople(MethodView):
    """/api/v1/repository/people: GET read only, across the projects you are on: who works on them, their roles and
    skills."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """Read only, across the projects you are on: who works on them, their roles and skills"""
        from .. import org_repository as orp
        return _run(lambda c: orp.people(c, g.user))


@blp.route("/repository/skills")
class OrgSkills(MethodView):
    """/api/v1/repository/skills: GET the Skills repository (D353): every EA Explorer user (from Keycloak) with the
    skills they gave themselves."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The Skills repository (D353): every EA Explorer user (from Keycloak) with the skills they gave themselves"""
        from .. import skills as sk
        return _run(lambda c: sk.repository(c, g.user))


@personal_blp.route("/skills")
class MySkills(MethodView):
    """/skills: GET your own skills (D353), and the skills others use, to offer as you type; PUT {skills: [tags]}:
    your skills, replaced (free tags, at most 40)."""
    @personal_blp.doc(security=SECURITY)
    @personal_blp.response(200, Free)
    @require_auth()
    def get(self):
        """Your own skills (D353), and the skills others use, to offer as you type"""
        from .. import skills as sk
        return _run(lambda c: sk.mine(c, g.user))

    @personal_blp.doc(security=SECURITY)
    @personal_blp.arguments(FreeIn)
    @personal_blp.response(200, Free)
    @require_auth()
    def put(self, data):
        """{skills: [tags]}: your skills, replaced (free tags, at most 40)"""
        from .. import skills as sk
        return _run(lambda c: sk.set_mine(c, g.user, (data or {}).get("skills") or [], (data or {}).get("togaf_roles"),
                                          (data or {}).get("togaf_levels")), write=True, action="skills.set",
                    obj=g.user.username)


@blp.route("/repository/board")
class OrgBoard(MethodView):
    """/api/v1/repository/board: GET the Architecture Board's members (D324); POST add or change a member {username,
    role}, or take one off {username, remove: true} (Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The Architecture Board's members (D324)"""
        from .. import org_repository as orp
        return _run(lambda c: orp.board(c, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data):
        """Add or change a member {username, role}, or take one off {username, remove: true} (Super Admins)"""
        from .. import org_repository as orp
        d = data or {}
        return _run(lambda c: orp.board_set(c, g.user, d.get("username") or "", d.get("role") or "", bool(d.get("remove"))),
                    write=True, action="repository.board", obj=d.get("username") or "")


@blp.route("/repository/measures/<string:what>")
class OrgMeasures(MethodView):
    """/api/v1/repository/measures/{what}: GET performance measurement across the projects you may see: completion,
    governance, turnaround or coverage."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, what):
        """Performance measurement across the projects you may see: completion, governance, turnaround or coverage"""
        from .. import org_repository as orp
        return _run(lambda c: orp.measures(c, g.user, what))


@blp.route("/repository/reference/<string:part>")
class OrgReferencePart(MethodView):
    """/api/v1/repository/reference/{part}: GET a part of the reference library (foundation, common, industry, own):
    its library models and its documents."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, part):
        """A part of the reference library (foundation, common, industry, own): its library models and its documents"""
        from .. import org_repository as orp
        return _run(lambda c: orp.reference_part(c, g.user, part))


# ---------------------------------------------------------------- calendars (D324): 'org' or a project's guid
@blp.route("/calendars/<string:cal>")
class Calendar(MethodView):
    """/api/v1/calendars/{cal}: GET the calendar's events and their occurrences between ?from= and ?to= (YYYY-MM-DD);
    POST add an event: {topic, starts_on, at_time, minutes, notes, repeat, weekdays, until_on, times}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, cal):
        """The calendar's events and their occurrences between ?from= and ?to= (YYYY-MM-DD)"""
        from .. import calendars as cl
        return _run(lambda c: cl.listing(c, cal, g.user, request.args.get("from"), request.args.get("to")))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, cal):
        """Add an event: {topic, starts_on, at_time, minutes, notes, repeat, weekdays, until_on, times}"""
        from .. import calendars as cl
        return _run(lambda c: cl.add(c, cal, g.user, data or {}), write=True, action="calendar.event.added", obj=cal)


@blp.route("/calendars/<string:cal>/events/<string:eid>")
class CalendarEvent(MethodView):
    """/api/v1/calendars/{cal}/events/{eid}: PUT change an event, or skip one occurrence {skip: YYYY-MM-DD}; DELETE
    delete an event (whoever made it, a Project Admin or Lead Architect, a Super Admin)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, cal, eid):
        """Change an event, or skip one occurrence {skip: YYYY-MM-DD}"""
        from .. import calendars as cl
        return _run(lambda c: cl.update(c, cal, g.user, eid, data or {}), write=True, action="calendar.event.changed", obj=cal)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, cal, eid):
        """Delete an event (whoever made it, a Project Admin or Lead Architect, a Super Admin)"""
        from .. import calendars as cl
        return _run(lambda c: cl.delete(c, cal, g.user, eid), write=True, action="calendar.event.deleted", obj=cal)


@blp.route("/calendars/<string:cal>/ics")
class CalendarIcs(MethodView):
    """/api/v1/calendars/{cal}/ics: GET download the calendar as an iCalendar file."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, cal):
        """Download the calendar as an iCalendar file"""
        from urllib.parse import quote

        from .. import calendars as cl
        body, name = _run(lambda c: cl.download(c, cal, g.user))
        return Response(body, mimetype="text/calendar", headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/calendars/<string:cal>/feed")
class CalendarFeedLink(MethodView):
    """/api/v1/calendars/{cal}/feed: POST your private subscription link for this calendar; {renew: true} makes a new
    one (the old one stops working)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, cal):
        """Your private subscription link for this calendar; {renew: true} makes a new one (the old one stops working)"""
        from .. import calendars as cl
        return _run(lambda c: cl.feed_link(c, cal, g.user, bool((data or {}).get("renew"))), write=True)


@blp.route("/calendar-feed/<string:token>.ics")
class CalendarFeed(MethodView):
    """/api/v1/calendar-feed/{token}.ics: GET a private calendar link, for calendar applications (no sign-in: the
    link is the key; renew it to stop it)."""
    def get(self, token):
        """A private calendar link, for calendar applications (no sign-in: the link is the key; renew it to stop it)"""
        from .. import calendars as cl
        body, _name = _run(lambda c: cl.feed(c, token))
        return Response(body, mimetype="text/calendar")


# ---------------------------------------------------------------- tracking sheets (D325): 'org' or a project's guid
@blp.route("/tracking-sheets/<string:scope>")
class TrackingSheets(MethodView):
    """/api/v1/tracking-sheets/{scope}: GET the sheets of a project, or of the organisation; POST a new sheet: JSON
    {name, description, columns}, or a multipart file (Excel's first tab or CSV) with name."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, scope):
        """The sheets of a project, or of the organisation"""
        from .. import tracking_sheets as ts
        return _run(lambda c: ts.listing(c, scope, g.user))

    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self, scope):
        """A new sheet: JSON {name, description, columns}, or a multipart file (Excel's first tab or CSV) with name"""
        from .. import tracking_sheets as ts
        if request.files.get("file"):
            name, data = _file()
            return _run(lambda c: ts.upload(c, scope, g.user, None, name, data, name=request.form.get("name") or ""), write=True,
                        action="sheet.uploaded", obj=scope)
        d = request.get_json(silent=True) or {}
        return _run(lambda c: ts.create(c, scope, g.user, d), write=True, action="sheet.made", obj=scope)


@blp.route("/tracking-sheets/<string:scope>/<string:sid>")
class TrackingSheet(MethodView):
    """/api/v1/tracking-sheets/{scope}/{sid}: GET a sheet: its columns and rows; PUT change it: {name, description,
    columns, renames, rows: [{id, cells}], add: [cells], delete: [id]}; DELETE delete the sheet."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, scope, sid):
        """A sheet: its columns and rows"""
        from .. import tracking_sheets as ts
        return _run(lambda c: ts.get(c, scope, g.user, sid))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, scope, sid):
        """Change it: {name, description, columns, renames, rows: [{id, cells}], add: [cells], delete: [id]}"""
        from .. import tracking_sheets as ts
        return _run(lambda c: ts.update(c, scope, g.user, sid, data or {}), write=True, action="sheet.changed", obj=sid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, scope, sid):
        """Delete the sheet"""
        from .. import tracking_sheets as ts
        return _run(lambda c: ts.delete(c, scope, g.user, sid), write=True, action="sheet.deleted", obj=sid)


@blp.route("/tracking-sheets/<string:scope>/<string:sid>/upload")
class TrackingSheetUpload(MethodView):
    """/api/v1/tracking-sheets/{scope}/{sid}/upload: POST upload into the sheet: multipart file, how (replace, add,
    update) and key (the column to match on, for update)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, scope, sid):
        """Upload into the sheet: multipart file, how (replace, add, update) and key (the column to match on, for update)"""
        from .. import tracking_sheets as ts
        name, data = _file()
        f = request.form
        return _run(lambda c: ts.upload(c, scope, g.user, sid, name, data, f.get("how") or "replace", f.get("key") or ""), write=True,
                    action="sheet.uploaded", obj=sid)


@blp.route("/tracking-sheets/<string:scope>/<string:sid>/xlsx")
class TrackingSheetXlsx(MethodView):
    """/api/v1/tracking-sheets/{scope}/{sid}/xlsx: GET download as Excel; ?rows=1,2,3 for only those rows (the
    filtered ones)."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, scope, sid):
        """Download as Excel; ?rows=1,2,3 for only those rows (the filtered ones)"""
        from urllib.parse import quote

        from .. import tracking_sheets as ts
        only = [int(x) for x in (request.args.get("rows") or "").split(",") if x.strip().isdigit()] or None
        data, name = _run(lambda c: ts.download(c, scope, g.user, sid, only))
        return Response(data, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/repository/model-levels")
class OrgModelLevels(MethodView):
    """/api/v1/repository/model-levels: GET each model's landscape level from its project's depth (Strategic,
    Segment, Capability) and its role there."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """Each model's landscape level from its project's depth (Strategic, Segment, Capability) and its role there"""
        from .. import org_repository as orp
        return _run(lambda c: orp.model_levels(c, g.user))


@blp.route("/repository/project-landscape")
class OrgProjectLandscape(MethodView):
    """/api/v1/repository/project-landscape: GET each project you see placed in the Architecture Landscape (D1300):
    its level from its scope depth, its models by role and its governance records by kind (counts only)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """Each project you see placed in the Architecture Landscape (D1300): level, models by role, governance counts"""
        from .. import org_repository as orp
        return _run(lambda c: orp.project_landscape(c, g.user))


@blp.route("/projects/library/template-setup")
class TemplateSetup(MethodView):
    """/api/v1/projects/library/template-setup: GET project admin › Template setup (D317): the deliverables and
    artifacts with their content framework areas, and one library's templates with their own areas (?library=guid)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """Project admin › Template setup (D317): the deliverables and artifacts with their content framework areas, and one
        library's templates with their own areas (?library=guid). Super Admins and Library Admins"""
        from .. import content_framework as cf
        return _run(lambda c: cf.template_setup(c, g.user, request.args.get("library") or ""))


@blp.route("/projects/library/items/<int:item>/repository-area")
class LibraryItemRepositoryArea(MethodView):
    """/api/v1/projects/library/items/{item}/repository-area: PUT a deliverable's or artifact's Repository Area:
    {repository_area} ('' = built in; Super and Library Admins)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, item):
        """A deliverable's or artifact's Repository Area: {repository_area} ('' = built in; Super and Library Admins)"""
        from .. import content_framework as cf
        return _run(lambda c: cf.place_library_repo(c, g.user, item, (data or {}).get("repository_area") or ""), write=True,
                    action="project.library.repository_area", obj=str(item))


@blp.route("/projects/library/templates/<int:template_id>/content-area")
class TemplateContentArea(MethodView):
    """/api/v1/projects/library/templates/{template_id}/content-area: PUT a template's own content framework areas,
    over its deliverable's or artifact's: {areas} (Super and Library Admins)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, template_id):
        """A template's own content framework areas, over its deliverable's or artifact's: {areas} (Super and Library Admins)"""
        from .. import content_framework as cf
        return _run(lambda c: cf.place_library_template(c, g.user, template_id, _areas_in(data)), write=True,
                    action="project.library.content_area", obj=str(template_id))


@blp.route("/projects/library/libraries/<string:library>/templates")
class LibraryTemplateAdd(MethodView):
    """/api/v1/projects/library/libraries/{library}/templates: POST upload a new template into a library, tagged as
    it is uploaded: multipart file, item (the deliverable or artifact), areas (its own, codes with commas),
    class_areas (the…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, library):
        """Upload a new template into a library, tagged as it is uploaded: multipart file, item (the deliverable or artifact),
        areas (its own, codes with commas), class_areas (the deliverable's or artifact's, for every project; optional)"""
        from .. import content_framework as cf
        name, data = _file()
        f = request.form
        return _run(lambda c: cf.add_template(c, g.user, library, f.get("item") or None, name, data, f.get("areas") or "",
                                              f.get("class_areas") if "class_areas" in f else None),
                    write=True, action="project.library.template", obj=library)


@blp.route("/projects/library/templates/load")
class TemplatesLoad(MethodView):
    """/api/v1/projects/library/templates/load: POST store every file of the library folder (library/templates) that
    matches a library template (Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self):
        """Store every file of the library folder (library/templates) that matches a library template (Super Admins)"""
        return _run(lambda c: pj.load_templates_from_folder(c, g.user), write=True, action="project.library.load")


def _queue_library(library_id: int) -> None:
    try:
        from ..jobs import app as jobs_app
        from ..jobs import template_library_load
        with jobs_app.open():
            template_library_load.defer(library_id=library_id)
    except Exception as exc:  # noqa: BLE001 - the minute job stores it
        log.info("template library not queued now (%s); the minute job stores it", exc)


@blp.route("/projects/library/setup")
class Setup(MethodView):
    """/api/v1/projects/library/setup: POST finish the template library setup: the libraries offered to projects
    (Super Admins; before the first project)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data):
        """Finish the template library setup: the libraries offered to projects (Super Admins; before the first project)"""
        return _run(lambda c: pj.finish_setup(c, g.user, (data or {}).get("shared") or []), write=True, action="project.library.setup")


@blp.route("/projects/library/libraries")
class Libraries(MethodView):
    """/api/v1/projects/library/libraries: POST a new template library from a zip in the library's folder layout;
    private until a Super Admin shares it."""
    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self):
        """A new template library from a zip in the library's folder layout; private until a Super Admin shares it"""
        f = request.files.get("file")
        if not f:
            abort(400, message="Send the zip as multipart \"file\".")
        data = f.read(pj.MAX_LIBRARY_ZIP + 1)
        out = _run(lambda c: pj.add_library(c, g.user, request.form.get("name", ""), data, request.form.get("description", "")),
                   write=True, action="project.library.add", obj=request.form.get("name", ""))
        _queue_library(out.pop("library_id"))
        return out


@blp.route("/projects/library/libraries/<string:library>/zip")
class LibraryZip(MethodView):
    """/api/v1/projects/library/libraries/{library}/zip: GET the whole template library as one zip in its folder
    layout (to rebrand and upload as your own); POST upload the TOGAF template deliverables as one zip (the I094
    download as it is; Super Admins)."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, library):
        """The whole template library as one zip in its folder layout (to rebrand and upload as your own).
        ?background=true: made in the background (D273), downloaded from the task"""
        if request.args.get("background") == "true":
            from .tasks import start
            return start("project.library_zip", None, "Download a template library (zip)", {"library": library},
                         "#/project-admin/library")
        data, name = _run(lambda c: pj.library_zip(c, g.user, library))
        return Response(data, mimetype="application/zip", headers={"Content-Disposition": f'attachment; filename="{name}"'})

    @blp.doc(security=SECURITY)
    @blp.response(202, Free)
    @require_auth()
    def post(self, library):
        """Upload the TOGAF template deliverables as one zip (the I094 download as it is; Super Admins)"""
        f = request.files.get("file")
        if not f:
            abort(400, message="Send the zip as multipart \"file\".")
        data = f.read(pj.MAX_LIBRARY_ZIP + 1)
        out = _run(lambda c: pj.add_library_zip(c, g.user, library, data), write=True, action="project.library.togaf", obj=library)
        _queue_library(out.pop("library_id"))
        return out


@blp.route("/projects/library/libraries/<string:library>/templates")
class LibraryTemplates(MethodView):
    """/api/v1/projects/library/libraries/{library}/templates: GET a template library's files by folder, to look
    through (read only)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, library):
        """A template library's files by folder, to look through (read only)"""
        return _run(lambda c: pj.library_templates(c, g.user, library))


@blp.route("/projects/library/libraries/<string:library>/share")
class LibraryShare(MethodView):
    """/api/v1/projects/library/libraries/{library}/share: POST offer a template library to every project, or stop
    offering it (Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, library):
        """Offer a template library to every project, or stop offering it (Super Admins)"""
        return _run(lambda c: pj.share_library(c, g.user, library, bool((data or {}).get("shared"))), write=True,
                    action="project.library.share", obj=library)


@blp.route("/projects/<string:project>")
class Project(MethodView):
    """/api/v1/projects/{project}: GET one project (its people, Super Admins); PUT the edit workflow (D275): the
    project as it should be, from the wizard (Project Admin, Lead Architect)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """One project (its people, Super Admins)"""
        return _run(lambda c: pj.detail(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project):
        """The edit workflow (D275): the project as it should be, from the wizard (Project Admin, Lead Architect). In the
        background (its new model copies and repository folders); ?wait=true in the request"""
        from .tasks import start, waiting
        if not waiting():
            p = _run(lambda c: pw.need(c, pj.project_row(c, project), g.user, "admin") and pj.project_row(c, project))
            return start("project.updated", None, f"Change the project '{p['name']}'", {"project": str(p["guid"]), "data": data or {}},
                         f"#/projects/{p['guid']}")
        return _run(lambda c: pw.update(c, g.user, project, data or {}), write=True, action="project.updated", obj=project)


@blp.route("/projects/templates")
class ProjectTemplates(MethodView):
    """/api/v1/projects/templates: GET the project templates (D282); ?all=true with the retired ones; POST a new
    project template (Super Admins, Library Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The project templates (D282); ?all=true with the retired ones"""
        from .. import project_templates as pt
        return {"templates": _run(lambda c: pt.listing(c, request.args.get("all") == "true")), "roles": __import__("eax.project_templates", fromlist=["x"]).ROLES}

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data):
        """A new project template (Super Admins, Library Admins)"""
        from .. import project_templates as pt
        return _run(lambda c: pt.save(c, g.user, None, data or {}), write=True, action="project.template.add", obj=(data or {}).get("name"))


@blp.route("/projects/templates/<string:code>")
class ProjectTemplate(MethodView):
    """/api/v1/projects/templates/{code}: PUT change a project template, or retire it ({retired: true})."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, code):
        """Change a project template, or retire it ({retired: true})"""
        from .. import project_templates as pt
        return _run(lambda c: pt.save(c, g.user, code, data or {}), write=True, action="project.template.change", obj=code)


@blp.route("/projects/<string:project>/as-template")
class AsTemplate(MethodView):
    """/api/v1/projects/{project}/as-template: POST save the project's decisions as a new project template (Super
    Admins, Library Admins)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Save the project's decisions as a new project template (Super Admins, Library Admins)"""
        from .. import project_templates as pt
        return _run(lambda c: pt.from_project(c, g.user, project, data or {}), write=True, action="project.template.add", obj=project)


@blp.route("/projects/<string:project>/files")
class ProjectFiles(MethodView):
    """/api/v1/projects/{project}/files: POST a file of the project's own: a contract, a statement of work."""
    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self, project):
        """A file of the project's own: a contract, a statement of work... (00_Project/Project files)"""
        name, data = _file()
        return _run(lambda c: pw.upload_project_file(c, project, g.user, name, data), write=True, action="project.file", obj=project)


@blp.route("/projects/<string:project>/documents/<string:doc>/kind")
class DocKind(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/kind: POST mark a document a deliverable (signed off) or an
    artifact."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, doc):
        """Mark a document a deliverable (signed off) or an artifact"""
        return _run(lambda c: pw.set_document_kind(c, project, g.user, doc, (data or {}).get("kind")), write=True,
                    action="project.document.kind", obj=doc)


@blp.route("/projects/<string:project>/documents/<string:doc>/accept")
class DocAccept(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/accept: POST accept a document directly (D290), multipart: note
    (the evidence, required) and an optional evidence file."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def post(self, project, doc):
        """Accept a document directly (D290), multipart: note (the evidence, required) and an optional evidence file"""
        f = request.files.get("evidence")
        data = f.read(MAX_UPLOAD + 1) if f else b""
        if len(data) > MAX_UPLOAD:
            abort(413, message="The file is larger than 200 MB.")
        return _run(lambda c: pj.accept(c, project, g.user, doc, request.form.get("note", ""), f.filename if f else "", data),
                    write=True, action="project.document.accept", obj=doc)


@blp.route("/projects/<string:project>/documents/<string:doc>/<any(archive,delete):how>")
class DocHide(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/{how}: POST archive or delete a document with all its versions;
    {undo: true} restores it (D290)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, doc, how):
        """Archive or delete a document with all its versions; {undo: true} restores it (D290)"""
        return _run(lambda c: pj.set_hidden(c, project, g.user, doc, how, bool((data or {}).get("undo"))), write=True,
                    action=f"project.document.{how}", obj=doc)


@blp.route("/projects/<string:project>/documents")
class DocList(MethodView):
    """/api/v1/projects/{project}/documents: GET the project's documents; ?show=archived,deleted adds those (they are
    not loaded otherwise)."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, project):
        """The project's documents; ?show=archived,deleted adds those (they are not loaded otherwise)"""
        show = tuple(x for x in (request.args.get("show") or "").split(",") if x in ("archived", "deleted"))

        def run(c):
            from .. import references as rf
            p = pj.project_row(c, project)
            pj._need(c, p, g.user, "read")
            docs = pj.documents(c, p, show)
            rf.targets(c, g.user, docs)          # links to other projects' documents keep their target (review)
            return {"documents": docs}
        return _run(run)


@blp.route("/projects/<string:project>/documents/<string:doc>/tags")
class DocTags(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/tags: POST set a document's tags (D290): {tags: [..]}, anyone who
    contributes to the project."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, doc):
        """Set a document's tags (D290): {tags: [..]}, anyone who contributes to the project"""
        return _run(lambda c: pj.set_tags(c, project, g.user, doc, (data or {}).get("tags") or []), write=True,
                    action="project.document.tags", obj=doc)


@blp.route("/projects/<string:project>/documents/<string:doc>/signoff")
class RaiseSignoff(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/signoff: POST ask the signers to sign off the document's current
    version (they are told in the application)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project, doc):
        """Ask the signers to sign off the document's current version (they are told in the application)"""
        return _run(lambda c: pw.raise_signoff(c, project, g.user, doc, (data or {}).get("note", "")), write=True,
                    action="project.signoff.raised", obj=doc)


@blp.route("/projects/<string:project>/signoffs/<string:request_id>/decide")
class DecideSignoff(MethodView):
    """/api/v1/projects/{project}/signoffs/{request_id}/decide: POST a signer approves or rejects (a comment is
    needed to reject)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, request_id):
        """A signer approves or rejects (a comment is needed to reject)"""
        d = data or {}
        return _run(lambda c: pw.decide_signoff(c, project, g.user, request_id, d.get("decision"), d.get("comment", "")), write=True,
                    action="project.signoff.decided", obj=request_id)


@blp.route("/projects/<string:project>/signoffs/<string:request_id>/record")
class RecordSignoff(MethodView):
    """/api/v1/projects/{project}/signoffs/{request_id}/record: POST record a signer's decision given outside the
    application, with the evidence (multipart: signer, decision, comment, file)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, request_id):
        """Record a signer's decision given outside the application, with the evidence (multipart: signer, decision,
        comment, file)"""
        name, data = _file()
        f = request.form
        return _run(lambda c: pw.record_signoff(c, project, g.user, request_id, f.get("signer", ""), f.get("decision", ""),
                                                f.get("comment", ""), name, data), write=True, action="project.signoff.recorded", obj=request_id)


@blp.route("/projects/<string:project>/views")
class ProjectViews(MethodView):
    """/api/v1/projects/{project}/views: POST a view made for the project (contributors): code PV-<n>."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A view made for the project (contributors): code PV-<n>"""
        return _run(lambda c: pw.add_view(c, project, g.user, data or {}), write=True, action="project.view", obj=project)


@blp.route("/projects/<string:project>/views/<string:code>/phase")
class ProjectViewPhase(MethodView):
    """/api/v1/projects/{project}/views/{code}/phase: POST the phase the project shows a view with: {phase} (empty:
    its usual one)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, code):
        """The phase the project shows a view with: {phase} (empty: its usual one)"""
        return _run(lambda c: pw.set_view_phase(c, project, g.user, code, (data or {}).get("phase") or ""), write=True,
                    action="project.view.phase", obj=project)


@blp.route("/projects/<string:project>/key-questions")
class KeyQuestions(MethodView):
    """/api/v1/projects/{project}/key-questions: GET the project's key questions, the views that answer each, and its
    placeholder views; POST a key question (contributors): {question, asked_by, approach, views: [codes]}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's key questions, the views that answer each, and its placeholder views"""
        from ..key_questions import read
        return _run(lambda c: read(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A key question (contributors): {question, asked_by, approach, views: [codes]}"""
        from ..key_questions import add_question
        return _run(lambda c: add_question(c, project, g.user, data or {}), write=True, action="project.question", obj=project)


@blp.route("/projects/<string:project>/key-questions/<string:qid>")
class KeyQuestion(MethodView):
    """/api/v1/projects/{project}/key-questions/{qid}: PUT change a key question: any of {question, asked_by,
    approach, views: [codes]}; DELETE remove a key question (its views stay in the project)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, qid):
        """Change a key question: any of {question, asked_by, approach, views: [codes]}"""
        from ..key_questions import change_question
        return _run(lambda c: change_question(c, project, g.user, qid, data or {}), write=True, action="project.question", obj=qid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, qid):
        """Remove a key question (its views stay in the project)"""
        from ..key_questions import delete_question
        return _run(lambda c: delete_question(c, project, g.user, qid), write=True, action="project.question.removed", obj=qid)


@blp.route("/projects/<string:project>/key-questions/<string:qid>/<string:act>")
class KeyQuestionStatus(MethodView):
    """/api/v1/projects/{project}/key-questions/{qid}/{act}: POST a key question's status: answer {answer, note,
    views} and reopen {note} (contributors); decide {decision: accepted | rejected, note} (the project's
    stakeholders, in the…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, qid, act):
        """A key question's status: answer {answer, note, views} and reopen {note} (contributors); decide {decision:
        accepted | rejected, note} (the project's stakeholders, in the application); record {by, on, decision, note} with
        an optional evidence file as multipart "file" (contributors, a decision given outside the application)"""
        from .. import key_questions as kq
        if request.files.get("file") or request.form:
            data, (name, content) = dict(request.form), (_file() if request.files.get("file") else ("", b""))
        else:
            data, name, content = request.get_json(silent=True) or {}, "", b""
        fns = {"answer": lambda c: kq.answer(c, project, g.user, qid, data),
               "reopen": lambda c: kq.reopen(c, project, g.user, qid, data.get("note", "")),
               "decide": lambda c: kq.decide(c, project, g.user, qid, data.get("decision", ""), data.get("note", "")),
               "record": lambda c: kq.record(c, project, g.user, qid, data, name, content)}
        if act not in fns:
            abort(404, message="Not something done here: it is one of answer, reopen, decide or record.")
        return _run(fns[act], write=True, action=f"project.question.{act}", obj=qid)


# ---------------------------------------------------------------- Business Model Canvases (D344)
def _body_and_file():
    """JSON, or a multipart form with an optional "file"."""
    if request.files.get("file") or request.form:
        name, content = _file() if request.files.get("file") else ("", b"")
        return dict(request.form), name, content
    return request.get_json(silent=True) or {}, "", b""


@blp.route("/projects/<string:project>/canvases")
class Canvases(MethodView):
    """/api/v1/projects/{project}/canvases: GET the project's Business Model Canvases, and the nine blocks; POST a
    new canvas (contributors): {name, kind: current | target | working | scenario, description}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's Business Model Canvases, and the nine blocks"""
        from .. import canvases as cv
        return _run(lambda c: cv.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A new canvas (contributors): {name, kind: current | target | working | scenario, description}"""
        from .. import canvases as cv
        return _run(lambda c: cv.create(c, project, g.user, data or {}), write=True, action="project.canvas", obj=project)


@blp.route("/projects/<string:project>/canvases/<string:cid>")
class CanvasOne(MethodView):
    """/api/v1/projects/{project}/canvases/{cid}: GET a canvas: its items by block (with a working copy's marks),
    documents and history; PUT change its name, kind, status (draft | agreed) or description; DELETE remove a canvas."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, cid):
        """A canvas: its items by block (with a working copy's marks), documents and history"""
        from .. import canvases as cv
        return _run(lambda c: cv.get(c, project, g.user, cid))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, cid):
        """Change its name, kind, status (draft | agreed) or description"""
        from .. import canvases as cv
        return _run(lambda c: cv.change(c, project, g.user, cid, data or {}), write=True, action="project.canvas", obj=cid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, cid):
        """Remove a canvas"""
        from .. import canvases as cv
        return _run(lambda c: cv.delete(c, project, g.user, cid), write=True, action="project.canvas.removed", obj=cid)


@blp.route("/projects/<string:project>/canvases/<string:cid>/<string:act>")
class CanvasAct(MethodView):
    """/api/v1/projects/{project}/canvases/{cid}/{act}: POST items {block, text, note}; copy {name, kind}; copy-to
    {project, name, kind}; clean {name, kind}; reorder {block, ids}; documents (multipart "file" and note, or…; GET
    export?format=pdf | pptx | drawio [&compare=<another canvas>]: the canvas (or the comparison) as a file."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, cid, act):
        """items {block, text, note}; copy {name, kind}; copy-to {project, name, kind}; clean {name, kind}; reorder
        {block, ids}; documents (multipart "file" and note, or {document, note})"""
        from .. import canvases as cv
        data, name, content = _body_and_file()
        fns = {"items": lambda c: cv.add_item(c, project, g.user, cid, data),
               "copy": lambda c: cv.copy(c, project, g.user, cid, data),
               "copy-to": lambda c: cv.copy_to(c, project, g.user, cid, data.get("project") or "", data),
               "clean": lambda c: cv.clean_up(c, project, g.user, cid, data),
               "reorder": lambda c: cv.reorder(c, project, g.user, cid, data.get("block") or "", data.get("ids") or []),
               "documents": lambda c: cv.add_document(c, project, g.user, cid, data, name, content)}
        if act not in fns:
            abort(404, message="Not something done here: it is one of items, copy, copy-to, clean, reorder or documents.")
        return _run(fns[act], write=True, action=f"project.canvas.{act}", obj=cid)

    @blp.doc(security=SECURITY)
    @blp.response(200)
    @require_auth()
    def get(self, project, cid, act):
        """export?format=pdf | pptx | drawio [&compare=<another canvas>]: the canvas (or the comparison) as a file"""
        from urllib.parse import quote

        from .. import canvases as cv
        if act != "export":
            abort(404, message="Not something done here: the one here is export.")
        data, name, ctype = _run(lambda c: cv.export(c, project, g.user, cid, request.args.get("format", "pdf"), request.args.get("compare", "")))
        return Response(data, mimetype=ctype, headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/projects/<string:project>/canvases/<string:cid>/documents/<string:doc>")
class CanvasDocument(MethodView):
    """/api/v1/projects/{project}/canvases/{cid}/documents/{doc}: DELETE take a document off the canvas (it stays in
    the project)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, cid, doc):
        """Take a document off the canvas (it stays in the project)"""
        from .. import canvases as cv
        return _run(lambda c: cv.remove_document(c, project, g.user, cid, doc), write=True, action="project.canvas.document", obj=cid)


@blp.route("/projects/<string:project>/canvases/<string:a>/compare/<string:b>")
class CanvasCompare(MethodView):
    """/api/v1/projects/{project}/canvases/{a}/compare/{b}: GET compare two canvases: each block's items added,
    changed or removed from a to b; POST a working copy of the changes from a to b, marked, to adjust and clean up:
    {name}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, a, b):
        """Compare two canvases: each block's items added, changed or removed from a to b"""
        from .. import canvases as cv
        return _run(lambda c: cv.compare(c, project, g.user, a, b))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project, a, b):
        """A working copy of the changes from a to b, marked, to adjust and clean up: {name}"""
        from .. import canvases as cv
        return _run(lambda c: cv.from_compare(c, project, g.user, a, b, data or {}), write=True, action="project.canvas.compare", obj=a)


@blp.route("/projects/<string:project>/canvas-items/<string:iid>")
class CanvasItem(MethodView):
    """/api/v1/projects/{project}/canvas-items/{iid}: PUT change an item's text, note or block (in a working copy it
    is marked changed); DELETE remove an item (in a working copy it is crossed out)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, iid):
        """Change an item's text, note or block (in a working copy it is marked changed)"""
        from .. import canvases as cv
        return _run(lambda c: cv.change_item(c, project, g.user, iid, data or {}), write=True, action="project.canvas.item", obj=iid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, iid):
        """Remove an item (in a working copy it is crossed out)"""
        from .. import canvases as cv
        return _run(lambda c: cv.remove_item(c, project, g.user, iid), write=True, action="project.canvas.item", obj=iid)


@blp.route("/projects/<string:project>/canvas-items/<string:iid>/restore")
class CanvasItemRestore(MethodView):
    """/api/v1/projects/{project}/canvas-items/{iid}/restore: POST undo a working copy's mark on an item."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, iid):
        """Undo a working copy's mark on an item"""
        from .. import canvases as cv
        return _run(lambda c: cv.restore_item(c, project, g.user, iid), write=True, action="project.canvas.item", obj=iid)


@blp.route("/projects/<string:project>/journeys")
class Journeys(MethodView):
    """/api/v1/projects/{project}/journeys: GET the project's customer journey maps and what one is made of (the kinds
    of part, the faces of the emotion, the templates); POST a new journey (contributors): {name, kind: current | target
    | working | scenario, description, persona, template: blank | starter}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's customer journey maps and what one is made of"""
        from .. import journeys as jy
        return _run(lambda c: jy.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A new journey (contributors): {name, kind, description, persona, template: blank | starter}"""
        from .. import journeys as jy
        return _run(lambda c: jy.create(c, project, g.user, data or {}), write=True, action="project.journey", obj=project)


@blp.route("/projects/<string:project>/journeys/elements")
class JourneyElements(MethodView):
    """/api/v1/projects/{project}/journeys/elements?q=&type=: GET elements of the project's models to link a stage or a
    part to (type repeated; type=all for any type; by default the usual ones for a journey)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """Elements of the project's models to link a stage or a part to"""
        from .. import journeys as jy
        return _run(lambda c: jy.elements(c, project, g.user, request.args.get("q", ""), request.args.getlist("type") or None))


@blp.route("/projects/<string:project>/journey-kinds")
class JourneyKinds(MethodView):
    """/api/v1/projects/{project}/journey-kinds: POST a kind of part of the project's own {label, fields, note}, or extra
    fields on a standard kind {code, fields} (contributors)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """A kind of part of the project's own, or extra fields on a standard kind"""
        from .. import journeys as jy
        return _run(lambda c: jy.set_part_kind(c, project, g.user, data or {}), write=True, action="project.journey.kind", obj=project)


@blp.route("/projects/<string:project>/journey-kinds/<string:code>")
class JourneyKind(MethodView):
    """/api/v1/projects/{project}/journey-kinds/{code}: DELETE a kind of part of the project's own (when no journey
    uses it), or a standard kind's extra fields."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, code):
        """A kind of part of the project's own, or a standard kind's extra fields"""
        from .. import journeys as jy
        return _run(lambda c: jy.remove_part_kind(c, project, g.user, code), write=True, action="project.journey.kind", obj=project)


@blp.route("/projects/<string:project>/journeys/<string:jid>")
class JourneyOne(MethodView):
    """/api/v1/projects/{project}/journeys/{jid}: GET a journey: its stages with their parts and linked elements, the
    personas, the emotion curve, documents and history; PUT its name, kind, status (draft | agreed), description or
    persona; DELETE remove it."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, jid):
        """A journey: stages, parts, links, personas, the emotion curve, documents and history"""
        from .. import journeys as jy
        return _run(lambda c: jy.get(c, project, g.user, jid))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, jid):
        """Its name, kind, status (draft | agreed), description or persona"""
        from .. import journeys as jy
        return _run(lambda c: jy.change(c, project, g.user, jid, data or {}), write=True, action="project.journey", obj=jid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, jid):
        """Remove the journey"""
        from .. import journeys as jy
        return _run(lambda c: jy.delete(c, project, g.user, jid), write=True, action="project.journey.removed", obj=jid)


@blp.route("/projects/<string:project>/journeys/<string:jid>/<string:act>")
class JourneyAct(MethodView):
    """/api/v1/projects/{project}/journeys/{jid}/{act}: POST stages {name, note, after}; items {stage, part, text, note,
    score, fields}; links {stage | item, entity}; reorder {stages} or {ids}; copy {name, kind}; copy-to {project, name,
    kind}; documents (multipart "file" and note, or {document, note}). GET export?format=pdf | pptx | drawio
    [&compare=<another journey>]: the journey (or the comparison) as a file."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, jid, act):
        """stages, items, links, reorder, copy, copy-to or documents"""
        from .. import journeys as jy
        data, name, content = _body_and_file()
        fns = {"stages": lambda c: jy.add_stage(c, project, g.user, jid, data),
               "items": lambda c: jy.add_item(c, project, g.user, jid, data),
               "links": lambda c: jy.link(c, project, g.user, jid, data),
               "reorder": lambda c: jy.reorder(c, project, g.user, jid, data),
               "copy": lambda c: jy.copy(c, project, g.user, jid, data),
               "copy-to": lambda c: jy.copy_to(c, project, g.user, jid, data.get("project") or "", data),
               "documents": lambda c: jy.add_document(c, project, g.user, jid, data, name, content)}
        if act not in fns:
            abort(404, message="Not something done here: it is one of stages, items, links, reorder, copy, copy-to or documents.")
        return _run(fns[act], write=True, action=f"project.journey.{act}", obj=jid)

    @blp.doc(security=SECURITY)
    @blp.response(200)
    @require_auth()
    def get(self, project, jid, act):
        """export?format=pdf | pptx | drawio [&compare=<another journey>]: the journey (or the comparison) as a file"""
        from urllib.parse import quote

        from .. import journeys as jy
        if act != "export":
            abort(404, message="Not something done here: the one here is export.")
        data, name, ctype = _run(lambda c: jy.export(c, project, g.user, jid, request.args.get("format", "pdf"), request.args.get("compare", "")))
        return Response(data, mimetype=ctype, headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/projects/<string:project>/journeys/<string:jid>/documents/<string:doc>")
class JourneyDocument(MethodView):
    """/api/v1/projects/{project}/journeys/{jid}/documents/{doc}: DELETE take a document off the journey (it stays in
    the project)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, jid, doc):
        """Take a document off the journey (it stays in the project)"""
        from .. import journeys as jy
        return _run(lambda c: jy.remove_document(c, project, g.user, jid, doc), write=True, action="project.journey.document", obj=jid)


@blp.route("/projects/<string:project>/journeys/<string:a>/compare/<string:b>")
class JourneyCompare(MethodView):
    """/api/v1/projects/{project}/journeys/{a}/compare/{b}: GET compare two journeys: stage by stage, the parts added,
    changed (with the old text and emotion) or removed from a to b, the personas and the linked elements."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, a, b):
        """Compare two journeys stage by stage"""
        from .. import journeys as jy
        return _run(lambda c: jy.compare(c, project, g.user, a, b))


@blp.route("/projects/<string:project>/journey-stages/<string:sid>")
class JourneyStage(MethodView):
    """/api/v1/projects/{project}/journey-stages/{sid}: PUT a stage's name or note; DELETE remove it with its parts."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, sid):
        """A stage's name or note"""
        from .. import journeys as jy
        return _run(lambda c: jy.change_stage(c, project, g.user, sid, data or {}), write=True, action="project.journey.stage", obj=sid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, sid):
        """Remove the stage with its parts"""
        from .. import journeys as jy
        return _run(lambda c: jy.remove_stage(c, project, g.user, sid), write=True, action="project.journey.stage", obj=sid)


@blp.route("/projects/<string:project>/journey-items/<string:iid>")
class JourneyItem(MethodView):
    """/api/v1/projects/{project}/journey-items/{iid}: PUT a part's text, note, emotion (steps), fields or stage;
    DELETE remove it."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, iid):
        """A part's text, note, emotion (steps), fields or stage"""
        from .. import journeys as jy
        return _run(lambda c: jy.change_item(c, project, g.user, iid, data or {}), write=True, action="project.journey.item", obj=iid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, iid):
        """Remove the part"""
        from .. import journeys as jy
        return _run(lambda c: jy.remove_item(c, project, g.user, iid), write=True, action="project.journey.item", obj=iid)


@blp.route("/projects/<string:project>/journey-links/<string:lid>")
class JourneyLink(MethodView):
    """/api/v1/projects/{project}/journey-links/{lid}: DELETE take a link to a model element off."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, lid):
        """Take the link off"""
        from .. import journeys as jy
        return _run(lambda c: jy.unlink(c, project, g.user, lid), write=True, action="project.journey.link", obj=lid)


# ---------------------------------------------------------------- operating models (Release 17, D1109)
@blp.route("/projects/<string:project>/operating-models")
class OperatingModels(MethodView):
    """/api/v1/projects/{project}/operating-models: GET the project's operating models with their states, and what one
    is made of (the areas and their fields, the kinds of state, the cadences, the templates); POST a new one
    (contributors): {name, description, template: blank | starter | <a template's id>}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's operating models and what one is made of"""
        from .. import operating_models as om
        return _run(lambda c: om.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A new operating model (contributors): {name, description, template}"""
        from .. import operating_models as om
        return _run(lambda c: om.create(c, project, g.user, data or {}), write=True, action="project.operating_model", obj=project)


@blp.route("/projects/<string:project>/operating-models/elements")
class OperatingModelElements(MethodView):
    """/api/v1/projects/{project}/operating-models/elements?area=&q=: GET elements of the project's models a supplier,
    location, information or system may link to (the usual types for the area; area=all for any type)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """Elements of the project's models to link a chip to"""
        from .. import operating_models as om
        return _run(lambda c: om.elements(c, project, g.user, request.args.get("area", "all"), request.args.get("q", "")))


@blp.route("/projects/<string:project>/operating-models/<string:mid>")
class OperatingModelOne(MethodView):
    """/api/v1/projects/{project}/operating-models/{mid}: GET an operating model: its states with their areas, the
    project's customer journeys and its history; PUT its name, description or status (draft | agreed); DELETE remove
    it."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, mid):
        """An operating model: its states and history"""
        from .. import operating_models as om
        return _run(lambda c: om.get(c, project, g.user, mid))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, mid):
        """Its name, description or status"""
        from .. import operating_models as om
        return _run(lambda c: om.change(c, project, g.user, mid, data or {}), write=True, action="project.operating_model", obj=mid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, mid):
        """Remove the operating model"""
        from .. import operating_models as om
        return _run(lambda c: om.delete(c, project, g.user, mid), write=True, action="project.operating_model.removed", obj=mid)


@blp.route("/projects/<string:project>/operating-models/<string:mid>/<string:act>")
class OperatingModelAct(MethodView):
    """/api/v1/projects/{project}/operating-models/{mid}/{act}: POST states {kind, name, from}; tasks {from, to, keys,
    assigned_to} (the gaps chosen become tasks); copy {name, project}; template {state, name, description}. GET
    gaps?from=&to= (what changes from one state to another); export?format=pdf | png | pptx &state= [&compare=<the state
    it is compared from>]."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, mid, act):
        """states, tasks, copy or template"""
        from .. import operating_models as om
        data = data or {}
        fns = {"states": lambda c: om.add_state(c, project, g.user, mid, data),
               "tasks": lambda c: om.gaps_to_tasks(c, project, g.user, mid, data),
               "copy": lambda c: om.copy(c, project, g.user, mid, data),
               "template": lambda c: om.save_template(c, project, g.user, mid, data)}
        if act not in fns:
            abort(404, message="Not something done here: it is one of states, tasks, copy or template.")
        return _run(fns[act], write=True, action=f"project.operating_model.{act}", obj=mid)

    @blp.doc(security=SECURITY)
    @blp.response(200)
    @require_auth()
    def get(self, project, mid, act):
        """gaps?from=&to=, or export?format=pdf | png | pptx &state= [&compare=]"""
        from urllib.parse import quote

        from .. import operating_models as om
        if act == "gaps":
            return _run(lambda c: om.gaps(c, project, g.user, mid, request.args.get("from", ""), request.args.get("to", "")))
        if act != "export":
            abort(404, message="Not something done here: the ones here are gaps and export.")
        data, name, ctype = _run(lambda c: om.export(c, project, g.user, mid, request.args.get("format", "pdf"),
                                                     request.args.get("state", ""), request.args.get("compare", "")))
        return Response(data, mimetype=ctype, headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/projects/<string:project>/operating-model-states/<string:sid>")
class OperatingModelState(MethodView):
    """/api/v1/projects/{project}/operating-model-states/{sid}: PUT a state's name, kind or place {name, kind, move:
    -1 | 1}; DELETE remove it with its items (not the only one); POST an item to one of its areas {area, lane (a
    step's lane), after, the area's fields}."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, sid):
        """A state's name, kind or place"""
        from .. import operating_models as om
        return _run(lambda c: om.change_state(c, project, g.user, sid, data or {}), write=True, action="project.operating_model.state", obj=sid)

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project, sid):
        """An item added to one of the state's areas"""
        from .. import operating_models as om
        return _run(lambda c: om.add_item(c, project, g.user, sid, data or {}), write=True, action="project.operating_model.item", obj=sid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, sid):
        """Remove the state"""
        from .. import operating_models as om
        return _run(lambda c: om.remove_state(c, project, g.user, sid), write=True, action="project.operating_model.state", obj=sid)


@blp.route("/projects/<string:project>/operating-model-states/<string:sid>/<string:area>/<string:iid>")
class OperatingModelItem(MethodView):
    """/api/v1/projects/{project}/operating-model-states/{sid}/{area}/{iid}: PUT an item's fields, or move it {move:
    -1 | 1}, or a step to another lane {lane}; DELETE remove it (a lane with its steps). area is the item's area, or
    steps for a lane's step."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, sid, area, iid):
        """An item's fields or place"""
        from .. import operating_models as om
        return _run(lambda c: om.change_item(c, project, g.user, sid, area, iid, data or {}), write=True,
                    action="project.operating_model.item", obj=sid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, sid, area, iid):
        """Remove the item"""
        from .. import operating_models as om
        return _run(lambda c: om.remove_item(c, project, g.user, sid, area, iid), write=True,
                    action="project.operating_model.item", obj=sid)


@blp.route("/operating-model-templates")
class OperatingModelTemplates(MethodView):
    """/api/v1/operating-model-templates: GET the templates a new operating model may start from (the built-in ones
    and the organisation's own)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The templates a new operating model may start from"""
        from .. import operating_models as om
        return _run(lambda c: om.list_templates(c, g.user))


@blp.route("/operating-model-templates/<string:tid>")
class OperatingModelTemplate(MethodView):
    """/api/v1/operating-model-templates/{tid}: DELETE one of the organisation's templates (who saved it, or a Super
    Admin)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, tid):
        """Remove one of the organisation's templates"""
        from .. import operating_models as om
        return _run(lambda c: om.delete_template(c, g.user, tid), write=True, action="operating_model_template.removed", obj=tid)


@blp.route("/projects/<string:project>/placeholder-views")
class PlaceholderViews(MethodView):
    """/api/v1/projects/{project}/placeholder-views: POST a placeholder view (contributors): {name, description,
    kind: text | file, file_type, questions: [ids]}; a file one's empty file is made in the project's files straight…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A placeholder view (contributors): {name, description, kind: text | file, file_type, questions: [ids]};
        a file one's empty file is made in the project's files straight away when Documents is up"""
        from ..key_questions import add_placeholder, make_files
        out = _run(lambda c: add_placeholder(c, project, g.user, data or {}), write=True, action="project.placeholder", obj=project)
        if out.get("kind") == "file":
            made = _run(lambda c: make_files(c, project, g.user), write=True)
            out["message"] += " " + made["message"]
        return out


@blp.route("/projects/<string:project>/placeholder-views/files")
class PlaceholderFiles(MethodView):
    """/api/v1/projects/{project}/placeholder-views/files: POST make the empty file of each file placeholder that has
    none yet (in the project's files)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project):
        """Make the empty file of each file placeholder that has none yet (in the project's files)"""
        from ..key_questions import make_files
        return _run(lambda c: make_files(c, project, g.user), write=True, action="project.placeholder.files", obj=project)


@blp.route("/projects/<string:project>/placeholder-views/<string:code>")
class PlaceholderView(MethodView):
    """/api/v1/projects/{project}/placeholder-views/{code}: PUT change a placeholder view's name or description;
    DELETE remove a placeholder view (its file, if made, stays in the project's files)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, code):
        """Change a placeholder view's name or description"""
        from ..key_questions import change_placeholder
        return _run(lambda c: change_placeholder(c, project, g.user, code, data or {}), write=True, action="project.placeholder", obj=code)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, code):
        """Remove a placeholder view (its file, if made, stays in the project's files)"""
        from ..key_questions import delete_placeholder
        return _run(lambda c: delete_placeholder(c, project, g.user, code), write=True, action="project.placeholder.removed", obj=code)


@blp.route("/projects/<string:project>/finish")
class Finish(MethodView):
    """/api/v1/projects/{project}/finish: POST finish the project (Project Admin, Lead Architect): freeze it (read
    only), or merge it into another project (documents copied into its repository); each model kept as it…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """Finish the project (Project Admin, Lead Architect): freeze it (read only), or merge it into another project
        (documents copied into its repository); each model kept as it is or merged into its parent model. In the
        background; ?wait=true in the request"""
        from .tasks import start, waiting
        d = data or {}
        if not waiting():
            p = _run(lambda c: pw.finish_check(c, project, g.user, d))
            return start("project.finished", None, f"{'Merge' if d.get('mode') == 'merge' else 'Freeze'} the project '{p['name']}'",
                         {"project": str(p["guid"]), "data": d}, f"#/projects/{p['guid']}")
        return _run(lambda c: pw.finish(c, project, g.user, d), write=True, action="project.finished", obj=project)


@blp.route("/projects/<string:project>/people")
class People(MethodView):
    """/api/v1/projects/{project}/people: PUT the people and who signs off (Project Admin, Lead Architect; the Project
    Manager gives or takes away Project Manager, Architect and Stakeholder for others, D1247)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project):
        """The people and who signs off (Project Admin, Lead Architect; the Project Manager in part)"""
        return _run(lambda c: pj.set_people(c, project, g.user, (data or {}).get("members") or [], (data or {}).get("signoff") or {},
                                            (data or {}).get("signoff_quorum", "keep")),
                    write=True, action="project.people", obj=project)


@blp.route("/projects/<string:project>/items/<string:item>/choose")
class Choose(MethodView):
    """/api/v1/projects/{project}/items/{item}/choose: POST bring a not_for_use item into use, or put one out of use."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, item):
        """Bring a not_for_use item into use, or put one out of use"""
        return _run(lambda c: pj.choose_item(c, project, g.user, item, bool((data or {}).get("chosen"))), write=True,
                    action="project.item", obj=project)


@blp.route("/projects/<string:project>/items")
class Items(MethodView):
    """/api/v1/projects/{project}/items: POST a new document class in a phase: {phase, name, kind, type, note}
    (anyone on the project, D290)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A new document class in a phase: {phase, name, kind, type, note} (anyone on the project, D290)"""
        out = _run(lambda c: pj.add_item(c, project, g.user, data or {}), write=True, action="project.item.add", obj=project)
        _queue_repository(project)     # the folder is made in Documents (the minute job does it too)
        return out


@blp.route("/projects/<string:project>/items/<string:item>/not-needed")
class NotNeeded(MethodView):
    """/api/v1/projects/{project}/items/{item}/not-needed: POST mark a document class "won't need this" ({reason}),
    or bring it back ({undo: true})."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, item):
        """Mark a document class "won't need this" ({reason}), or bring it back ({undo: true})"""
        d = data or {}
        return _run(lambda c: pj.not_needed(c, project, g.user, item, d.get("reason", ""), bool(d.get("undo"))), write=True,
                    action="project.item.not_needed", obj=project)


@blp.route("/projects/<string:project>/repository")
class Repository(MethodView):
    """/api/v1/projects/{project}/repository: POST build the project's repository in Documents again: a background
    task (it shows in the task drawer)."""
    @blp.doc(security=SECURITY)
    @blp.response(202, Free)
    @require_auth()
    def post(self, project):
        """Build the project's repository in Documents again: a background task (it shows in the task drawer)"""
        from .tasks import start, waiting
        out = _run(lambda c: pj.retry_repository(c, project, g.user), write=True)
        if not waiting():
            name = _run(lambda c: pj.project_row(c, project)["name"])
            return start("project.repository", None, f"Build the repository of '{name}'",
                         {"project": out["id"], "project_id": out["project_id"], "name": name}, f"#/projects/{out['id']}")
        _queue_repository(out["id"])
        return {"message": "The repository is being built in Documents."}


def _admin_project(c, project):
    """The project, when you look after its backups: its Project Admin or Lead Architect, IT or a Super Admin (a finished
    or frozen project too: backing it up changes nothing)."""
    from .. import project_backup as pb
    p = pj.project_row(c, project)
    pb.need_manage(c, p, g.user)
    return p


@blp.route("/projects/<string:project>/backups")
class ProjectBackups(MethodView):
    """/api/v1/projects/{project}/backups: GET the project's backups (each with its models and documents); POST back
    up the project now, with its models and documents (Project Admin): a background task."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's backups (each with its models and documents)"""
        from .. import project_backup as pb
        return _run(lambda c: pb.list_backups(c, g.user, project))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(202, Free)
    @require_auth()
    def post(self, data, project):
        """Back up the project now, with its models and documents (Project Admin): a background task. {why}"""
        from .tasks import start
        p = _run(lambda c: _admin_project(c, project))
        return start("project.backup", None, f"Back up the project '{p['name']}'", {"project": str(p["guid"]), "why": (data or {}).get("why", "")},
                     f"#/projects/{p['guid']}/about")


@blp.route("/projects/<string:project>/backups/<string:file>")
class ProjectBackup(MethodView):
    """/api/v1/projects/{project}/backups/{file}: GET download a project backup file; DELETE delete a project backup
    file (Project Admin)."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, project, file):
        """Download a project backup file"""
        from .. import project_backup as pb
        # R4.14: the file checked inside _run, so "No such backup" is a 404, not a server error
        f = _run(lambda c: pb.path_of(str(_admin_project(c, project)["guid"]), file))
        return Response(f.read_bytes(), mimetype="application/zip", headers={"Content-Disposition": f'attachment; filename="{file}"'})

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, file):
        """Delete a project backup file (Project Admin)"""
        from .. import project_backup as pb
        return _run(lambda c: pb.delete_backup(c, g.user, project, file))


@blp.route("/projects/<string:project>/backups/<string:file>/restore")
class ProjectBackupRestore(MethodView):
    """/api/v1/projects/{project}/backups/{file}/restore: POST restore a project backup as a NEW project (with its
    models and documents): a background task."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(202, Free)
    @require_auth()
    def post(self, data, project, file):
        """Restore a project backup as a NEW project (with its models and documents): a background task. {name}.
        {over: true} (Super Admin): the project, its own models and its documents put back over themselves instead"""
        from .. import project_backup as pb
        from .tasks import start
        p = _run(lambda c: _admin_project(c, project))
        over = bool((data or {}).get("over"))
        if over and perms.SUPER_ADMIN not in g.user.roles:
            abort(403, message="Putting a project back over itself needs the Super Admin role.")
        if not over and not pb.may_restore_new(g.user):
            abort(403, message="Restoring a project makes a new one: it needs the right to create projects (or IT).")
        return start("project.restore", None, f"Put '{p['name']}' back as it was" if over else f"Restore '{p['name']}' as a new project",
                     {"project": str(p["guid"]), "file": file, "name": (data or {}).get("name", ""), "over": over},
                     f"#/projects/{p['guid']}" if over else "#/work")


@blp.route("/projects/restore")
class ProjectRestoreUpload(MethodView):
    """/api/v1/projects/restore: POST restore a project backup file you upload (from this installation or another) as
    a new project."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def post(self):
        """Restore a project backup file you upload (from this installation or another) as a new project. Multipart: file, name"""
        from .. import project_backup as pb
        from .tasks import start
        f = request.files.get("file")
        if not f or not f.filename.endswith(pb.SUFFIX):
            abort(400, message=f"Choose a project backup file ({pb.SUFFIX}).")
        if not pb.may_restore_new(g.user):
            abort(403, message="Restoring a project makes a new one: it needs the right to create projects (or IT).")
        up = pb.folder() / "_uploads"
        up.mkdir(parents=True, exist_ok=True)
        import uuid as _uuid
        name = f"{_uuid.uuid4().hex}{pb.SUFFIX}"
        f.save(up / name)
        return start("project.restore", None, f"Restore the project from {f.filename}", {"upload": name, "name": request.form.get("name", "")},
                     "#/work")


@blp.route("/projects/<string:project>/items/<string:item>/documents")
class Upload(MethodView):
    """/api/v1/projects/{project}/items/{item}/documents: POST add a document to an item: multipart "file"
    (optional), "title" (its name, apart from the file's name), "kind" (Deliverable, Artifact or None; empty: the
    class's)."""
    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self, project, item):
        """Add a document to an item: multipart "file" (optional), "title" (its name, apart from the file's name), "kind"
        (Deliverable, Artifact or None; empty: the class's). With no file and a title it is planned: its file comes later"""
        f = request.files.get("file")
        if f:
            name, data = _file()
        else:
            name, data = "", b""
        return _run(lambda c: pj.upload(c, project, g.user, item, name, data, request.form.get("user_version", ""),
                                        request.form.get("title", ""), request.form.get("kind") or None), write=True,
                    action="project.document.upload", obj=project)


@blp.route("/projects/<string:project>/items/<string:item>/documents/from-templates")
class FromTemplates(MethodView):
    """/api/v1/projects/{project}/items/{item}/documents/from-templates: POST documents of a class made from
    templates: {documents: [{template: id, title: name}], kind}: any number, the same template more than once if
    wanted; a library not yet in…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project, item):
        """Documents of a class made from templates: {documents: [{template: id, title: name}], kind}: any number, the same
        template more than once if wanted; a library not yet in the project joins it"""
        data = data or {}
        return _run(lambda c: pj.from_templates(c, project, g.user, item, data.get("documents") or [], data.get("kind") or None),
                    write=True, action="project.document.from_templates", obj=project)


@blp.route("/projects/<string:project>/documents/<string:doc>/file")
class AddFile(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/file: POST the first file of a planned document (multipart "file",
    "user_version")."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, doc):
        """The first file of a planned document (multipart "file", "user_version")"""
        name, data = _file()
        return _run(lambda c: pj.add_file(c, project, g.user, doc, name, data, request.form.get("user_version", "")), write=True,
                    action="project.document.file", obj=project)


@blp.route("/projects/<string:project>/documents/<string:doc>/title")
class DocTitle(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/title: PUT a document's name, apart from its file's name: {title}."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, doc):
        """A document's name, apart from its file's name: {title}"""
        return _run(lambda c: pj.set_title(c, project, g.user, doc, (data or {}).get("title") or ""), write=True,
                    action="project.document.renamed", obj=project)


@blp.route("/projects/<string:project>/documents/<string:doc>")
class Download(MethodView):
    """/api/v1/projects/{project}/documents/{doc}: GET download the document's latest version."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, project, doc):
        """Download the document's latest version"""
        data, ctype, name = _run(lambda c: pj.download(c, project, g.user, doc))
        from urllib.parse import quote  # any name, in UTF-8 (review, 8 Nov 2026)
        return Response(data, mimetype=ctype, headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/projects/<string:project>/templates/<int:template>")
class TemplateDownload(MethodView):
    """/api/v1/projects/{project}/templates/{template}: GET download a template of the project's libraries."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, project, template):
        """Download a template of the project's libraries"""
        data, ctype, name = _run(lambda c: pj.template_download(c, project, g.user, template))
        from urllib.parse import quote  # any name, in UTF-8 (review, 8 Nov 2026)
        return Response(data, mimetype=ctype, headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/projects/<string:project>/steps/<int:step>/done")
class StepDone(MethodView):
    """/api/v1/projects/{project}/steps/{step}/done: POST mark a step done, or reopen it."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, step):
        """Mark a step done, or reopen it"""
        return _run(lambda c: pj.mark_step(c, project, g.user, step, bool((data or {}).get("done")), (data or {}).get("note", "")), write=True,
                    action="project.step", obj=project)


@blp.route("/projects/<string:project>/steps")
class StepAdd(MethodView):
    """/api/v1/projects/{project}/steps: POST add a step of the project's own at any time: {phase, name, due_date}."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """Add a step of the project's own at any time: {phase, name, due_date}"""
        return _run(lambda c: pj.add_step(c, project, g.user, data or {}), write=True, action="project.step.added", obj=project)


@blp.route("/projects/<string:project>/steps/<int:step>/move")
class ProjectStepMove(MethodView):
    """/api/v1/projects/{project}/steps/{step}/move: POST move a step within its phase (R4.21): {to:
    up|down|start|end} or {after: another step's id}; its sub steps move with it; recorded on the step (contributors;
    not in a…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, step):
        """Move a step within its phase (R4.21): {to: up|down|start|end} or {after: another step's id}; its sub steps move
        with it; recorded on the step (contributors; not in a frozen phase)"""
        return _run(lambda c: pj.move_step(c, project, g.user, step, data or {}), write=True)


@blp.route("/projects/<string:project>/steps/<int:step>/sub")
class StepSub(MethodView):
    """/api/v1/projects/{project}/steps/{step}/sub: POST + sub step: the step is to be done again, completed later:
    {due_date, note}; DELETE take an open sub step away."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, step):
        """+ sub step: the step is to be done again, completed later: {due_date, note}"""
        return _run(lambda c: pj.add_substep(c, project, g.user, step, data or {}), write=True, action="project.step.sub", obj=project)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, step):
        """Take an open sub step away"""
        return _run(lambda c: pj.delete_substep(c, project, g.user, step), write=True, action="project.step.sub_deleted", obj=project)


@blp.route("/projects/<string:project>/documents/<string:doc>/history")
class History(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/history: GET who did what to the document."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, doc):
        """Who did what to the document"""
        return {"events": _run(lambda c: pj.history(c, project, g.user, doc))}


@blp.route("/projects/<string:project>/documents/<string:doc>/versions")
class Versions(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/versions: GET the document's versions only, newest first: number,
    your version, who, when, what changed (D312)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, doc):
        """The document's versions only, newest first: number, your version, who, when, what changed (D312)"""
        return {"versions": _run(lambda c: pj.versions(c, project, g.user, doc))}


@blp.route("/projects/<string:project>/documents/<string:doc>/versions/<int:version>")
class VersionDownload(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/versions/{version}: GET download one version of the document (1 =
    the first)."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, project, doc, version):
        """Download one version of the document (1 = the first)"""
        from urllib.parse import quote
        data, ctype, name = _run(lambda c: pj.download_version(c, project, g.user, doc, version))
        return Response(data, mimetype=ctype or "application/octet-stream",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/projects/<string:project>/items/<string:item>/templates")
class ClassTemplates(MethodView):
    """/api/v1/projects/{project}/items/{item}/templates: POST a template added to a document class to download:
    {template, remove} (its library joins the project)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, item):
        """A template added to a document class to download: {template, remove} (its library joins the project)"""
        data = data or {}
        return _run(lambda c: pj.offer_template(c, project, g.user, item, int(data.get("template") or 0), bool(data.get("remove"))),
                    write=True, action="project.class.template", obj=project)


@blp.route("/projects/<string:project>/repo-tags")
class RepoTags(MethodView):
    """/api/v1/projects/{project}/repo-tags: GET the tags on the project's whole repository (D312); POST tag the
    whole repository now: {name, note}: every document at its current version."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The tags on the project's whole repository (D312)"""
        from .. import repo_tags as rt
        return _run(lambda c: rt.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Tag the whole repository now: {name, note}: every document at its current version"""
        from .. import repo_tags as rt
        data = data or {}
        return _run(lambda c: rt.add(c, project, g.user, data.get("name") or "", data.get("note") or ""), write=True,
                    action="project.repo_tag", obj=project)


@blp.route("/projects/<string:project>/repo-tags/<string:tag>")
class RepoTag(MethodView):
    """/api/v1/projects/{project}/repo-tags/{tag}: GET the documents at the tag, their version then and now, and the
    documents added since; DELETE remove a tag (the documents are not changed): a Project Admin or Lead Architect."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, tag):
        """The documents at the tag, their version then and now, and the documents added since"""
        from .. import repo_tags as rt
        return _run(lambda c: rt.detail(c, project, g.user, tag))

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, tag):
        """Remove a tag (the documents are not changed): a Project Admin or Lead Architect"""
        from .. import repo_tags as rt
        return _run(lambda c: rt.delete(c, project, g.user, tag), write=True, action="project.repo_tag.delete", obj=project)


@blp.route("/projects/<string:project>/repo-tags/<string:tag>/revert")
class RepoTagRevert(MethodView):
    """/api/v1/projects/{project}/repo-tags/{tag}/revert: POST bring the repository back to the tag (a background
    task): a tag "before application of tag <name>" first."""
    @blp.doc(security=SECURITY)
    @blp.response(202, Free)
    @require_auth()
    def post(self, project, tag):
        """Bring the repository back to the tag (a background task): a tag "before application of tag <name>" first"""
        from .tasks import start

        def check(c):          # refused at once, not later in the task drawer (review, 8 Nov 2026)
            from .. import repo_tags as rt
            p = pj.project_row(c, project)
            pj._need(c, p, g.user, "admin")
            rt._tag(c, p, tag)
            return p["name"]
        name = _run(check)
        return start("project.repo_revert", None, f"Bring '{name}' back to a tag", {"project": project, "tag": tag},
                     f"#/projects/{project}/home")


@blp.route("/projects/<string:project>/repo-zip")
class RepoZip(MethodView):
    """/api/v1/projects/{project}/repo-zip: GET every document in one zip, a folder per class: ?tag= as at a tag,
    ?item= one class, neither: the whole repository as it is now."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, project):
        """Every document in one zip, a folder per class: ?tag= as at a tag, ?item= one class, neither: the whole repository
        as it is now. ?background=true: made in the background, downloaded from the task"""
        tag, item = request.args.get("tag", ""), request.args.get("item", "")
        if request.args.get("background") == "true":
            from .tasks import start
            return start("project.repo_zip", None, "Download documents (zip)", {"project": project, "tag": tag, "item": item},
                         f"#/projects/{project}/home")
        from .. import repo_tags as rt
        data, name = _run(lambda c: rt.zip_documents(c, project, g.user, tag, item))
        from urllib.parse import quote
        return Response(data, mimetype="application/zip", headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/projects/<string:project>/documents/<string:doc>/checkout")
class CheckOut(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/checkout: POST check the document out to yourself: nothing is asked
    (D290)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, doc):
        """Check the document out to yourself: nothing is asked (D290)"""
        return _run(lambda c: pj.check_out(c, project, g.user, doc, (data or {}).get("user_version", "")), write=True,
                    action="project.document.checkout", obj=doc)


@blp.route("/projects/<string:project>/documents/<string:doc>/checkin")
class CheckIn(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/checkin: POST check in the new file as the next version."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, doc):
        """Check in the new file as the next version"""
        name, data = _file()
        comment = request.form.get("comment", "")
        uv = request.form.get("user_version", "")
        return _run(lambda c: pj.check_in(c, project, g.user, doc, name, data, comment, uv), write=True,
                    action="project.document.checkin", obj=doc)


@blp.route("/projects/<string:project>/documents/<string:doc>/undo-checkout")
class UndoCheckOut(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/undo-checkout: POST end a check-out without a new version (who
    checked out; Lead Architect, Model Admin, Project Admin, Super Admin)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, doc):
        """End a check-out without a new version (who checked out; Lead Architect, Model Admin, Project Admin, Super Admin)"""
        return _run(lambda c: pj.undo_check_out(c, project, g.user, doc), write=True, action="project.document.undo_checkout", obj=doc)


# ---------------------------------------------------------------- the content framework (D299)
@blp.route("/projects/<string:project>/content-framework")
class ContentFramework(MethodView):
    """/api/v1/projects/{project}/content-framework: GET the content framework's areas with, for each, the entity
    types and entities, document types and documents placed there."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The content framework's areas with, for each, the entity types and entities, document types and documents placed there"""
        from .. import content_framework as cf
        return _run(lambda c: cf.overview(c, project, g.user))


@blp.route("/projects/<string:project>/content-framework/<string:area>")
class ContentFrameworkArea(MethodView):
    """/api/v1/projects/{project}/content-framework/{area}: GET one area as a tree: the project's models, their
    entity types placed here and their entities; the document types placed here and their documents."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, area):
        """One area as a tree: the project's models, their entity types placed here and their entities; the document types
        placed here and their documents. area _unplaced: what is not placed anywhere"""
        from .. import content_framework as cf
        return _run(lambda c: cf.area(c, project, g.user, area))


@blp.route("/projects/<string:project>/cf-tags")
class ContentFrameworkTags(MethodView):
    """/api/v1/projects/{project}/cf-tags: GET tag items: the project's deliverables and artifacts (kind=classes),
    documents, entity types (types) or entities with their content framework areas; PUT areas for several rows at
    once: {kind, ids, how: set|add|remove|reset, areas}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """Tag items: the project's deliverables and artifacts (kind=classes), documents, entity types (types) or entities with
        their content framework areas. q finds, phase and area (_none = not placed, _changed = changed from the default) filter"""
        from .. import content_framework as cf
        a = request.args
        try:
            off = max(0, int(a.get("offset") or 0))
        except ValueError:
            off = 0
        return _run(lambda c: cf.tag_list(c, project, g.user, a.get("kind") or "classes", a.get("q") or "", a.get("phase") or "",
                                          a.get("area") or "", off))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project):
        """Areas for several rows at once: {kind, ids, how: set|add|remove|reset, areas}"""
        from .. import content_framework as cf
        d = data or {}
        return _run(lambda c: cf.place(c, project, g.user, d.get("kind") or "", d.get("ids") or [], d.get("how") or "", d.get("areas")),
                    write=True, action="project.content_area", obj=project)


def _areas_in(data) -> object:
    """{areas: [...]} (several areas, D309) or {area: "code"}; empty = none chosen."""
    data = data or {}
    return data["areas"] if "areas" in data else (data.get("area") or "")


@blp.route("/projects/<string:project>/items/<string:item>/content-area")
class ItemContentArea(MethodView):
    """/api/v1/projects/{project}/items/{item}/content-area: PUT where a document type sits in the content framework:
    {area} ('' = its default)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, item):
        """Where a document type sits in the content framework: {area} ('' = its default)"""
        from .. import content_framework as cf
        return _run(lambda c: cf.place_item(c, project, g.user, item, _areas_in(data)), write=True,
                    action="project.content_area", obj=project)


@blp.route("/projects/<string:project>/documents/<string:doc>/content-area")
class DocumentContentArea(MethodView):
    """/api/v1/projects/{project}/documents/{doc}/content-area: PUT a document placed in the content framework on its
    own: {area} ('' = under its document type only)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, doc):
        """A document placed in the content framework on its own: {area} ('' = under its document type only)"""
        from .. import content_framework as cf
        return _run(lambda c: cf.place_document(c, project, g.user, doc, _areas_in(data)), write=True,
                    action="project.content_area", obj=project)


@blp.route("/projects/library/items/<int:item>/content-area")
class LibraryItemContentArea(MethodView):
    """/api/v1/projects/library/items/{item}/content-area: PUT where a document type of the project library sits in
    the content framework: {area} (Super and Library Admins)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, item):
        """Where a document type of the project library sits in the content framework: {area} (Super and Library Admins)"""
        from .. import content_framework as cf
        return _run(lambda c: cf.place_library_item(c, g.user, item, _areas_in(data)), write=True,
                    action="project.library.content_area", obj=str(item))


# ---------------------------------------------------------------- the project's organisation (D302)
@blp.route("/projects/<string:project>/organisation")
class ProjectOrg(MethodView):
    """/api/v1/projects/{project}/organisation: GET who works on the project and their role on it (flat: no
    hierarchy); POST add a person: {name, role, username}; {members: true} adds the project's members not listed yet;
    {stakeholders: true or [ids]} adds stakeholders of the matrix; {order…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """Who works on the project and their role on it (flat: no hierarchy)"""
        from .. import project_org as po
        return _run(lambda c: po.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Add a person: {name, role, username}; {members: true} adds the project's members not listed yet; {stakeholders: true
        or [ids]} adds stakeholders of the matrix;
        {order: [ids]} reorders"""
        from .. import project_org as po
        d = data or {}
        if d.get("members"):
            return _run(lambda c: po.add_members(c, project, g.user), write=True, action="project.org.changed", obj=project)
        if d.get("stakeholders"):           # true: all not listed yet; or a list of stakeholder ids
            ids = d["stakeholders"] if isinstance(d["stakeholders"], list) else None
            return _run(lambda c: po.add_stakeholders(c, project, g.user, ids), write=True, action="project.org.changed", obj=project)
        if "order" in d:
            return _run(lambda c: po.reorder(c, project, g.user, d.get("order") or []), write=True)
        return _run(lambda c: po.add(c, project, g.user, d), write=True, action="project.org.changed", obj=project)


@blp.route("/projects/<string:project>/organisation/<string:pid>")
class ProjectOrgPerson(MethodView):
    """/api/v1/projects/{project}/organisation/{pid}: PUT change a person (the fields sent); DELETE take a person
    out."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, pid):
        """Change a person (the fields sent)"""
        from .. import project_org as po
        return _run(lambda c: po.update(c, project, g.user, pid, data or {}), write=True, action="project.org.changed", obj=project)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, pid):
        """Take a person out"""
        from .. import project_org as po
        return _run(lambda c: po.delete(c, project, g.user, pid), write=True, action="project.org.changed", obj=project)


# ---------------------------------------------------------------- phase 13.1: bases, standards, governance log, charter (D303-D307)
@blp.route("/projects/bases")
class ProjectBases(MethodView):
    """/api/v1/projects/bases: GET the project hierarchy: the bases (Empty, TOGAF 10, Organisation) and the library
    projects, with the projects below each."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The project hierarchy: the bases (Empty, TOGAF 10, Organisation) and the library projects, with the projects below each"""
        from .. import project_bases as pb
        return _run(lambda c: pb.tree(c, g.user))


@blp.route("/projects/<string:project>/base")
class ProjectBase(MethodView):
    """/api/v1/projects/{project}/base: GET what the project derives from (the chain of bases) and what its base
    offers it; POST {kind, id, take: true|false}: take or skip what the base offers (id '*': all); {base}: derive
    from another base or library project (Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """What the project derives from (the chain of bases) and what its base offers it"""
        from .. import project_bases as pb
        return _run(lambda c: pb.view(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """{kind, id, take: true|false}: take or skip what the base offers (id '*': all); {base}: derive from another base
        or library project (Super Admins)"""
        from .. import project_bases as pb
        d = data or {}
        if d.get("base"):
            return _run(lambda c: pb.rebase(c, project, g.user, d["base"]), write=True, action="project.rebased", obj=project)
        return _run(lambda c: pb.decide(c, project, g.user, d.get("kind") or "*", d.get("id") or "*", bool(d.get("take", True))),
                    write=True, action="project.base.taken", obj=project)


@blp.route("/projects/<string:project>/standards")
class ProjectStandards(MethodView):
    """/api/v1/projects/{project}/standards: GET the project's standards by area; POST add a standard: {area, name,
    description, status, source}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's standards by area"""
        from .. import standards as st
        return _run(lambda c: st.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Add a standard: {area, name, description, status, source}"""
        from .. import standards as st
        return _run(lambda c: st.add(c, project, g.user, data or {}), write=True, action="project.standard.added", obj=project)


@blp.route("/projects/<string:project>/standards/<string:sid>")
class ProjectStandard(MethodView):
    """/api/v1/projects/{project}/standards/{sid}: PUT change a standard (not one mandatory from the base); DELETE
    take a standard out (not one mandatory from the base)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, sid):
        """Change a standard (not one mandatory from the base)"""
        from .. import standards as st
        return _run(lambda c: st.update(c, project, g.user, sid, data or {}), write=True, action="project.standard.changed", obj=project)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, sid):
        """Take a standard out (not one mandatory from the base)"""
        from .. import standards as st
        return _run(lambda c: st.delete(c, project, g.user, sid), write=True, action="project.standard.removed", obj=project)


@blp.route("/projects/<string:project>/governance")
class ProjectGovernance(MethodView):
    """/api/v1/projects/{project}/governance: GET the governance log: records of every kind, the kinds (each a tab),
    principles and standards to point at; POST log a record: {kind, title, html, status, owner, raised_on,
    expires_on, principle, standard, related}; or a new kind: {new_kind: {name, prefix, statuses[]}}; or remove a…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The governance log: records of every kind, the kinds (each a tab), principles and standards to point at"""
        from .. import governance as gv
        return _run(lambda c: gv.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Log a record: {kind, title, html, status, owner, raised_on, expires_on, principle, standard, related}; or a new kind:
        {new_kind: {name, prefix, statuses[]}}; or remove a kind of one's own: {remove_kind: name}"""
        from .. import governance as gv
        d = data or {}
        if d.get("new_kind"):
            return _run(lambda c: gv.add_kind(c, project, g.user, d["new_kind"]), write=True, action="project.governance.kind", obj=project)
        if d.get("remove_kind"):
            return _run(lambda c: gv.delete_kind(c, project, g.user, d["remove_kind"]), write=True, action="project.governance.kind", obj=project)
        return _run(lambda c: gv.add(c, project, g.user, d), write=True, action="project.governance.logged", obj=project)


@blp.route("/projects/<string:project>/governance/<string:rid>")
class ProjectGovernanceRecord(MethodView):
    """/api/v1/projects/{project}/governance/{rid}: PUT change a record of the governance log; DELETE take a record
    out (Project Admin, Lead Architect)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, rid):
        """Change a record of the governance log"""
        from .. import governance as gv
        return _run(lambda c: gv.update(c, project, g.user, rid, data or {}), write=True, action="project.governance.changed", obj=project)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, rid):
        """Take a record out (Project Admin, Lead Architect)"""
        from .. import governance as gv
        return _run(lambda c: gv.delete(c, project, g.user, rid), write=True, action="project.governance.removed", obj=project)


@blp.route("/projects/<string:project>/governance/<string:rid>/approval")
class ProjectGovernanceApproval(MethodView):
    """/api/v1/projects/{project}/governance/{rid}/approval: POST approval of a record (D321): {action: send, note}
    asks the project's sign-off people; {action: approve|reject, comment} is a sign-off person's decision (a
    rejection…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, rid):
        """Approval of a record (D321): {action: send, note} asks the project's sign-off people; {action: approve|reject,
        comment} is a sign-off person's decision (a rejection needs a comment)"""
        from .. import governance as gv
        d = data or {}
        if d.get("action") == "send":
            return _run(lambda c: gv.send_for_approval(c, project, g.user, rid, d.get("note") or ""), write=True,
                        action="project.governance.approval_asked", obj=project)
        if d.get("action") in ("approve", "reject"):
            return _run(lambda c: gv.decide(c, project, g.user, rid, "approved" if d["action"] == "approve" else "rejected", d.get("comment") or ""),
                        write=True, action="project.governance.approval_decided", obj=project)
        abort(400, message="Check what was sent: action is send, approve or reject.")


@blp.route("/projects/<string:project>/governance/<string:rid>/evidence")
class ProjectGovernanceEvidence(MethodView):
    """/api/v1/projects/{project}/governance/{rid}/evidence: POST approve a record with evidence (anyone who
    contributes): multipart reason and/or file."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, rid):
        """Approve a record with evidence (anyone who contributes): multipart reason and/or file"""
        from .. import governance as gv
        f = request.files.get("file")
        name, data = (_file() if f else ("", b""))
        reason = request.form.get("reason") or ""
        return _run(lambda c: gv.approve_with_evidence(c, project, g.user, rid, reason, name, data), write=True,
                    action="project.governance.approved_evidence", obj=project)


@blp.route("/projects/<string:project>/governance/<string:rid>/history")
class ProjectGovernanceHistory(MethodView):
    """/api/v1/projects/{project}/governance/{rid}/history: GET a record's history: logged, changed, sent for
    approval, decisions, approved; the record as it was each time."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, rid):
        """A record's history: logged, changed, sent for approval, decisions, approved; the record as it was each time"""
        from .. import governance as gv
        return _run(lambda c: gv.history(c, project, g.user, rid))


@blp.route("/projects/<string:project>/charter")
class ProjectCharter(MethodView):
    """/api/v1/projects/{project}/charter: GET the architecture charter: its sections and state; PUT {sections: {key:
    html}} and/or {approve: true} (Project Admin, Lead Architect)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The architecture charter: its sections and state"""
        from .. import governance as gv
        return _run(lambda c: gv.charter(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project):
        """{sections: {key: html}} and/or {approve: true} (Project Admin, Lead Architect)"""
        from .. import governance as gv
        return _run(lambda c: gv.save_charter(c, project, g.user, data or {}), write=True, action="project.charter.saved", obj=project)


@blp.route("/projects/<string:project>/complete")
class ProjectComplete(MethodView):
    """/api/v1/projects/{project}/complete: POST mark the project complete ({complete: true}) or open again
    ({complete: false}); Project Admin, Lead Architect."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """Mark the project complete ({complete: true}) or open again ({complete: false}); Project Admin, Lead Architect"""
        return _run(lambda c: pj.mark_project(c, project, g.user, bool((data or {}).get("complete", True))), write=True,
                    action="project.completed", obj=project)


@blp.route("/projects/<string:project>/phases/<string:phase>")
class ProjectPhase(MethodView):
    """/api/v1/projects/{project}/phases/{phase}: POST mark a phase complete ({complete: true, note}) or open it
    again ({complete: false})."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project, phase):
        """Mark a phase complete ({complete: true, note}) or open it again ({complete: false})"""
        d = data or {}
        return _run(lambda c: pj.mark_phase(c, project, g.user, phase, bool(d.get("complete", True)), d.get("note") or ""), write=True,
                    action="project.phase", obj=project)


@blp.route("/projects/<string:project>/iteration")
class ProjectIteration(MethodView):
    """/api/v1/projects/{project}/iteration: GET the project's ADM iteration in its current cycle, the choices and
    the history of changes (D571-D574); POST change the iteration ({iteration:
    full|capability|development|transition|governance|custom, phases: [..] for custom, note}); anyone who can open
    the project, at any…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's ADM iteration in its current cycle, the choices and the history of changes (D571-D574)"""
        from .. import iterations as it

        def run(c):
            p = pj.project_row(c, project)
            pj._need(c, p, g.user, "read")
            return {"iteration": it.current(c, p), "iterations": it.catalogue(), "history": it.history(c, p)}
        return _run(run)

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """Change the iteration ({iteration: full|capability|development|transition|governance|custom, phases: [..] for
        custom, note}); anyone who can open the project, at any time; the phases left out are frozen, never deleted"""
        from .. import iterations as it
        d = data or {}
        return _run(lambda c: it.set_iteration(c, project, g.user, d.get("iteration"), d.get("phases"), d.get("note") or ""),
                    write=True)


# ---------------------------------------------------------------- the organisation's reference library (phase 13.0.8, D300)
def _form(*keys):
    return {k: request.form.get(k) for k in keys if request.form.get(k) is not None}


@blp.route("/reference-library")
class RefLibrary(MethodView):
    """/api/v1/reference-library: GET the library: folders, tags and entries
    (?folder=&q=&tag=&kind=file|link&deep=true); q searches the text inside documents."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The library: folders, tags and entries (?folder=&q=&tag=&kind=file|link&deep=true); q searches the text inside documents"""
        from .. import reference_library as rl
        a = request.args
        return _run(lambda c: rl.browse(c, g.user, a.get("folder", ""), a.get("q", ""), a.get("tag", ""), a.get("kind", ""), a.get("deep") == "true"))


@blp.route("/reference-library/guides")
class RefLibraryGuides(MethodView):
    """/api/v1/reference-library/guides: GET the TOGAF guides EA Explorer follows, with their pages (Release 12, R12.9)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The TOGAF guides EA Explorer follows: number, title, page and what each is used for"""
        from .. import guides
        return {"guides": guides.listing()}


@blp.route("/reference-library/pick")
class RefLibraryPick(MethodView):
    """/api/v1/reference-library/pick: GET entries a project may link to (?q=)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """Entries a project may link to (?q=)"""
        from .. import reference_library as rl
        return {"entries": _run(lambda c: rl.pick_list(c, g.user, request.args.get("q", "")))}


@blp.route("/reference-library/folders")
class RefLibraryFolders(MethodView):
    """/api/v1/reference-library/folders: POST {path, description}: a folder (Super Admins); {path, delete: true}: an
    empty one removed."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data):
        """{path, description}: a folder (Super Admins); {path, delete: true}: an empty one removed"""
        from .. import reference_library as rl
        d = data or {}
        if d.get("delete"):
            return _run(lambda c: rl.delete_folder(c, g.user, d.get("path") or ""), write=True, action="reference_library.folder", obj="")
        return _run(lambda c: rl.add_folder(c, g.user, d.get("path") or "", d.get("description") or ""), write=True,
                    action="reference_library.folder", obj="")


@blp.route("/reference-library/links")
class RefLibraryLinks(MethodView):
    """/api/v1/reference-library/links: POST a link: {folder, title, url, description, source, tags} (Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data):
        """A link: {folder, title, url, description, source, tags} (Super Admins)"""
        from .. import reference_library as rl
        return _run(lambda c: rl.add_link(c, g.user, data or {}), write=True, action="reference_library.added", obj="")


@blp.route("/reference-library/files")
class RefLibraryFiles(MethodView):
    """/api/v1/reference-library/files: POST a document: multipart "file" with folder, title, description, source,
    tags, note (Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self):
        """A document: multipart "file" with folder, title, description, source, tags, note (Super Admins)"""
        from .. import reference_library as rl
        name, data = _file()
        return _run(lambda c: rl.add_file(c, g.user, _form("folder", "title", "description", "source", "tags", "note"), name, data),
                    write=True, action="reference_library.added", obj="")


@blp.route("/reference-library/guides-zip")
class RefLibraryGuidesZip(MethodView):
    """/api/v1/reference-library/guides-zip: POST the organisation's own guides as a zip: multipart "file", with folder
    (Organisation guides unless given), source and tags; its folders are kept and each file is stored in Documents
    (Release 12, R12.12; Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self):
        """The organisation's guides as a zip: unpacked into the Reference library, folders kept (Super Admins)"""
        from .. import reference_library as rl
        _name, data = _file()
        return _run(lambda c: rl.add_zip(c, g.user, data, _form("folder", "source", "tags")),
                    write=True, action="reference_library.guides_zip", obj="")


@blp.route("/reference-library/collections/<string:collection>")
class RefLibraryCollection(MethodView):
    """/api/v1/reference-library/collections/{collection}: POST TOGAF books (togaf), ArchiMate books (archimate), the
    organisation's guides (guides) or other reference material (other), as a zip (multipart "file") or as a folder
    (multipart "files", one for each file, with "paths", each file's path inside the folder, in the same order), with
    folder, description, source, tags and, for the books, ai (true only when your licence allows AI to read them).
    Unpacked into the Reference library, its folders kept, each file stored in Documents (D1269; Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self, collection):
        """TOGAF or ArchiMate books, guides or other reference material, as a zip or a folder (Super Admins)"""
        from .. import reference_library as rl
        d = _form("folder", "description", "source", "tags", "ai")
        many = request.files.getlist("files")
        if many:
            paths = request.form.getlist("paths")
            datas, total = [], 0
            for f in many:
                data = f.read(MAX_UPLOAD + 1)
                if len(data) > MAX_UPLOAD:
                    abort(413, message=f"{f.filename or 'A file'} is larger than 200 MB.")
                total += len(data)
                if total > rl.ZIP_MAX_BYTES:
                    abort(413, message="The folder holds more than 500 MB: upload it in parts.")
                datas.append(data)
            return _run(lambda c: rl.add_collection(c, g.user, collection, rl.folder_files(paths, datas), d), write=True,
                        action="reference_library.collection", obj=collection)
        _name, data = _file()
        return _run(lambda c: rl.add_collection(c, g.user, collection, rl.zip_files(data) if rl.may_write(g.user) else [], d),
                    write=True, action="reference_library.collection", obj=collection)


@blp.route("/reference-library/<string:eid>")
class RefLibraryEntry(MethodView):
    """/api/v1/reference-library/{eid}: GET one entry with its versions; PUT change an entry: {title, description,
    source, tags, folder, url} (Super Admins); DELETE delete an entry (its files go to the document store's trash;
    Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, eid):
        """One entry with its versions"""
        from .. import reference_library as rl
        return _run(lambda c: rl.entry(c, g.user, eid))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, eid):
        """Change an entry: {title, description, source, tags, folder, url} (Super Admins)"""
        from .. import reference_library as rl
        return _run(lambda c: rl.update(c, g.user, eid, data or {}), write=True, action="reference_library.changed", obj=eid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, eid):
        """Delete an entry (its files go to the document store's trash; Super Admins)"""
        from .. import reference_library as rl
        return _run(lambda c: rl.delete(c, g.user, eid), write=True, action="reference_library.deleted", obj=eid)


@blp.route("/reference-library/<string:eid>/versions")
class RefLibraryVersion(MethodView):
    """/api/v1/reference-library/{eid}/versions: POST a new version of a document: multipart "file", "note" (Super
    Admins); the earlier versions stay."""
    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self, eid):
        """A new version of a document: multipart "file", "note" (Super Admins); the earlier versions stay"""
        from .. import reference_library as rl
        name, data = _file()
        return _run(lambda c: rl.new_version(c, g.user, eid, name, data, request.form.get("note", "")), write=True,
                    action="reference_library.version", obj=eid)


@blp.route("/reference-library/<string:eid>/file")
class RefLibraryFile(MethodView):
    """/api/v1/reference-library/{eid}/file: GET download a document (?version=n; the current one by default)."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, eid):
        """Download a document (?version=n; the current one by default)"""
        from urllib.parse import quote

        from .. import reference_library as rl
        v = request.args.get("version")
        data, ctype, name = _run(lambda c: rl.file_of(c, g.user, eid, int(v) if v and v.isdigit() else None))
        return Response(data, mimetype=ctype, headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


# ---------------------------------------------------------------- tasks (D298)
@blp.route("/projects/<string:project>/tasks")
class Tasks(MethodView):
    """/api/v1/projects/{project}/tasks: GET the project's tasks (a scratchpad, no dates), its statuses, its people
    and its steps; POST add a task: {title, notes_html, status, assigned_to, step_id}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's tasks (a scratchpad, no dates), its statuses, its people and its steps"""
        from .. import project_tasks as pt
        return _run(lambda c: pt.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Add a task: {title, notes_html, status, assigned_to, step_id}"""
        from .. import project_tasks as pt
        return _run(lambda c: pt.add(c, project, g.user, data or {}), write=True, action="project.task.added", obj=project)


@blp.route("/projects/<string:project>/tasks/<string:tid>")
class Task(MethodView):
    """/api/v1/projects/{project}/tasks/{tid}: PUT change a task (the fields sent; the person it is assigned to may
    change its status and notes); DELETE delete a task (who made it, a Project Admin or a Lead Architect)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, tid):
        """Change a task (the fields sent; the person it is assigned to may change its status and notes)"""
        from .. import project_tasks as pt
        return _run(lambda c: pt.update(c, project, g.user, tid, data or {}), write=True, action="project.task.changed", obj=project)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, tid):
        """Delete a task (who made it, a Project Admin or a Lead Architect)"""
        from .. import project_tasks as pt
        return _run(lambda c: pt.delete(c, project, g.user, tid), write=True, action="project.task.deleted", obj=project)


@blp.route("/projects/<string:project>/task-statuses")
class TaskStatuses(MethodView):
    """/api/v1/projects/{project}/task-statuses: POST add a status of the project's own: {name}; DELETE remove a
    status of the project's own (?name=; not while a task has it)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Add a status of the project's own: {name}"""
        from .. import project_tasks as pt
        return _run(lambda c: pt.add_status(c, project, g.user, (data or {}).get("name") or ""), write=True)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project):
        """Remove a status of the project's own (?name=; not while a task has it)"""
        from .. import project_tasks as pt
        return _run(lambda c: pt.delete_status(c, project, g.user, request.args.get("name") or ""), write=True)


# ---------------------------------------------------------------- the stakeholder matrix (D294)
@blp.route("/projects/<string:project>/stakeholders")
class Stakeholders(MethodView):
    """/api/v1/projects/{project}/stakeholders: GET the project's stakeholders: category, power and interest, class,
    position, concerns and artifacts, engagement, contact, last and next contact; POST add a stakeholder: {name,
    organisation, role_title, category, power, interest, class, disrupt, understanding_now, understanding_needed,
    commitment_now…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's stakeholders: category, power and interest, class, position, concerns and artifacts, engagement,
        contact, last and next contact. ?format=csv: as a CSV file for Excel"""
        from .. import stakeholders as sh
        if request.args.get("format") == "csv":
            name, data = _run(lambda c: sh.to_csv(c, project, g.user))
            return Response(data, mimetype="text/csv", headers={"Content-Disposition": f'attachment; filename="{name}"'})
        return _run(lambda c: sh.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Add a stakeholder: {name, organisation, role_title, category, power, interest, class, disrupt, understanding_now,
        understanding_needed, commitment_now, commitment_needed, support_needed, concerns, views[], items[], approach,
        frequency, channel, owner, email, phone, next_contact, notes_html}"""
        from .. import stakeholders as sh
        return _run(lambda c: sh.add(c, project, g.user, data or {}), write=True, action="project.stakeholder.added", obj=project)


@blp.route("/projects/<string:project>/stakeholders/to-model")
class StakeholdersToModel(MethodView):
    """/api/v1/projects/{project}/stakeholders/to-model: POST put stakeholders into one of the project's models as
    Stakeholder entities: {model (default: the project's model), ids (default: all)}; ones put there before are
    brought…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """Put stakeholders into one of the project's models as Stakeholder entities: {model (default: the project's
        model), ids (default: all)}; ones put there before are brought up to date"""
        from .. import stakeholders as sh
        d = data or {}
        return _run(lambda c: sh.to_model(c, project, g.user, d.get("model"), d.get("ids")), write=True,
                    action="project.stakeholders.to_model", obj=project)


@blp.route("/projects/<string:project>/stakeholders/order")
class StakeholderOrder(MethodView):
    """/api/v1/projects/{project}/stakeholders/order: POST the stakeholders' order: {order: [ids]}."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """The stakeholders' order: {order: [ids]}"""
        from .. import stakeholders as sh
        return _run(lambda c: sh.reorder(c, project, g.user, (data or {}).get("order") or []), write=True)


@blp.route("/projects/<string:project>/stakeholders/<string:sid>")
class Stakeholder(MethodView):
    """/api/v1/projects/{project}/stakeholders/{sid}: PUT change a stakeholder (the fields sent; the rest stay);
    DELETE take a stakeholder out (with its discussion notes)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, sid):
        """Change a stakeholder (the fields sent; the rest stay)"""
        from .. import stakeholders as sh
        return _run(lambda c: sh.update(c, project, g.user, sid, data or {}), write=True, action="project.stakeholder.changed", obj=project)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, sid):
        """Take a stakeholder out (with its discussion notes)"""
        from .. import stakeholders as sh
        return _run(lambda c: sh.delete(c, project, g.user, sid), write=True, action="project.stakeholder.removed", obj=project)


@blp.route("/projects/<string:project>/stakeholders/<string:sid>/notes")
class StakeholderNotes(MethodView):
    """/api/v1/projects/{project}/stakeholders/{sid}/notes: GET a stakeholder's discussion notes, newest first; POST
    note a discussion: {held_on (date), title, html (rich text)}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, sid):
        """A stakeholder's discussion notes, newest first"""
        from .. import stakeholders as sh
        return _run(lambda c: sh.notes(c, project, g.user, sid))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project, sid):
        """Note a discussion: {held_on (date), title, html (rich text)}"""
        from .. import stakeholders as sh
        return _run(lambda c: sh.add_note(c, project, g.user, sid, data or {}), write=True, action="project.stakeholder.note", obj=project)


@blp.route("/projects/<string:project>/stakeholder-notes/<string:nid>")
class StakeholderNote(MethodView):
    """/api/v1/projects/{project}/stakeholder-notes/{nid}: PUT change a discussion note; DELETE delete a discussion
    note."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, nid):
        """Change a discussion note"""
        from .. import stakeholders as sh
        return _run(lambda c: sh.update_note(c, project, g.user, nid, data or {}), write=True)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, nid):
        """Delete a discussion note"""
        from .. import stakeholders as sh
        return _run(lambda c: sh.delete_note(c, project, g.user, nid), write=True)


# ---------------------------------------------------------------- a project's principles, at any time (owner, 8 Nov 2026)
@blp.route("/projects/<string:project>/principles")
class ProjectPrinciples(MethodView):
    """/api/v1/projects/{project}/principles: POST add a principle of the project's own: {name, area, code,
    statement, rationale, implications} (the last three rich text)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Add a principle of the project's own: {name, area, code, statement, rationale, implications} (the last three rich text)"""
        return _run(lambda c: pw.add_principle(c, project, g.user, data or {}), write=True, action="project.principle.added", obj=project)


@blp.route("/projects/<string:project>/principles/<int:pid>")
class ProjectPrinciple(MethodView):
    """/api/v1/projects/{project}/principles/{pid}: PUT change a principle of the project's own (a library one: its
    area only); DELETE take a principle out of the project."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, pid):
        """Change a principle of the project's own (a library one: its area only)"""
        return _run(lambda c: pw.update_principle(c, project, g.user, pid, data or {}), write=True)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, pid):
        """Take a principle out of the project"""
        return _run(lambda c: pw.delete_principle(c, project, g.user, pid), write=True, action="project.principle.removed", obj=project)


# ---------------------------------------------------------------- links and the Reference area (D296)
@blp.route("/projects/<string:project>/principle-areas")
class ProjectPrincipleAreas(MethodView):
    """/api/v1/projects/{project}/principle-areas: POST add a top-level area for principles {name}, or remove an
    empty one {name, remove: true} (D327)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """Add a top-level area for principles {name}, or remove an empty one {name, remove: true} (D327)"""
        from .. import project_work as pw
        d = data or {}
        return _run(lambda c: pw.principle_area(c, project, g.user, d.get("name") or "", bool(d.get("remove"))), write=True,
                    action="project.principle_area", obj=project)


@blp.route("/projects/<string:project>/links")
class ProjectLinks(MethodView):
    """/api/v1/projects/{project}/links: POST add a link: {title, url | link_project (+ link_document | link_item),
    description, item (a document class) or folder (in the Reference area), kind, tags}."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """Add a link: {title, url | link_project (+ link_document | link_item), description, item (a document class) or
        folder (in the Reference area), kind, tags}"""
        from .. import references as rf
        return _run(lambda c: rf.add_link(c, project, g.user, data or {}), write=True, action="project.link.added", obj=project)


@blp.route("/projects/<string:project>/links/<string:doc>")
class ProjectLink(MethodView):
    """/api/v1/projects/{project}/links/{doc}: PUT change a link: {title, url, link_project, link_document,
    link_item, description}."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, doc):
        """Change a link: {title, url, link_project, link_document, link_item, description}"""
        from .. import references as rf
        return _run(lambda c: rf.update_link(c, project, g.user, doc, data or {}), write=True)


@blp.route("/projects/<string:project>/reference")
class ProjectReference(MethodView):
    """/api/v1/projects/{project}/reference: GET the Reference area: its folders, documents and links; POST a file
    into a folder of the Reference area (multipart "file", "folder")."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The Reference area: its folders, documents and links"""
        from .. import references as rf
        return _run(lambda c: rf.reference(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self, project):
        """A file into a folder of the Reference area (multipart "file", "folder")"""
        from .. import references as rf
        name, data = _file()
        folder = request.form.get("folder") or ""
        return _run(lambda c: rf.upload(c, project, g.user, folder, name, data), write=True, action="project.reference.file", obj=project)


@blp.route("/projects/<string:project>/reference/folders")
class ProjectReferenceFolders(MethodView):
    """/api/v1/projects/{project}/reference/folders: POST a folder of the Reference area: {path} (under
    05_Reference_Library); {path, delete: true} takes an empty one away."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A folder of the Reference area: {path} (under 05_Reference_Library); {path, delete: true} takes an empty one away"""
        from .. import references as rf
        d = data or {}
        if d.get("delete"):
            return _run(lambda c: rf.delete_folder(c, project, g.user, d.get("path") or ""), write=True)
        return _run(lambda c: rf.add_folder(c, project, g.user, d.get("path") or ""), write=True)


@blp.route("/projects/<string:project>/library")
class ProjectIsLibrary(MethodView):
    """/api/v1/projects/{project}/library: POST {on: true|false}: a library project offers its reference material to
    new projects (Super Admins)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """{on: true|false}: a library project offers its reference material to new projects (Super Admins)"""
        from .. import references as rf
        return _run(lambda c: rf.set_library(c, project, g.user, bool((data or {}).get("on"))), write=True)


@blp.route("/projects/reference-sources")
class ReferenceSources(MethodView):
    """/api/v1/projects/reference-sources: GET what a new project can copy into its Reference area:
    ?parent=<project>&template=<code>."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """What a new project can copy into its Reference area: ?parent=<project>&template=<code>"""
        from .. import references as rf
        return _run(lambda c: rf.sources(c, g.user, request.args.get("parent") or None, request.args.get("template") or None))


# ---------------------------------------------------------------- the project's own uploads (D461)
@blp.route("/projects/<string:project>/other-uploads")
class OtherUploads(MethodView):
    """/api/v1/projects/{project}/other-uploads: GET the project's own uploads on Other views and documents, newest
    first; POST upload one or more files (multipart "file", repeated), with an optional title and description."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's own uploads on Other views and documents, newest first"""
        from .. import other_uploads as ou
        return _run(lambda c: ou.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.response(201, Free)
    @require_auth()
    def post(self, project):
        """Upload one or more files (multipart "file", repeated), with an optional title and description"""
        from .. import other_uploads as ou
        files = []
        for f in request.files.getlist("file"):
            data = f.read(ou.MAX_BYTES + 1)
            if len(data) > ou.MAX_BYTES:
                abort(413, message=f"{f.filename} is larger than {ou.MAX_BYTES // (1024 * 1024)} MB.")
            files.append((f.filename or "file", data))
        return _run(lambda c: ou.upload(c, project, g.user, files, request.form.get("title", ""), request.form.get("description", "")),
                    write=True, action="project.other_upload.add", obj=project)


@blp.route("/projects/<string:project>/other-uploads/<string:doc>")
class OtherUpload(MethodView):
    """/api/v1/projects/{project}/other-uploads/{doc}: PUT {title, description}: the uploader, the Project Admin or
    Lead Architect, or a Super Admin; DELETE delete an upload (the uploader, the Project Admin or Lead Architect, or
    a Super Admin)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, doc):
        """{title, description}: the uploader, the Project Admin or Lead Architect, or a Super Admin"""
        from .. import other_uploads as ou
        data = data or {}
        return _run(lambda c: ou.update(c, project, g.user, doc, data.get("title"), data.get("description")),
                    write=True, action="project.other_upload.change", obj=doc)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, doc):
        """Delete an upload (the uploader, the Project Admin or Lead Architect, or a Super Admin)"""
        from .. import other_uploads as ou
        return _run(lambda c: ou.delete(c, project, g.user, doc), write=True, action="project.other_upload.delete", obj=doc)


@blp.route("/projects/<string:project>/other-uploads/<string:doc>/replace")
class OtherUploadReplace(MethodView):
    """/api/v1/projects/{project}/other-uploads/{doc}/replace: POST a new file for the upload (multipart "file",
    optional "note"); the earlier one stays as an earlier version."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, doc):
        """A new file for the upload (multipart "file", optional "note"); the earlier one stays as an earlier version"""
        from .. import other_uploads as ou
        f = request.files.get("file")
        if not f:
            abort(400, message="Send the file as multipart \"file\".")
        data = f.read(ou.MAX_BYTES + 1)
        if len(data) > ou.MAX_BYTES:
            abort(413, message=f"{f.filename} is larger than {ou.MAX_BYTES // (1024 * 1024)} MB.")
        return _run(lambda c: ou.replace(c, project, g.user, doc, f.filename or "", data, request.form.get("note", "")),
                    write=True, action="project.other_upload.replace", obj=doc)


@blp.route("/projects/<string:project>/other-uploads/<string:doc>/versions")
class OtherUploadVersions(MethodView):
    """/api/v1/projects/{project}/other-uploads/{doc}/versions: GET the upload's files, newest first."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, doc):
        """The upload's files, newest first"""
        from .. import other_uploads as ou
        return {"versions": _run(lambda c: ou.versions(c, project, g.user, doc))}


@blp.route("/projects/<string:project>/other-uploads/<string:doc>/download")
class OtherUploadDownload(MethodView):
    """/api/v1/projects/{project}/other-uploads/{doc}/download: GET download the upload (?version=n for an earlier
    file)."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, project, doc):
        """Download the upload (?version=n for an earlier file)"""
        from urllib.parse import quote

        from .. import other_uploads as ou
        v = request.args.get("version")
        data, ctype, name = _run(lambda c: ou.download(c, project, g.user, doc, int(v) if v and v.isdigit() else None))
        return Response(data, mimetype=ctype or "application/octet-stream",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})
