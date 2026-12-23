"""The self-test (phase 36.1, D367, D522 to D529) and the scaling rules (phase 36.3, D526): System admin > Self-test and
System admin > Scaling. Super Admins and IT Admins (system.operate) only; nobody else sees self-test results.

  GET  /api/v1/admin/tests                              runs (newest first), the runner, the choices and how long each takes
  POST /api/v1/admin/tests                              {level, suites, role, area, watch, build_first}: start a run now
                                                        (build_first, default true: the runner is prepared first, then the run; D570, D584)
  POST /api/v1/admin/tests/build                        build the test runner (eax test --build, in the operations helper)
  GET  /api/v1/admin/tests/build/<id>?from=             the build: its record, its log from byte `from`, its steps
  PUT  /api/v1/admin/tests/settings                     {auto_build, keep_days}: build it automatically after each start or
                                                        update; keep test results N days (R2.43)
  POST /api/v1/admin/tests/delete                       {runs | "all", older_than_days}: delete test results for good (R2.43)
  POST /api/v1/admin/tests/prune                        {runs | "all", fulls, older_than_days}: delete only the detailed
                                                        files; the summaries and results stay (D825)
  GET  /api/v1/admin/tests/manual                       the manual tests (manual-tests/), each step's newest result
  POST /api/v1/admin/tests/manual                       {case, result, notes}: record one step's result (its history kept)
  GET  /api/v1/admin/tests/manual/<case>                one step's results, newest first
  GET  /api/v1/admin/tests/manual/workbook              the steps as Excel with this site's results filled in
  GET  /api/v1/admin/tests/manual/pack                  the whole pack (test data, prompts, the workbook) as a zip
  GET  /api/v1/admin/tests/full                         the full tests kept (eax test full), newest first (D825)
  GET  /api/v1/admin/tests/full/<id>                    one, with every step's summary;  .../page  its summary page
  GET  /api/v1/admin/tests/coverage?scope=             the code coverage over the last runs (R3.10)
  GET  /api/v1/admin/tests/<run>                        a run, its results (?outcome=, ?suite=), files and fixtures; while it
                                                        waits for a watching browser also its ticket and journeys
  GET  /api/v1/admin/tests/<run>/live?after=&from=     watching it (R3.2): its step, counts, the checks since result
                                                        `after`, every failure so far, run.log from byte `from`
  POST /api/v1/admin/tests/<run>/repeat                 {warnings}: run its failed checks again (R2.36)
  POST /api/v1/admin/tests/<run>/stop                   stop it
  POST /api/v1/admin/tests/<run>/browser                {results: [...], done}: journeys watched in this browser
  GET  /api/v1/admin/tests/<run>/report?format=html|xlsx  its report
  GET  /api/v1/admin/tests/<run>/screenshot/<id>        a failed journey's screenshot (PNG)
  GET  /api/v1/admin/tests/<run>/story?format=json|zip  the run's story (D1026): its parts, scenes and screens (json), or
                                                        its captions, pictures and story.json in one zip (the video's
                                                        material; the video itself is files/story/story.webm)
  GET  /api/v1/admin/tests/story/plan                   the story as it will be told, before any run (D1029)
  GET  /api/v1/admin/tests/api-scenarios?run=<id>       every API scenario and how each went in that run, or the latest
                                                        run with the api-scenario suite (D1029)
  GET  /api/v1/admin/tests/<run>/files/<path>           a file of the run (run.log, a video, zap.json, trivy-*.json)
  GET  /api/v1/admin/tests/<run>/tutorials             the tutorials suite's checks and videos of a run (D1133)
  GET  /api/v1/admin/tests/fixtures                     every self-test fixture of every run (?run=)
  POST /api/v1/admin/tests/fixtures/purge               {runs: [ids] | "all", fixtures: [ids], confirm: "DELETE"}: purge
  GET  /api/v1/admin/scaling   PUT /api/v1/admin/scaling   the scaling rules;  GET /api/v1/admin/scaling/load (ops only)"""

from __future__ import annotations

import base64
import binascii
import contextlib
import io
import json
import os
from pathlib import Path

from flask import Response, g, request, send_file
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy import text

from .. import audit
from ..auth import require_auth
from ..db import get_engine
from ..testing import SUITES, WEB_FULL_SUITES, WEB_SUITES, report, store
from .admin import _ops, _ops_raw
from .models import Free, FreeIn

blp = Blueprint("platform_tests", __name__, url_prefix="/api/v1/admin",
                description="The self-test (phase 36.1) and the scaling rules (phase 36.3)")
SECURITY = [{"bearerAuth": []}]
WORK_TESTS = Path(os.environ.get("EAX_WORK_DIR", "/eax-work")) / "tests"


def _ops_message(exc: Exception) -> str:
    msg = getattr(exc, "reason", None) or str(exc)
    with contextlib.suppress(Exception):  # noqa: BLE001
        msg = json.load(exc).get("message", msg)          # an HTTP error from the helper: its own words
    return str(msg)


def _run_file(folder: str, name: str) -> bytes | None:
    """A file of a run, from the file store or work/tests (read only); None when it is not there."""
    from .. import filestore
    if filestore.in_database():
        try:
            return filestore.get("tests", f"{folder}/{name}")
        except ValueError:
            return None
    base = WORK_TESTS.resolve()
    path = (WORK_TESTS / folder / name).resolve()
    if base not in path.parents or not path.is_file():
        return None
    try:
        return path.read_bytes()
    except OSError:
        return None


def _coverage(conn, folder: str) -> tuple[dict, list[dict]]:
    """A run's coverage files and the trend of runs of its kind (R3.10)."""
    from ..testing import coverage_view
    files = coverage_view.run_files(folder, _run_file)
    scope = (files.get("coverage") or {}).get("scope")
    points = coverage_view.trend(store.runs(conn, 200), _run_file, scope=scope) if scope is not None else []
    return files, points


def _tidy() -> list[int]:
    """Closes the runs no one is running any more (R2.64) before a page shows them or a run starts; never fails a call."""
    try:
        with store.engine().begin() as conn:
            return store.close_orphans(conn)
    except Exception:  # noqa: BLE001 - only tidying
        return []


