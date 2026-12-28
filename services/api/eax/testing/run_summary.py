"""A self-test run's summary, kept in its row (tests.test_runs.summary) and as summary.json in its folder (D825; owner,
21 Nov 2026: "We also need the ability to only keep summary in a DB table or something and delete detailed result
files form UI or command line").

The summary is what the full test's summary page shows of the run once its detailed files are gone: the counts, the
functional health and why, the code coverage (this run, the unit tests, joined, against the goal), the security gate's
counts, the attack test's tools and findings, and the API's response times (D1305). It is small (a few kilobytes) and made from what the run already
wrote; nothing is measured again. Pure functions, apart from save()."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from sqlalchemy import text

FILE = "summary.json"
SEVERITIES = ("critical", "high", "medium", "low", "info")
ATTACK_SOURCES = ("zap-full", "schemathesis", "nuclei", "semgrep", "gitleaks")


def _load(folder: Path | None, name: str) -> dict | None:
    if folder is None:
        return None
    try:
        got = json.loads((folder / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return got if isinstance(got, dict) else None


def _num(v: Any) -> float | None:
    try:
        return None if v is None else round(float(v), 1)
    except (TypeError, ValueError):
        return None


def coverage(c: dict | None) -> dict | None:
    """The coverage figures only (never which lines ran)."""
    if not c or c.get("percent") is None:
        return None
    return {"percent": _num(c.get("percent")), "live": _num(c.get("live")), "unit": _num(c.get("unit")),
            "goal": _num(c.get("goal")), "lines": int(c.get("lines") or 0), "run": int(c.get("run") or 0),
            "joined": bool(c.get("joined")),
            # the goal's own figure (eax/api, D923); percent stays all the server's code, shown beside it
            "api": _num(c.get("goal_percent")), "api_lines": int(c.get("goal_lines") or 0),
            "api_run": int(c.get("goal_run") or 0), "api_left_out": int(c.get("goal_left_out_lines") or 0),
            "jobs": _num(c.get("jobs_percent")), "jobs_lines": int(c.get("jobs_lines") or 0),
            "jobs_run": int(c.get("jobs_run") or 0), "risky": bool(c.get("risky"))}


def _screens(got: dict | None) -> dict | None:
    from . import screen_coverage
    return screen_coverage.summary(got)


def security(found: dict | None) -> dict | None:
    """The gate's counts from security-findings.json: failing, accepted, expired, no fix yet, new; by source and
    severity."""
    if not found:
        return None
    gate = found.get("gate") or {}
    by: dict[str, dict[str, int]] = {}
    for f in found.get("findings") or []:
        src, sev = str(f.get("source") or "?"), str(f.get("severity") or "info").lower()
        by.setdefault(src, {}).setdefault(sev, 0)
        by[src][sev] += 1
    n = lambda k: len(gate.get(k) or [])  # noqa: E731
    return {"findings": len(found.get("findings") or []), "failing": n("failing"), "accepted": n("accepted"),
            "expired": n("expired"), "no_fix": n("no_fix"), "new": len(found.get("new") or []), "by_source": by}


def attack(tools: dict | None, sec: dict | None) -> dict | None:
    """The attack test's scanners (each one's image, whether it was brought up to date) and their findings."""
    if not tools:
        return None
    out = {"tools": {name: {"pulled": bool(t.get("pulled")), "present": bool(t.get("present")),
                            "created": str(t.get("created") or "")[:25], "note": str(t.get("note") or "")[:120]}
                     for name, t in (tools.get("tools") or {}).items()}}
    by = (sec or {}).get("by_source") or {}
    out["findings"] = {s: by[s] for s in ATTACK_SOURCES if s in by}
    return out


def mcp(results: list[dict]) -> dict | None:
    """The MCP suite's checks, for a card of their own on the full test's summary page (owner, 22 Nov 2026, 14:12: "they
    should have there own cards"): the counts, and each check with its outcome (failures first)."""
    rows = [r for r in results if r.get("suite") == "mcp"]
    if not rows:
        return None
    count = {k: sum(1 for r in rows if r.get("outcome") == k) for k in ("passed", "failed", "warning", "skipped")}
    return {**count, "checks": [{"name": str(r.get("name") or "").removeprefix("mcp: ")[:120], "outcome": r.get("outcome"),
                                 "detail": str(r.get("detail") or "")[:200]} for r in rows][:400]}


def tutorials(results: list[dict]) -> dict | None:
    """The tutorials suite's checks, for a card of their own on the full test's summary page (owner, 8 Dec 2026, 21:15:
    "add the results into a new tile"; D1131): the counts, and each check with its outcome."""
    rows = [r for r in results if r.get("suite") == "tutorials"]
    if not rows:
        return None
    count = {k: sum(1 for r in rows if r.get("outcome") == k) for k in ("passed", "failed", "warning", "skipped")}
    return {**count, "checks": [{"name": str(r.get("name") or "").removeprefix("tutorial: ")[:120], "outcome": r.get("outcome"),
                                 "detail": str(r.get("detail") or "")[:200]} for r in rows][:600]}


# the API's response times (owner, 27 Dec 2026, 16:26: "Yes add api response time to card"; D1305): from the times the API
# checks already record, never measured again. A check named "GET /api/v1/x: every test role" made one call a role (its
# detail lists each role's answer code); a check refused before it reached the work (no token, no role) is kept apart
API_CALL = re.compile(r"^(GET|POST|PUT|PATCH|DELETE) (/[^\s:]+):")
REFUSED = ("without a token", "refused without a global role")
API_SUITES = ("api", "api-scenario")


def _pct(xs: list[float], p: float) -> int:
    xs = sorted(xs)
    return int(round(xs[min(len(xs) - 1, int(len(xs) * p))])) if xs else 0


def api_times(rows: list[dict]) -> dict | None:
    """The API's response times from a run's API checks: per call, the typical (median), the average, the 95th
    percentile and the slowest; by method; the ten slowest endpoints (their average per call); and the refused calls'
    typical time apart. None without API checks."""
    real: list[float] = []
    refused: list[float] = []
    by_method: dict[str, list[float]] = {}
    by_endpoint: dict[str, list[float]] = {}
    checks = calls = 0
    for r in rows:
        m = API_CALL.match(str(r.get("name") or ""))
        ms = r.get("duration_ms")
        if not m or r.get("suite") not in API_SUITES or r.get("outcome") not in ("passed", "warning") or not ms or ms <= 0:
            continue
        name = str(r.get("name") or "")
        n = len(re.findall(r"\b[1-5]\d\d\b", str(r.get("detail") or ""))) if "every test role" in name else 1
        n = max(1, n)
        per = float(ms) / n
        checks += 1
        calls += n
        if any(x in name for x in REFUSED):
            refused.append(per)
            continue
        real.append(per)
        by_method.setdefault(m.group(1), []).append(per)
        by_endpoint.setdefault(f"{m.group(1)} {m.group(2)}", []).append(per)
    if not real and not refused:
        return None
    slow = sorted(((k, sum(v) / len(v)) for k, v in by_endpoint.items()), key=lambda kv: -kv[1])[:10]
    return {"checks": checks, "calls": calls, "endpoints": len(by_endpoint),
            "median_ms": _pct(real, 0.5), "mean_ms": int(round(sum(real) / len(real))) if real else 0,
            "p95_ms": _pct(real, 0.95), "max_ms": int(round(max(real))) if real else 0,
            "by_method": {k: {"median_ms": _pct(v, 0.5), "checks": len(v)} for k, v in sorted(by_method.items())},
            "slowest": [{"endpoint": k[:160], "ms": int(round(v))} for k, v in slow],
            "refused_median_ms": _pct(refused, 0.5), "refused_calls": len(refused)}


def api_rows(conn, run_id: int) -> list[dict]:
    """A run's API checks with their times (the run's summary reads no other result rows)."""
    return [dict(r) for r in conn.execute(text("""SELECT suite, name, outcome, detail, duration_ms FROM tests.test_results
                                                   WHERE run_id = :id AND suite IN ('api', 'api-scenario')"""),
                                          {"id": run_id}).mappings().all()]


def make(detail: dict, folder: Path | None, times: dict | None = None) -> dict[str, Any]:
    """The summary of a finished run from store.run_detail() and its folder's files."""
    run, hs, t = detail.get("run") or {}, detail.get("health") or {}, detail.get("tally") or {}
    sec = security(_load(folder, "security-findings.json"))
    return {
        "run": run.get("id"), "folder": run.get("folder") or "", "state": run.get("state") or "",
        "suites": list(run.get("suites") or []), "level": run.get("level") or "", "version": run.get("version") or "",
        "started_at": str(run.get("started_at") or "")[:19], "finished_at": str(run.get("finished_at") or "")[:19],
        "tally": {k: int(t.get(k) or 0) for k in ("passed", "failed", "warning", "skipped")},
        "health": hs.get("health") or "", "reason": str(hs.get("reason") or "")[:400],
        "by_suite": {s: {k: int(v.get(k) or 0) for k in ("passed", "failed", "warning", "skipped")}
                     for s, v in (hs.get("suites") or {}).items()},
        "mcp": mcp(detail.get("results") or []),
        "tutorials": tutorials(detail.get("results") or []),
        "coverage": coverage(_load(folder, "coverage.json")),
        "screens": _screens(_load(folder, "screens-coverage.json")),   # by the journeys (R14.5.1, D924)
        "security": sec,
        "attack": attack(_load(folder, "attack-tools.json"), sec),
        "api_times": times,                                            # the API's response times (D1305)
    }


def save(conn, run_id: int, summary: dict, folder: Path | None) -> None:
    """Kept in the run's row and, when the folder is there, as summary.json beside the report."""
    conn.execute(text("UPDATE tests.test_runs SET summary = CAST(:s AS jsonb) WHERE id = :id"),
                 {"s": json.dumps(summary, default=str), "id": run_id})
    if folder is not None and folder.is_dir():
        (folder / FILE).write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
