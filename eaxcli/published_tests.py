"""The full test's summary on the website, with the release notes (D1301; owner, 27 Dec 2026, 14:38: "Moving forward from
next release onwards I also want to publish the test report of the release, the summary page").

At the end of eax test full the run's summary (fullreport.gather) is kept as releases/tests/<run>.json, a public copy
with what the summary page prints and nothing else: when it ran, the version, how long, passed or not, each step's
result and minutes, the tests by kind (set 1) and the code coverage (set 2), SonarQube's counts. No failure text, no
file or folder name, no person, no host: those stay in work/tests. eax site build also picks up a run still only in
work/tests (one made before this, or by a run whose recording failed). tools/build_website.py makes the pages:
Releases › Test reports (the newest five) and its archive, a page a run, and each release's notes listing its runs.

Every run with a release number is kept, a page a run, under the release it ran against (D1323).

The verdict (owner, 27 Dec 2026, 14:50: "we cant go around callling things failed, if we publish them. No test suite runs
with 100% accuracy. If we fall below 95% we will fail it unless smoke test fails"): passed when at least 95% of the tests
counted passed (a skipped test not counted) and the smoke checks all passed; else "below 95%" or "smoke test not passed".
Nothing in the copy says failed: a step is ok or not, with its share passed. Memory and CPU through the run are in it too
(the peaks, the averages and each step's, D1233), and the API's response times (D1305). Standard library only."""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import fullreport

RUN = re.compile(r"^full-(\d{8}T\d{6}Z)$")
NAME = re.compile(r"^\d{8}T\d{6}Z$")
VERSION = re.compile(r"^\d+(\.\d+){1,3}(-[0-9A-Za-z.]+)?$")
TEXT_MAX = 120
PASS_BAR = 95.0                  # the share of the tests that must pass (owner, 14:50)


def version_key(v: str) -> tuple:
    """19.10.0 after 19.9.0; a pre-release (20.0.0-rc.1) before its release."""
    main, _, pre = (v or "").partition("-")
    nums = tuple(int(x) for x in main.split(".") if x.isdigit())
    nums = nums + (0,) * (4 - len(nums))
    return nums + ((0, pre) if pre else (1, ""))


def wanted(version: str) -> bool:
    """Every run with a release number is published, whichever release it ran against, as often as it ran (D1323; the
    owner, 28 Dec 2026, 11:17: "A test can run against any release. We put in the release number in the test. For a
    release we can run a test multiple times. On multiple days"); before, only runs of versions after 19.6.0 (D1301)."""
    return bool(VERSION.match(version or ""))


def _clean(text, most: int = TEXT_MAX) -> str:
    """A step's title as it may go on the web: one line, no path, short."""
    s = re.sub(r"([A-Za-z]:)?[\\/][^\s]*", "", str(text or ""))
    return " ".join(s.split())[:most]


def _clock(v) -> str:
    """A step's start or end as the summary page shows it (10:42): nothing else."""
    m = re.fullmatch(r"\d{1,2}:\d{2}(:\d{2})?", str(v or "").strip())
    return m.group(0) if m else ""


def _int(v) -> int:
    try:
        return int(v or 0)
    except (TypeError, ValueError):
        return 0


def _num(v):
    try:
        return None if v is None else round(float(v), 1)
    except (TypeError, ValueError):
        return None


def public(summary: dict) -> dict | None:
    """The public copy of a run's summary, or None when it is not one to publish (an older version, no run name)."""
    m = RUN.match(str(summary.get("folder") or ""))
    version = str(summary.get("version") or "")
    if not m or not wanted(version):
        return None
    rows, total = fullreport.test_rows(summary)
    cov_rows, cov_total, screens = fullreport.coverage_rows(summary)
    sonar = summary.get("sonar") or {}
    steps = []
    for x in summary.get("steps") or []:
        fo = x.get("failed_of")
        steps.append({"title": _clean(x.get("title")), "ok": bool(x.get("passed")),
                      "passed_of": ([_int(fo[1]) - _int(fo[0]), _int(fo[1])] if isinstance(fo, (list, tuple)) and len(fo) == 2
                                    else None),
                      "minutes": _num(x.get("minutes")), "within": _clean(x.get("within"), 40),
                      "start": _clock(x.get("start")), "end": _clock(x.get("end")), "skipped": bool(x.get("skipped"))})
    run = summary.get("selftest") or {}
    cov, scr = run.get("coverage") or {}, run.get("screens") or {}
    t_total = [total[0], *(_int(v) for v in total[1:5])]
    counted = t_total[2] + t_total[3]
    share = t_total[2] * 100 / counted if counted else None          # judged unrounded: 94.99% is under the bar
    rate = round(share, 2) if share is not None else None
    smoke = ((run.get("by_suite") or {}).get("smoke") or {})
    verdict = ("smoke" if isinstance(smoke, dict) and _int(smoke.get("failed")) else
               "passed" if share is not None and share >= PASS_BAR else "below")
    return {"run": m.group(1), "version": version, "started_at": str(summary.get("started_at") or "")[:20],
            "finished_at": str(summary.get("finished_at") or "")[:20], "minutes": _num(summary.get("minutes")),
            "began_local": _clock(summary.get("began_local")), "ended_local": _clock(summary.get("ended_local")),
            "verdict": verdict, "pass_rate": rate, "pass_bar": PASS_BAR, "steps": steps,
            "tests": {"rows": [[_clean(r[0]), *(_int(v) for v in r[1:5])] for r in rows], "total": t_total},
            "coverage": {"rows": [[_clean(r[0]), _int(r[1]), _int(r[2]), _num(r[3]), _num(r[4])] for r in cov_rows],
                         "total": [cov_total[0], _int(cov_total[1]), _int(cov_total[2]), _num(cov_total[3]), _num(cov_total[4])],
                         "screens": _clean(screens, 200),
                         # the figures of the summary page's rings and its "where it stands" line
                         "figures": {k: _num(cov.get(k)) for k in ("api", "jobs", "percent", "goal")}
                         | {k: _int(cov.get(k)) for k in ("api_lines", "api_run", "jobs_lines", "jobs_run", "lines", "run")},
                         "screen_figures": ({"screens": _int(scr.get("screens")), "covered": _int(scr.get("covered")),
                                             "percent": _num(scr.get("percent")), "bar": _num(scr.get("bar"))}
                                            if scr.get("screens") else None)},
            "sonar": ({k: _int(sonar.get(k)) for k in ("to_fix", "issues", "hotspots", "accepted")} | {"ok": bool(sonar.get("passed"))}
                      if sonar else None),
            "build": build(summary.get("build")),
            "resources": resources(summary.get("resources")),
            "api_times": api_times(run.get("api_times"))}


