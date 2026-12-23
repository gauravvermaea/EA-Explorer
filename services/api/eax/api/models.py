"""Creating, copying and sharing models (build phase 4): new models and roots, copies (in the background),
archive and delete, the library (publish, withdraw, promote), packages (download, analyse, upload),
moving to a new framework version, and metamodel drafts (D115, D116-D121).

Writes go through eax.model_ops; the database decides who may do what (0006, 0008) and the checks here
give a clear message first. Every write is audited.
"""

from __future__ import annotations

import datetime as dt
import json
import logging
import uuid
from decimal import Decimal

from flask import Response, g, request
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from marshmallow import INCLUDE, Schema, fields
from sqlalchemy.exc import DBAPIError

from .. import audit, permissions, reports
from .. import model_ops as mo
from .. import repository as repo
from ..auth import require_auth
from ..db import get_engine
from ..metamodel_edit import EditError, _db_message
from .schemas import ModelOut

log = logging.getLogger(__name__)
blp = Blueprint("models", __name__, url_prefix="/api/v1",
                description="Create, copy and share models: roots, copies, the library, packages, framework versions, metamodel drafts")
SECURITY = [{"bearerAuth": []}]
EXPORT_DIR = "/data/exports"


def _plain(v):
    """JSON-ready: dates as ISO text, UUIDs and decimals as text, nested dicts and lists followed."""
    if isinstance(v, dict):
        return {str(k): _plain(x) for k, x in v.items() if not str(k).startswith("_")}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if isinstance(v, (dt.datetime, dt.date)):
        return v.isoformat()
    if isinstance(v, (uuid.UUID, Decimal)):
        return str(v)
    return v


# api/tasks.py imports Free from here, so the task helpers are looked up when called, not at import (a cycle)
def start(*a, **k):
    """Starts a background task (eax/api/tasks.py's start, imported late to keep the start-up light)."""
    from .tasks import start as _start
    return _start(*a, **k)


def upload(*a, **k):
    """Takes an uploaded file for a background task (eax/api/tasks.py's upload, imported late)."""
    from .tasks import upload as _upload
    return _upload(*a, **k)


def waiting(*a, **k):
    """The background tasks waiting for a person (eax/api/tasks.py's waiting, imported late)."""
    from .tasks import waiting as _waiting
    return _waiting(*a, **k)


class Free(Schema):
    """A response whose shape varies (counts, findings, drafts): passed through as JSON. flask-smorest
    needs a Schema here; a bare marshmallow field has no dump() and every call would end in a 500."""

    def dump(self, obj, *, many=None):  # noqa: ARG002
        """Writes any answer as it is (dates as ISO text): the schema for answers whose shape varies."""
        return _plain(obj)


class FreeIn(Schema):
    """A request body whose shape varies ({key: value} settings, a list of types...): every field passed through as
    sent. (Free is for answers: as a body it has no fields and refuses everything with 422.)"""

    class Meta:
        unknown = INCLUDE


class CreateIn(Schema):
    """The shape of create sent to the API: kind, name, source, parent, copy, version_label, industry, description,
    owner, framework, wait, icon."""
    kind = fields.String(load_default="project", metadata={"description": "root, project or library (Library Admins)"})
    name = fields.String(required=True)
    source = fields.String(load_default=None, metadata={"description": "The model to start from (guid or name): a root "
                                                                          "metamodel, a library model or a model you may read"})
    parent = fields.String(load_default=None, metadata={"description": "Derive from (merge back into) this project model"})
    copy = fields.String(load_default=None, metadata={"description": "metamodel (no data) | content (with the data) | history "
                                                                     "(a deep copy: the data and its full history, D132). Default content; roots: metamodel"})
    version_label = fields.String(load_default="")
    industry = fields.String(load_default="")
    description = fields.String(load_default="")
    owner = fields.String(load_default="")
    framework = fields.String(load_default="", metadata={"description": "Roots: the framework's name (for example ArchiMate)"})
    wait = fields.Boolean(load_default=False, metadata={"description": "Copy the content in this request instead of in the background"})
    # the New model dialog sends the icon it picked (ModelOps.jsx); without the field every create was refused with 422
    # (the owner, 29 Nov 2026, 17:26); create_model keeps it (model_ops._create_row(icon=...))
    icon = fields.String(load_default=None, metadata={"description": "A library icon's name (building, bank, ...)"})


class CreateOut(Schema):
    """The shape of create sent to the API: model, copied, job."""
    model = fields.Nested(ModelOut)
    copied = fields.Dict(metadata={"description": "Rows copied now, by kind"})
    job = fields.Integer(allow_none=True, metadata={"description": "The background job copying the content (GET /api/v1/jobs/<id>)"})