@blp.route("/tests")
class Tests(MethodView):
    """/api/v1/admin/tests: GET self-test runs, newest first; the test runner (built, a run going on); the choices
    (levels, suites, roles, areas) and how long each kind of run takes; POST starts a self-test now (never scheduled)
    {level: smoke|detailed, suites: [api, ui, db, security] (detailed), role, area, watch}: it makes its own
    fixtures…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self):
        """Self-test runs, newest first; the test runner (built, a run going on); the choices (levels, suites, roles,
        areas) and how long each kind of run takes"""
        from ..machine_access import AREAS
        _tidy()
        with store.engine().connect() as conn:
            runs = store.runs(conn, int(request.args.get("limit", 30)))
        try:
            runner = _ops_raw("GET", "/tests", timeout=10)
        except Exception as exc:  # noqa: BLE001 - the history still shows when the helper is down
            runner = {"image_present": None, "message": f"The operations helper is not reachable ({exc})."}
        from ..testing import ui_flows
        return {"runs": runs, "runner": runner, "suites": list(WEB_SUITES),   # restore: the command line only (R3.8)
                "journeys": [{"name": j["name"], "key": ui_flows.key(j), "smoke": j["smoke"], "roles": j["roles"],
                              "headless_only": bool(j.get("headless_only"))} for j in ui_flows.JOURNEYS],
                "commands": _test_commands(),
                "roles": store.TEST_ROLES, "areas": [{"code": c, "label": lbl} for c, lbl, _ in AREAS],
                "estimates": {"smoke": store.estimate_minutes("smoke", []),
                              "quick": (min(store.estimate_minutes("detailed", list(store.QUICK_SUITES))[0], store.QUICK_MINUTES),
                                        store.QUICK_MINUTES),
                              "quick_suites": list(store.QUICK_SUITES),
                              **{s: store.estimate_minutes("detailed", [s]) for s in SUITES},
                              "detailed_all": store.estimate_minutes("detailed", list(WEB_FULL_SUITES))}}

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(202, Free)
    @require_auth("system.operate")
    def post(self, data):
        """Starts a self-test now (never scheduled) {level: smoke|detailed, suites: [api, ui, db, security] (detailed),
        role, area, watch}: it makes its own fixtures (self_test_<id>_<n>) and tests in them; follow it here"""
        data = data or {}
        try:
            level, role, area = store.clean_options(data.get("level"), data.get("role"), data.get("area"))
            asked = data.get("suites")
            suites = store.clean_suites(asked)
            if "restore" in suites:                     # back up, change and restore: the command line only (R3.8)
                if asked and "restore" in (asked if isinstance(asked, list) else str(asked).replace(",", " ").split()):
                    raise ValueError("The backup and restore test runs from the command line only (eax test backup-restore): "
                                     "restores stop the services the web runs on.")
                suites = [x for x in suites if x != "restore"]
            journeys = store.clean_journeys(data.get("journeys"))
            pages_only = bool(data.get("pages_only"))
            quick = bool(data.get("quick"))             # the quick test (D1190): its suites, stopped at its limit
            if quick:
                level, suites, journeys, pages_only = "detailed", list(store.QUICK_SUITES), [], False
            if journeys or pages_only:                  # a journey or the page sweep: the browser suite (D577)
                level, suites = "detailed", ["ui"]
        except ValueError as exc:
            abort(400, message=str(exc))
        watch = bool(data.get("watch")) and level == "detailed" and "ui" in suites
        # the risky suite (D927) and full site replication (D999): a full (detailed) run only; the operations helper
        # refuses them on an installation that is not a laptop or marked as a test one
        risky = bool(data.get("risky")) and level == "detailed"
        replication = (bool(data.get("replication")) or risky) and level == "detailed"
        # always prepare the runner first (owner, 11 Nov 2026, D584): `docker compose build` is near-instant when the image is
        # current (layer cache) and rebuilds it when the code or version changed, so no one builds it by hand
        build_first = data.get("build_first", True) is not False
        _tidy()                                       # a run left "running" by a runner that is gone does not block (R2.64)
        with get_engine().begin() as conn, store.tests(conn) as tc:
            busy = tc.execute(text("SELECT id FROM tests.test_runs WHERE state IN ('queued', 'running') "
                                   "AND queued_at > now() - interval '3 hours' ORDER BY id DESC LIMIT 1")).scalar()
            if busy:
                abort(409, message=f"Self-test {busy} is going on: stop it or wait for it to finish.")
            run_id = store.create_run(tc, g.user.username, "web", suites, level=level, role=role, area=area, watch=watch,
                                      journeys=journeys, pages_only=pages_only)
            audit.record(conn, actor=g.user.username, action="selftest.started", object_type="test_run", object_id=str(run_id),
                         details={"level": level, "suites": suites, "role": role, "area": area, "watch": watch,
                                  "journeys": journeys, "pages_only": pages_only, "risky": risky, "replication": replication})
        body = {"run_id": run_id, "level": level, "suites": suites, "role": role, "area": area, "watch": watch,
                "journeys": journeys, "pages_only": pages_only, "by": g.user.username,
                "live_slow": bool(data.get("live_slow")) and "ui" in suites,      # to be watched (R5.20)
                "risky": risky, "replication": replication,
                "film": bool(data.get("film")) and "tutorials" in suites,          # the tutorials filmed, only when asked (D1133)
                "limit_minutes": store.QUICK_MINUTES if quick else 0,             # the quick test's limit (D1190)
                **{f"bench_{k}": data.get(f"bench_{k}") for k in ("size", "users", "minutes") if data.get(f"bench_{k}")}}
        from ..testing import waiter
        if waiter.platform_managed():          # no Docker socket (R2.44, D635): the always-on runner service takes it
            with store.engine().begin() as conn:
                store.set_state(conn, run_id, step=f"{waiter.WAITING} (the platform runs it; the security scanners need "
                                                   "the Docker socket and are left out)")
            lo, hi = store.estimate_minutes(level, suites, watch)
            return {"run_id": run_id, "message": f"Queued for the test runner service: about {lo} to {hi} minutes."}
        try:
            if build_first:                     # the helper prepares (builds) the runner, then starts this run
                _ops_raw("POST", "/tests/build", {"by": g.user.username, "then": body}, timeout=60)
                with store.engine().begin() as conn:
                    store.set_state(conn, run_id, step="Preparing the test runner (seconds when it is current; the first time 5 to 15 minutes), then the run")
            else:
                _ops_raw("POST", "/tests", body, timeout=30)
        except Exception as exc:  # noqa: BLE001 - the run is closed with the reason
            msg = _ops_message(exc)
            with store.engine().begin() as conn:
                store.set_state(conn, run_id, state="error", message=f"Could not start: {msg}")
            abort(503, message=f"The self-test could not start: {msg}")
        lo, hi = store.estimate_minutes(level, suites, watch)
        if quick:                                     # never longer than its limit (D1190)
            lo, hi = min(lo, store.QUICK_MINUTES), store.QUICK_MINUTES
        if build_first:
            return {"run_id": run_id, "message": f"Preparing the test runner (the first time 5 to 15 minutes), then the run: about {lo} to {hi} minutes."}
        return {"run_id": run_id, "message": f"Started: about {lo} to {hi} minutes."}


@blp.route("/tests/build")
class TestRunnerBuild(MethodView):
    """/api/v1/admin/tests/build: POST builds the test runner image (about 1.5 GB, 5 to 15 minutes): `eax test
    --build` in the operations helper's short-lived command container; follow it with GET…"""
    @blp.doc(security=SECURITY)
    @blp.response(202, Free)
    @require_auth("system.operate")
    def post(self):
        """Builds the test runner image (about 1.5 GB, 5 to 15 minutes): `eax test --build` in the operations helper's
        short-lived command container; follow it with GET /tests/build/<id>"""
        try:
            out = _ops_raw("POST", "/tests/build", {"by": g.user.username}, timeout=60)
        except Exception as exc:  # noqa: BLE001
            abort(503, message=f"The build could not start: {_ops_message(exc)}")
        with get_engine().begin() as conn:
            audit.record(conn, actor=g.user.username, action="selftest.runner_build", object_type="test_runner",
                         object_id=str(out.get("run_id") or ""))
        return out


