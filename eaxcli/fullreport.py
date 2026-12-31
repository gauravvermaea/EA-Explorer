"""The full test's summary page (D825; owner, 21 Nov 2026: "Please add them in one summary page for anyone to check").

At the end of eax test full every step's own result files are read (nothing is run again) and one page is written,
work/tests/full-<time>/index.html, with its figures in summary.json beside it, kept in the database too (eax test
summary; System admin > Self-test > Summary). One card a step:

  dev check          lint, the unit tests, the documents (dev-check-<time>.json)
  code coverage      our code only: the lines run, against the goal, as a ring (the run joined with the unit tests)
  self-test          the counts and the functional health, by suite (the run's summary.json)
  MCP tools          the MCP suite's checks, a card of their own (the self-test's summary.json, "mcp")
  Tutorials          the tutorials suite's checks, a card of their own (the self-test's summary.json, "tutorials"; D1131)
  security gate      the findings: failing, accepted, no fix yet, new
  attack test        each scanner, whether it was brought up to date, its findings by severity
  backup and restore every check passed or not (backup-restore-<time>/report.json)
  SonarQube          to fix, issues, security hotspots, accepted in writing (sonar-<time>/summary.json)
  API response times the typical, average, 95th percentile and slowest time per call, by method, the ten slowest
                     endpoints (the self-test's summary.json, "api_times"; D1305)
  DR drill           each step, the recovery time and the warnings (drill-<time>/report.md; R9.10)
  backup cases, the site mirror, every safe eax command, the release and the upgrade tests (D1042): each one's
                     passed, failed, warnings and skipped, the failures and warnings by name, a link to its report

Each card links to its detailed report; once those files are deleted (eax test prune) the card's figures stay. The
page needs nothing from outside (no script, no font, no picture). Standard library only."""

from __future__ import annotations

import html
import json
import math
import re
import time
from pathlib import Path

BAR = 85.0   # the bar of the API, the screens and the overall figure (D934; owner, 26 Nov 2026, 11:00: "Ok the target is 85%")
RUN_FOLDER = re.compile(r"^\d{8}T\d{6}Z$")
KINDS = {"dev check": "dev", "self-test": "selftest", "backup and restore test": "backup", "SonarQube scan": "sonar",
         "DR drill": "dr", "no test container left running": "containers"}
DRILL_STATES = ("ok", "warn", "FAILED")
# the parts with a card of the same kind (owner, 1 Dec 2026, 14:05: yes to a card each, D1042): kind, the step's title in
# the full test, its folder under work/tests, the card's title
MORE = (("cases", "backup and restore cases", "backup-cases-", "Backup and restore cases"),
        ("mirror", "site mirror test", "site-mirror-", "Site mirror"),
        ("commands", "every safe eax command", "commands-", "Every safe eax command"),
        ("ocr", "OCR test", "ocr-", "OCR"),                     # owner, 1 Dec 2026, 20:00: "add ocr to full test" (D1057)
        ("release", "release test", "release-2", "Release test"),   # release-<time>, not release-pack-test- (D1196)
        ("upgrade", "upgrade test", "upgrade-test-", "Upgrade test"),
        ("packs", "release pack test", "release-pack-test-", "Release packs"),        # D1196
        ("lifecycle", "lifecycle test", "lifecycle-", "Lifecycle: backups, restores, DR and upgrades"))   # D1198
KINDS.update({title: kind for kind, title, _p, _c in MORE})


def drill_row(line: str) -> tuple[str, str, int] | None:
    """A step row of the drill's report.md, "| ok | step | 12 | note |": (state, step, seconds), or None. Read by hand,
    not by the pattern it replaced (SonarQube S8786: two open-ended parts backtracked), giving what that pattern gave:
    the step is everything up to the first "| <digits> |" that has a note after it."""
    s = line.rstrip()
    if not (s.startswith("| ") and s.endswith(" |")) or len(s) < 4:
        return None
    parts = s[2:-2].split(" | ")
    if len(parts) < 4 or parts[0] not in DRILL_STATES:
        return None
    for k in range(2, len(parts) - 1):
        if parts[k] and parts[k].isascii() and parts[k].isdigit():
            return parts[0], " | ".join(parts[1:k]), int(parts[k])
    return None
GOOD, NEAR, LOW, GREY = "#1a7f37", "#b7791f", "#c62828", "#8a8f98"


def _list(path: Path) -> list:
    """A JSON list from a file ([] when it is not there or not a list)."""
    try:
        got = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return got if isinstance(got, list) else []


def _json(path: Path) -> dict | None:
    try:
        got = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return got if isinstance(got, dict) else None


def part_summary(folder: Path, kind: str, title: str) -> dict:
    """One of the later parts' figures from its own report (pure but for reading it): report.json's results (ok True,
    False, "warn" or None) or commands (an outcome each), else report.md's table (the site mirror: pass or FAIL)."""
    r = _json(folder / "report.json") or {}
    rows: list[tuple[str, str]] = []                    # (passed|failed|warning|skipped, name)
    word = {True: "passed", False: "failed", "warn": "warning", None: "skipped"}
    for x in r.get("results") or []:
        if isinstance(x, dict):
            rows.append((word.get(x.get("ok"), "failed"), str(x.get("name") or "")))
    for x in r.get("commands") or []:
        if isinstance(x, dict) and x.get("outcome"):
            rows.append((str(x["outcome"]), f"{x.get('command', '')}: {x.get('why', '')}".rstrip(": ")))
    if not rows:
        try:
            md = (folder / "report.md").read_text(encoding="utf-8").splitlines()
        except OSError:
            md = []
        for ln in md:
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] in ("pass", "ok", "FAIL", "warn", "skip"):
                rows.append(({"pass": "passed", "ok": "passed", "FAIL": "failed", "warn": "warning"}.get(cells[0], "skipped"), cells[1]))
    counts = {k: sum(1 for o, _n in rows if o == k) for k in ("passed", "failed", "warning", "skipped")}
    passed = r.get("passed") if isinstance(r.get("passed"), bool) else (counts["failed"] == 0 and bool(rows))
    return {"kind": kind, "title": title, "folder": folder.name, "passed": passed, "counts": counts,
            "skipped": str(r.get("skipped") or ""),
            "failures": [n[:200] for o, n in rows if o == "failed"][:10],
            "warnings": [n[:200] for o, n in rows if o == "warning"][:10],
            # the upgrade test's paths, from the last three releases (D1194): [{from, how, route, passed}]
            "upgrades": [u for u in r.get("upgrades") or [] if isinstance(u, dict)][:20],
            "upgraded_to": str(r.get("to") or "") if r.get("upgrades") else ""}


def _word_char(ch: str) -> bool:
    """What a regular expression's \\w is: a letter, a digit or the underscore."""
    return ch.isalnum() or ch == "_"


def _has_duration(line: str) -> bool:
    """Whether a line says how long pytest took (" in 4.2s"), read character by character (SonarQube python:S8786,
    D1143)."""
    i = line.find(" in ")
    while i >= 0:
        j = i + 4
        while j < len(line) and (line[j].isdecimal() or line[j] == "."):
            j += 1
        if j > i + 4 and j < len(line) and line[j] == "s" and (j + 1 == len(line) or not _word_char(line[j + 1])):
            return True
        i = line.find(" in ", i + 1)
    return False


SUMMARY_WORDS = ("failed", "passed", "error", "errors")


def _summary_counts(summary: str) -> dict[str, int]:
    """pytest's counts in its summary ("3 failed, 10 passed, 2 errors"), the last of each word kept (D1143)."""
    got, i, n = {}, 0, len(summary)
    while i < n:
        if not summary[i].isdecimal():
            i += 1
            continue
        j = i
        while j < n and summary[j].isdecimal():
            j += 1
        if j < n and summary[j] == " ":
            for w in SUMMARY_WORDS:
                end = j + 1 + len(w)
                if summary.startswith(w, j + 1) and (end == n or not _word_char(summary[end])):
                    got[w] = int(summary[i:j])
                    j = end
                    break
        i = j
    return got


def unit_counts(log: Path) -> tuple[int, int] | None:
    """The unit tests' failed and passed from the dev check's log (pytest's last line: "6 failed, 4175 passed ..")."""
    try:
        text = log.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    # pytest's summary lines ("===== 3 failed, 10 passed in 4.2s ====="), read line by line: no lazy regular
    # expression over the whole log (SonarQube python:S8786); the last one is the run's summary
    found = [ln.strip("= ").rsplit(" in ", 1)[0] for ln in text.splitlines()
             if ln.startswith("=") and _has_duration(ln)]
    if not found:
        return None
    got = _summary_counts(found[-1])
    return got.get("failed", 0) + got.get("error", 0) + got.get("errors", 0), got.get("passed", 0)