class PromoteIn(Schema):
    """The shape of promote sent to the API: name, copy, version_label, industry, description, owner."""
    name = fields.String(load_default=None)
    copy = fields.String(load_default=None, metadata={"description": "metamodel, content (default) or history (deep copy)"})
    version_label = fields.String(load_default="1.0")
    industry = fields.String(load_default="")
    description = fields.String(load_default=None)
    owner = fields.String(load_default="")


class DeleteQuery(Schema):
    """The shape of delete query in the API's answers: confirm."""
    confirm = fields.String(required=True, metadata={"description": "The model's name, typed"})


class PackageQuery(Schema):
    """The shape of package query in the API's answers: format, content."""
    format = fields.String(load_default="zip", metadata={"description": "zip (manifest, metamodel JSON, CSV), xlsx (one workbook) or "
                                                                         "xml (one XML file in xml_format, D1255)"})
    xml_format = fields.String(load_default="eax", metadata={"description": "format xml: eax (EA Explorer's own, eax-model/1), "
                                                                             "archimate4-draft, or a custom format's code (GET /exchange-formats)"})
    content = fields.String(load_default="content", metadata={"description": "metamodel (no data), content (with the data) or history "
                                                                             "(deep: the data, its change history and the metamodel's history, D132)"})


class MoveIn(Schema):
    """The shape of move sent to the API: target, mode, map, name, with_data."""
    target = fields.String(required=True, metadata={"description": "The root metamodel to move to"})
    mode = fields.String(load_default="copy", metadata={"description": "copy (a new model) or in_place"})
    map = fields.Dict(load_default=None, metadata={"description": "Entity type code -> target type code (null: leave out)"})
    name = fields.String(load_default=None, metadata={"description": "copy: the new model's name"})
    with_data = fields.Boolean(load_default=True, metadata={"description": "copy: bring the content across (false: the target's metamodel only)"})


class MovePreviewQuery(Schema):
    """The shape of move preview query in the API's answers: target, map."""
    target = fields.String(required=True)
    map = fields.String(load_default=None, metadata={"description": "JSON object: entity type code -> target type code"})


class DraftIn(Schema):
    """The shape of draft sent to the API: kind, name, base, target, version, framework, note, spec."""
    class Meta:
        unknown = INCLUDE
    kind = fields.String(load_default="root", metadata={"description": "root (a new root metamodel) or changes (to target)"})
    name = fields.String(load_default=None)
    base = fields.String(load_default=None, metadata={"description": "root: start from a copy of this root"})
    target = fields.String(load_default=None, metadata={"description": "changes: the model they are for"})
    version = fields.String(load_default="")
    framework = fields.String(load_default="")
    note = fields.String(load_default="", metadata={"description": "What was asked for"})
    spec = fields.Dict(load_default=None, metadata={"description": "A whole metamodel document (eax-metamodel/1)"})


class DraftEditIn(Schema):
    """The shape of draft edit sent to the API: action, section, item, code, spec."""
    action = fields.String(required=True, metadata={"description": "set, remove or replace"})
    section = fields.String(load_default=None, metadata={"description": "domains, pick_lists, attributes, entity_types, "
                                                                        "relationship_types, allowed or rules"})
    item = fields.Dict(load_default=None)
    code = fields.String(load_default=None, metadata={"description": "remove: the item's code (allowed and rules: its position)"})
    spec = fields.Dict(load_default=None, metadata={"description": "replace: the whole metamodel document"})


class DraftApplyIn(Schema):
    """The shape of draft apply sent to the API: name, version_label, description, create_model, remove_missing."""
    name = fields.String(load_default=None, metadata={"description": "root drafts: the new root's name"})
    version_label = fields.String(load_default=None)
    description = fields.String(load_default=None)
    create_model = fields.String(load_default=None, metadata={"description": "root drafts: also create a project model of this name"})
    remove_missing = fields.Boolean(load_default=False, metadata={"description": "changes drafts: retire what the draft leaves out"})


class RejectIn(Schema):
    """The shape of reject sent to the API: reason."""
    reason = fields.String(load_default="")


class NoteIn(Schema):
    """The shape of note sent to the API: note."""
    note = fields.String(load_default="", metadata={"description": "Shown to everyone on the draft as a comment"})


class CommentIn(Schema):
    """The shape of comment sent to the API: body, section, code."""
    body = fields.String(required=True)
    section = fields.String(load_default=None, metadata={"description": "On one item: its section (entity_types, ...)"})
    code = fields.String(load_default=None, metadata={"description": "On one item: its code"})


class ResolveIn(Schema):
    """The shape of resolve sent to the API: resolved."""
    resolved = fields.Boolean(load_default=True)


