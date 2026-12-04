"""A Lite project on GitHub (Release 16, R27.14; D1085): one repository per project, the project taken apart into small
JSON files (eax/project_git.py).

  GET  /api/v1/projects/<p>/git          the project's repository (address and branch) and its last push and pull
  PUT  /api/v1/projects/<p>/git          {repo, branch}: the project's repository (kept; no user name or token)
  POST /api/v1/projects/<p>/git/push     {username, token, message}: the project as it is now, committed and pushed
  POST /api/v1/projects/<p>/git/pull     {username, token}: the project put back as the repository has it (a task)
  POST /api/v1/projects/git/pull         {repo, branch, username, token}: a project from its repository, on this
                                         installation as it is there (a task); its repository kept with it

The user name and token come with each push and pull, are used for that call and never kept, logged or put in a
task. EA Explorer Lite only: every other installation answers 404. Whoever looks after the project's backups
(project_backup.need_manage; on Lite its one person, a Super Admin) may use them.
"""

from __future__ import annotations

import uuid

from flask import g
from flask.views import MethodView
from flask_smorest import Blueprint, abort

from .. import audit, auth
from .. import project_git as pg
from .. import projects as pj
from ..auth import require_auth
from ..metamodel_edit import EditError
from .models import Free, FreeIn
from .projects import _admin_project, _run

blp = Blueprint("lite_git", __name__, url_prefix="/api/v1", description="EA Explorer Lite: projects on GitHub")
SECURITY = [{"bearerAuth": []}]


NOT_LITE = ("Projects on GitHub are part of EA Explorer Lite only: on this installation, back a project up from its "
            "Back up and restore panel instead.")


def _lite() -> None:
    """Refuses (404) on every installation but EA Explorer Lite."""
    if not auth.is_lite():
        abort(404, message=NOT_LITE)


@blp.before_request
def _only_on_lite() -> None:
    """Before the sign-in is checked: elsewhere these addresses do not exist (404), signed in or not (D1096)."""
    _lite()


def _creds(data: dict) -> tuple[str, str]:
    return str(data.get("username") or "").strip(), str(data.get("token") or "")


def _where(c, p: dict) -> dict:
    d = pg.details(pj.core(c), str(p["guid"]))
    if not d.get("repo"):
        raise EditError(f"{p['name']} has no GitHub repository yet: put its address in first.", 409)
    return d


def _restore_from(data_bytes: bytes, manifest: dict, label: str, repo: dict) -> dict:
    """The rebuilt backup file restored in a task (as the upload restore does), over the project when it is here."""
    from .. import project_backup as pb
    from .tasks import start
    up = pb.folder() / "_uploads"
    up.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}{pb.SUFFIX}"
    (up / name).write_bytes(data_bytes)
    guid = str((manifest.get("project") or {}).get("id") or "")
    if guid:
        _run(lambda c: pg.save(pj.core(c), guid, {**repo, "last_pull": {"at": manifest.get("pushed"), "by": g.user.username}}),
             write=True)
    return start("project.restore", None, label, {"upload": name, "name": "", "over": True}, f"#/projects/{guid}" if guid else "#/work")


@blp.route("/projects/<string:project>/git")
class ProjectGit(MethodView):
    """/api/v1/projects/{project}/git: GET the project's GitHub repository and its last push and pull; PUT set it
    {repo, branch} (EA Explorer Lite)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, project):
        """The project's GitHub repository and its last push and pull (EA Explorer Lite)"""
        _lite()
        return _run(lambda c: pg.details(pj.core(c), str(_admin_project(c, project)["guid"])))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def put(self, data, project):
        """Set the project's GitHub repository {repo, branch}: no user name or token is kept (EA Explorer Lite)"""
        _lite()

        def go(c):
            p = _admin_project(c, project)
            return pg.save(pj.core(c), str(p["guid"]), pg.checked_details(data or {}))
        return _run(go, write=True, action="project.git.set", obj=project)


@blp.route("/projects/<string:project>/git/push")
class ProjectGitPush(MethodView):
    """/api/v1/projects/{project}/git/push: POST the project as it is now, committed and pushed (EA Explorer Lite)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth()
    def post(self, data, project):
        """The project as it is now, with its models and documents, committed and pushed {username, token, message}: the
        token is used for this push only (EA Explorer Lite)"""
        from .. import project_backup as pb
        _lite()
        data = data or {}
        user, token = _creds(data)

        def build(c):
            p = _admin_project(c, project)
            where = _where(c, p)
            body, info = pb.project_file(pj.core(c), c, g.user, p, "pushed to GitHub")
            return p, where, body, info
        p, where, body, info = _run(build)
        try:
            out = pg.push(body, info, where["repo"], where.get("branch") or "main", user, token, g.user.username,
                          str(data.get("message") or ""))
        except EditError as exc:
            abort(exc.status, message=str(exc))
        if out.get("pushed"):
            _run(lambda c: pg.save(pj.core(c), str(p["guid"]), {"last_push": {"at": pb._stamp(), "by": g.user.username,
                                                                               "commit": out.get("commit"), "files": out.get("files")}}),
                 write=True)
        _run(lambda c: audit.record(pj.core(c), actor=g.user.username, action="project.git.push", object_type="project",
                                    object_id=str(p["guid"]), source="api", details={"repository": where["repo"],
                                                                                     "pushed": bool(out.get("pushed"))}), write=True)
        return out


@blp.route("/projects/<string:project>/git/pull")
class ProjectGitPull(MethodView):
    """/api/v1/projects/{project}/git/pull: POST the project put back as its repository has it (EA Explorer Lite)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(202, Free)
    @require_auth()
    def post(self, data, project):
        """The project put back as its repository has it {username, token}: a background task (EA Explorer Lite)"""
        _lite()
        user, token = _creds(data or {})
        p, where = _run(lambda c: (lambda p: (p, _where(c, p)))(_admin_project(c, project)))
        try:
            body, manifest = pg.pull(where["repo"], where.get("branch") or "main", user, token)
        except EditError as exc:
            abort(exc.status, message=str(exc))
        if str((manifest.get("project") or {}).get("id")) != str(p["guid"]):
            abort(409, message=f"That repository holds another project ({(manifest.get('project') or {}).get('name')}): "
                               "use Projects › Get a project from GitHub for it.")
        return _restore_from(body, manifest, f"Put '{p['name']}' back as GitHub has it", where)


@blp.route("/projects/git/pull")
class GitPullNew(MethodView):
    """/api/v1/projects/git/pull: POST a project from its GitHub repository (EA Explorer Lite)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(202, Free)
    @require_auth()
    def post(self, data):
        """A project from its GitHub repository {repo, branch, username, token}: a background task; the repository is
        kept with the project for its next push (EA Explorer Lite)"""
        from .. import permissions as perms
        _lite()
        data = data or {}
        if perms.SUPER_ADMIN not in g.user.roles:
            abort(403, message="Getting a project from GitHub needs the Super Admin role.")
        try:
            where = pg.checked_details(data)
            body, manifest = pg.pull(where["repo"], where["branch"], *_creds(data))
        except EditError as exc:
            abort(exc.status, message=str(exc))
        name = (manifest.get("project") or {}).get("name") or "the project"
        return _restore_from(body, manifest, f"Get '{name}' from GitHub", where)