def unit_skipped(log: Path) -> int:
    """The unit tests skipped, from pytest's last summary line (0 when it does not say)."""
    try:
        text = log.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return 0
    found = [ln.strip("= ").rsplit(" in ", 1)[0] for ln in text.splitlines() if ln.startswith("=") and _has_duration(ln)]
    return _summary_counts(found[-1]).get("skipped", 0) if found else 0


def pytest_failures(log: Path, most: int = 200) -> list[str]:
    """The unit tests that failed, as pytest's short summary names them ("FAILED tests/x.py::test_y - why")."""
    try:
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    return [ln.strip()[:400] for ln in lines if ln.startswith(("FAILED ", "ERROR "))][:most]


def runner_failures(log: Path, most: int = 300) -> list[str]:
    """The self-test's failed checks, as its output names them ("  FAILED  <suite><check>: why")."""
    try:
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    return [" ".join(ln.split())[:400] for ln in lines if ln.strip().startswith("FAILED ")][:most]


def failed_of(s: dict, kind: str, step: dict) -> tuple[int, int] | None:
    """A step's failed and total, for the one line a step at the top (owner, 1 Dec 2026, 14:09: "one line for how many
    tests failed in each Step ... just step name and number failed out of total, dont tell warnings", D1043): a warning
    counts in the total, never as failed; None when the step left no figures."""
    if kind == "dev" and s.get("dev"):
        u = s["dev"].get("unit")                          # the unit tests one by one when the log says how many
        subs = [x for x in s["dev"].get("steps") or [] if not (u and x.get("title") == "tests")]
        f, t = sum(1 for x in subs if not x.get("passed")), len(subs)
        return (f + u[0], t + u[0] + u[1]) if u else ((f, t) if t else None)
    if kind == "selftest" and s.get("selftest", {}).get("tally"):
        t = s["selftest"]["tally"]
        return int(t.get("failed") or 0), sum(int(t.get(k) or 0) for k in ("passed", "failed", "warning"))
    if kind == "backup" and s.get("backup"):
        return s["backup"]["failed"], s["backup"]["checks"]
    if kind == "sonar" and s.get("sonar") and s["sonar"].get("issues") is not None:
        return int(s["sonar"].get("to_fix") or 0), int(s["sonar"]["issues"]) + int(s["sonar"].get("hotspots") or 0)
    if kind == "dr" and s.get("dr", {}).get("steps"):
        st = s["dr"]["steps"]
        return sum(1 for x in st if x.get("state") == "FAILED"), len(st)
    if kind == "containers":
        return (0 if step.get("passed") else 1), 1
    m = next((x for x in s.get("more") or [] if x.get("kind") == kind), None)
    if m and not m.get("skipped"):
        c = m.get("counts") or {}
        return c.get("failed", 0), c.get("passed", 0) + c.get("failed", 0) + c.get("warning", 0)
    return None


def _newest(tests: Path, match, since: float) -> Path | None:
    """The newest folder or file under work/tests that match() takes, made or changed since the full test began."""
    found = []
    for p in tests.iterdir() if tests.is_dir() else []:
        try:
            if match(p) and p.stat().st_mtime >= since:
                found.append((p.stat().st_mtime, p.name, p))
        except OSError:
            continue
    return max(found)[2] if found else None


def gather(tests: Path, since: float, steps: list[tuple[str, bool, str]], *, version: str = "", by: str = "",
           now: float | None = None, times: dict | None = None, sonar_since: float | None = None,
           resources: dict | None = None) -> dict:
    """The full test's summary from each step's own files (pure but for reading them). sonar_since: when the SonarQube
    scan began, when clean-restart-full-test made it before EA Explorer started (D1232), before the test itself began."""
    now = now or time.time()
    sonar_from = (sonar_since - 60) if sonar_since else since - 60
    since = since - 60                                  # a folder named a moment before the clock was read
    out: dict = {"folder": "full-" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(now)), "version": version, "by": by,
                 "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(since + 60)),
                 "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
                 "began_local": _clock(since + 60), "ended_local": _clock(now), "minutes": round((now - since - 60) / 60, 1),
                 "passed": all(p for _t, p, _w in steps),
                 "steps": [{"title": t, "passed": p, "why": w, "kind": KINDS.get(t, "")} for t, p, w in steps],
                 "details": []}
    if resources:                                       # memory and CPU through the run (D1233)
        out["resources"] = resources
    dev = _newest(tests, lambda p: p.is_file() and p.name.startswith("dev-check-") and p.suffix == ".json", since)
    if dev:
        d = _json(dev) or {}
        out["dev"] = {"file": d.get("log") or dev.name, "passed": bool(d.get("passed")), "coverage": d.get("coverage"),
                      "steps": d.get("steps") or [], "unit": unit_counts(tests / (d.get("log") or "")),
                      "unit_skipped": unit_skipped(tests / (d.get("log") or "")),
                      "unit_failures": pytest_failures(tests / (d.get("log") or ""))}
        out["details"] += [dev.name] + ([d["log"]] if d.get("log") else [])
    run = _newest(tests, lambda p: p.is_dir() and RUN_FOLDER.match(p.name), since)
    if run:
        s = _json(run / "summary.json") or {}
        if not s.get("coverage"):
            c = _json(run / "coverage.json") or {}
            if c.get("percent") is not None:
                s["coverage"] = {k: c.get(k) for k in ("percent", "live", "unit", "goal", "lines", "run")} | {
                    "api": c.get("goal_percent"), "api_lines": c.get("goal_lines"), "api_run": c.get("goal_run"),
                    "api_left_out": c.get("goal_left_out_lines"),
                    "jobs": c.get("jobs_percent"), "jobs_lines": c.get("jobs_lines"), "jobs_run": c.get("jobs_run")}
        out["selftest"] = {**s, "folder": run.name, "failed_lines": runner_failures(run / "runner-output.log")}
        out["details"].append(run.name)
        out["gaps"] = gaps(_json(run / "coverage.json") or {}, _json(run / "screens-coverage.json") or {})
    br = _newest(tests, lambda p: p.is_dir() and p.name.startswith("backup-restore-"), since)
    if br:
        r = _json(br / "report.json") or {}
        checks = r.get("results") or []
        out["backup"] = {"folder": br.name, "passed": bool(r.get("passed")), "checks": len(checks),
                         "failed": sum(1 for c in checks if isinstance(c, dict) and c.get("ok") is False),
                         "skipped": sum(1 for c in checks if isinstance(c, dict) and c.get("ok") is None),
                         "all_failures": [f"{c.get('name') or c.get('check') or ''}: {c.get('detail') or ''}".rstrip(": ")[:400]
                                          for c in checks if isinstance(c, dict) and c.get("ok") is False],
                         "failures": [str(c.get("name") or c.get("check") or "")[:160] for c in checks
                                      if isinstance(c, dict) and c.get("ok") is False][:10]}
        out["details"].append(br.name)
    sq = _newest(tests, lambda p: p.is_dir() and p.name.startswith("sonar-"), min(since, sonar_from))
    if sq:
        s = _json(sq / "summary.json") or {}
        out["sonar"] = {"folder": sq.name, **{k: s.get(k) for k in ("passed", "to_fix", "issues", "hotspots", "accepted",
                                                                    "by_severity", "by_kind")},
                        # the findings themselves, kept with the summary (owner, 24 Nov 2026, 06:40: "put sonar's snapshot
                        # of findings on the test report too"): the scan's folder may be pruned, the summary stays
                        "findings": _list(sq / "to_fix.json")[:SONAR_SHOWN]}
        out["details"].append(sq.name)
    dr = _newest(tests, lambda p: p.is_dir() and p.name.startswith("drill-"), since)
    if dr:
        out["dr"] = {"folder": dr.name, **drill_report(dr / "report.md")}
        out["details"].append(dr.name)
    out["more"] = []
    for kind, _title, prefix, card in MORE:
        f = _newest(tests, lambda p, x=prefix: p.is_dir() and p.name.startswith(x), since)
        if f:
            out["more"].append(part_summary(f, kind, card))
            out["details"].append(f.name)
    # the self-test's end-to-end suites on lines of their own, after it (owner, 14:10: "It doesnt show story test site
    # mirroring please add those too"): the story and the API scenarios, from its suites' counts
    suites = (out.get("selftest") or {}).get("by_suite") or {}
    at = next((i for i, x in enumerate(out["steps"]) if x.get("kind") == "selftest"), None)
    if at is not None:
        for key, title in (("story", "story (the end-to-end story)"), ("api-scenario", "API scenarios (end to end)")):
            c = suites.get(key)
            if isinstance(c, dict):
                at += 1
                out["steps"].insert(at, {"title": title, "passed": not c.get("failed"), "why": "", "kind": key, "within": "self-test",
                                         "failed_of": [int(c.get("failed") or 0), sum(int(c.get(k) or 0) for k in ("passed", "failed", "warning"))]})
    for x in out["steps"]:                              # each step's start, end and minutes (D1045)
        t = (times or {}).get(x.get("title"))
        if t:
            x["start"], x["end"], x["minutes"] = _clock(t[0]), _clock(t[1]), round((t[1] - t[0]) / 60, 1)
    for x in out["steps"]:                              # the one line a step: failed of the total (D1043)
        if x.get("kind") in ("story", "api-scenario"):
            x["skipped"] = ""
            continue
        fo = failed_of(out, x.get("kind") or "", x)
        x["failed_of"] = list(fo) if fo else None
        x["skipped"] = next((m["skipped"] for m in out["more"] if m.get("kind") == x.get("kind") and m.get("skipped")), "")
    return out


