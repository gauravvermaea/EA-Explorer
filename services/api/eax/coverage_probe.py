"""Code coverage of the API while it is tested (D642; owner, 13 Nov 2026: "In testing can we get code coverage? If so
then build it").

  EAX_COVERAGE=on      each API worker, each job runner and the MCP server (D810) measures which lines of EA Explorer's
                       own code run (coverage.py), from its start,
                       saved every 30 seconds into EAX_COVERAGE_DIR (default /tmp/eax-coverage, in the container)
  off (default)        nothing is measured; it costs nothing
  work/coverage-on     asked for one test (D1231; owner, 18 Dec 2026, 18:23: "Have full test and code coverage as an
                       option so that we enable it when needed"): eax test ... --coverage writes it and restarts the API,
                       which then measures from its start as if EAX_COVERAGE were on; taken away when the test ends

The self-test reads the report at its end (GET /api/v1/admin/coverage): the share of lines run, by file and by area, and
keeps it in its run's folder (coverage.json and coverage.html) and as a result line. Measured since the API started, so
after `eax clean-restart` and one full self-test it is that test's coverage. Measuring slows the API a little (about a
fifth): on for test installations (the laptop template), off on servers.

The unit tests are measured too (R8.1, D807; owner, 20 Nov 2026: "Both combined"): eax dev check runs them with pytest
--cov over the same code and keeps which lines ran in work/tests/unit-coverage.json; the self-test then joins the two,
line by line (combine): a line counts when either the live run or the unit tests ran it. Goal: 90% (D802).
"""

from __future__ import annotations

import atexit
import contextlib
import os
import re
import shutil
import tempfile
import threading
import time
from pathlib import Path

ON = ("on", "1", "true", "yes")
PACKAGE = str(Path(__file__).resolve().parent)
SWITCH = "/eax-work/coverage-on"        # work/coverage-on as the API container sees it (D1231)
REFUSE = "/eax-work/coverage-off"       # work/coverage-off: a test ran with --no-coverage (D1232)
_cov: dict = {"c": None}


def asked() -> bool:
    """Whether a test asked for coverage (eax test ... --coverage wrote work/coverage-on, D1231)."""
    try:
        return Path(os.environ.get("EAX_COVERAGE_SWITCH") or SWITCH).is_file()
    except OSError:
        return False


def refused() -> bool:
    """Whether a test switched coverage off (eax test ... --no-coverage wrote work/coverage-off, D1232)."""
    try:
        return Path(os.environ.get("EAX_COVERAGE_OFF_SWITCH") or REFUSE).is_file()
    except OSError:
        return False


def enabled() -> bool:
    """Whether code coverage is measured: EAX_COVERAGE on, or a test asked for it (D1231), unless a test switched it off
    (--no-coverage, D1232); a process that started measuring keeps saying so until it stops."""
    if _cov["c"] is not None:
        return True
    return ((os.environ.get("EAX_COVERAGE") or "off").strip().lower() in ON or asked()) and not refused()


def folder() -> Path:
    """Where coverage data is written."""
    # the system's temporary folder (/tmp in the containers), not a fixed /tmp (Bandit B108, D912)
    return Path(os.environ.get("EAX_COVERAGE_DIR") or Path(tempfile.gettempdir()) / "eax-coverage")


def start() -> bool:
    """In each process before EA Explorer's modules are imported (eax/wsgi.py, eax/jobs.py for the job runners,
    eax/mcp_server.py; D810: they had shown 0% for the job and MCP code the self-test runs). Once per process: True
    when it started measuring here."""
    if not enabled() or _cov["c"] is not None:
        return False
    try:
        import coverage
    except ImportError:
        return False
    current = getattr(coverage.Coverage, "current", None)
    if current is not None and current() is not None:
        # something is measuring this process already (the unit tests' pytest --cov imports eax.jobs and
        # eax.mcp_server): a second measurer clashed with it and ended the dev check of 21 Nov 2026 in an error, its
        # coverage unsaved, and slowed the tests (R12 fix)
        return False
    folder().mkdir(parents=True, exist_ok=True)
    c = coverage.Coverage(data_file=str(folder() / ".coverage"), data_suffix=True, source=[PACKAGE],
                          omit=[f"{PACKAGE}/testing/*"])
    c.start()
    _cov["c"] = c

    def keep():
        while True:
            time.sleep(30)
            save()
    threading.Thread(target=keep, daemon=True, name="eax-coverage").start()
    atexit.register(save)
    return True