def api_times(a) -> dict | None:
    """The API's response times (D1305): figures and the API's own paths (as its public documentation names them)."""
    if not isinstance(a, dict):
        return None
    path = re.compile(r"^(GET|POST|PUT|PATCH|DELETE) /api/[\w{}./-]+$")
    return {**{k: _int(a.get(k)) for k in ("checks", "calls", "endpoints", "median_ms", "mean_ms", "p95_ms", "max_ms",
                                           "refused_median_ms", "refused_calls")},
            "by_method": {m: {"median_ms": _int(v.get("median_ms")), "checks": _int(v.get("checks"))}
                          for m, v in (a.get("by_method") or {}).items()
                          if m in ("GET", "POST", "PUT", "PATCH", "DELETE") and isinstance(v, dict)},
            "slowest": [{"endpoint": str(x.get("endpoint")), "ms": _int(x.get("ms"))} for x in (a.get("slowest") or [])[:10]
                        if isinstance(x, dict) and path.match(str(x.get("endpoint") or ""))]}


MEMORY_KEYS = ("peak_memory_mb", "average_memory_mb", "app_peak_mb", "app_average_mb", "test_peak_mb", "test_average_mb",
               "peak_cpu", "average_cpu", "app_peak_cpu", "app_average_cpu", "test_peak_cpu", "test_average_cpu")  # D1385


def build(b) -> dict | None:
    """The build the run tested (D1325): git's commit count on the branch (the build number), the commit, the branch,
    whether the code had changes not committed; figures and git's own names only."""
    if not isinstance(b, dict) or not re.fullmatch(r"[0-9a-f]{7,40}", str(b.get("commit") or "")):
        return None
    return {"number": _int(b.get("number")) or None, "commit": str(b["commit"])[:12],
            "branch": _clean(re.sub(r"[^\w./-]", "", str(b.get("branch") or "")), 60), "changes": bool(b.get("changes"))}


def resources(r) -> dict | None:
    """Memory and CPU through the run (resource_watch.summary): the whole run's peaks and averages, when they came, the
    CPUs, and each step's peaks; figures and clock times only."""
    if not isinstance(r, dict) or not isinstance(r.get("whole"), dict):
        return None
    w = r["whole"]
    return {"whole": {k: _num(w.get(k)) for k in MEMORY_KEYS} | {"cpus": _int(w.get("cpus")) or None,
                                                                "peak_memory_at": _clock(w.get("peak_memory_at")),
                                                                "peak_cpu_at": _clock(w.get("peak_cpu_at")),
                                                                "peak_memory_step": _clean(w.get("peak_memory_step"), 80)},
            "steps": [{"title": _clean(x.get("title"), 80), **{k: _num(x.get(k)) for k in MEMORY_KEYS}}
                      for x in r.get("steps") or [] if isinstance(x, dict)]}


def record(summary: dict, dest: Path) -> Path | None:
    """Keeps a run's public copy as dest/<run>.json (dest is releases/tests); None when it is not one to publish."""
    p = public(summary)
    if not p:
        return None
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / f"{p['run']}.json"
    out.write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return out


def pick_up(tests: Path, dest: Path) -> list[Path]:
    """Every run in work/tests (full-<time>/summary.json) not yet in dest, recorded now; what was recorded."""
    got = []
    if not tests.is_dir():
        return got
    for folder in sorted((p for p in tests.iterdir() if p.is_dir() and RUN.match(p.name)), key=lambda p: p.name):
        if (dest / f"{RUN.match(folder.name).group(1)}.json").is_file():
            continue
        try:
            s = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        out = record(s, dest) if isinstance(s, dict) else None
        if out:
            got.append(out)
    return got


def runs(dest: Path) -> list[dict]:
    """The kept runs, newest first; a file that is not a run's public copy is left out."""
    out = []
    for f in sorted(dest.glob("*.json"), key=lambda f: f.name) if dest.is_dir() else []:
        if not NAME.match(f.stem):
            continue
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(r, dict) and r.get("run") == f.stem and wanted(str(r.get("version") or "")):
            out.append(r)
    return sorted(out, key=lambda r: r["run"], reverse=True)