SONAR_SHOWN = 300          # the findings kept and shown on the summary page; report.md has them all


def sonar_table(rows: list, to_fix=None) -> str:
    """SonarQube's findings still to fix, as a table (the snapshot of the scan the full test ran)."""
    if not rows:
        return "<p>No finding to fix.</p>" if to_fix == 0 else ""
    head = "<tr><th>Severity</th><th>Kind</th><th>File and line</th><th>Rule</th><th>What</th></tr>"
    body = "".join(
        f"<tr><td>{html.escape(str(r.get('severity') or ''))}</td><td>{html.escape(str(r.get('kind') or '').lower().replace('_', ' '))}</td>"
        f"<td><code>{html.escape(str(r.get('file') or ''))}:{html.escape(str(r.get('line') or '-'))}</code></td>"
        f"<td>{html.escape(str(r.get('rule') or ''))}</td><td>{html.escape(str(r.get('message') or ''))}</td></tr>"
        for r in rows if isinstance(r, dict))
    more = (f"<p>The first {len(rows)} of {to_fix}; report.md has every one.</p>"
            if isinstance(to_fix, int) and to_fix > len(rows) else "")
    return f"<h3>Still to fix</h3><table>{head}{body}</table>{more}"


def to_reach(percent, bar: float, total, done, what: str = "lines") -> str:
    """How far a figure is from its bar (owner, 25 Nov 2026, 16:24: "show the actual measure that you say here"): "short
    by 6.7 points: about 783 more lines to run", or "at or over the goal of 85%"; as coverage_view.to_reach and the app's
    Summary screen (FullSummary.jsx toReach)."""
    if percent is None or not total:
        return "-"
    p, b = float(percent), float(bar or BAR)
    if p >= b:
        return f"at or over the {'bar' if what == 'screens' else 'goal'} of {b:g}%"
    more = max(0, math.ceil(b * float(total) / 100 - float(done or 0)))
    return f"short by {b - p:.1f} points: about {more:,} more {'screens covered' if what == 'screens' else 'lines to run'}"


def overall(cov: dict, scr: dict) -> float | None:
    """The overall coverage (owner, 25 Nov 2026, 16:34: "can there a an overall coverage ring too, these two can be under
    it"): the API's and the screens' figures, each counted equally (lines and screens are not the same unit, so neither
    outweighs the other), to one decimal; one alone when only it was measured; None with neither. Its bar is 85% (D934), as
    both of theirs. As coverage_view.overall and the app's Summary screen (FullSummary.jsx overall)."""
    got = [float(x) for x in (cov.get("api"), scr.get("percent")) if x is not None]
    return round(sum(got) / len(got), 1) if got else None


def where_it_stands(s: dict) -> str:
    """The one line at the top of the page: the API and the screens against their bars, the jobs beside them."""
    run = s.get("selftest") or {}
    cov, scr = run.get("coverage") or {}, run.get("screens") or {}
    goal = float(cov.get("goal") or BAR)
    parts = []
    whole = overall(cov, scr)
    if whole is not None and cov.get("api") is not None and scr.get("percent") is not None:
        parts.append(f"Overall {whole}% (the API and the screens counted equally), bar {BAR:g}%: "
                     + (f"short by {BAR - whole:.1f} points" if whole < BAR else "at or over the bar"))
    if cov.get("api") is not None:
        parts.append(f"The API {cov['api']}% of {cov.get('api_lines', 0)} lines, goal {goal:g}%: "
                     f"{to_reach(cov['api'], goal, cov.get('api_lines'), cov.get('api_run'))}")
    if cov.get("jobs") is not None:
        parts.append(f"background jobs {cov['jobs']}% (shown, not judged)")
    if scr.get("percent") is not None:
        bar = float(scr.get("bar") or BAR)
        parts.append(f"the screens {scr['percent']}% ({scr.get('covered')} of {scr.get('screens')}), bar {bar:g}%: "
                     f"{to_reach(scr['percent'], bar, scr.get('screens'), scr.get('covered'), 'screens')}")
    return f'<p class="where"><b>Where it stands:</b> {html.escape("; ".join(parts))}.</p>' if parts else ""


def gaps(cov: dict, scr: dict, goal: float = BAR) -> dict:
    """What is not covered, from the self-test's coverage.json and screens-coverage.json (owner, 25 Nov 2026, 12:19:
    "In the coverage clearly call out areas not being covered in a table"): the API's files under the goal, what is left
    out of the API's goal and why, the background jobs' files, the screens not covered yet (by area) and the screens left
    out and why. Kept in the summary (the figures stay when the detailed files are pruned)."""
    goal = float(cov.get("goal") or goal)
    bar = float(scr.get("bar") or BAR)
    by_area: dict[str, list[str]] = {}
    for x in scr.get("not_covered") or []:
        parts = [y for y in str(x).split("/") if y and y != "#"]
        by_area.setdefault(parts[0] if parts else "home", []).append(x)
    return {
        "api_goal": goal,
        "api_files": [f for f in cov.get("goal_files") or [] if (f.get("percent") or 0) < goal],
        "api_left_out": [{k: x.get(k) for k in ("file", "route", "methods", "why")} for x in cov.get("goal_left_out") or []],
        "jobs_files": sorted(cov.get("jobs_files") or [], key=lambda f: f.get("percent") or 0),
        "screens_bar": bar,
        "screens_not_covered": [{"area": a, "screens": v} for a, v in sorted(by_area.items(), key=lambda kv: (-len(kv[1]), kv[0]))],
        "screens_left_out": scr.get("screens_left_out") or [],
        "controls_left_out": len(scr.get("left_out") or []),
    }


