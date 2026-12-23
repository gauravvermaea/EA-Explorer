"""Architecture trade-offs in a project (D1263): the REST endpoints.

GET    /projects/<p>/tradeoffs                    the project's trade-offs, each with its status
POST   /projects/<p>/tradeoffs                    a new trade-off {question, traded_off?, phase?, answers?, criteria?, options?}
GET    /projects/<p>/tradeoffs/linkable           what an option or criterion may point to: the project's own vision,
                                                  principles, requirements, the sponsor's asks and key questions
GET    /projects/<p>/tradeoffs/<t>                one in full: criteria, options, the figures, the sign-off, its history
PUT    /projects/<p>/tradeoffs/<t>                change any part {question, traded_off, phase, answers, criteria, options,
                                                  why, consequences, notes}
DELETE /projects/<p>/tradeoffs/<t>                remove it (not once signed off)
POST   /projects/<p>/tradeoffs/<t>/signoff        {action: send | approve | reject | record, note, comment, reason}; record
                                                  takes an optional evidence file as multipart "file"
GET    /projects/<p>/tradeoffs/<t>/export         the comparison as Excel

Every rule is in eax/tradeoffs.py.
"""

from __future__ import annotations

from urllib.parse import quote

from flask import Response, g, request
from flask.views import MethodView
from flask_smorest import Blueprint, abort

from .. import audit
from .. import projects as pj
from .. import repository as repo
from .. import tradeoffs as to
from ..auth import require_auth
from ..metamodel_edit import EditError
from .models import Free, FreeIn

blp = Blueprint("tradeoffs", __name__, url_prefix="/api/v1", description="Architecture trade-offs in a project (D1263)")
SECURITY = [{"bearerAuth": []}]
MAX_UPLOAD = 200 * 1024 * 1024


def _read(fn):
    try:
        with pj.connections(False) as conn:
            return fn(conn)
    except (repo.NotFound, EditError) as exc:
        abort(getattr(exc, "status", 404) if isinstance(exc, EditError) else 404, message=str(exc))


def _write(fn, action: str, obj: str = ""):
    try:
        with pj.connections(True) as conn:
            out = fn(conn)
            audit.record(pj.core(conn), actor=g.user.username, action=action, object_type="project", object_id=obj,
                         details={k: v for k, v in (out or {}).items() if k in ("message", "ref")},
                         request_id=getattr(g, "request_id", None))
            return out
    except (repo.NotFound, EditError) as exc:
        abort(getattr(exc, "status", 400) if isinstance(exc, EditError) else 404, message=str(exc))


@blp.route("/projects/<string:project>/tradeoffs")
class Tradeoffs(MethodView):
    """/api/v1/projects/{project}/tradeoffs: GET the project's trade-offs; POST a new one (contributors)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's architecture trade-offs, each with its status"""
        return _read(lambda c: to.listing(c, project, g.user))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(201, Free)
    @require_auth()
    def post(self, data, project):
        """A new trade-off (contributors): {question, traded_off?, phase?, answers?, criteria?, options?}"""
        return _write(lambda c: to.create(c, project, g.user, data or {}), "project.tradeoff", project)


@blp.route("/projects/<string:project>/tradeoffs/linkable")
class Linkable(MethodView):
    """/api/v1/projects/{project}/tradeoffs/linkable: GET what an option or a criterion may point to."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's own vision, principles, requirements, the sponsor's asks and key questions"""
        return _read(lambda c: to.linkable(c, project, g.user))


@blp.route("/projects/<string:project>/tradeoffs/<string:tid>")
class Tradeoff(MethodView):
    """/api/v1/projects/{project}/tradeoffs/{tid}: GET one in full; PUT a change; DELETE it."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project, tid):
        """One trade-off in full: criteria, options, the figures, the sign-off and its history"""
        return _read(lambda c: to.read(c, project, g.user, tid))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project, tid):
        """Change any part (contributors): {question, traded_off, phase, answers, criteria, options, why, consequences, notes}"""
        return _write(lambda c: to.change(c, project, g.user, tid, data or {}), "project.tradeoff", tid)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def delete(self, project, tid):
        """Remove a trade-off (contributors); not one signed off"""
        return _write(lambda c: to.delete(c, project, g.user, tid), "project.tradeoff.removed", tid)


@blp.route("/projects/<string:project>/tradeoffs/<string:tid>/signoff")
class Signoff(MethodView):
    """/api/v1/projects/{project}/tradeoffs/{tid}/signoff: POST {action: send | approve | reject | record, ...}."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def post(self, project, tid):
        """send {note} (contributors); approve or reject {comment} (a sign-off person; a rejection needs one); record {reason}
        with an optional evidence file as multipart "file" (contributors: a decision taken outside)"""
        if request.files.get("file") or request.form:
            data = dict(request.form)
            f = request.files.get("file")
            name, content = (f.filename or "evidence", f.read(MAX_UPLOAD + 1)) if f else ("", b"")
            if len(content) > MAX_UPLOAD:
                abort(413, message="The file is larger than 200 MB.")
        else:
            data, name, content = request.get_json(silent=True) or {}, "", b""
        if not isinstance(data, dict):
            abort(400, message="Send {action, ...}.")
        return _write(lambda c: to.signoff(c, project, g.user, tid, data, name, content),
                      f"project.tradeoff.{str(data.get('action') or 'signoff')[:20]}", tid)


@blp.route("/projects/<string:project>/tradeoffs/<string:tid>/export")
class Export(MethodView):
    """/api/v1/projects/{project}/tradeoffs/{tid}/export: GET the comparison as Excel."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, project, tid):
        """The comparison as an Excel workbook: criteria side by side, what each option satisfies, what the selection meets"""
        name, data = _read(lambda c: to.workbook(c, project, g.user, tid))
        return Response(data, mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})