@blp.route("/tests/build/<string:build_id>")
class TestRunnerBuildRun(MethodView):
    """/api/v1/admin/tests/build/{build_id}: GET a test-runner build: its record, its log from byte ?from=, its steps
    (base image, Python packages, Chromium, scanners, the code), whether it ended and, if it failed, why."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self, build_id):
        """A test-runner build: its record, its log from byte ?from=, its steps (base image, Python packages, Chromium,
        scanners, the code), whether it ended and, if it failed, why"""
        from urllib.parse import quote
        try:
            return _ops_raw("GET", f"/tests/build/{quote(build_id)}?from={int(request.args.get('from', 0) or 0)}", timeout=20)
        except ValueError:
            abort(400, message="Check what was sent: from must be a number.")
        except Exception as exc:  # noqa: BLE001
            abort(404, message=f"No such build: {_ops_message(exc)}")


@blp.route("/tests/settings")
class TestRunnerSettings(MethodView):
    """/api/v1/admin/tests/settings: PUT {auto_build: true|false, keep_days: N}: build the test runner automatically
    after each start or update when its image is missing; keep test results N days, 0 always…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def put(self, data):
        """{auto_build: true|false, keep_days: N}: build the test runner automatically after each start or update when
        its image is missing; keep test results N days, 0 always (R2.43) (both in persist/settings.json)"""
        data = data or {}
        body = {"by": g.user.username}
        if "auto_build" in data:
            body["auto_build"] = bool(data.get("auto_build"))
        if "keep_days" in data:
            try:
                body["keep_days"] = int(data.get("keep_days"))
            except (TypeError, ValueError):
                abort(400, message="Check what was sent: keep_days is a number of days (0 keeps test results always).")
        try:
            out = _ops_raw("POST", "/tests/settings", body, timeout=20)
        except Exception as exc:  # noqa: BLE001
            abort(503, message=f"The setting could not be saved: {_ops_message(exc)}")
        with get_engine().begin() as conn:
            audit.record(conn, actor=g.user.username, action="selftest.settings", object_type="test_runner",
                         object_id="settings", details={k: v for k, v in body.items() if k != "by"})
        return out


@blp.route("/tests/delete")
class TestDelete(MethodView):
    """/api/v1/admin/tests/delete: POST delete test results for good (R2.43) {runs: [ids] | "all", older_than_days}:
    each run's test data, its results and screenshots, its reports, logs and videos in work/tests."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def post(self, data):
        """Delete test results for good (R2.43) {runs: [ids] | "all", older_than_days}: each run's test data, its results
        and screenshots, its reports, logs and videos in work/tests. A run still going is left"""
        from ..testing import cleanup
        data = data or {}
        runs = data.get("runs")
        try:
            with store.engine().connect() as conn:
                if runs == "all" or data.get("older_than_days"):
                    ids = [r["id"] for r in cleanup.pick(conn, "all" if runs == "all" else "",
                                                         int(data["older_than_days"]) if data.get("older_than_days") else None)]
                else:
                    ids = [int(x) for x in (runs or [])]
        except (TypeError, ValueError) as exc:
            abort(400, message=str(exc))
        if not ids:
            return {"runs": 0, "message": "No finished test runs to delete for that."}
        from .. import filestore

        def drop_folders(folders):
            if filestore.in_database():              # no local file system: the runs' files are in the store (R2.44)
                return {"removed": [f for f in folders if filestore.delete("tests", f) >= 0], "left": []}
            return _ops_raw("POST", "/tests/results/delete", {"folders": folders}, timeout=120)
        out = cleanup.delete(get_engine(), ids, g.user.username, drop_folders)
        with get_engine().begin() as conn:
            audit.record(conn, actor=g.user.username, action="selftest.delete", object_type="test_run",
                         object_id=",".join(map(str, ids))[:200], details={k: v for k, v in out.items() if k != "notes"})
        return {**out, "message": cleanup.message(out)}


@blp.route("/tests/prune")
class TestPrune(MethodView):
    """/api/v1/admin/tests/prune: POST delete only the detailed files (D825) {runs: [ids] | "all", fulls: [ids],
    older_than_days}: the reports, logs, videos, scanners' reports and screenshots; the summaries and results stay."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def post(self, data):
        """Delete only the detailed files (D825) {runs: [ids] | "all", fulls: [ids], older_than_days}: the reports,
        logs, videos, scanners' reports and screenshots of those runs and full tests; their summaries, counts and
        results stay. With "all" or older_than_days also SonarQube, backup and restore and dev check results run by
        themselves. A run still going is left"""
        from ..testing import full_tests
        data = data or {}
        runs, fulls = data.get("runs"), data.get("fulls") or []
        try:
            days = int(data["older_than_days"]) if data.get("older_than_days") not in (None, "", 0, "0") else None
            with store.engine().connect() as conn:
                if runs == "all" or (days is not None and not fulls and not runs):
                    picked = full_tests.pick(conn, "all", days)
                    picked["loose"] = full_tests.loose(WORK_TESTS, days)
                else:
                    picked = {"runs": [], "fulls": []}
                    for x in runs or []:
                        picked["runs"] += full_tests.pick(conn, str(int(x)))["runs"]
                    for x in fulls:
                        picked["fulls"] += full_tests.pick(conn, f"full-{int(x)}")["fulls"]
        except (TypeError, ValueError) as exc:
            abort(400, message=str(exc))
        if not picked["runs"] and not picked["fulls"] and not picked.get("loose"):
            return {"runs": 0, "fulls": 0, "message": "No detailed files left to delete for that."}
        from .. import filestore

        def drop(names):
            if filestore.in_database():              # no local file system: the runs' files are in the store (R2.44)
                return {"removed": [n for n in names if filestore.delete("tests", n) >= 0], "left": []}
            return _ops_raw("POST", "/tests/results/delete", {"folders": names}, timeout=120)
        out = full_tests.prune(store.engine(), picked, g.user.username, drop)
        with get_engine().begin() as conn:
            audit.record(conn, actor=g.user.username, action="selftest.prune", object_type="test_run",
                         object_id=",".join(str(r["id"]) for r in picked["runs"])[:200],
                         details={k: v for k, v in out.items() if k not in ("notes", "removed")})
        return {**{k: v for k, v in out.items() if k != "removed"}, "removed": len(out["removed"]),
                "message": full_tests.message(out)}