def gaps_card(g: dict | None) -> str:
    """The "Not covered yet" card: one table a kind of gap, each line with why or how far from the goal."""
    if not g:
        return ""
    e = html.escape

    def table(head: list[str], rows: list[list[str]]) -> str:
        if not rows:
            return '<p class="quiet">None.</p>'
        return ("<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>"
                + "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in r) + "</tr>" for r in rows) + "</table>")
    api = [[f["file"], f"{f.get('percent')}%", str(int(f.get("lines") or 0) - int(f.get("run") or 0))] for f in g.get("api_files") or []]
    out = [f'<h3>The API: files under the goal of {float(g.get("api_goal") or BAR):.0f}% ({len(api)})</h3>',
           table(["file", "covered", "lines not run"], api),
           f'<h3>The API: left out of the goal ({len(g.get("api_left_out") or [])})</h3>',
           table(["file", "route", "methods", "why"],
                 [[x.get("file", ""), x.get("route", ""), ", ".join(x["methods"]) if isinstance(x.get("methods"), list)
                   else str(x.get("methods") or "all"), x.get("why", "")] for x in g.get("api_left_out") or []]),
           '<h3>Background jobs (shown, not judged)</h3>',
           table(["file", "covered", "lines not run"],
                 [[f["file"], f"{f.get('percent')}%", str(int(f.get("lines") or 0) - int(f.get("run") or 0))]
                  for f in g.get("jobs_files") or []]),
           f'<h3>Screens not covered yet, by area ({sum(len(x["screens"]) for x in g.get("screens_not_covered") or [])})</h3>',
           table(["area", "screens", "which"], [[x["area"], str(len(x["screens"])), ", ".join(x["screens"])]
                                                for x in g.get("screens_not_covered") or []]),
           f'<h3>Screens left out of the bar ({len(g.get("screens_left_out") or [])})</h3>',
           table(["screen", "why"], [[x.get("screen", ""), x.get("why", "")] for x in g.get("screens_left_out") or []]),
           f'<p class="quiet">{int(g.get("controls_left_out") or 0)} risky controls (stop, restart, restore, delete, ...) '
           'are not pressed and not counted; they are listed in screens-coverage.json.</p>']
    return '<section class="card wide"><h2>Not covered yet</h2>' + "".join(out) + "</section>"


def drill_report(path: Path) -> dict:
    """The DR drill's report.md read: its verdict, the recovery time, each step and the warnings (R9.10)."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return {"passed": None, "verdict": "no report", "recovery": None, "steps": [], "warnings": 0}
    lines = text.splitlines()
    verdict = next((x.strip().strip("*").replace("**", "") for x in lines if x.startswith("**")), "")
    rec = re.search(r"Recovery time[^:]*\): (\d+) minutes", text)
    steps = [{"state": m[0], "step": m[1], "seconds": m[2]} for m in (drill_row(x) for x in lines) if m]
    return {"passed": bool(verdict) and not verdict.startswith("Failed"), "verdict": verdict[:300],
            "recovery": int(rec.group(1)) if rec else None, "steps": steps,
            "warnings": sum(1 for x in steps if x["state"] == "warn")}


# ---------------------------------------------------------------- the page
def _colour(p: float | None, goal: float) -> str:
    return GREY if p is None else GOOD if p >= goal else NEAR if p >= goal - 15 else LOW


def ring(percent: float | None, goal: float = BAR, size: int = 150, label: str = "our code") -> str:
    """A ring: the share of our code's lines run, a tick at the goal (as coverage_view.ring_svg)."""
    r, w = size / 2 - 12, 16
    c = 2 * math.pi * r
    p = max(0.0, min(100.0, percent or 0.0))
    ang = math.radians(goal / 100 * 360 - 90)
    gx, gy = size / 2 + r * math.cos(ang), size / 2 + r * math.sin(ang)
    text = "no figure" if percent is None else f"{p:.1f}%"
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" role="img" aria-label="{html.escape(label)}: '
            f'{text} of the lines run, goal {goal:.0f}%">'
            f'<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="#e3e6ea" stroke-width="{w}"/>'
            f'<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="{_colour(percent, goal)}" stroke-width="{w}" '
            f'stroke-dasharray="{c * p / 100:.1f} {c:.1f}" transform="rotate(-90 {size/2} {size/2})"/>'
            f'<line x1="{gx:.1f}" y1="{gy:.1f}" x2="{size/2 + (r - w) * math.cos(ang):.1f}" '
            f'y2="{size/2 + (r - w) * math.sin(ang):.1f}" stroke="#222" stroke-width="2"/>'
            f'<text x="50%" y="50%" text-anchor="middle" dominant-baseline="middle" font-size="22" font-weight="600">{text}</text>'
            f'<text x="50%" y="66%" text-anchor="middle" font-size="11" fill="#555">{html.escape(label)}</text></svg>')


def _state(ok) -> str:
    return ('<span class="pill none">not run</span>' if ok is None else
            '<span class="pill good">passed</span>' if ok else '<span class="pill bad">failed</span>')


def _link(href: str, words: str) -> str:
    return f'<a href="{html.escape(href)}">{html.escape(words)}</a>'


def _rows(pairs) -> str:
    return "<table>" + "".join(f"<tr><th>{html.escape(str(k))}</th><td>{html.escape(str(v))}</td></tr>" for k, v in pairs) + "</table>"


