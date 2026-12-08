"""The industry packs' files (phase 39; owner 10 Nov 2026, D546 to D549): the library's Pack tab.

GET  /industry-packs                          every industry: how many files its pack has in Documents
GET  /industry-packs/<industry>               one pack's tiles (book, workbook, metamodel Excel, templates, PowerPoints...)
GET  /models/<model>/industry-pack            the pack of a library reference model (its tiles), or none
GET  /industry-packs/files/<file>/download    one file (anyone signed in: the library is everyone's)
POST /industry-packs/load                     {folder: "shipped" | "extra", dry_run}: load a folder of packs into Documents
                                              (Library Admins and Super Admins; also `eax packs load` and at start-up)

Industry packs from GitHub (D1118; Library Admins and Super Admins; eax/pack_sources.py):
GET    /industry-packs/sources                EA Explorer's own repository and the ones added, each on or off
POST   /industry-packs/sources                {url, branch, folder, name}: another GitHub repository of packs
PUT    /industry-packs/sources/<source>       {enabled, name}
DELETE /industry-packs/sources/<source>       one added (EA Explorer's own is only switched off)
POST   /industry-packs/check                  reads every source switched on: each pack new, an update or installed
POST   /industry-packs/install                {source, pack}: installs or updates one pack
DELETE /industry-packs/installed/<pack>       takes a pack installed from GitHub out of the library
"""

from __future__ import annotations

from urllib.parse import quote

from flask import Response, g
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import DBAPIError

from .. import industry_packs as ip
from .. import pack_sources as ps
from ..auth import require_auth
from ..db import get_engine
from ..metamodel_edit import EditError, _db_message
from .models import Free, FreeIn

blp = Blueprint("industry_packs", __name__, url_prefix="/api/v1", description="The industry packs' files (phase 39)")
SECURITY = [{"bearerAuth": []}]


def _run(fn, write: bool = False):
    from .. import mayan
    try:
        with (get_engine().begin() if write else get_engine().connect()) as conn:
            return fn(conn)
    except EditError as exc:
        abort(getattr(exc, "status", 400), message=str(exc))
    except mayan.MayanError as exc:
        abort(exc.status, message=str(exc))
    except DBAPIError as exc:          # said in words, as the models' calls do (owner's run, 8 Dec 2026: a 500 with no why)
        abort(403 if "Not allowed" in str(exc.orig) else 409, message=_db_message(exc))


@blp.route("/industry-packs")
class Packs(MethodView):
    """/api/v1/industry-packs: GET every industry and how many files its pack has."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free(many=True))
    @require_auth()
    def get(self):
        """Every industry and how many files its pack has"""
        return _run(ip.listing)


@blp.route("/industry-packs/<string:industry>")
class Pack(MethodView):
    """/api/v1/industry-packs/{industry}: GET one industry pack's tiles."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, industry):
        """One industry pack's tiles"""
        return _run(lambda c: ip.pack(c, industry))


@blp.route("/models/<string:model>/industry-pack")
class ModelPack(MethodView):
    """/api/v1/models/{model}/industry-pack: GET the pack of a library reference model, or none."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth()
    def get(self, model):
        """The pack of a library reference model, or none"""
        return _run(lambda c: ip.for_model(c, model))


@blp.route("/industry-packs/files/<string:file_id>/download")
class PackFile(MethodView):
    """/api/v1/industry-packs/files/{file_id}/download: GET download one pack file."""
    @blp.doc(security=SECURITY)
    @require_auth()
    def get(self, file_id):
        """Download one pack file"""
        content, ctype, name = _run(lambda c: ip.download(c, file_id))
        return Response(content, mimetype=ctype or "application/octet-stream",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})


@blp.route("/industry-packs/load")
class Load(MethodView):
    """/api/v1/industry-packs/load: POST load a folder of packs into Documents: the shipped packs or the extra folder
    (EAX_PACKS_DIR)."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("library.curate")
    def post(self, data):
        """Load a folder of packs into Documents: the shipped packs or the extra folder (EAX_PACKS_DIR)"""
        where = (data or {}).get("folder") or "shipped"
        if where not in ("shipped", "extra"):
            abort(400, message="Check what was sent: folder is 'shipped' (library/industry-packs) or 'extra' (the folder EAX_PACKS_DIR mounts).")
        root = ip.PACKS_DIR if where == "shipped" else ip.EXTRA_DIR
        return _run(lambda c: ip.load_folder(c, root, g.user.username, dry_run=bool((data or {}).get("dry_run"))), write=True)


# ---------------------------------------------------------------- industry packs from GitHub (D1118)
@blp.route("/industry-packs/sources")
class Sources(MethodView):
    """/api/v1/industry-packs/sources: GET the GitHub repositories packs come from; POST add one."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free(many=True))
    @require_auth("library.curate")
    def get(self):
        """The GitHub repositories industry packs come from"""
        return _run(ps.sources)

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("library.curate")
    def post(self, data):
        """Add a GitHub repository of industry packs"""
        return _run(lambda c: ps.add_source(c, g.user, data or {}), write=True)


@blp.route("/industry-packs/sources/<string:source>")
class Source(MethodView):
    """/api/v1/industry-packs/sources/{source}: PUT switch on or off, rename; DELETE remove one added."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("library.curate")
    def put(self, data, source):
        """Switch a source of industry packs on or off"""
        return _run(lambda c: ps.change_source(c, g.user, source, data or {}), write=True)

    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("library.curate")
    def delete(self, source):
        """Remove a source of industry packs (EA Explorer's own is only switched off)"""
        return _run(lambda c: ps.remove_source(c, g.user, source), write=True)


@blp.route("/industry-packs/check")
class Check(MethodView):
    """/api/v1/industry-packs/check: POST read every source switched on and list its packs against what is installed."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("library.curate")
    def post(self, data):
        """Check the sources for new and updated industry packs"""
        return _run(ps.check)


@blp.route("/industry-packs/install")
class Install(MethodView):
    """/api/v1/industry-packs/install: POST {source, pack} install or update one pack from GitHub."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("library.curate")
    def post(self, data):
        """Install or update one industry pack from GitHub"""
        data = data or {}
        return _run(lambda c: ps.install(c, g.user, str(data.get("source") or ""), str(data.get("pack") or "")), write=True)


@blp.route("/industry-packs/installed/<string:pack>")
class Installed(MethodView):
    """/api/v1/industry-packs/installed/{pack}: DELETE take a pack installed from GitHub out of the library."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("library.curate")
    def delete(self, pack):
        """Remove an industry pack installed from GitHub"""
        return _run(lambda c: ps.remove(c, g.user, pack), write=True)