class DraftQuery(Schema):
    """The shape of draft query in the API's answers: status."""
    status = fields.String(load_default=None, metadata={"description": "draft, applied or rejected"})


def _write(fn, action: str, object_id=None, details=None, status: int = 200):
    """Runs fn(conn) in one transaction as the signed-in person, audits it, and turns refusals into 4xx."""
    try:
        with get_engine().begin() as conn:
            out = fn(conn)
            audit.record(conn, actor=g.user.username, action=action, object_type="model", object_id=str(object_id or ""),
                         details=details or {}, request_id=getattr(g, "request_id", None))
        return out
    except EditError as exc:
        abort(exc.status, message=str(exc))
    except repo.NotFound as exc:
        abort(404, message=str(exc))
    except DBAPIError as exc:
        abort(403 if "Not allowed" in str(exc.orig) else 409, message=_db_message(exc))


def _start_copy(out: dict, wait: bool) -> dict:
    """Starts the background copy a create or promote asked for (or runs it now)."""
    c = out.pop("_copy", None)
    if not c:
        return out
    roles = list(g.user.roles)
    if not wait:
        try:
            from ..jobs import app as jobs_app
            from ..jobs import copy_model
            with jobs_app.open():
                out["job"] = copy_model.defer(source=c["source"], target=c["target"], actor=g.user.username, roles=roles,
                                              publish=bool(c.get("publish")))
            return out
        except Exception:  # no job runner reachable: copy in this request instead
            log.warning("job runner not reachable; copying in the request")
    out["copied"] = _write(lambda conn: mo.run_copy(conn, c["source"], c["target"], g.user.username, bool(c.get("publish"))),
                           "model.copied", c["target"], {"source": c["source"]})
    with get_engine().connect() as conn:
        out["model"] = repo.get_model(conn, c["target"])
    return out


def _user_can(permission: str) -> bool:
    return permissions.allowed(g.user.roles, permission)


@blp.route("/models")
class Models(MethodView):
    """/api/v1/models: POST create a model: a root metamodel, a project model or a library model root: from Root
    (empty) or a copy of another root (Model Creators)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(CreateIn)
    @blp.response(201, CreateOut)
    @require_auth()
    def post(self, data):
        """Create a model: a root metamodel, a project model or a library model

        root: from Root (empty) or a copy of another root (Model Creators). project: from a root, a library
        model or any model you may read, with its metamodel only, its content, or its content and history;
        `parent` derives it from (merges it back into) a project model whose Model Admin you are. library: a
        reference model built from `source` (Library Admins), left editable until published. You become the
        new model's Model Admin. Copying content runs in the background (see `job`).
        """
        if data["kind"] == "library" and not _user_can("library.curate"):
            abort(403, message="Creating a library model needs the Library Admin role (D118).")
        wait = data.pop("wait")
        out = _write(lambda conn: mo.create_model(conn, g.user.username, data), "model.created", None,
                     {k: v for k, v in data.items() if v})
        return _start_copy(out, wait)


# R4.13 (the full self-test of 14 Nov 2026): POST /models/<id>/archive was here too, the phase-2 archive (read only and
# hidden, no body). Registered before the archive's own route (eax/api/archive.py, R2.41: the model moves to the
# archive, {state, note}), it took every call: the screens' Archive button only hid the model, and a body that was not
# JSON archived it. The archive's own route is the only one now; the read-only flag stays for MCP and the wizards
# (model_ops.set_lifecycle) and /reactivate brings such a model back.


@blp.route("/models/<uuid:model_id>/reactivate")
class Reactivate(MethodView):
    """/api/v1/models/{model_id}/reactivate: POST bring an archived model back (its Model Admin)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, ModelOut)
    @require_auth()
    def post(self, model_id):
        """Bring an archived model back (its Model Admin)"""
        return _write(lambda conn: mo.set_lifecycle(conn, model_id, False, g.user.username), "model.reactivated", model_id)


@blp.route("/models/<uuid:model_id>")
class DeleteModel(MethodView):
    """/api/v1/models/{model_id}: DELETE delete a model (Super Admins, D121) Type its name in `confirm`."""
    @blp.doc(security=SECURITY)
    @blp.arguments(DeleteQuery, location="query")
    @blp.response(200, Free)
    @require_auth("models.delete")
    def delete(self, query, model_id):
        """Delete a model (Super Admins, D121)

        Type its name in `confirm`. A package of it is written to the exports folder first as its backup.
        Refused while other models are derived from it or built on it: archive it instead.
        """
        return _write(lambda conn: mo.delete_model(conn, model_id, query["confirm"], g.user.username, EXPORT_DIR),
                      "model.deleted", model_id)