def cards(s: dict) -> list[str]:
    """One card a step, as HTML."""
    out = []
    steps = {x.get("kind"): x for x in s.get("steps") or []}
    dev = s.get("dev")
    st = steps.get("dev")
    if dev or st:
        body = _rows((x.get("title"), ("ok" if x.get("passed") else "FAILED") + (f": {x['why']}" if x.get("why") else ""))
                     for x in (dev or {}).get("steps") or []) if dev else f"<p>{html.escape((st or {}).get('why') or '')}</p>"
        link = _link(f"../{dev['file']}", "The whole check's log") if dev and dev.get("file") else ""
        out.append(f'<section class="card"><h2>Dev check {_state((st or dev or {}).get("passed"))}</h2>{body}<p>{link}</p></section>')
    run = s.get("selftest") or {}
    cov = run.get("coverage") or {}
    unit = ((s.get("dev") or {}).get("coverage") or {}).get("percent")
    goal = float(cov.get("goal") or BAR)
    api = cov.get("api")                                  # the goal's measure: eax/api (D923); else all our code
    pairs = [*([("the API (eax/api), the goal's measure", f"{api}% ({cov.get('api_run', 0)} of {cov.get('api_lines', 0)} lines)"),
                ("to reach the goal", to_reach(api, goal, cov.get("api_lines"), cov.get("api_run"))),
                *([("left out of the goal", f"{cov['api_left_out']} lines: pairing (a second installation), the routes "
                    "that stop, restart, restore or wipe it and the self-test's own controls; listed in coverage.json")] if cov.get("api_left_out") else []),
                *([("the background jobs", f"{cov['jobs']}% ({cov.get('jobs_run', 0)} of {cov.get('jobs_lines', 0)} lines)")]
                  if cov.get("jobs") is not None else []),
                ("all the server's code", f"{cov.get('percent')}%")] if api is not None else []),
             ("the risky suite (--risky)", "on: the routes it runs count" if cov.get("risky") else "off: its routes left out"),
             ("this run alone", f"{cov['live']}%" if cov.get("live") is not None else "-"),
             ("the unit tests alone", f"{cov.get('unit') if cov.get('unit') is not None else unit}%" if
              (cov.get("unit") is not None or unit is not None) else "-"),
             ("lines", f"{cov.get('run', 0)} of {cov.get('lines', 0)} run" if cov.get("lines") else "-"),
             ("goal", f"{goal:.0f}%")]
    shown = api if api is not None else cov.get("percent")
    scr = run.get("screens") or {}
    whole = overall(cov, scr)
    if whole is not None and api is not None and scr.get("percent") is not None:     # one ring over the two below it
        small = (f'<div class="pair">{ring(api, goal, 120, "the API")}'
                 f'{ring(scr.get("percent"), float(scr.get("bar") or BAR), 120, "the screens")}</div>')
        out.append(f'<section class="card wide overall"><h2>Overall coverage</h2><div class="ring">{ring(whole, BAR, 190, "overall")}</div>'
                   f'{small}<p class="quiet">Overall: the API ({api}%) and the screens ({scr["percent"]}%) counted equally. '
                   f'Bar {BAR:g}%: {"at or over it" if whole >= BAR else f"short by {BAR - whole:.1f} points"}. Each is in full in its '
                   'own card below.</p></section>')
    out.append(f'<section class="card"><h2>Code coverage</h2><div class="ring">{ring(shown, goal, label="the API" if api is not None else "our code")}</div>'
               f'{_rows(pairs)}<p class="quiet">The goal is measured on the API (eax/api); the rest of our code is shown, '
               'not judged. Joined line by line with the unit tests\'.</p></section>')
    if scr.get("percent") is not None:              # the screens, by the journeys (R14.5.1, D924)
        pairs = [("screens covered", f"{scr.get('covered', 0)} of {scr.get('screens', 0)}"),
                 ("to reach the bar", to_reach(scr.get("percent"), float(scr.get("bar") or BAR), scr.get("screens"),
                                               scr.get("covered"), "screens")),
                 ("acted on by a journey", str(scr.get("acted_on", 0))), ("read only, opened", str(scr.get("read_only", 0))),
                 ("controls used", f"{scr.get('controls_used', 0)} of {scr.get('controls', 0)} ({scr.get('controls_percent')}%)"),
                 ("risky controls left out", str(scr.get("left_out", 0))),
                 ("screens left out", f"{scr.get('screens_left_out', 0)} (a second installation, restores, a test run in the run)"),
                 ("bar", f"{float(scr.get('bar') or BAR):.0f}%")]
        out.append(f'<section class="card"><h2>Screens covered by journeys</h2><div class="ring">{ring(scr.get("percent"), float(scr.get("bar") or BAR), label="the screens")}</div>'
                   f'{_rows(pairs)}<p class="quiet">A screen a journey acts on, or a read-only one that opens; the list is in '
                   'screens-coverage.json in the self-test\'s folder. The bar: 85% of the screens counted.</p></section>')
    stp = steps.get("selftest")
    if run or stp:
        t = run.get("tally") or {}
        suites = "".join(f"<tr><th>{html.escape(k)}</th><td>{v.get('passed', 0)} passed, {v.get('failed', 0)} failed, "
                         f"{v.get('warning', 0)} warnings</td></tr>" for k, v in (run.get("by_suite") or {}).items())
        link = _link(f"../{run['folder']}/report.html", f"Self-test {run.get('run', '')}: the whole report") if run.get("folder") else ""
        out.append(f'<section class="card"><h2>Self-test {_state((stp or {}).get("passed", run.get("state") == "passed"))}</h2>'
                   f'<p class="big">{t.get("passed", 0)} passed · {t.get("failed", 0)} failed · {t.get("warning", 0)} warnings · '
                   f'{t.get("skipped", 0)} skipped</p><p>Functional health: <b>{html.escape(str(run.get("health") or "-"))}</b> '
                   f'{html.escape(str(run.get("reason") or ""))}</p><table>{suites}</table><p>{link}</p></section>')
    mc = run.get("mcp")
    if mc:                     # the MCP tools, called as an AI calls them, a card of their own (owner, 22 Nov 2026)
        bad = [c for c in mc.get("checks") or [] if c.get("outcome") == "failed"]
        body = (_rows((c["name"], c.get("detail") or "") for c in bad[:30]) if bad else
                "<p>Every tool answered as it should: the reading tools with the run's data, the tools that change "
                "something with a preview (and a wrong confirm token refused), the others refusing what is not there.</p>")
        out.append(f'<section class="card"><h2>MCP tools {_state(not bad)}</h2><p class="big">{mc.get("passed", 0)} passed · '
                   f'{mc.get("failed", 0)} failed · {mc.get("skipped", 0)} skipped</p>{body}</section>')
    tu = run.get("tutorials")
    if tu:                     # the tutorials, as a learner does them, a card of their own (owner, 8 Dec 2026, D1131)
        bad = [c for c in tu.get("checks") or [] if c.get("outcome") == "failed"]
        skipped = [c for c in tu.get("checks") or [] if c.get("outcome") == "skipped"]
        body = (_rows((c["name"], c.get("detail") or "") for c in bad[:30]) if bad else
                (_rows((c["name"], c.get("detail") or "") for c in skipped[:5]) if skipped else
                 "<p>Every tutorial file downloaded from the tutorials repository, every lesson's load previewed, "
                 "added and committed as the lesson says (the lessons about mistakes showed exactly their mistakes), "
                 "and every answer file read.</p>"))
        out.append(f'<section class="card"><h2>Tutorials {_state(not bad)}</h2><p class="big">{tu.get("passed", 0)} passed · '
                   f'{tu.get("failed", 0)} failed · {tu.get("skipped", 0)} skipped</p>{body}</section>')
    at = run.get("api_times")
    if at:
        out.append(api_times_card(at))
    sec = run.get("security")
    if sec:
        out.append(f'<section class="card"><h2>Security gate {_state(not sec.get("failing"))}</h2>' + _rows([
            ("findings", sec.get("findings", 0)), ("high or critical, not accepted", sec.get("failing", 0)),
            ("accepted in writing", sec.get("accepted", 0)), ("accepted until a date now past", sec.get("expired", 0)),
            ("no fix released yet", sec.get("no_fix", 0)), ("new since the run before", sec.get("new", 0))])
            + (f'<p>{_link(f"../{run["folder"]}/security-findings.json", "Every finding")}</p>' if run.get("folder") else "")
            + "</section>")
    att = run.get("attack")
    if att:
        tools = "".join(f"<tr><th>{html.escape(n)}</th><td>{'the newest' if t.get('pulled') else 'the last pulled' if t.get('present') else 'not there: left out'}"
                        f"{(' (' + html.escape(t['created'][:10]) + ')') if t.get('created') else ''}</td></tr>"
                        for n, t in (att.get("tools") or {}).items())
        found = "".join(f"<tr><th>{html.escape(src)}</th><td>{html.escape(', '.join(f'{n} {sev}' for sev, n in sorted(by.items())))}</td></tr>"
                        for src, by in (att.get("findings") or {}).items())
        out.append(f'<section class="card"><h2>Attack test</h2><h3>Scanners</h3><table>{tools}</table><h3>Findings</h3>'
                   f'<table>{found or "<tr><td>none</td></tr>"}</table></section>')
    br, bst = s.get("backup"), steps.get("backup")
    if br or bst:
        fails = "".join(f"<li>{html.escape(x)}</li>" for x in (br or {}).get("failures") or [])
        body = (f'<p class="big">{br["checks"] - br["failed"]} of {br["checks"]} checks passed</p>'
                + (f"<ul>{fails}</ul>" if fails else "") + f'<p>{_link(f"../{br["folder"]}/report.md", "The whole report")}</p>'
                if br else f"<p>{html.escape((bst or {}).get('why') or '')}</p>")
        out.append(f'<section class="card"><h2>Backup and restore {_state((bst or br or {}).get("passed"))}</h2>{body}</section>')
    sq, sst = s.get("sonar"), steps.get("sonar")
    if sq or sst:
        body = (_rows([("to fix", sq.get("to_fix")), ("issues", sq.get("issues")), ("security hotspots", sq.get("hotspots")),
                       ("accepted in writing", sq.get("accepted"))]
                      + [(f"severity {k.lower()}", v) for k, v in (sq.get("by_severity") or {}).items()])
                + sonar_table(sq.get("findings") or [], sq.get("to_fix"))
                + f'<p>{_link(f"../{sq["folder"]}/report.md", "Every issue by file and line")}</p>'
                if sq else f"<p>{html.escape((sst or {}).get('why') or '')}</p>")
        out.append(f'<section class="card"><h2>SonarQube {_state((sst or sq or {}).get("passed"))}</h2>{body}</section>')
    dr, dst = s.get("dr"), steps.get("dr")
    if dr or dst:
        body = ((f'<p class="big">{html.escape(dr.get("verdict") or "")}</p>'
                 + (f'<p>Recovery time: <b>{dr["recovery"]} minutes</b> (the installation shut down to the DR copy '
                    'restored and signed in to)</p>' if dr.get("recovery") is not None else "")
                 + _rows((x["step"], x["state"]) for x in dr.get("steps") or [])
                 + f'<p>{_link(f"../{dr["folder"]}/report.md", "The whole report")}</p>')
                if dr else f"<p>{html.escape((dst or {}).get('why') or '')}</p>")
        out.append(f'<section class="card"><h2>DR drill {_state((dst or dr or {}).get("passed"))}</h2>{body}</section>')
    shown = {m.get("kind") for m in s.get("more") or []}
    for kind, _title, _p, card in MORE:                   # a step that wrote nothing still shows why
        if kind in steps and kind not in shown:
            out.append(f'<section class="card"><h2>{html.escape(card)} {_state(steps[kind].get("passed"))}</h2>'
                       f'<p>{html.escape(steps[kind].get("why") or "")}</p></section>')
    for m in s.get("more") or []:
        out.append(more_card(m, steps.get(m.get("kind"))))
    ct = steps.get("containers")
    if ct:
        out.append(f'<section class="card"><h2>Test containers {_state(ct.get("passed"))}</h2><p>'
                   + (html.escape(ct.get("why") or "") if not ct.get("passed") else
                      "None left running: every scanner, k6 and the test runner removed when done.") + "</p></section>")
    return out


def api_times_card(at: dict) -> str:
    """The API's response times (owner, 27 Dec 2026, 16:26: "Yes add api response time to card"; D1305): per call, from
    the times the API checks recorded (a check of every test role counted as one call a role); refused calls apart."""
    methods = "".join(f"<tr><th>{html.escape(k)}</th><td>{v.get('median_ms', 0)} ms typical ({v.get('checks', 0)} checks)</td></tr>"
                      for k, v in (at.get("by_method") or {}).items())
    slow = "".join(f"<tr><th>{html.escape(str(x.get('endpoint') or ''))}</th><td>{x.get('ms', 0):,} ms</td></tr>"
                   for x in at.get("slowest") or [])
    return (f'<section class="card wide"><h2>API response times</h2><p class="big">{at.get("median_ms", 0)} ms typical · '
            f'{at.get("mean_ms", 0)} ms average · 95% under {at.get("p95_ms", 0):,} ms · slowest {at.get("max_ms", 0):,} ms</p>'
            + _rows([("calls timed", f"{at.get('calls', 0):,} in {at.get('checks', 0):,} checks, {at.get('endpoints', 0)} endpoints"),
                     ("refused before the work (no token, no role)", f"{at.get('refused_median_ms', 0)} ms typical, "
                                                                     f"{at.get('refused_calls', 0):,} checks")])
            + (f"<h3>By method</h3><table>{methods}</table>" if methods else "")
            + (f"<h3>The ten slowest endpoints (average per call)</h3><table>{slow}</table>" if slow else "")
            + '<p class="quiet">Measured while the full test runs, one call at a time, on the test computer: a guide, not '
              'a load test (eax test performance is the load test).</p></section>')