def save() -> None:
    """Writes the coverage measured so far."""
    c = _cov["c"]
    if c is not None:
        with contextlib.suppress(Exception):  # noqa: BLE001 - a measurement never breaks a request
            c.save()


def area_of(path: str) -> str:
    """eax/api/models.py -> api; eax/repository.py -> core; eax/testing/... is left out."""
    rel = path.split("eax/", 1)[-1]
    return rel.split("/", 1)[0] if "/" in rel else "core"


_OURS = re.compile(r"(?:^|/)eax/(.+)$")


def ours(name: str) -> str | None:
    """eax/<path> for a file of the eax package wherever it was measured (/app/eax/..., eax/... in the test runner's
    copy); None for anything else (25 Nov 2026: the unit tests' copies of eaxcli in pytest's own folders,
    /tmp/pytest-of-eax/pytest-0/..., and the runner's /tmp/repo/eaxcli were counted as 8,689 lines of "our code", most of
    them not run) and for the tests' own code (eax/testing)."""
    m = _OURS.search((name or "").replace("\\", "/"))
    if not m or m.group(1).startswith("testing/"):
        return None
    return "eax/" + m.group(1)


def summarise(files: dict) -> dict:
    """A coverage.py JSON report's files -> the totals, each area and the files least covered."""
    rows = []
    for name, f in files.items():
        s = f.get("summary") or {}
        n, hit = int(s.get("num_statements") or 0), int(s.get("covered_lines") or 0)
        short = ours(name)
        if not n or short is None:
            continue
        row = {"file": short, "lines": n, "run": hit, "percent": round(hit / n * 100, 1)}
        if "executed_lines" in f:                               # which lines (D807): to join with the unit tests'
            row["ran"] = sorted(f.get("executed_lines") or [])
            row["statements"] = sorted(set(row["ran"]) | set(f.get("missing_lines") or []))
        rows.append(row)
    out = _totals(rows)
    out.update(on=True, at=time.time())
    return out


def _totals(rows: list[dict]) -> dict:
    areas: dict = {}
    run = total = 0
    for r in rows:
        a = areas.setdefault(area_of(r["file"]), {"area": area_of(r["file"]), "lines": 0, "run": 0})
        a["lines"] += r["lines"]
        a["run"] += r["run"]
        run += r["run"]
        total += r["lines"]
    for a in areas.values():
        a["percent"] = round(a["run"] / a["lines"] * 100, 1) if a["lines"] else 0.0
    rows.sort(key=lambda r: (r["percent"], -r["lines"]))
    return {"percent": round(run / total * 100, 1) if total else 0.0, "lines": total, "run": run,
            "areas": sorted(areas.values(), key=lambda a: a["percent"]), "files": rows}


def combine(live: dict, unit: dict) -> dict:
    """The live run's coverage joined with the unit tests' (D807): for each file a line counts when either ran it. A file
    is joined only when both measured the same version of it (the same statements); otherwise the live run's figure
    stands and the file is named under "not_joined". Files only one of them measured are taken as they are."""
    units = {r["file"]: r for r in unit.get("files") or []}
    rows, joined, not_joined = [], 0, []
    for r in live.get("files") or []:
        u = units.pop(r["file"], None)
        row = dict(r)
        if u is not None and r.get("statements") and r.get("statements") == u.get("statements"):
            ran = sorted(set(r.get("ran") or []) | set(u.get("ran") or []))
            row.update(ran=ran, run=len(ran), percent=round(len(ran) / r["lines"] * 100, 1) if r["lines"] else 0.0)
            joined += 1
        elif u is not None:
            not_joined.append(r["file"])
        rows.append(row)
    rows += [dict(u) for u in units.values()]          # code the live run never loaded but the unit tests did
    out = _totals(rows)
    out.update(on=True, at=time.time(), live=live.get("percent"), unit=unit.get("percent"), joined=joined,
               not_joined=not_joined)
    return out


REPORT_SECONDS = 120              # a report is kept this long: combining every worker's data takes a minute or more
MAKING_STALE = 600                # a report being made this long is taken to have stopped (its worker restarted)
_report: dict = {"at": 0.0, "out": None}
_report_lock = threading.Lock()


def _kept() -> Path:
    return folder() / "report.json"


def _making() -> Path:
    return folder() / "report.making"