# ---------------------------------------------------------------- publishing a draft model (D131, D134)
@blp.route("/models/<uuid:model_id>/publishing")
class Publishing(MethodView):
    """/api/v1/models/{model_id}/publishing: GET a model's publishing state, its steps so far (requested, sent back,
    approved) and what you may do next."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, model_id):
        """A model's publishing state, its steps so far (requested, sent back, approved) and what you may do next"""
        with get_engine().connect() as conn:
            try:
                return mo.publishing(conn, model_id, g.user)
            except repo.NotFound as exc:
                abort(404, message=str(exc))


# ---------------------------------------------------------------- reports (phase 5, D71, D137)
@blp.route("/models/<uuid:model_id>/reports")
class ModelReports(MethodView):
    """/api/v1/models/{model_id}/reports: GET the model's standard reports (dashboard links) and report catalogue:
    every entity type and attribute with the report view and column it is in (rpt.t_<type>), and which…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, model_id):
        """The model's standard reports (dashboard links) and report catalogue: every entity type and
        attribute with the report view and column it is in (rpt.t_<type>), and which types count as
        applications, capabilities, ... for the standard reports"""
        with get_engine().connect() as conn:
            try:
                return reports.model_reports(conn, model_id)
            except repo.NotFound as exc:
                abort(404, message=str(exc))


def _publish_step(action: str, fn):
    def view(data, model_id):
        return _write(lambda conn: fn(conn, model_id, g.user.username, g.user, data.get("note", "")), action, model_id, data)
    return view


@blp.route("/models/<uuid:model_id>/request-publish")
class RequestPublish(MethodView):
    """/api/v1/models/{model_id}/request-publish: POST ask for a draft model to be published (its Model Admin); an
    approver then approves or sends it back."""
    @blp.doc(security=SECURITY)
    @blp.arguments(NoteIn)
    @blp.response(200, ModelOut)
    @require_auth()
    def post(self, data, model_id):
        """Ask for a draft model to be published (its Model Admin); an approver then approves or sends it back"""
        return _publish_step("model.publish_requested", mo.request_publish)(data, model_id)


@blp.route("/models/<uuid:model_id>/publish")
class Publish(MethodView):
    """/api/v1/models/{model_id}/publish: POST approve a requested draft and publish it (D134): Library Admins for
    roots and library models (locked into the library); for a project model its Model Admins or those of…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(NoteIn)
    @blp.response(200, ModelOut)
    @require_auth()
    def post(self, data, model_id):
        """Approve a requested draft and publish it (D134): Library Admins for roots and library models (locked
        into the library); for a project model its Model Admins or those of the model it comes from"""
        return _publish_step("model.published", mo.publish)(data, model_id)


@blp.route("/models/<uuid:model_id>/send-back-publish")
class SendBackPublish(MethodView):
    """/api/v1/models/{model_id}/send-back-publish: POST send a requested draft back to its makers with a note
    (approvers)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(NoteIn)
    @blp.response(200, ModelOut)
    @require_auth()
    def post(self, data, model_id):
        """Send a requested draft back to its makers with a note (approvers)"""
        return _publish_step("model.publish_sent_back", mo.send_back_publish)(data, model_id)


@blp.route("/models/<uuid:model_id>/withdraw-publish-request")
class WithdrawPublishRequest(MethodView):
    """/api/v1/models/{model_id}/withdraw-publish-request: POST take back a request to publish (the model's Model
    Admin)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(NoteIn)
    @blp.response(200, ModelOut)
    @require_auth()
    def post(self, data, model_id):
        """Take back a request to publish (the model's Model Admin)"""
        return _publish_step("model.publish_request_withdrawn", mo.withdraw_publish_request)(data, model_id)


@blp.route("/models/<uuid:model_id>/withdraw")
class Withdraw(MethodView):
    """/api/v1/models/{model_id}/withdraw: POST withdraw a library model: gone from the library, kept for the models
    built on it (Library Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, ModelOut)
    @require_auth("library.curate")
    def post(self, model_id):
        """Withdraw a library model: gone from the library, kept for the models built on it (Library Admins)"""
        return _write(lambda conn: mo.withdraw(conn, model_id, g.user.username), "library.withdrawn", model_id)


@blp.route("/models/<uuid:model_id>/restore")
class Restore(MethodView):
    """/api/v1/models/{model_id}/restore: POST put a withdrawn library model back in the library (Library Admins)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, ModelOut)
    @require_auth("library.curate")
    def post(self, model_id):
        """Put a withdrawn library model back in the library (Library Admins)"""
        return _write(lambda conn: mo.withdraw(conn, model_id, g.user.username, restore=True), "library.restored", model_id)