def api_times_line(at: dict | None) -> list[str]:
    """The console's lines for the API's response times (D1305)."""
    if not at:
        return []
    out = ["", "Set 4: API response times (per call, while the full test runs)",
           f"  {at.get('median_ms', 0)} ms typical, {at.get('mean_ms', 0)} ms average, 95% under {at.get('p95_ms', 0):,} ms, "
           f"slowest {at.get('max_ms', 0):,} ms ({at.get('calls', 0):,} calls, {at.get('endpoints', 0)} endpoints)"]
    out += [f"  slow: {x.get('endpoint')} {x.get('ms', 0):,} ms" for x in (at.get("slowest") or [])[:3]]
    return out


def more_card(m: dict, step: dict | None) -> str:
    """A card for one of the later parts: its counts, its failures and warnings by name, a link to its report."""
    c = m.get("counts") or {}
    ok = (step or {}).get("passed", m.get("passed"))
    state = (_state(ok) if not (ok and c.get("warning")) else '<span class="pill warn">passed, with warnings</span>')
    if m.get("skipped"):
        state = '<span class="pill none">skipped</span>'
    lists = "".join(f"<h3>{h}</h3><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in xs) + "</ul>"
                    for h, xs in (("Failed", m.get("failures") or []), ("Warnings", m.get("warnings") or [])) if xs)
    body = (f"<p>{html.escape(m['skipped'])}</p>" if m.get("skipped") else
            f'<p class="big">{c.get("passed", 0)} passed · {c.get("failed", 0)} failed · {c.get("warning", 0)} warnings'
            f' · {c.get("skipped", 0)} skipped</p>')
    return (f'<section class="card"><h2>{html.escape(str(m.get("title")))} {state}</h2>{body}{upgrades_table(m)}{lists}'
            f'<p>{_link(f"../{m.get("folder")}/report.md", "The whole report")}</p></section>')


def upgrades_table(m: dict) -> str:
    """The upgrade test's paths, one row each: from which release, how, the route and the result (D1194; owner, 14 Dec
    2026, 17:04: "Ensure both the command line and the website tests show that last 3 release upgrades were tested")."""
    ups = m.get("upgrades") or []
    if not ups:
        return ""
    froms = ", ".join(dict.fromkeys(str(u.get("from")) for u in ups))
    rows = "".join(f"<tr><td>{html.escape(str(u.get('from')))}</td><td>{html.escape(str(u.get('how')))}</td>"
                   f"<td>{html.escape(str(u.get('route')))}</td><td>{_state(u.get('passed'))}</td></tr>" for u in ups)
    return (f"<h3>The upgrades proved: to {html.escape(str(m.get('upgraded_to') or 'this release'))}, from "
            f"{html.escape(froms)}</h3><table><tr><th>From</th><th>How</th><th>Route</th><th>Result</th></tr>{rows}</table>")


def upgrades_lines(s: dict) -> list[str]:
    """The same for the console (D1194)."""
    part = next((m for m in s.get("more") or [] if m.get("upgrades")), None)
    if not part:
        return []
    ups, to = part["upgrades"], part.get("upgraded_to") or "this release"
    return ["", f"The upgrades proved: to {to}, from {', '.join(dict.fromkeys(str(u.get('from')) for u in ups))}"] + \
        [f"  {'passed' if u.get('passed') else 'FAILED':6}  {u.get('from')} to {to}, {u.get('how')}: {u.get('route')}"
         for u in ups]


CSS = """body{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:24px;color:#1f2328;background:#f6f8fa}
h1{margin:0 0 4px}.quiet{color:#57606a;font-size:13px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-top:16px}
.card{background:#fff;border:1px solid #d0d7de;border-radius:10px;padding:14px 16px}.card h2{font-size:17px;margin:0 0 10px}
.card h3{font-size:13px;margin:10px 0 4px;color:#57606a}table{border-collapse:collapse;width:100%;font-size:13px}
th{text-align:left;font-weight:500;color:#57606a;padding:3px 8px 3px 0;vertical-align:top}td{padding:3px 0}
.pill{font-size:12px;border-radius:10px;padding:2px 8px;margin-left:6px;vertical-align:middle;color:#fff}
.good{background:#1a7f37}.bad{background:#c62828}.warn{background:#b7791f}.none{background:#8a8f98}.big{font-size:16px;font-weight:600}
.ring{text-align:center}ol{margin:6px 0 0 18px;padding:0;font-size:14px}table.steps{width:auto;font-size:14px;margin:6px 0;background:#fff}table.steps td,table.steps th{padding:3px 12px;border-bottom:1px solid #d0d7de}table.steps td:nth-child(n+2){text-align:right}.wide{grid-column:1/-1}.pair{display:flex;justify-content:center;gap:32px;margin:4px 0 8px}.where{margin:8px 0;padding:8px 12px;border-left:4px solid #2563eb;background:#fff}
table tr:nth-child(even)>td{background:#f2f5f8}.headline-figures{font-size:17px;margin:6px 0 10px;line-height:1.6}table.memory th{text-align:center}table.memory tr.whole td{font-weight:600}
.print{margin:4px 0 8px}.print button{font:inherit;font-size:13px;padding:4px 12px;border:1px solid #d0d7de;border-radius:6px;background:#fff;cursor:pointer}
@page{size:A4 landscape;margin:12mm}
@media print{.print{display:none}body{margin:0;background:#fff}.card,table.steps,.where,.headline-figures{break-inside:avoid}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}a{color:inherit;text-decoration:none}}"""
# printed, or saved as a PDF from the browser's print dialog (D1325; owner, 28 Dec 2026, 12:05: "allow to print and
# download as pdf"); Ctrl+P does the same where a page's own script is not let run
PRINT = ('<p class="print"><button type="button" onclick="window.print()">Print or save as PDF</button> '
         '<span class="quiet">(or Ctrl+P; choose "Save as PDF" as the printer)</span></p>')


def _clock(t: float) -> str:
    """A moment on this computer's clock, as the table shows it: "30 Nov 23:32"."""
    return time.strftime("%d %b %H:%M", time.localtime(t))


def took(minutes) -> str:
    """Minutes in words for the table: "46 min", "3 h 42 min", "-" when not known (pure)."""
    if minutes is None:
        return "-"
    m = int(round(float(minutes)))
    return f"{m // 60} h {m % 60} min" if m >= 60 else f"{m} min"


def pct(failed: int, total: int) -> str:
    """The share passed, one decimal: "99.4%" (pure); "-" with nothing counted."""
    return f"{(total - failed) * 100 / total:.1f}%" if total else "-"


def step_rows(steps: list[dict], began: str = "", ended: str = "", minutes=None) -> tuple[list[list[str]], list[str]]:
    """The table of steps (owner, 14:11: "in a table ... have a total ... tell % passed", D1043; 14:28: "put time start
    time, end time and total time", D1045): a row a step (step, failed, total, % passed, start, end, time) and the total
    row (the whole run's start, end and time); a row within another step (the self-test's story and API scenarios) is
    shown but not added again to the total."""
    rows, f_all, t_all = [], 0, 0
    for x in steps:
        fo = x.get("failed_of")
        when = [x.get("start") or "", x.get("end") or "", took(x.get("minutes")) if x.get("minutes") is not None else ""]
        if x.get("skipped"):
            rows.append([str(x.get("title")), "skipped", "", "", *when])
        elif fo:
            rows.append([str(x.get("title")) + (f" (within the {x['within']})" if x.get("within") else ""),
                         f"{fo[0]:,}", f"{fo[1]:,}", pct(fo[0], fo[1]), *when])
            if not x.get("within"):
                f_all, t_all = f_all + fo[0], t_all + fo[1]
        else:
            rows.append([str(x.get("title")), "passed" if x.get("passed") else "failed", "", "", *when])
    return rows, ["Total", f"{f_all:,}", f"{t_all:,}", pct(f_all, t_all), began, ended, took(minutes)]


def step_line(x: dict) -> str:
    """A step's one line: "6 failed of 4187", "skipped", or passed or failed when it left no figures (D1043)."""
    if x.get("skipped"):
        return "skipped"
    fo = x.get("failed_of")
    if fo:
        return f"{fo[0]:,} failed of {fo[1]:,}"
    return "passed" if x.get("passed") else "failed"