# ---------------------------------------------------------------- the risky suite and full site replication (D999)
@blp.route("/tests/suite-runs/<string:suite>")
class SuiteRuns(MethodView):
    """/api/v1/admin/tests/suite-runs/<risky|replication>: GET the runs that ran the risky suite or full site
    replication, newest first, with that suite's own passed and failed (the Self-test page's Risky tests and Full
    site replication tabs, owner, 29 Nov 2026, 15:56)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self, suite):
        """The runs that ran the risky suite or full site replication, with that suite's results counted"""
        if suite not in ("risky", "replication", "tutorials"):
            abort(404, message="Not something done here: it is one of risky, replication or tutorials.")
        with store.engine().connect() as conn:
            rows = conn.execute(text("""
                SELECT r.id, r.state, r.started_by, r.trigger, r.queued_at, r.finished_at, r.folder,
                       count(*) FILTER (WHERE x.outcome = 'passed') AS passed,
                       count(*) FILTER (WHERE x.outcome = 'failed') AS failed
                  FROM tests.test_results x JOIN tests.test_runs r ON r.id = x.run_id
                 WHERE x.suite = :s GROUP BY r.id ORDER BY r.id DESC LIMIT 30"""), {"s": suite}).mappings().all()
        return {"suite": suite, "runs": [dict(r) for r in rows]}


@blp.route("/tests/<int:run_id>/tutorials")
class TutorialChecks(MethodView):
    """/api/v1/admin/tests/{run_id}/tutorials: GET the tutorials suite's checks of a run (D1131, D1133): each with its
    tutorial, what it checked, how it went and why; the videos when it was filmed (play them with .../files/<video>);
    the chains of loads it does. The Self-test page's Tutorials tab."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self, run_id):
        """A run's tutorials checks and videos"""
        from ..testing import tutorials_check
        with store.engine().connect() as conn:
            rows = conn.execute(text("""
                SELECT name, outcome, detail, duration_ms, coalesce(video, '') AS video FROM tests.test_results
                 WHERE run_id = :id AND suite = 'tutorials' ORDER BY id"""), {"id": run_id}).mappings().all()
        checks = []
        for r in rows:
            what = str(r["name"]).removeprefix("tutorial: ")
            first = what.split(" ", 1)[0]
            tid = first if len(first) == 4 and first[1] == "-" else ""
            checks.append({"tutorial": tid, "what": what, "outcome": r["outcome"], "detail": r["detail"] or "",
                           "ms": r["duration_ms"] or 0, "video": r["video"]})
        count = {k: sum(1 for c in checks if c["outcome"] == k) for k in ("passed", "failed", "skipped", "warning")}
        return {"run": run_id, "checks": checks, "counts": count,
                "videos": [{"chain": c["what"].split(":", 1)[0], "video": c["video"]} for c in checks if c["video"]],
                "chains": [{"chain": ch, "loads": [{"tutorial": t, "file": f, "how": h} for t, f, h in steps]}
                           for ch, steps in tutorials_check.CHAINS],
                "repository": tutorials_check.REPO}


