"""Flask application factory."""

from __future__ import annotations

import json
import logging
import uuid

from flask import Flask, g, request
from flask_smorest import Api

from . import __version__
from .config import get_settings
from .logging_setup import configure_logging

log = logging.getLogger(__name__)


def create_app(testing: bool = False) -> Flask:
    """Makes the Flask application: logging, settings, the OpenAPI description, every blueprint, the request hooks and
    the error handlers."""
    configure_logging()
    settings = get_settings()

    app = Flask(__name__)
    app.config.update(
        TESTING=testing,
        API_TITLE="EA Explorer API",
        API_VERSION=__version__,
        OPENAPI_VERSION="3.0.3",
        OPENAPI_URL_PREFIX="/api",
        OPENAPI_JSON_PATH="openapi.json",
        OPENAPI_SWAGGER_UI_PATH="/docs",
        OPENAPI_SWAGGER_UI_URL="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/",
        API_SPEC_OPTIONS={
            "info": {
                "description": (
                    "EA Explorer REST API. Public calls: heartbeat and health. Everything else "
                    "needs a Keycloak access token: sign in on the start page, or use "
                    "'Authorize' with a token."
                ),
            },
            "servers": [{"url": settings.public_base_url, "description": "This installation"}],
        },
        JSON_SORT_KEYS=False,
    )

    api = Api(app)
    from . import service_split

    class _Only:
        """The blueprints this container serves (EAX_SERVE, R2.27 part 2): the main API, a service, or all."""
        def __init__(self, api):
            self.api, self.spec = api, api.spec

        def register_blueprint(self, blp, **kw):
            if service_split.wanted(blp.name):
                self.api.register_blueprint(blp, **kw)
    real_api = api
    api = _Only(real_api)
    api.spec.components.security_scheme(
        "bearerAuth", {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
    )

    from .api.access import blp as access_blp
    from .api.admin import blp as admin_blp
    from .api.agile import blp as agile_blp
    from .api.archive import blp as archive_blp
    from .api.audit import blp as audit_blp
    from .api.backups import blp as backups_blp
    from .api.break_glass import blp as break_glass_blp
    from .api.change_log import blp as change_log_blp
    from .api.commits import blp as commits_blp
    from .api.commons import blp as commons_blp
    from .api.content import blp as content_blp
    from .api.drawn_views import blp as drawn_views_blp
    from .api.grids import blp as grids_blp
    from .api.heartbeat import blp as heartbeat_blp
    from .api.icons import blp as icons_blp
    from .api.jobs import blp as jobs_blp
    from .api.kpi_reports import blp as kpi_reports_blp
    from .api.kpi_reports import odata_blp
    from .api.me import blp as me_blp
    from .api.metamodel import blp as metamodel_blp
    from .api.metamodel_edit import blp as metamodel_edit_blp
    from .api.model_wizards import blp as model_wizards_blp
    from .api.models import blp as models_blp
    from .api.notifications import blp as notifications_blp
    from .api.pm import blp as plan_blp
    from .api.projects import blp as projects_blp
    from .api.quality import blp as quality_blp
    from .api.risk_register import blp as risk_blp
    from .api.sheets import blp as sheets_blp
    from .api.sql import blp as sql_blp
    from .api.startup import blp as startup_blp
    from .api.tasks import blp as tasks_blp
    from .api.trees import blp as trees_blp
    from .api.versions import blp as versions_blp
    from .api.views import blp as views_blp

    for blp in (heartbeat_blp, me_blp, access_blp, break_glass_blp, jobs_blp, audit_blp, metamodel_blp,
                metamodel_edit_blp, models_blp, content_blp, grids_blp, views_blp, commits_blp,
                versions_blp, change_log_blp, admin_blp, sql_blp, tasks_blp, sheets_blp, notifications_blp, backups_blp,
                quality_blp, icons_blp, trees_blp, startup_blp, projects_blp, model_wizards_blp, commons_blp, drawn_views_blp, kpi_reports_blp,
                agile_blp, plan_blp, risk_blp):
        api.register_blueprint(blp)
    # machine access and operations (phases 25 and 35, F3 of batch 1)
    from .api.machine_access import blp as machine_access_blp
    from .api.operations import blp as operations_blp
    api.register_blueprint(machine_access_blp)
    from .api.pairing import (
        blp as pairing_blp,  # site pairings and sync, git for packages (Release 6.5, D749)
    )
    api.register_blueprint(pairing_blp)
    from .api.settings_transfer import (
        blp as settings_transfer_blp,  # settings exported and imported (Release 6.7, D755)
    )
    api.register_blueprint(settings_transfer_blp)
    api.register_blueprint(operations_blp)
    api.register_blueprint(archive_blp)               # archived and deleted models (R2.41)
    from .api.decisions import blp as decisions_blp  # decision records and dispensations (R5.5.1)
    api.register_blueprint(decisions_blp)
    from .api.discovery_projects import blp as discovery_projects_blp  # enterprise discovery (R5.5)
    api.register_blueprint(discovery_projects_blp)
    # merging a child into its parent, dedupe, sample documents (phases 19, 20, 21, 15.3; F1 of batch 1)
    from .api.merge_back import blp as merge_back_blp
    api.register_blueprint(merge_back_blp)
    # surveys and EA capability maturity (phases 38.1 and 40, F4 of batch 1)
    from .api.surveys import blp as surveys_blp
    api.register_blueprint(surveys_blp)
    from .api.harness import blp as harness_blp  # the API test harness (R3.16)
    api.register_blueprint(harness_blp)
    # the AI activity log and the MCP connector (phases 26/27, D482, D483)
    from .api.mcp_activity import blp as mcp_activity_blp
    api.register_blueprint(mcp_activity_blp)
    # scenario planning (phase 27.1, D490 to D495)
    from .api.scenarios import blp as scenarios_blp
    api.register_blueprint(scenarios_blp)
    # Monte Carlo studies in a project (Release 14.7, D957, D962)
    from .api.monte_carlo import blp as monte_carlo_blp
    api.register_blueprint(monte_carlo_blp)
    # architecture trade-offs in a project (D1263)
    from .api.tradeoffs import blp as tradeoffs_blp
    api.register_blueprint(tradeoffs_blp)
    # published import formats, deliveries and a model from a metamodel workbook (phase 34, D419, D462 to D468)
    from .api.deliveries import blp as deliveries_blp
    api.register_blueprint(deliveries_blp)
    # data discovery and ingestion: OData feeds read, pushes taken, documents read by AI (the Release 3 epic, D670)
    from .api.discovery import blp as discovery_blp
    api.register_blueprint(discovery_blp)
    # updating to a new release (phase 36, D417)
    from .api.updates import blp as updates_blp
    api.register_blueprint(updates_blp)
    # the outside test bench's door into a self-test run (D580, D581)
    from .api.testbench_api import blp as testbench_blp
    api.register_blueprint(testbench_blp)
    # deploying EA Explorer to another place from System admin > Deploy (phase 36, D555)
    from .api.deploys import blp as deploys_blp
    api.register_blueprint(deploys_blp)

    from .api.servicedesk import blp as servicedesk_blp  # the service desk (R5.11)
    api.register_blueprint(servicedesk_blp)
    # eax commands from a web page: the Command centre and the Console (D554)
    from .api.command_centre import blp as command_centre_blp
    api.register_blueprint(command_centre_blp)
    from .api.banner import blp as banner_blp
    api.register_blueprint(banner_blp)
    from .api.branding import blp as branding_blp  # logo and branding of the screens (R5.7-B1)
    api.register_blueprint(branding_blp)
    # the documents of this version, for everyone (D550)
    from .api.documentation import blp as documentation_blp
    api.register_blueprint(documentation_blp)
    # the industry packs' files in Documents: the library's Pack tab (phase 39, D546 to D549)
    from .api.industry_packs import blp as industry_packs_blp
    api.register_blueprint(industry_packs_blp)
    from .api.platform_tests import (
        blp as platform_tests_blp,  # test runs (36.1) and scaling rules (36.3)
    )
    api.register_blueprint(platform_tests_blp)
    from .api.selftest_session import (
        blp as selftest_session_blp,  # the self-test's browser sign-in (D529)
    )
    api.register_blueprint(selftest_session_blp)
    from .api.lite_session import blp as lite_session_blp  # EA Explorer Lite's sign-in (D1078)
    api.register_blueprint(lite_session_blp)
    from .api.lite_git import blp as lite_git_blp  # EA Explorer Lite's projects on GitHub (D1085)
    api.register_blueprint(lite_git_blp)
    # remote instances (R2.2): the list on the personal data service, the SSH session on the main API
    from .api.remote_instances import blp as remote_ssh_blp
    api.register_blueprint(remote_ssh_blp)
    # each person's own data (R2.53): its routes are defined beside the code they use (notifications, grids, projects,
    # remote instances) on this one blueprint, which only the personal data service serves (EAX_SERVE=personal)
    from .api.personal import blp as personal_blp
    api.register_blueprint(personal_blp)
    api.spec.components.security_scheme("apiKey", {"type": "apiKey", "in": "header", "name": "X-API-Key"})
    try:   # the OData feed's Basic sign-in takes a token or API key as the password (phase 24, D433)
        from . import machine_access as _ma
        from . import odata_auth as _oa
        if _ma.odata_check not in _oa.CHECKS:
            _oa.CHECKS.append(_ma.odata_check)
    except ImportError:
        pass
    app.register_blueprint(odata_blp)          # OData's own JSON, outside the OpenAPI document (phase 24, D433)

    @app.before_request
    def _request_id() -> None:
        g.request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex

    @app.before_request
    def _library_route() -> None:
        """A request about a library model reads its content from the library schema (R2.42, D633): its path's model
        (or ?model=) decides; a request that makes something from one (a copy, a comparison) reads each side where it
        is (eax/library_models.py reading())."""
        from . import library_models
        model = library_models.model_of(request.view_args, request.args)
        if model and library_models.is_library(model):
            g.library_route = library_models.set_route(True)

    @app.teardown_request
    def _library_route_end(_exc) -> None:
        token = g.pop("library_route", None)
        if token is not None:
            from . import library_models
            library_models.reset_route(token)

    @app.before_request
    def _log_level():
        """The log level set in the administration console (D191), applied at once."""
        from . import settings as app_settings
        app_settings.apply_log_level()

    @app.before_request
    def _upload_limit():
        """The largest upload set in the administration console (phase 10, D183), applied at once."""
        size = request.content_length or 0
        if size > 1024 * 1024 and request.method in ("POST", "PUT", "PATCH"):
            from . import settings as app_settings
            limit = int(app_settings.values().get("upload_max_mb") or 50)
            if size > limit * 1024 * 1024:
                return {"message": f"The upload is {size / 1048576:.1f} MB; the largest allowed is {limit} MB "
                                   "(Administration > System settings)."}, 413
        return None

    @app.before_request
    def _parts():
        """A part switched off in System settings (D329): its API answers 404 with why; its data is kept."""
        if not request.path.startswith("/api/v1/"):
            return None
        from . import settings as app_settings
        try:
            part = app_settings.part_of_path(request.path, app_settings.parts())
        except Exception:  # noqa: BLE001 - the database not there yet: nothing is refused for this
            return None
        if part:
            return {"message": f"{part.title()} is switched off in this installation (System admin > System settings). "
                               "Its data is kept and comes back when a Super Admin switches it on.", "part_off": part,
                    "error_code": "EAX-PART-001"}, 404
        return None

    @app.before_request
    def _maintenance():
        """While a backup is restored (D216) the installation is read only: every change is refused with why."""
        if request.method in ("GET", "HEAD", "OPTIONS") or request.path.startswith("/api/v1/internal/"):
            return None
        from . import maintenance
        m = maintenance.state()
        if m:
            return {"message": f"EA Explorer is read only while {m.get('what') or 'a restore runs'} (started by {m.get('by') or '?'} "
                               f"at {m.get('since') or '?'}): nothing can be changed until it is done.", "maintenance": m,
                    "error_code": "EAX-MNT-001"}, 503
        return None

    @app.before_request
    def _lab():
        """The Lab (Release 19, D1171): what it does not run (backups, updates, rotation, the self-test...) refused at
        its source with EAX-LAB-001; reading stays open (eax/lab.py)."""
        from . import lab
        if not lab.on():
            return None
        what = lab.refused(request.method, request.path)
        return lab.answer(what) if what else None

    @app.before_request
    def _dr_copy():
        """A DR copy (Release 6.5, D749) is read only while its DR pairing holds: every change is refused with why;
        the sync itself and the pairings page stay open (a Super Admin stops the pairing to take over)."""
        from . import pairing
        why = pairing.refused_on_dr(request.method, request.path)
        if why:
            return {"message": why, "dr_copy": pairing.dr_copy(), "error_code": "EAX-DR-001"}, 503
        return None

    @app.after_request
    def _machine_and_usage(response):
        """Phase 25: a machine credential's last use and the call in the change log; phase 35: the call counted."""
        machine = getattr(g, "machine", None)
        user = getattr(g, "user", None)
        try:
            from . import operations
            if user is not None:
                operations.count_call(user.username, request.path, machine is not None)
            if machine is not None:
                from . import machine_access
                from .db import get_engine
                with get_engine().begin() as conn:
                    machine_access.note_use(conn, machine, request.method, request.path, response.status_code,
                                            request.headers.get("X-Real-IP") or request.remote_addr or "",
                                            getattr(g, "request_id", None))
        except Exception:  # noqa: BLE001 - recording never fails the call
            log.exception("recording the call failed")
        return response

    @app.get("/api/metrics")
    def metrics():
        """Prometheus metrics (phase 35, D371): read with a token or API key that may read Administration."""
        from flask import Response

        from . import operations
        from .auth import require_auth
        from .db import get_engine

        @require_auth("system.operate")
        def read():
            operations.flush()
            with get_engine().connect() as conn:
                return Response(operations.metrics(conn), mimetype="text/plain; version=0.0.4")
        return read()

    @app.after_request
    def _add_request_id(response):
        response.headers["X-Request-ID"] = getattr(g, "request_id", "")
        # who made the call, for the front door's web log (R5.6); the front door does not pass it on to the caller
        user = getattr(g, "user", None)
        if user is not None:
            machine = getattr(user, "machine", None)
            response.headers["X-EAX-Actor"] = (f"{user.username} ({machine.name})" if machine is not None else user.username)[:120]
        try:
            from . import weblog
            weblog.debug_line(request, response, getattr(g, "request_id", ""), getattr(user, "username", "") if user else "")
        except Exception:  # noqa: BLE001 - the web log never fails a call
            log.debug("web log debug line skipped", exc_info=True)
        return response

    @app.after_request
    def _error_code(response):
        """Release 7.9 (D787): every error answer carries its code (EAX-AREA-NNN) and what to do, in the body when it is
        JSON and always in the X-EAX-Error-Code header; one log line names it. A guard or handler that knows the
        problem sets its own code; any other answer gets the code of its HTTP status (eax/errors.json)."""
        if response.status_code < 400:
            return response
        try:
            from . import errors
            body = response.get_json(silent=True) if response.is_json else None
            code = (body or {}).get("error_code") if isinstance(body, dict) else None
            code = code or getattr(g, "error_code", None) or errors.for_status(response.status_code)
            response.headers["X-EAX-Error-Code"] = code
            changed = False
            # D1007 (owner, 29 Nov 2026, 18:31: "ensure error messages are more user friendly"): a form refused by its
            # checks (422, or a 400 that lists errors) says in plain words which field and what to do, first in the body
            if isinstance(body, dict) and response.status_code in (400, 422) and isinstance(body.get("errors"), dict) \
                    and not body.get("message") and "accept_maintenance" not in body["errors"]:
                from . import friendly_errors
                body = {"message": friendly_errors.explain(body["errors"]), "fields": friendly_errors.fields(body["errors"]), **body}
                changed = True
            elif isinstance(body, dict) and not body.get("message"):
                # an answer with only its status (abort(404) and the like) still says what it means and what to do
                e = errors.get(code) or {}
                body = {"message": f"{e.get('title') or body.get('status') or 'Refused'}. {e.get('to_do') or ''}".strip(), **body}
                changed = True
            if isinstance(body, dict) and ("error_code" not in body or "to_do" not in body):
                errors.stamp(body, code)
                changed = True
            if changed:
                response.set_data(json.dumps(body))
            if not getattr(g, "error_logged", False):
                (log.warning if response.status_code >= 500 else log.info)(
                    "%s %s %s answered %s", code, request.method, request.path, response.status_code, extra={"error_code": code})
        except Exception:  # noqa: BLE001 - the code never fails the answer
            log.debug("error code not added", exc_info=True)
        return response

    @app.get("/api/health")
    def health():
        """Liveness check for Docker: the process is up (does not touch the database)."""
        return {"status": "ok"}

    def _part_health(part: str):
        svc = service_split.SERVICES[part]

        def part_health():
            """The part is served and reaches its schema (public, like /api/health)."""
            from sqlalchemy import text as _t

            from . import databases
            try:
                with databases.engine_for(part).connect() as c:
                    c.execute(_t("SELECT 1"))
                return {"status": "ok", "service": part, "what": svc["what"], "version": __version__}
            except Exception as exc:  # noqa: BLE001 - answered, not raised
                return {"status": "down", "service": part, "message": str(exc).splitlines()[0][:200]}, 503
        return part_health

    # each part this container serves answers its own health by its prefix: the whole API all of them (D677, R3.5-M1b)
    for part in service_split.parts_served():
        app.add_url_rule(f"{service_split.SERVICES[part]['prefix']}/health", f"{part}_health", _part_health(part))

    @app.get("/api/startup")
    def startup_public():
        """The start-up status without signing in (D255): each part up, starting, down or off; nothing more."""
        from .api.startup import public
        try:
            return public()
        except Exception as exc:  # noqa: BLE001 - the database may not be there yet
            return {"overall": "starting", "parts": [], "message": str(exc)[:200]}

    log.info("EA Explorer API %s started (%s deployment)", __version__, settings.deployment)
    from .personal import Unavailable as _PersonalAway

    @app.errorhandler(_PersonalAway)
    def _personal_away(exc):
        """The personal data service's schema cannot be reached (R2.53): the screens show "not available right now"."""
        return {"code": 503, "status": "Service Unavailable", "unavailable": "personal", "error_code": "EAX-PDATA-001",
                "message": f"Your personal data is not available right now: {exc}"}, 503

    from .repository import NotFound as _NotFound

    @app.errorhandler(_NotFound)
    def _not_found(exc):
        """Something the person may not read, or that is not there, is a 404 wherever it is raised: never a server error
        (the full self-test, 13 Nov 2026: archive/references answered 500 "NotFound")."""
        return {"code": 404, "status": "Not Found", "message": str(exc)}, 404

    from sqlalchemy.exc import DataError as _DataError

    from .metamodel_edit import EditError as _EditError

    @app.errorhandler(_EditError)
    def _edit_error(exc):
        """A change or a request that cannot be made answers with its own status (400 unless it says otherwise) wherever
        it is raised: never a server error (R5.40: a package asked for with a content it does not know answered 500)."""
        status = getattr(exc, "status", 400) or 400
        return {"code": status, "status": "Bad Request" if status == 400 else "Refused", "message": str(exc),
                "error_code": "EAX-API-102"}, status

    @app.errorhandler(_DataError)
    def _bad_value(exc):
        """A value the database cannot take as asked (not an identifier, not a date: PostgreSQL's class 22) is the
        caller's mistake: 400 saying which value, never a server error (R5.40, the security scan of 16 Nov 2026: the
        change log with model=model answered 500 DataError)."""
        from . import friendly_errors
        first = (str(getattr(exc, "orig", exc)).splitlines() or [""])[0][:200]
        return {"code": 400, "status": "Bad Request", "message": friendly_errors.database_value(first),
                "error_code": "EAX-API-101"}, 400

    @app.errorhandler(Exception)
    def _server_error(exc):
        """A server error answers as JSON with its kind and the request's id, and its traceback goes to the API's log
        under that id: so the self-test's report (and anyone asked to look) can find it (R2.0.1: the laptop's full run
        had two bare "Internal Server Error" pages and nothing to go on). An HTTP error (abort) is answered as usual."""
        from werkzeug.exceptions import HTTPException
        if isinstance(exc, HTTPException):
            return exc
        rid = getattr(g, "request_id", "") or ""
        log.exception("EAX-API-500 server error %s on %s %s (request %s)", type(exc).__name__, request.method, request.path, rid,
                      extra={"error_code": "EAX-API-500"})
        g.error_logged = True
        return {"code": 500, "status": "Internal Server Error", "error": type(exc).__name__, "request_id": rid, "error_code": "EAX-API-500",
                "message": f"Something went wrong on the server ({type(exc).__name__}); it was not something you did. Try again. If it "
                           f"happens again, give your System Admin this request id: {rid}. The API's log has the details under request {rid}."}, 500

    if not testing:                                      # the Documentation page's list ready before its first visitor (D1230)
        import threading

        from . import shipped_docs
        threading.Thread(target=shipped_docs.warm, name="eax-docs-warm", daemon=True).start()
    return app