# ---------------------------------------------------------------- at the end on the command line (D1158)
def _p(passed: int, failed: int) -> str:
    """Passed of those that ran (skipped left out), one decimal, rounded down: a run with a failure never shows 100.0%;
    "-" when none ran (pure)."""
    if not passed + failed:
        return "-"
    return f"{math.floor(passed * 1000 / (passed + failed)) / 10:.1f}%"


def test_rows(s: dict) -> tuple[list[list], list]:
    """Set 1 (owner, 11 Dec 2026, 14:56: "Test Type, Number of tests, Pass, Fail, Skipped, % With a total line"): a row a
    kind of test with figures, [type, tests, passed, failed, skipped]; a warning counts as passed (it never fails a test).
    The steps with no tests to count (SonarQube, the security gate, the containers) are in the step list above it."""
    rows: list[list] = []
    d = s.get("dev") or {}
    if d.get("unit"):
        f, p, k = int(d["unit"][0]), int(d["unit"][1]), int(d.get("unit_skipped") or 0)
        rows.append(["Unit tests (dev check)", p + f + k, p, f, k])
    for suite, c in sorted(((s.get("selftest") or {}).get("by_suite") or {}).items()):
        if isinstance(c, dict):
            p, f, k = int(c.get("passed") or 0) + int(c.get("warning") or 0), int(c.get("failed") or 0), int(c.get("skipped") or 0)
            rows.append([f"Self-test: {suite}", p + f + k, p, f, k])
    st = s.get("selftest") or {}
    if st.get("state") == "error" and not int((st.get("tally") or {}).get("failed") or 0):
        # it broke with nothing failed: its later suites and the coverage never ran, so it is never shown as all passed
        # (D1375; the server, 31 Dec 2026: 3,591 checks passed, the browser, reports and backup suites not run)
        rows.append(["Self-test: stopped before its end (its later suites not run)", 1, 0, 1, 0])
    b = s.get("backup")
    if b:
        f, k = int(b.get("failed") or 0), int(b.get("skipped") or 0)
        rows.append(["Backup and restore test", int(b.get("checks") or 0), int(b.get("checks") or 0) - f - k, f, k])
    for m in s.get("more") or []:
        c = m.get("counts") or {}
        p, f, k = int(c.get("passed") or 0) + int(c.get("warning") or 0), int(c.get("failed") or 0), int(c.get("skipped") or 0)
        if p + f + k:
            rows.append([str(m.get("title")), p + f + k, p, f, k])
    dr = (s.get("dr") or {}).get("steps") or []
    if dr:
        f = sum(1 for x in dr if x.get("state") == "FAILED")
        rows.append(["DR drill", len(dr), len(dr) - f, f, 0])
    total = ["Total", *(sum(int(r[i]) for r in rows) for i in range(1, 5))]
    return rows, total


def coverage_rows(s: dict) -> tuple[list[list], list, str]:
    """Set 2: the code coverage as the summary page gives it, [part, lines, run, percent, goal], the total line (our
    code, the live run joined with the unit tests) and the screens' line."""
    c = (s.get("selftest") or {}).get("coverage") or {}
    rows: list[list] = []
    goal = c.get("goal") or BAR
    lines, ran = int(c.get("lines") or 0), int(c.get("run") or 0)
    api_l, api_r = int(c.get("api_lines") or 0), int(c.get("api_run") or 0)
    job_l, job_r = int(c.get("jobs_lines") or 0), int(c.get("jobs_run") or 0)
    if api_l:
        rows.append(["The API", api_l, api_r, c.get("api"), goal])
    if job_l:
        rows.append(["The background jobs", job_l, job_r, c.get("jobs"), goal])
    if lines and (api_l or job_l):
        rest_l, rest_r = lines - api_l - job_l, ran - api_r - job_r
        rows.append(["The rest of our code", rest_l, rest_r, round(rest_r * 100 / rest_l, 1) if rest_l else None, None])
    total = ["Total (our code)", lines, ran, c.get("percent"), goal]
    sc = (s.get("selftest") or {}).get("screens") or {}
    screens = (f"Screens: {sc.get('covered')} of {sc.get('screens')} used ({sc.get('percent')}%, goal {sc.get('bar') or BAR}%)"
               if sc.get("screens") else "")
    return rows, total, screens


def _table(head: list[str], rows: list[list], total: list) -> list[str]:
    """A plain text table with a line under the head and above the total (pure)."""
    def cell(v) -> str:
        if v is None:
            return "-"
        if isinstance(v, int):
            return f"{v:,}"
        if isinstance(v, float):
            return f"{v:.1f}"
        return str(v)
    body = [[cell(v) for v in r] for r in rows]
    tot = [cell(v) for v in total]
    widths = [max(len(x[i]) for x in [head, *body, tot]) for i in range(len(head))]

    def line(cells: list[str]) -> str:
        return "  " + "  ".join(c.ljust(w) if i == 0 else c.rjust(w) for i, (c, w) in enumerate(zip(cells, widths, strict=True)))
    rule = "  " + "  ".join("-" * w for w in widths)
    return [line(head), rule, *(line(r) for r in body), rule, line(tot)]


def console(s: dict, failures_file: str = "") -> list[str]:
    """What the full test prints at its end (D1158): set 1, the tests by kind; set 2, the code coverage; then where the
    failures and their logs are listed."""
    rows, total = test_rows(s)
    out = ["", "Set 1: the tests"]
    if rows:
        out += _table(["Test type", "Tests", "Pass", "Fail", "Skipped", "% passed"],
                      [[*r, _p(r[2], r[3])] for r in rows], [*total, _p(total[2], total[3])])
        out.append("  (a warning counts as passed; % passed leaves the skipped out)")
    else:
        out.append("  no test figures were found")
    c_rows, c_total, screens = coverage_rows(s)
    out += ["", "Set 2: code coverage"]
    if c_total[1]:
        pct_ = [[r[0], r[1], r[2], f"{r[3]}%" if r[3] is not None else "-", f"{r[4]}%" if r[4] else "-"] for r in c_rows]
        tot = [c_total[0], c_total[1], c_total[2], f"{c_total[3]}%" if c_total[3] is not None else "-", f"{c_total[4]}%"]
        out += _table(["Code", "Lines", "Run", "Covered", "Goal"], pct_, tot)
        if screens:
            out.append("  " + screens)
    else:
        out.append("  no coverage figures were found (the self-test did not run, or did not measure)")
    out += upgrades_lines(s)
    from .resource_watch import lines as resource_lines
    if s.get("resources"):
        out += resource_lines(s["resources"])
    out += api_times_line((s.get("selftest") or {}).get("api_times"))
    if failures_file:
        out += ["", f"What failed, with where its logs are: {failures_file}"]
    return out


def failures_md(s: dict, tests: Path) -> str:
    """Every failure of the run, step by step, each with the report and the logs to read (owner, 11 Dec 2026, 14:56:
    "with a link to file with what failed with logs etc", D1158)."""
    def where(name: str) -> str:
        return str(tests / name)
    lines = [f"# What failed: the full test of {s.get('finished_at', '')}", "",
             f"Version {s.get('version') or '?'}. The summary page: {where(s['folder'])}/index.html", ""]
    n = 0
    d = s.get("dev") or {}
    if d and (not d.get("passed") or d.get("unit_failures")):
        lines += ["## Dev check", "", f"Log: {where(d.get('file') or '')}", ""]
        lines += [f"- {x['title']}: {x.get('why') or 'failed'}" for x in d.get("steps") or [] if not x.get("passed")]
        lines += [f"- {x}" for x in d.get("unit_failures") or []]
        n += sum(1 for x in d.get("steps") or [] if not x.get("passed")) + len(d.get("unit_failures") or [])
        lines.append("")
    st = s.get("selftest") or {}
    if st.get("failed_lines") or (st.get("tally") or {}).get("failed"):
        f = st.get("folder") or ""
        lines += ["## Self-test", "", f"Report: {where(f)}/report.html (and report.xlsx); its output: {where(f)}/runner-output.log; "
                  f"the API's log: .\\eax logs api", ""]
        lines += [f"- {x}" for x in st.get("failed_lines") or []] or ["- (see the report)"]
        n += len(st.get("failed_lines") or []) or int((st.get("tally") or {}).get("failed") or 0)
        lines.append("")
    broke = next((x for x in s.get("steps") or [] if x.get("kind") == "selftest" and not x.get("passed")), None)
    if broke and not (st.get("failed_lines") or (st.get("tally") or {}).get("failed")):
        # no failed check, but the run did not end well: it broke, and the suites after it never ran (D1375)
        f = st.get("folder") or ""
        said = broke.get("why") or st.get("state") or "failed"
        if st.get("reason"):
            said += f", {st['reason']}"
        lines += ["## Self-test", "",
                  f"Its log: {where(f)}/run.log (its end says where it broke); its output: {where(f)}/runner-output.log", "",
                  (f"- the self-test did not end well ({said}): the suites after where it stopped, and the code coverage, "
                   "may not have run"), ""]
        n += 1
    b = s.get("backup") or {}
    if b and (b.get("failed") or not b.get("passed")):
        lines += ["## Backup and restore test", "", f"Report: {where(b['folder'])}/report.md; the restores' logs: .\\eax restores; "
                  "the API's log: .\\eax logs api", ""]
        lines += [f"- {x}" for x in b.get("all_failures") or b.get("failures") or []]
        n += int(b.get("failed") or 0)
        lines.append("")
    for m in s.get("more") or []:
        if (m.get("counts") or {}).get("failed"):
            lines += [f"## {m['title']}", "", f"Report: {where(m['folder'])}/report.md", ""]
            lines += [f"- {x}" for x in m.get("failures") or []]
            n += int(m["counts"]["failed"])
            lines.append("")
    sq = s.get("sonar") or {}
    if sq and sq.get("passed") is False:
        lines += ["## SonarQube", "", f"Report: {where(sq['folder'])}/report.md", "", f"- {sq.get('to_fix')} to fix", ""]
        n += 1
    dr = s.get("dr") or {}
    if dr and dr.get("passed") is False:
        lines += ["## DR drill", "", f"Report: {where(dr['folder'])}/report.md", ""]
        lines += [f"- {x['step']}" for x in dr.get("steps") or [] if x.get("state") == "FAILED"]
        n += 1
        lines.append("")
    for x in s.get("steps") or []:
        if not x.get("passed") and x.get("kind") in ("", "containers") and x.get("why"):
            lines += [f"## {x['title']}", "", f"- {x['why']}", ""]
            n += 1
    if n == 0:
        lines += ["Nothing failed.", ""]
    return "\n".join(lines).rstrip() + "\n"