def _read_kept() -> dict | None:
    """The last report made by any worker (kept in the coverage folder, which every worker shares); None if there is
    none or it cannot be read."""
    import json
    try:
        return json.loads(_kept().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _keep(out: dict) -> None:
    import json
    f = _kept()
    tmp = f.with_name(f"report.{os.getpid()}.tmp")
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps({**out, "made_at": time.time()}), encoding="utf-8")
        tmp.replace(f)
    except OSError:
        tmp.unlink(missing_ok=True)


def _claim() -> bool:
    """Whether this worker makes the report now: one at a time across every worker (a marker file), a marker left by a
    worker that stopped mid-way is taken over after MAKING_STALE seconds."""
    m = _making()
    try:
        m.parent.mkdir(parents=True, exist_ok=True)
        if m.exists() and time.time() - m.stat().st_mtime > MAKING_STALE:
            m.unlink(missing_ok=True)
        fd = os.open(m, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
        return True
    except OSError:
        return False


def _make_and_keep() -> dict:
    try:
        out = _build()
        if out.get("percent") is not None:
            _keep(out)
            _report.update(at=time.time(), out=out)
        return out
    finally:
        _making().unlink(missing_ok=True)


def report(fresh: bool = False, background=None) -> dict:
    """Every worker's measurement so far, combined, as a summary (the workers' own files are kept).

    fresh: made now and answered when made (the self-test's own reading at its end, given 3 minutes).
    Otherwise it answers at once (D1152; the full test of 10 Dec 2026: "GET /api/v1/admin/coverage: every test role:
    super-admin: no answer; it-admin: no answer"): combining every worker's data now takes longer than the minute a call
    is given, and each API worker kept its own copy, so a role answered by another worker made it again. The last report
    any worker made (kept in the shared coverage folder) is answered while it is younger than REPORT_SECONDS; when it is
    older, or there is none, a new one is made in the background (one at a time across the workers) and the answer says
    so: the last one with "being_made", or none yet with "making"."""
    if not enabled():
        return _build()
    if fresh:
        with _report_lock:
            return _make_and_keep() if _claim() else _wait_for_another()
    kept = _read_kept()
    age = time.time() - float(kept.get("made_at") or 0) if kept else None
    if kept is not None and age is not None and age < REPORT_SECONDS:
        return {**kept, "made_seconds_ago": int(age)}
    making = _claim()
    if making:
        start = background or (lambda fn: threading.Thread(target=fn, name="eax-coverage-report", daemon=True).start())
        start(_make_and_keep)
    if kept is not None:
        return {**kept, "made_seconds_ago": int(age or 0), "being_made": True}
    return {"on": True, "percent": None, "making": True,
            "why": "The coverage report is being made now (a minute or more): ask again shortly."}


def _wait_for_another(seconds: float = 170.0, step: float = 2.0) -> dict:
    """fresh, while another worker is making one: its report when it is done (the self-test's reading never makes a
    second one at the same time)."""
    end = time.time() + seconds
    while time.time() < end and _making().exists():
        time.sleep(step)
    kept = _read_kept()
    if kept is not None and time.time() - float(kept.get("made_at") or 0) < seconds + 10:
        return {**kept, "made_seconds_ago": int(time.time() - float(kept.get("made_at") or 0))}
    return _make_and_keep() if _claim() else {"on": True, "percent": None,
                                               "why": "Another worker is still making the coverage report."}


def _build() -> dict:
    """The report made now."""
    if not enabled():
        return {"on": False, "why": "Code coverage is off: the test ran with --no-coverage, or EAX_COVERAGE=off in the "
                                    "config file (set EAX_COVERAGE=on to measure; D1232)."}
    try:
        import coverage
    except ImportError:
        return {"on": False, "why": "coverage.py is not installed in this image."}
    save()
    work = Path(tempfile.mkdtemp(prefix="eax-cov-"))
    try:
        for f in folder().glob(".coverage*"):
            shutil.copy(f, work / f.name)
        c = coverage.Coverage(data_file=str(work / ".coverage"))
        c.combine([str(work)], keep=False)
        c.save()
        out = work / "coverage.json"
        c.json_report(outfile=str(out), ignore_errors=True)
        import json
        return summarise(json.loads(out.read_text(encoding="utf-8")).get("files") or {})
    except Exception as exc:  # noqa: BLE001 - no data yet (nothing run since the start)
        return {"on": True, "percent": None, "why": f"No coverage data yet ({exc})."}
    finally:
        shutil.rmtree(work, ignore_errors=True)