@blp.route("/models/<uuid:model_id>/promote")
class Promote(MethodView):
    """/api/v1/models/{model_id}/promote: POST promote a model into the library (Library Admins, D118) A copy of it
    (metamodel and content) becomes a published library model; a root makes a root."""
    @blp.doc(security=SECURITY)
    @blp.arguments(PromoteIn)
    @blp.response(201, Free)
    @require_auth("library.curate")
    def post(self, data, model_id):
        """Promote a model into the library (Library Admins, D118)

        A copy of it (metamodel and content) becomes a published library model; a root makes a root.
        The model itself carries on as it is.
        """
        if not waiting():   # D273: the promotion and its copy in the background
            return start("library.promoted", model_id, f"Promote into the library as '{data.get('name') or 'a library model'}'",
                         data, "#/library")
        out = _write(lambda conn: mo.promote(conn, model_id, data, g.user.username), "library.promoted", model_id, data)
        return _start_copy(out, False)


@blp.route("/models/<uuid:model_id>/package")
class Package(MethodView):
    """/api/v1/models/{model_id}/package: GET download a model as a package (D116): a zip (manifest.json,
    metamodel.json, one CSV per entity type, relationships.csv) or one Excel workbook."""
    @blp.doc(security=SECURITY, responses={"200": {"description": "The package file"}})
    @blp.arguments(PackageQuery, location="query")
    @require_auth()
    def get(self, query, model_id):
        """Download a model as a package (D116): a zip (manifest.json, metamodel.json, one CSV per entity type,
        relationships.csv) or one Excel workbook. Change it and upload it again, here or elsewhere."""
        fmt = query["format"] if query["format"] in ("xlsx", "xml") else "zip"
        xf = query["xml_format"] if fmt == "xml" else None
        if request.args.get("background") == "true":   # D273: made in the background, downloaded from the task
            return start("model.downloaded", model_id, f"Download the model package ({xf or fmt}, {query['content']})",
                         {"format": fmt, "content": query["content"], "xml_format": xf}, f"#/metamodel/{model_id}")
        try:
            with get_engine().connect() as conn:
                data, filename, ctype = mo.export_package(conn, model_id, fmt, g.user.username, query["content"], xf or "eax")
        except repo.NotFound as exc:
            abort(404, message=str(exc))
        except EditError as exc:
            abort(exc.status, message=str(exc))
        with get_engine().begin() as conn:
            audit.record(conn, actor=g.user.username, action="model.downloaded", object_type="model", object_id=str(model_id),
                         details={"format": fmt, "content": query["content"], "xml_format": xf},
                         request_id=getattr(g, "request_id", None))
        return Response(data, mimetype=ctype, headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@blp.route("/models/<uuid:model_id>/metamodel-spec")
class Spec(MethodView):
    """/api/v1/models/{model_id}/metamodel-spec: GET a model's metamodel as one JSON document (eax-metamodel/1), as
    packages and drafts use it."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, model_id):
        """A model's metamodel as one JSON document (eax-metamodel/1), as packages and drafts use it"""
        with get_engine().connect() as conn:
            try:
                return mo.metamodel_spec(conn, model_id)
            except repo.NotFound as exc:
                abort(404, message=str(exc))


def _uploaded() -> dict:
    f = request.files.get("file")
    if f is None:
        abort(400, message="Send the package as the form field 'file'.")
    try:
        with get_engine().connect() as conn:          # the custom XML formats are rows (D1255)
            return mo.read_package(f.read(), f.filename or "", conn)
    except EditError as exc:
        abort(exc.status, message=str(exc))
    except Exception as exc:  # a damaged file
        abort(400, message=f"The file could not be read as a package: {exc}")


@blp.route("/packages/analyse")
class Analyse(MethodView):
    """/api/v1/packages/analyse: POST look at a package before uploading it (D108): what it holds, its checks, and
    where it can go: under its root metamodel (found by name and version, and matching it…"""
    @blp.doc(security=SECURITY, requestBody={"content": {"multipart/form-data": {"schema": {
        "type": "object", "properties": {"file": {"type": "string", "format": "binary"}}}}}})
    @blp.response(200, Free)
    @require_auth()
    def post(self):
        """Look at a package before uploading it (D108): what it holds, its checks, and where it can go:
        under its root metamodel (found by name and version, and matching it completely) or under Root
        as a root of its own. In the background (D273): the answer is a task; ?wait=true checks it in the request"""
        if not waiting():
            f = upload()
            return start("package.analyse", None, f"Check the package {f[0]}", {}, "#/metamodel", [f])
        pkg = _uploaded()
        with get_engine().connect() as conn:
            return mo.analyse_package(conn, pkg)


@blp.route("/packages/import")
class Import(MethodView):
    """/api/v1/packages/import: POST upload a package (D108): placement root (under the root metamodel `root`, which
    it must match completely) or own_root (its metamodel becomes a root of its own under Root)."""
    @blp.doc(security=SECURITY, requestBody={"content": {"multipart/form-data": {"schema": {
        "type": "object", "properties": {"file": {"type": "string", "format": "binary"},
                                         "placement": {"type": "string", "enum": ["root", "own_root"]},
                                         "root": {"type": "string", "description": "placement root: the root metamodel (id)"},
                                         "content": {"type": "string", "enum": ["metamodel", "content", "history"],
                                                     "description": "what to load (default: everything the package has)"},
                                         "name": {"type": "string"}, "as_kind": {"type": "string", "enum": ["library", "project"]}}}}}})
    @blp.response(201, Free)
    @require_auth()
    def post(self):
        """Upload a package (D108): placement root (under the root metamodel `root`, which it must match completely) or own_root (its metamodel
        becomes a root of its own under Root). as_kind library (Library Admins) or project (Model Creators)."""
        pkg = _uploaded()
        placement = request.form.get("placement") or "root"
        as_kind = request.form.get("as_kind") or None
        kind = pkg["manifest"].get("model", {}).get("kind")
        wants_library = as_kind == "library" or (as_kind is None and kind == "reference")
        if wants_library and not _user_can("library.curate"):
            abort(403, message="Uploading into the library needs the Library Admin role (D118); upload it as a project model.")
        if not wants_library and not (_user_can("models.create") or _user_can("library.curate")):
            abort(403, message="Uploading a model needs the Model Creator role.")
        if not waiting():   # D273: loaded in the background
            f = upload()
            return start("package.uploaded", None, f"Upload the package {f[0]}",
                         {"placement": placement, "as_kind": as_kind, "name": request.form.get("name") or None,
                          "root": request.form.get("root") or None, "content": request.form.get("content") or None},
                         "#/metamodel", [f])
        out = _write(lambda conn: mo.import_package(conn, pkg, placement, g.user.username, request.form.get("name") or None,
                                                    as_kind, request.form.get("root") or None, request.form.get("content") or None),
                     "package.uploaded", None,
                     {"package": pkg["manifest"].get("model", {}).get("name"), "placement": placement})
        return {"model": repo_model_out(out["model"]), "root": repo_model_out(out.get("root")), "counts": out["counts"]}


def repo_model_out(m):
    """A model as the API answers it: its fields without the internal ones (those starting with an underscore)."""
    return None if m is None else {k: v for k, v in m.items() if not k.startswith("_")}


@blp.route("/models/<uuid:model_id>/framework-preview")
class MovePreview(MethodView):
    """/api/v1/models/{model_id}/framework-preview: GET what moving the model to another root metamodel (a new
    framework version) would do: each entity type and the type it maps to, and what would be left out."""
    @blp.doc(security=SECURITY)
    @blp.arguments(MovePreviewQuery, location="query")
    @blp.response(200, Free)
    @require_auth()
    def get(self, query, model_id):
        """What moving the model to another root metamodel (a new framework version) would do: each entity type
        and the type it maps to, and what would be left out"""
        try:
            tmap = json.loads(query["map"]) if query.get("map") else None
        except ValueError:                 # R5.40: not JSON is the caller's mistake, never a server error
            abort(400, message="Check what was sent: map must be JSON: each entity type and the type it maps to")
        if tmap is not None and not isinstance(tmap, dict):
            abort(400, message="Check what was sent: map must be JSON: each entity type and the type it maps to")
        with get_engine().connect() as conn:
            try:
                return mo.framework_preview(conn, model_id, query["target"], tmap)
            except EditError as exc:
                abort(exc.status, message=str(exc))
            except repo.NotFound as exc:
                abort(404, message=str(exc))


@blp.route("/models/<uuid:model_id>/framework-move")
class Move(MethodView):
    """/api/v1/models/{model_id}/framework-move: POST move the model to another root metamodel (D121): copy (a new
    model, the content mapped across) or in_place (the model takes the new metamodel as one version; its Model…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(MoveIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, model_id):
        """Move the model to another root metamodel (D121): copy (a new model, the content mapped across) or
        in_place (the model takes the new metamodel as one version; its Model Admin). In the background (D273)"""
        if not waiting():
            return start("model.framework_moved", model_id, f"Move the model to another framework ({data['mode']})", data,
                         f"#/metamodel/{model_id}")
        out = _write(lambda conn: mo.framework_move(conn, model_id, data["target"], data["mode"], g.user.username, data.get("map"),
                                                    data.get("name"), data.get("with_data", True)), "model.framework_moved", model_id, data)
        out["model"] = repo_model_out(out["model"])
        return out


# ---------------------------------------------------------------- metamodel drafts (D115, D120)

@blp.route("/metamodel-drafts")
class Drafts(MethodView):
    """/api/v1/metamodel-drafts: GET your metamodel drafts, and drafts of changes to models you are Model Admin of;
    POST start a metamodel draft: a new root (empty, or from a copy of `base`) or changes to `target`; give `spec` to
    upload a whole metamodel document at once."""
    @blp.doc(security=SECURITY)
    @blp.arguments(DraftQuery, location="query")
    @blp.response(200, Free(many=True))
    @require_auth()
    def get(self, query):
        """Your metamodel drafts, and drafts of changes to models you are Model Admin of"""
        with get_engine().connect() as conn:
            return mo.draft_list(conn, g.user, query["status"])

    @blp.doc(security=SECURITY)
    @blp.arguments(DraftIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data):
        """Start a metamodel draft: a new root (empty, or from a copy of `base`) or changes to `target`; give
        `spec` to upload a whole metamodel document at once"""
        via = "upload" if data.get("spec") else "screen"
        return _write(lambda conn: mo.draft_create(conn, g.user, data, via), "draft.created", None,
                      {"name": data.get("name"), "kind": data.get("kind")})


@blp.route("/metamodel-drafts/<uuid:draft_id>")
class Draft(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}: GET a draft: its metamodel, its checks, and what it changes against the
    model it starts from."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, draft_id):
        """A draft: its metamodel, its checks, and what it changes against the model it starts from"""
        with get_engine().connect() as conn:
            try:
                return mo.draft_get(conn, g.user, draft_id)
            except EditError as exc:
                abort(exc.status, message=str(exc))


@blp.route("/metamodel-drafts/<uuid:draft_id>/edit")
class DraftEdit(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}/edit: POST change a draft: set or remove one item, or replace the whole
    document; it is checked again."""
    @blp.doc(security=SECURITY)
    @blp.arguments(DraftEditIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, draft_id):
        """Change a draft: set or remove one item, or replace the whole document; it is checked again"""
        return _write(lambda conn: mo.draft_edit(conn, g.user, draft_id, data["action"], data.get("section"), data.get("item"),
                                                 data.get("code"), data.get("spec")), "draft.changed", draft_id,
                      {"action": data["action"], "section": data.get("section")})


@blp.route("/metamodel-drafts/<uuid:draft_id>/apply")
class DraftApply(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}/apply: POST apply a reviewed draft (D115): a new root metamodel (and
    optionally a model from it), or one new metamodel version of the model it changes."""
    @blp.doc(security=SECURITY)
    @blp.arguments(DraftApplyIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, draft_id):
        """Apply a reviewed draft (D115): a new root metamodel (and optionally a model from it), or one new
        metamodel version of the model it changes. In the background (D273)"""
        if not waiting():
            # refused here, not only inside the background task, when this person may not apply it (D1243)
            with get_engine().connect() as conn:
                try:
                    mo.draft_may_apply(conn, g.user, draft_id)
                except EditError as exc:
                    abort(exc.status, message=str(exc))
            return start("draft.applied", None, "Apply a metamodel draft", {"draft": str(draft_id), "data": data},
                         "#/metamodel/drafts")
        out = _write(lambda conn: mo.draft_apply(conn, g.user, draft_id, g.user.username, data), "draft.applied", draft_id, data)
        out["model"] = repo_model_out(out["model"])
        if out.get("created"):
            out["created"] = repo_model_out(out["created"])
        return out


@blp.route("/metamodel-drafts/<uuid:draft_id>/reject")
class DraftReject(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}/reject: POST reject a draft (from waiting for review or sent back); it is
    kept, and can be reopened as a new round."""
    @blp.doc(security=SECURITY)
    @blp.arguments(RejectIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, draft_id):
        """Reject a draft (from waiting for review or sent back); it is kept, and can be reopened as a new round"""
        return _write(lambda conn: mo.draft_reject(conn, g.user, draft_id, g.user.username, data["reason"]), "draft.rejected",
                      draft_id, data)


# Review rounds (D130): send back for changes, resubmit, reopen, and comments on the draft or its items
def _round(action: str, fn):
    def view(data, draft_id):
        return _write(lambda conn: fn(conn, g.user, draft_id, g.user.username, data.get("note", "")), action, draft_id, data)
    return view


@blp.route("/metamodel-drafts/<uuid:draft_id>/send-back")
class DraftSendBack(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}/send-back: POST send a draft back to its maker for changes (reviewers): it
    becomes editable, with your note and comments."""
    @blp.doc(security=SECURITY)
    @blp.arguments(NoteIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, draft_id):
        """Send a draft back to its maker for changes (reviewers): it becomes editable, with your note and comments"""
        return _round("draft.sent_back", mo.draft_send_back)(data, draft_id)


@blp.route("/metamodel-drafts/<uuid:draft_id>/resubmit")
class DraftResubmit(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}/resubmit: POST send a fixed draft back for review: a new round."""
    @blp.doc(security=SECURITY)
    @blp.arguments(NoteIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, draft_id):
        """Send a fixed draft back for review: a new round"""
        return _round("draft.resubmitted", mo.draft_resubmit)(data, draft_id)


@blp.route("/metamodel-drafts/<uuid:draft_id>/reopen")
class DraftReopen(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}/reopen: POST open a rejected draft again for changes, as a new round."""
    @blp.doc(security=SECURITY)
    @blp.arguments(NoteIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, draft_id):
        """Open a rejected draft again for changes, as a new round"""
        return _round("draft.reopened", mo.draft_reopen)(data, draft_id)


@blp.route("/metamodel-drafts/<uuid:draft_id>/comments")
class DraftComments(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}/comments: POST comment on a draft, or on one of its items (section and
    code)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(CommentIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, draft_id):
        """Comment on a draft, or on one of its items (section and code)"""
        return _write(lambda conn: mo.draft_comment(conn, g.user, draft_id, data["body"], data.get("section"), data.get("code")),
                      "draft.commented", draft_id, {"section": data.get("section"), "code": data.get("code")})


@blp.route("/metamodel-drafts/<uuid:draft_id>/comments/<uuid:comment_id>/resolve")
class DraftCommentResolve(MethodView):
    """/api/v1/metamodel-drafts/{draft_id}/comments/{comment_id}/resolve: POST mark a comment fixed (resolved true)
    or open again (false)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(ResolveIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, draft_id, comment_id):
        """Mark a comment fixed (resolved true) or open again (false)"""
        return _write(lambda conn: mo.draft_resolve_comment(conn, g.user, draft_id, comment_id, data["resolved"]),
                      "draft.comment_resolved", draft_id, {"comment": str(comment_id), "resolved": data["resolved"]})



# ---------------------------------------------------------------- XML formats (Release 19.8, D1255)
@blp.route("/exchange-formats")
class ExchangeFormats(MethodView):
    """/api/v1/exchange-formats: GET the XML formats a model can be downloaded in and uploaded from; POST add a custom
    one (a Model Admin of any model, or a Super Admin): its XSD and two XSLTs."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self):
        """The XML formats: EA Explorer's own (eax), the ArchiMate 4 exchange draft and the custom ones. Download a model in one
        with GET /models/{id}/package?format=xml&xml_format=<code>; upload or merge a file of one as any package."""
        from .. import xml_exchange as xe
        with get_engine().connect() as conn:
            return {"formats": xe.listed(conn), "may_manage": xe.may_manage(conn, g.user) is None}

    @blp.doc(security=SECURITY, requestBody={"content": {"multipart/form-data": {"schema": {
        "type": "object", "required": ["code", "name", "xsd", "to_eax", "from_eax"],
        "properties": {"code": {"type": "string"}, "name": {"type": "string"}, "description": {"type": "string"},
                       "xsd": {"type": "string", "format": "binary"}, "to_eax": {"type": "string", "format": "binary"},
                       "from_eax": {"type": "string", "format": "binary"}}}}}})
    @blp.response(201, Free)
    @require_auth()
    def post(self):
        """Add a custom XML format: code, name, description, and three files: xsd (the format's schema, with a targetNamespace),
        to_eax (XSLT: a file of the format into EA Explorer's XML, eax-model/1) and from_eax (XSLT: eax-model/1 into the format).
        The XSLTs run with no access to files or the network."""
        from .. import xml_exchange as xe
        part = lambda k: (request.files[k].read(xe.MAX_FORMAT_BYTES + 1) if k in request.files else b"")  # noqa: E731
        return _write(lambda conn: xe.add(conn, g.user, request.form.get("code", ""), request.form.get("name", ""),
                                          request.form.get("description", ""), part("xsd"), part("to_eax"), part("from_eax")),
                      "exchange_format.added", None, {"code": request.form.get("code")})


@blp.route("/exchange-formats/<string:code>")
class ExchangeFormat(MethodView):
    """/api/v1/exchange-formats/{code}: GET a format's files (its XSD and XSLTs); DELETE remove a custom one."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, code):
        """A format's files: its XSD and (not EA Explorer's own) its two XSLTs, to read or to start another from"""
        from .. import xml_exchange as xe
        try:
            with get_engine().connect() as conn:
                return {"code": code, **xe.files_of(conn, code)}
        except EditError as exc:
            abort(exc.status, message=str(exc))

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, code):
        """Remove a custom format (a Model Admin of any model, or a Super Admin). The built-in ones stay"""
        from .. import xml_exchange as xe
        return _write(lambda conn: xe.remove(conn, g.user, code), "exchange_format.removed", None, {"code": code})