def build_text(b) -> str:
    """" · build 4812 (a1b2c3d) on main", the build the run tested (D1325); "" for a run before builds were kept."""
    if not isinstance(b, dict) or not b.get("commit"):
        return ""
    n = f"{b['number']} ({str(b['commit'])[:7]})" if b.get("number") else str(b["commit"])[:7]
    return html.escape(f" · build {n}" + (f" on {b['branch']}" if b.get("branch") else "")
                       + (", with changes not committed" if b.get("changes") else ""))


def resources_html(r: dict | None) -> str:
    """Memory and CPU through the run (D1233): the whole run's peaks, then each step's."""
    if not r:
        return ""
    w = r["whole"]
    head = (f'<h2>Memory and CPU</h2><p>All containers\' peak at {html.escape(w.get("peak_memory_at") or "-")}'
            + (f' (during {html.escape(w["peak_memory_step"])})' if w.get("peak_memory_step") else "")
            + f'; CPU\'s peak at {html.escape(w.get("peak_cpu_at") or "-")}' + (f', of {w["cpus"]} CPUs' if w.get("cpus") else "")
            + '.</p>')
    return (head + memory_table(w, r.get("steps") or [])
            + f'<p class="quiet">EA Explorer: this installation\'s own containers. The test containers: the test runner, '
            f'SonarQube and the tests\' own copies of EA Explorer. All: every container on this computer. Sampled every '
            f'{w.get("every_seconds") or "?"} s: {w.get("samples", 0)} samples; each peak is its own moment.</p>')


def memory_table(whole: dict, steps: list[dict]) -> str:
    """EA Explorer's memory, the test containers' and all containers', and the CPU: each its peak and its average, the
    whole run first, then each step, the rows shaded in turn (D1325; owner, 28 Dec 2026, 12:04: "Make the table in
    alternating colors so its easy to read ... add EA explorer memory along with test continer memory ... show average
    memory for each type along with peak like you show CPU"). The website's run page draws the same (it loads this file on
    its own: no import of the package here)."""
    def gb(mb) -> str:
        return "-" if mb is None else f"{float(mb) / 1000:.1f} GB"

    def cpu(v) -> str:
        return "-" if v is None else f"{v}%"

    def cells(x: dict) -> str:
        return "".join(f"<td>{c}</td>" for c in (
            gb(x.get("app_peak_mb")), gb(x.get("app_average_mb")), gb(x.get("test_peak_mb")), gb(x.get("test_average_mb")),
            gb(x.get("peak_memory_mb")), gb(x.get("average_memory_mb")), cpu(x.get("peak_cpu")), cpu(x.get("average_cpu"))))
    rows = ([f'<tr class="whole"><td>The whole run</td>{cells(whole)}</tr>'] if whole else []) + [
        f'<tr><td>{html.escape(str(x.get("title") or ""))}</td>{cells(x)}</tr>' for x in steps]
    return ('<table class="steps memory"><tr><th rowspan="2">Step</th><th colspan="2">EA Explorer memory</th>'
            '<th colspan="2">Test containers\' memory</th><th colspan="2">All containers\' memory</th><th colspan="2">CPU</th></tr>'
            '<tr>' + '<th>Peak</th><th>Average</th>' * 4 + '</tr>' + "".join(rows) + '</table>')


def page(s: dict) -> str:
    """The whole page."""
    rows, total = step_rows(s.get("steps") or [], s.get("began_local") or "", s.get("ended_local") or "", s.get("minutes"))
    steps = ("<tr><th>Step</th><th>Failed</th><th>Total</th><th>% passed</th><th>Start</th><th>End</th><th>Time</th></tr>"
             + "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rows)
             + "<tr class=\"total\">" + "".join(f"<td><b>{html.escape(c)}</b></td>" for c in total) + "</tr>")
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Full test {html.escape(s["finished_at"])}</title>'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><style>{CSS}</style></head><body>'
            f'<h1>EA Explorer full test {_state(s.get("passed"))}</h1>' + headline(s) + PRINT
            + f'<p class="quiet">Version {html.escape(s.get("version") or "?")}' + build_text(s.get("build"))
            + f' · began {html.escape(s.get("started_at") or "")} · '
            f'ended {html.escape(s.get("finished_at") or "")}' + (f' · by {html.escape(s["by"])}' if s.get("by") else "")
            + '</p><table class="steps">' + steps + '</table>' + resources_html(s.get("resources")) + where_it_stands(s)
            + '<div class="grid">' + "".join(cards(s))
            + gaps_card(s.get("gaps")) + '</div>'
            '<p class="quiet">The figures on this page stay when the detailed files are deleted (eax test prune, or System '
            'admin &gt; Self-test &gt; History); its links then no longer open.</p></body></html>')


def totals(s: dict) -> dict:
    """The tests counted (Set 1's total): {"tests", "passed", "failed", "skipped", "percent"}; percent of those counted
    (a skipped test is not), None with none counted."""
    _rows, total = test_rows(s)
    tests, passed, failed, skipped = (int(x or 0) for x in total[1:5])
    counted = passed + failed
    return {"tests": tests, "passed": passed, "failed": failed, "skipped": skipped,
            "percent": round(passed * 100 / counted, 2) if counted else None}


def headline(s: dict, failed_word: str = "failed") -> str:
    """The line at the top (D1325; owner, 28 Dec 2026, 12:05: "On top with passed show percentage, number of tests total,
    number passed and number failed"; "Show release and build number against the test"): the release and build, then the
    share passed, the tests, passed and failed. The website says "not passed" for failed (D1301)."""
    t = s.get("totals") or totals(s)
    parts = [f"Release {s.get('version') or '?'}"] + ([build_text(s.get("build"))[3:]] if build_text(s.get("build")) else [])
    figs = ([f"<b>{t['percent']:.2f}% passed</b>"] if t.get("percent") is not None else []) + [
        f"{t['tests']:,} tests", f"{t['passed']:,} passed", f"{t['failed']:,} {failed_word}"] + (
        [f"{t['skipped']:,} skipped (not counted)"] if t.get("skipped") else [])
    return (f'<p class="headline-figures"><b>{html.escape(" · ".join(parts))}</b><br>' + " · ".join(figs) + "</p>")


def write(tests: Path, summary: dict) -> Path:
    """work/tests/full-<time>/index.html and summary.json; the folder."""
    summary["totals"] = totals(summary)                 # the headline's figures, for the Summary tab too (D1325)
    folder = tests / summary["folder"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "summary.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    (folder / "index.html").write_text(page(summary), encoding="utf-8")
    (folder / "failures.md").write_text(failures_md(summary, tests), encoding="utf-8")     # D1158
    return folder