# ---------------------------------------------------------------- the manual tests (owner, 29 Nov 2026, 11:46)
@blp.route("/tests/manual")
class ManualTests(MethodView):
    """/api/v1/admin/tests/manual: GET the manual tests and each step's newest result; POST one step's result."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self):
        """The manual tests (the repository's manual-tests pack): every area and step with its newest result"""
        from ..testing import manual
        with store.engine().connect() as conn:
            return manual.listing(conn)

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def post(self, data):
        """Record one step's result {case, result: Pass|Fail|Blocked|Not run, notes}; earlier ones are kept"""
        from .. import __version__
        from ..metamodel_edit import EditError
        from ..testing import manual
        data = data or {}
        try:
            with store.engine().begin() as conn:
                out = manual.record(conn, str(data.get("case") or ""), str(data.get("result") or ""),
                                    str(data.get("notes") or ""), g.user.username, __version__)
        except EditError as exc:
            abort(exc.status, message=str(exc))
        with get_engine().begin() as conn:
            audit.record(conn, actor=g.user.username, action="selftest.manual_result", object_type="manual_test",
                         object_id=out["case"], details={"result": out["result"]})
        return out


@blp.route("/tests/manual/workbook")
class ManualWorkbook(MethodView):
    """/api/v1/admin/tests/manual/workbook: GET the manual tests as Excel, this site's results filled in."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self):
        """The manual tests as an Excel workbook with each step's newest result"""
        from ..testing import manual
        with store.engine().connect() as conn:
            data = manual.workbook(conn)
        return send_file(io.BytesIO(data), as_attachment=True, download_name="manual-tests.xlsx",
                         mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@blp.route("/tests/manual/pack")
class ManualPack(MethodView):
    """/api/v1/admin/tests/manual/pack: GET the whole manual test pack as a zip (test data, prompts, the workbook)."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self):
        """The manual test pack as a zip: its test data, prompts and the workbook with this site's results"""
        from ..testing import manual
        if not manual.pack_here():
            abort(404, message="The manual test pack is not here (manual-tests, mounted at /data/manual-tests).")
        with store.engine().connect() as conn:
            data = manual.pack_zip(conn)
        return send_file(io.BytesIO(data), as_attachment=True, download_name="manual-tests.zip", mimetype="application/zip")


@blp.route("/tests/manual/<string:case_id>")
class ManualCase(MethodView):
    """/api/v1/admin/tests/manual/{case_id}: GET one step's results, newest first."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self, case_id):
        """One manual test step's results, newest first"""
        from ..testing import manual
        with store.engine().connect() as conn:
            history = manual.history(conn, case_id)
        if not history and manual.pack_here() and case_id not in manual._ids(manual.cases()):
            # a step that is not in the pack and was never tested: not found (run 6: it answered 200, D1015)
            abort(404, message=f"No manual test step {case_id}: the steps are on System Admin > Self-test > Manual tests.")
        return {"case": case_id, "history": history}


@blp.route("/tests/full")
class FullTests(MethodView):
    """/api/v1/admin/tests/full: GET the full tests kept (D825), newest first, each step's outcome."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self):
        """The full tests kept (eax test full, D825), newest first: each step's title and outcome"""
        from ..testing import full_tests
        with store.engine().connect() as conn:
            return {"full_tests": full_tests.listing(conn, int(request.args.get("limit", 30) or 30))}


@blp.route("/tests/full/<int:full_id>")
class FullTest(MethodView):
    """/api/v1/admin/tests/full/<id>: GET one full test's summary: every step's card (D825)."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self, full_id):
        """One full test's summary (D825): each step's figures, its self-test run, whether its detailed files are there"""
        from ..testing import full_tests
        with store.engine().connect() as conn:
            f = full_tests.get(conn, full_id)
            run = store.run_row(conn, int(f["run_id"])) if f and f.get("run_id") else None
        if not f:
            abort(404, message="No such full test.")
        f["run"] = {k: (str(v) if k.endswith("_at") and v is not None else v) for k, v in (run or {}).items()
                    if k in ("id", "state", "folder", "files_deleted_at")} or None
        f["page"] = _run_file(f["folder"], "index.html") is not None
        return f


@blp.route("/tests/full/<int:full_id>/page")
class FullTestPage(MethodView):
    """/api/v1/admin/tests/full/<id>/page: GET its summary page (work/tests/full-<time>/index.html)."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self, full_id):
        """The full test's summary page, as written by eax test full (D825)"""
        from ..testing import full_tests
        with store.engine().connect() as conn:
            f = full_tests.get(conn, full_id)
        body = _run_file(f["folder"], "index.html") if f else None
        if body is None:
            abort(404, message="That full test's summary page is not there.")
        return Response(body, mimetype="text/html",
                        headers={"Content-Disposition": f'attachment; filename="full-test-{full_id}.html"'})


@blp.route("/tests/security")
class TestSecurity(MethodView):
    """/api/v1/admin/tests/security: GET the security trend (R5.17): failed and warnings per run and kind, the newest
    gate and the accepted findings with their reasons and dates."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self):
        """The security trend (R5.17): failed and warnings per run and kind, the newest gate and the accepted findings with
        their reasons and dates"""
        from datetime import date

        from .. import settings as st
        from ..testing import security_gate as sg
        with store.engine().connect() as conn:
            rows = [dict(r) for r in conn.execute(text("""
                SELECT x.run_id AS run, r.finished_at AS at, x.name, x.outcome FROM tests.test_results x
                  JOIN tests.test_runs r ON r.id = x.run_id
                 WHERE x.suite = 'security' AND x.run_id IN (SELECT run_id FROM tests.test_results WHERE suite = 'security'
                                                             GROUP BY run_id ORDER BY run_id DESC LIMIT 20)""")).mappings()]
            gate = conn.execute(text("SELECT run_id, outcome, detail FROM tests.test_results WHERE name = :n ORDER BY id DESC LIMIT 1"),
                                {"n": sg.GATE}).mappings().first()
        today = date.today().isoformat()
        return {"trend": [{**t, "at": t["at"].isoformat() if t["at"] else None} for t in sg.trend(rows)],
                "gate": dict(gate) if gate else None, "weekly": bool(st.values().get("security_test_weekly", True)),
                "accepted": [{**a, "expired": a["until"] < today} for a in sg.accepted()]}


@blp.route("/tests/performance")
class TestPerformance(MethodView):
    """/api/v1/admin/tests/performance: GET the benchmark's trend (R5.18): each operation's median per run of one
    data size, oldest first, and the baseline of each release."""
    @blp.doc(security=SECURITY, parameters=[{"in": "query", "name": "size", "schema": {"type": "string"}}])
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self):
        """The benchmark's trend (R5.18): each operation's median per run of one data size, oldest first, and the baseline
        of each release"""
        from ..testing import benchmark
        out = benchmark.trend(WORK_TESTS, request.args.get("size", ""))
        out["operations"] = [{"key": k, "label": label} for k, label, _p in benchmark.OPERATIONS] + [
            {"key": "add_elements", "label": "adding elements"}, {"key": "add_relationships", "label": "adding relationships"},
            {"key": "commit", "label": "a commit"}]
        out["margin"] = benchmark.MARGIN
        return out


@blp.route("/tests/coverage")
class TestCoverage(MethodView):
    """/api/v1/admin/tests/coverage: GET the code coverage over the last runs that kept it (?scope= one kind of run),
    oldest first, with the trend drawn."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self):
        """The code coverage over the last runs that kept it (?scope= one kind of run), oldest first, with the trend drawn"""
        from ..testing import coverage_view
        scope = request.args.get("scope")
        with store.engine().connect() as conn:
            points = coverage_view.trend(store.runs(conn, 200), _run_file, scope=scope)
        return {"trend": points, "chart": coverage_view.trend_svg(points), "goal": coverage_view.GOAL,
                "scopes": sorted({p["scope"] for p in points})}


@blp.route("/tests/<int:run_id>")
class TestRun(MethodView):
    """/api/v1/admin/tests/{run_id}: GET a run: its results (failures first; ?outcome=passed|failed|skipped|warning,
    ?suite=), its files, its fixtures; while it waits for a watching browser also its ticket and…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self, run_id):
        """A run: its results (failures first; ?outcome=passed|failed|skipped|warning, ?suite=), its files, its fixtures;
        while it waits for a watching browser also its ticket and the journeys to drive"""
        _tidy()
        with store.engine().connect() as conn:
            d = store.run_detail(conn, run_id, request.args.get("outcome", ""), request.args.get("suite", ""))
            if not d:
                abort(404, message=f"No self-test run {run_id}.")
            row = store.run_row(conn, run_id) or {}
            files, points = _coverage(conn, d["run"]["folder"])
        from ..testing import coverage_view
        d["coverage"] = {**files, "trend": points, "charts": coverage_view.charts(files, points),
                         "summary": coverage_view.summary_line(files), "negative_totals": coverage_view.negative_totals(files["negative"])}
        with get_engine().connect() as conn:          # the fixtures' sizes are in the repository
            d["fixtures"] = store.fixtures(conn, run_id, include_purged=True)
        b = row.get("browser") or {}
        if row.get("watch") and row.get("state") in store.OPEN and b.get("ticket") and not b.get("done"):
            d["browser"] = {"ticket": b["ticket"], "journeys": b.get("journeys") or [], "roles": sorted((b.get("tokens") or {}).keys()),
                            # the page sweep in this browser (D575): where it starts, what it skips, the run's own ids
                            "pages": b.get("pages") or [], "pages_skip": b.get("pages_skip") or {}, "scope": b.get("scope") or []}
        from .. import filestore
        if filestore.in_database() and d["run"]["folder"]:       # its files are in the store (R2.44, D635)
            pre = f"{d['run']['folder']}/"
            d["files"] = [x["name"][len(pre):] for x in filestore.listing("tests", pre)]
            return d
        folder = WORK_TESTS / d["run"]["folder"] if d["run"]["folder"] else None
        d["files"] = sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file()) if folder and folder.is_dir() else []
        return d


@blp.route("/tests/<int:run_id>/repeat")
class TestRepeat(MethodView):
    """/api/v1/admin/tests/{run_id}/repeat: POST runs the failed ones again (R2.36, D605) {warnings: false}: a new
    run of only the checks that failed in this run (and its warnings, if asked), as the same roles, in…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(202, Free)
    @require_auth("system.operate")
    def post(self, data, run_id):
        """Runs the failed ones again (R2.36, D605) {warnings: false}: a new run of only the checks that failed in this
        run (and its warnings, if asked), as the same roles, in fresh fixtures; its report shows each check then and now"""
        data = data or {}
        warnings = bool(data.get("warnings"))
        with get_engine().begin() as conn, store.tests(conn) as tc:
            busy = tc.execute(text("SELECT id FROM tests.test_runs WHERE state IN ('queued', 'running') "
                                   "AND queued_at > now() - interval '3 hours' ORDER BY id DESC LIMIT 1")).scalar()
            if busy:
                abort(409, message=f"Self-test {busy} is going on: stop it or wait for it to finish.")
            try:
                o = store.repeat_options(tc, run_id, warnings)
            except ValueError as exc:
                abort(404 if "No self-test" in str(exc) else 409, message=str(exc))
            new_id = store.create_run(tc, g.user.username, "web", o["suites"], level=o["level"], role=o["role"],
                                      area=o["area"], repeat_of=run_id, repeat_warnings=warnings)
            audit.record(conn, actor=g.user.username, action="selftest.started", object_type="test_run", object_id=str(new_id),
                         details={"repeat_of": run_id, "warnings": warnings, "checks": o["checks"]})
        body = {"run_id": new_id, "level": o["level"], "suites": o["suites"], "role": o["role"], "area": o["area"],
                "repeat": run_id, "warnings": warnings, "by": g.user.username}
        from ..testing import waiter
        if waiter.platform_managed():          # no Docker socket (R2.44): the always-on runner service takes it
            with store.engine().begin() as conn:
                store.set_state(conn, new_id, step=f"{waiter.WAITING} (the failed checks again)")
            return {"run_id": new_id, "checks": o["checks"],
                    "message": f"Queued: the {o['checks']} failed check(s) of self-test {run_id} again, by the test runner service."}
        try:
            _ops_raw("POST", "/tests/build", {"by": g.user.username, "then": body}, timeout=60)
            with store.engine().begin() as conn:
                store.set_state(conn, new_id, step="Preparing the test runner (seconds when it is current), then the failed checks again")
        except Exception as exc:  # noqa: BLE001 - the run is closed with the reason
            msg = _ops_message(exc)
            with store.engine().begin() as conn:
                store.set_state(conn, new_id, state="error", message=f"Could not start: {msg}")
            abort(503, message=f"The self-test could not start: {msg}")
        return {"run_id": new_id, "checks": o["checks"],
                "message": f"Running the {o['checks']} failed check(s) of self-test {run_id} again."}


@blp.route("/tests/<int:run_id>/live")
class TestLive(MethodView):
    """/api/v1/admin/tests/{run_id}/live: GET watching a run as it happens (R3.2): the step now running, the counts
    and how many are left, each check recorded since ?after=<result id>, every failure so far with its…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self, run_id):
        """Watching a run as it happens (R3.2): the step now running, the counts and how many are left, each check recorded
        since ?after=<result id>, every failure so far with its reason, and run.log from byte ?from= on"""
        from ..testing import live
        try:
            after, start = int(request.args.get("after") or 0), int(request.args.get("from") or 0)
        except ValueError:
            abort(400, message="Check what was sent: after and from are numbers.")
        _tidy()
        with store.engine().connect() as conn:
            s = live.snapshot(conn, run_id, after, start, live.file_log_reader(WORK_TESTS))
        if s is None:
            abort(404, message=f"No self-test run {run_id}.")
        return s


@blp.route("/tests/<int:run_id>/live-browser")
class TestLiveBrowser(MethodView):
    """/api/v1/admin/tests/{run_id}/live-browser: GET the Live browser panel's ask (R5.20): every browser of the
    running run watched for 30 seconds more (the one shown large, ?large=, at full rate); the tiles and the large…;
    POST {action: pause | step | continue}: a run started to be watched, paused after each step, stepped or let go."""
    @blp.doc(security=SECURITY, parameters=[{"in": "query", "name": "large", "schema": {"type": "string"}},
                                           {"in": "query", "name": "since", "schema": {"type": "integer"}}])
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self, run_id):
        """The Live browser panel's ask (R5.20): every browser of the running run watched for 30 seconds more (the one
        shown large, ?large=, at full rate); the tiles and the large one's newest frame when newer than ?since="""
        from ..testing import screencast
        with store.engine().begin() as conn:
            return screencast.view(conn, run_id, request.args.get("large", ""), int(request.args.get("since") or 0))

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def post(self, data, run_id):
        """{action: pause | step | continue}: a run started to be watched, paused after each step, stepped or let go"""
        from ..testing import screencast
        try:
            with store.engine().begin() as conn:
                return screencast.set_controls(conn, run_id, str((data or {}).get("action") or ""), g.user.username)
        except ValueError as exc:
            abort(400, message=str(exc))


@blp.route("/tests/<int:run_id>/stop")
class TestStop(MethodView):
    """/api/v1/admin/tests/{run_id}/stop: POST stops a running self-test: it ends at its next step, keeps what it
    found, and its tokens are revoked; one no one is running any more (its test runner was restarted or…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def post(self, run_id):
        """Stops a running self-test: it ends at its next step, keeps what it found, and its tokens are revoked; one no one is
        running any more (its test runner was restarted or removed) is closed as stopped at once (R2.64)"""
        if run_id in _tidy():
            return {"message": f"Self-test {run_id} is closed as stopped: its test runner was no longer running."}
        with get_engine().begin() as conn, store.tests(conn) as tc:
            if not store.ask_stop(tc, run_id, g.user.username):
                abort(409, message=f"Self-test {run_id} is not running.")
            audit.record(conn, actor=g.user.username, action="selftest.stopped", object_type="test_run", object_id=str(run_id))
        with contextlib.suppress(Exception):  # noqa: BLE001 - the runner also sees the request at its next step
            _ops_raw("POST", "/tests/stop", {"run_id": run_id, "by": g.user.username}, timeout=30)
        return {"message": "Stopping: it ends at its next step."}


@blp.route("/tests/<int:run_id>/browser")
class TestBrowser(MethodView):
    """/api/v1/admin/tests/{run_id}/browser: POST journeys watched in this browser {results: [{name, outcome, detail,
    ms, browser, screenshot: PNG base64}], done}."""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def post(self, data, run_id):
        """Journeys watched in this browser {results: [{name, outcome, detail, ms, browser, screenshot: PNG base64}], done}"""
        data = data or {}
        with store.engine().begin() as conn:
            row = store.run_row(conn, run_id)
            if not row or not row["watch"] or row["state"] not in store.OPEN:
                abort(409, message=f"Self-test {run_id} is not waiting for a browser.")
            for r in (data.get("results") or [])[:50]:
                shot = None
                if r.get("screenshot"):
                    try:
                        shot = base64.b64decode(str(r["screenshot"]).split(",")[-1], validate=True)[:3_000_000]
                    except (binascii.Error, ValueError):
                        shot = None
                outcome = r.get("outcome") if r.get("outcome") in store.OUTCOMES else "failed"
                nm = str(r.get("name") or "")[:300]
                nm = nm if nm.startswith(("page: ", "page sweep")) else f"journey: {nm}"   # the sweep names its own (D575)
                store.add_result(conn, run_id, "ui", nm, outcome,
                                 str(r.get("detail") or ""), int(r.get("ms") or 0), shot, "", "", "", str(r.get("browser") or "")[:200])
            if data.get("done"):
                store.set_browser(conn, run_id, {"done": True})
        return {"ok": True}


@blp.route("/tests/<int:run_id>/report")
class TestReport(MethodView):
    """/api/v1/admin/tests/{run_id}/report: GET the run's report: ?format=html (default; one page, screenshots
    inside) or xlsx (Excel)."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self, run_id):
        """The run's report: ?format=html (default; one page, screenshots inside) or xlsx (Excel)"""
        fmt = request.args.get("format", "html")
        with store.engine().connect() as conn:
            folder = conn.execute(text("SELECT folder FROM tests.test_runs WHERE id = :id"), {"id": run_id}).scalar()
            files, points = _coverage(conn, folder or "")
            try:
                if fmt == "xlsx":
                    return send_file(io.BytesIO(report.to_xlsx(conn, run_id, files, points)), as_attachment=True,
                                     download_name=f"self-test-{run_id}.xlsx",
                                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                body = report.to_html(conn, run_id, files, points)
            except KeyError:
                abort(404, message=f"No self-test run {run_id}.")
        return Response(body, mimetype="text/html", headers={"Content-Disposition": f'attachment; filename="self-test-{run_id}.html"'})


def story_zip(data: dict, read) -> bytes:
    """The story's material in one zip (D1026): story.json, captions.txt and each scene's picture, in order. read(name)
    gives a file of the run's story folder (bytes or None)."""
    import zipfile

    from ..testing import story
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("story.json", json.dumps(data, indent=1))
        z.writestr("captions.txt", story.captions(data))
        for part in data.get("parts", []):
            for e in part.get("scenes", []):
                shot = str(e.get("shot") or "")
                if not shot.startswith(f"{story.FOLDER}/") or ".." in shot:
                    continue
                png = read(shot)
                if png:
                    z.writestr(shot.split("/", 1)[1], png)
    return buf.getvalue()


@blp.route("/tests/<int:run_id>/story")
class TestStory(MethodView):
    """/api/v1/admin/tests/{run_id}/story: GET the run's story (D1026): ?format=json (default) its title, cast, parts,
    scenes and screens; ?format=zip its captions, pictures and story.json in one zip, for the video of the whole app."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self, run_id):
        """The run's story: its parts, scenes and screens (json), or its captions and pictures in one zip"""
        from ..testing import story
        with store.engine().connect() as conn:
            folder = conn.execute(text("SELECT folder FROM tests.test_runs WHERE id = :id"), {"id": run_id}).scalar()
        raw = _run_file(folder, f"{story.FOLDER}/{story.FILE}") if folder else None
        if not raw:
            abort(404, message=f"Run {run_id} has no story kept: only the newest story's pictures and video are kept (D1036); "
                               "the story runs in the full test (or eax test story).")
        try:
            data = json.loads(raw)
        except ValueError:
            abort(404, message=f"Run {run_id}'s story could not be read.")
        if request.args.get("format") == "zip":
            return send_file(io.BytesIO(story_zip(data, lambda name: _run_file(folder, name))), mimetype="application/zip",
                             as_attachment=True, download_name=f"self-test-{run_id}-story.zip")
        return {"run": run_id, **data}


@blp.route("/tests/story/plan")
class TestStoryPlan(MethodView):
    """/api/v1/admin/tests/story/plan: GET the story as it will be told, before any run (D1029): its parts and scenes,
    each "planned", in the same shape as a run's story."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self):
        """The story's parts and scenes, as planned"""
        from ..testing import story
        return story.plan()


def scenario_counts(rows: list[dict]) -> dict:
    """How many scenarios, positive, negative, and each outcome (D1029)."""
    out = {"scenarios": len(rows), "positive": 0, "negative": 0}
    for r in rows:
        out[r["kind"]] = out.get(r["kind"], 0) + 1
        out[r["outcome"]] = out.get(r["outcome"], 0) + 1
    return out


def scenarios_of_run(conn, run_arg) -> dict:
    """Every API scenario and how each went in a run (D1029): run_arg is ?run= (a run's number), or empty for the latest
    finished run that had the api-scenario suite; with none, every scenario is "not run". ValueError: run_arg is not a
    number; LookupError: no such run."""
    from ..testing import api_scenarios
    try:
        want = int(run_arg or 0)
    except (TypeError, ValueError):
        raise ValueError("Choose a run by its number, as History lists them (for example ?run=12).") from None
    if not want:
        want = conn.execute(text(
            "SELECT id FROM tests.test_runs WHERE :s = ANY(suites) AND state NOT IN ('queued', 'running') "
            "ORDER BY id DESC LIMIT 1"), {"s": api_scenarios.SUITE}).scalar() or 0
    elif not conn.execute(text("SELECT 1 FROM tests.test_runs WHERE id = :id"), {"id": want}).first():
        raise LookupError(f"No run {want}: choose one of the runs History lists.")
    rows = conn.execute(text(
        "SELECT name, outcome, detail, duration_ms FROM tests.test_results WHERE run_id = :id AND suite = :s "
        "ORDER BY id"), {"id": want, "s": api_scenarios.SUITE}).mappings().all() if want else []
    got = {api_scenarios.result_id(r["name"]): {"outcome": r["outcome"], "detail": r["detail"], "ms": r["duration_ms"]}
           for r in rows}                          # a repeat's later row wins
    scenarios = api_scenarios.overview(got)
    return {"run": want or None, "scenarios": scenarios, "counts": scenario_counts(scenarios)}


@blp.route("/tests/api-scenarios")
class TestApiScenarios(MethodView):
    """/api/v1/admin/tests/api-scenarios: GET every API scenario (D1029), each with how it went in a run: ?run=<id>, or
    the latest finished run that had the api-scenario suite; with no such run, every scenario is "not run"."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self):
        """Every API scenario and how each went in a run"""
        with store.engine().connect() as conn:
            try:
                return scenarios_of_run(conn, request.args.get("run"))
            except ValueError as e:
                abort(422, message=str(e))
            except LookupError as e:
                abort(404, message=str(e))


@blp.route("/tests/<int:run_id>/screenshot/<int:result_id>")
class TestScreenshot(MethodView):
    """/api/v1/admin/tests/{run_id}/screenshot/{result_id}: GET a failed browser journey's screenshot (PNG)."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self, run_id, result_id):
        """A failed browser journey's screenshot (PNG)"""
        with store.engine().connect() as conn:
            ok = conn.execute(text("SELECT 1 FROM tests.test_results WHERE id = :r AND run_id = :run"),
                              {"r": result_id, "run": run_id}).first()
            png = store.screenshot(conn, result_id) if ok else None
        if not png:
            abort(404, message="No screenshot.")
        return send_file(io.BytesIO(png), mimetype="image/png", download_name=f"self-test-{run_id}-{result_id}.png")


@blp.route("/tests/<int:run_id>/files/<path:name>")
class TestFile(MethodView):
    """/api/v1/admin/tests/{run_id}/files/{name}: GET a file of the run from work/tests/<folder>: run.log, a failed
    journey's video, the ZAP and Trivy reports."""
    @blp.doc(security=SECURITY)
    @require_auth("system.operate")
    def get(self, run_id, name):
        """A file of the run from work/tests/<folder>: run.log, a failed journey's video, the ZAP and Trivy reports"""
        with store.engine().connect() as conn:
            folder = conn.execute(text("SELECT folder FROM tests.test_runs WHERE id = :id"), {"id": run_id}).scalar()
        if not folder:
            abort(404, message=f"No files for self-test run {run_id}.")
        from .. import filestore
        if filestore.in_database():                  # no local file system: the run's files are in the store (R2.44)
            try:
                data = filestore.get("tests", f"{folder}/{name}")
            except ValueError:
                data = None
            if data is None:
                abort(404, message="No such file in this run.")
            return send_file(io.BytesIO(data), mimetype=filestore.kind_of(name), as_attachment=True,
                             download_name=name.rsplit("/", 1)[-1])
        base = (WORK_TESTS / folder).resolve()
        path = (base / name).resolve()
        if base not in path.parents or not path.is_file():
            abort(404, message="No such file in this run.")
        return send_file(path, as_attachment=True)


@blp.route("/tests/fixtures")
class Fixtures(MethodView):
    """/api/v1/admin/tests/fixtures: GET every self-test fixture still there (models, projects, service accounts,
    credentials), with its run, kind, name, when it was made and its size (?run=<id> for one run…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self):
        """Every self-test fixture still there (models, projects, service accounts, credentials), with its run, kind,
        name, when it was made and its size (?run=<id> for one run; ?purged=1 for those already purged too)"""
        run = request.args.get("run")
        with get_engine().connect() as conn:
            return {"fixtures": store.fixtures(conn, int(run) if run else None, request.args.get("purged") == "1")}


@blp.route("/tests/fixtures/purge")
class FixturesPurge(MethodView):
    """/api/v1/admin/tests/fixtures/purge: POST purges self-test fixtures, for good (cannot be undone) {runs: [ids]
    or "all", fixtures: [fixture ids] (or every fixture of those runs), confirm: "DELETE"}: a background…"""
    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(202, Free)
    @require_auth("system.operate")
    def post(self, data):
        """Purges self-test fixtures, for good (cannot be undone) {runs: [ids] or "all", fixtures: [fixture ids] (or every
        fixture of those runs), confirm: "DELETE"}: a background task, run by run; only what each run recorded.
        {dry_run: true}: what would be removed (each fixture, its run, and a model's entities, relationships and history
        versions), at once; nothing is deleted and no confirm is needed (R2.11)"""
        data = data or {}
        if data.get("dry_run"):
            with store.engine().connect() as conn:
                if data.get("runs") == "all":
                    runs = [r[0] for r in conn.execute(text("SELECT DISTINCT run_id FROM tests.test_fixtures "
                                                            "WHERE purged_at IS NULL ORDER BY run_id")).all()]
                else:
                    runs = sorted({int(x) for x in data.get("runs") or []})
                picked = {int(x) for x in data.get("fixtures") or []}
                if picked:
                    runs = sorted(set(runs) | {r[0] for r in conn.execute(text(
                        "SELECT DISTINCT run_id FROM tests.test_fixtures WHERE id = ANY(:i)"), {"i": list(picked)}).all()})
            from ..testing import fixtures as fx
            with get_engine().connect() as conn:
                p = fx.preview(conn, runs)
            if picked:
                p["fixtures"] = [f for f in p["fixtures"] if f["id"] in picked]
            return {"dry_run": True, **p, "text": fx.preview_text(p)}
        if data.get("confirm") != "DELETE":
            abort(400, message='Type DELETE to confirm: the fixtures are removed for good and cannot be brought back.')
        with store.engine().connect() as conn:
            if data.get("runs") == "all":
                runs = [r[0] for r in conn.execute(text(
                    "SELECT DISTINCT run_id FROM tests.test_fixtures WHERE purged_at IS NULL ORDER BY run_id")).all()]
            else:
                runs = sorted({int(x) for x in data.get("runs") or []})
            picked = [int(x) for x in data.get("fixtures") or []]
            if picked:
                runs = sorted(set(runs) | {r[0] for r in conn.execute(text(
                    "SELECT DISTINCT run_id FROM tests.test_fixtures WHERE id = ANY(:i)"), {"i": picked}).all()})
            busy = conn.execute(text("SELECT id FROM tests.test_runs WHERE id = ANY(:r) AND state IN ('queued', 'running')"),
                                {"r": runs}).scalar()
        if not runs:
            abort(400, message="Choose fixtures or runs to purge.")
        if busy:
            abort(409, message=f"Self-test {busy} is still running: stop it or let it finish first.")
        from .sheets import _task
        return {"task": _task("selftest.purge", None, f"Purge the fixtures of self-test run(s) {', '.join(map(str, runs))}",
                              {"runs": runs, "fixtures": picked})}


@blp.route("/scaling")
class Scaling(MethodView):
    """/api/v1/admin/scaling: GET the scaling rules of the API and job servers (fixed or by rules: fewest and most
    servers, people per server, CPU up and down, minutes, cool-down), the load seen and the…; PUT saves the scaling
    rules {settings: {EAX_SCALE_MODE: fixed|auto, EAX_SCALE_MIN, ...}} in the config file (a dated copy first); in
    auto mode the operations helper applies…"""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def get(self):
        """The scaling rules of the API and job servers (fixed or by rules: fewest and most servers, people per server,
        CPU up and down, minutes, cool-down), the load seen and the decisions taken (D526)"""
        return _ops("GET", "/scaling", timeout=30)

    @blp.doc(security=SECURITY)
    @blp.arguments(FreeIn)
    @blp.response(200, Free)
    @require_auth("system.operate")
    def put(self, data):
        """Saves the scaling rules {settings: {EAX_SCALE_MODE: fixed|auto, EAX_SCALE_MIN, ...}} in the config file (a dated
        copy first); in auto mode the operations helper applies them every minute"""
        settings = (data or {}).get("settings") or {}
        if not isinstance(settings, dict):
            abort(400, message="Check what was sent: settings is an object of EAX_SCALE_* values.")
        with get_engine().begin() as conn:
            audit.record(conn, actor=g.user.username, action="system.scaling", object_type="system", object_id="api",
                         details={"settings": settings})
        return _ops("POST", "/scaling", {"settings": settings, "by": g.user.username}, timeout=30)


@blp.route("/scaling/load")
class ScalingLoad(MethodView):
    """/api/v1/admin/scaling/load: GET for the operations helper only (its X-Ops-Token): how many people the API has
    seen in the last 15 minutes."""
    @blp.doc(security=SECURITY)
    @blp.response(200, Free)
    def get(self):
        """For the operations helper only (its X-Ops-Token): how many people the API has seen in the last 15 minutes"""
        import hmac
        token = os.environ.get("EAX_OPS_TOKEN", "")
        if not token or not hmac.compare_digest(request.headers.get("X-Ops-Token", ""), token):
            abort(401, message="For the operations helper only.")
        with get_engine().connect() as conn:
            n = conn.execute(text("SELECT count(*) FROM core.known_users WHERE seen_at > now() - interval '15 minutes'")).scalar()
        return {"people": int(n or 0), "window_minutes": 15}


def _test_commands() -> dict:
    """The `eax test` entry of the shared command-line help (eaxcli/help.txt, mounted read-only like the documents), for
    the Self-test page's "From the command line" section: generated from the help, so it never drifts from it (D578)."""
    from .. import shipped_docs
    base = shipped_docs.root()
    for f in (base / "eaxcli" / "help.txt", base / "help.txt"):
        if f.is_file():
            return store.test_entry(f.read_text(encoding="utf-8"))
    return {"syntax": "", "summary": "", "options": [], "examples": []}

