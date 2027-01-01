"""The full test's memory and CPU, watched for the whole run (D1233; owner, 18 Dec 2026, 18:55: "On the test run screen
please do type peak memory ... for test and CPU %"; "Put in summary screen please").

While the full test runs (and with clean-restart-full-test from its first step, so the SonarQube scan before up and the
start-up are in it), a thread here asks Docker every EVERY seconds for one `docker stats` of every container on this
computer: this installation, the test runner, SonarQube and the copies the DR drill, release, upgrade, release pack and
lifecycle tests make. Each sample is one line of work/tests/resource-samples.jsonl: the time, all the containers' memory,
their CPU as a share of the CPUs Docker has, the application's memory (this installation's own containers) and the test
containers' (the test runner, SonarQube and the tests' own copies), told apart by their Docker names (D1325; owner, 28 Dec
2026, 11:55: "report should clearly call out in the table the application memory and test container memory, this will
allow easy demarcation"). Before D1325 the test figure was the test runner's alone. summary() makes the run's peaks of them,
the whole run's and each step's, for the summary page, the Summary tab and the console. Nothing here holds a password.
"""

from __future__ import annotations

import json
import os
import subprocess
import threading
import time
from pathlib import Path

FILE = "resource-samples.jsonl"       # in work/tests
# the test containers (D1325): the services that only test, and the Docker projects of the tests' own installations
TEST_SERVICES = ("testrunner", "testrunner-service", "sonarqube", "sonar-scanner")
TEST_PROJECTS = ("eaexplorer-upgrade-test", "eaexplorer-release-test", "eaexplorer-pack-test", "eaexplorer-lifecycle",
                 "eaexplorer-dr")
EVERY = 30                            # seconds between samples (EAX_FULL_SAMPLE_SECONDS)
UNITS = {"B": 1, "KB": 1e3, "MB": 1e6, "GB": 1e9, "TB": 1e12, "KIB": 1024, "MIB": 1024 ** 2, "GIB": 1024 ** 3,
         "TIB": 1024 ** 4}


def every() -> int:
    """Seconds between samples: EAX_FULL_SAMPLE_SECONDS, at least 5."""
    try:
        return max(5, int(os.environ.get("EAX_FULL_SAMPLE_SECONDS") or EVERY))
    except ValueError:
        return EVERY


def size_mb(text: str) -> float:
    """Docker's "1.5GiB", "512MiB", "0B" in MB (1,000,000 bytes, as the resource history counts)."""
    t = (text or "").strip().upper()
    num = t.rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    unit = t[len(num):].strip() or "B"
    try:
        return round(float(num) * UNITS.get(unit, 1) / 1e6, 1)
    except ValueError:
        return 0.0


def _docker(args: list[str]) -> str:
    try:
        p = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=90, check=False)
    except (OSError, subprocess.SubprocessError):
        return ""
    return p.stdout if p.returncode == 0 else ""


def cpus(run=_docker) -> int:
    """How many CPUs Docker has (its NCPU); 0 when it does not say."""
    try:
        return int((run(["info", "--format", "{{.NCPU}}"]) or "0").strip() or 0)
    except ValueError:
        return 0


def own_project() -> str:
    """This installation's Docker project: work/compose-project (set as COMPOSE_PROJECT_NAME by eaxcli.core), else the
    compose file's name."""
    return (os.environ.get("COMPOSE_PROJECT_NAME") or "eaexplorer").strip().lower()


def kind(name: str, own: str) -> str:
    """"test", "app" or "other" for a container's name (<project>-<service>-<n>, or <project>-<service>-run-<id>): a
    test installation's or a testing service's is a test container; the rest of this installation's is the application."""
    n = (name or "").strip().lstrip("/").lower()
    if any(n.startswith(f"{p}-") for p in TEST_PROJECTS if p != own):
        return "test"
    if not n.startswith(f"{own}-"):
        return "other"
    service = n[len(own) + 1:]
    if any(service == x or service.startswith(f"{x}-") for x in TEST_SERVICES):
        return "test"
    return "app"


def sample(run=_docker, ncpu: int = 0, now: float | None = None, own: str | None = None) -> dict | None:
    """One `docker stats` of every container: {"t", "mem_mb", "cpu", "app_mb", "test_mb", "containers"}; None when
    Docker said nothing. cpu is the share of all of Docker's CPUs (docker stats gives 100% a CPU); app_mb this
    installation's application containers, test_mb the test containers (kind())."""
    own = own or own_project()
    out = run(["stats", "--no-stream", "--format", "{{json .}}"])
    if not out.strip():
        return None
    mem = cpu = test = app = app_cpu = test_cpu = 0.0
    n = 0
    for line in out.splitlines():
        try:
            st = json.loads(line)
        except ValueError:
            continue
        if not isinstance(st, dict):
            continue
        used = size_mb((st.get("MemUsage") or "").partition("/")[0])
        try:
            c = float(str(st.get("CPUPerc") or "0").strip().rstrip("%") or 0)
        except ValueError:
            c = 0.0
        mem, cpu, n = mem + used, cpu + c, n + 1
        k = kind(st.get("Name") or "", own)
        if k == "test":
            test, test_cpu = test + used, test_cpu + c
        elif k == "app":
            app, app_cpu = app + used, app_cpu + c
    # a share of every CPU: docker stats' figures are read one container after another, so their sum can pass the whole
    # machine for a moment (the full test of 31 Dec 2026: 105.7% of 16 CPUs); never more than all of them (D1385)
    share = (lambda x: min(100.0, round(x / ncpu, 1))) if ncpu else (lambda x: round(x, 1))
    return {"t": round(now if now is not None else time.time(), 1), "mem_mb": round(mem, 1),
            "cpu": share(cpu), "app_mb": round(app, 1), "test_mb": round(test, 1),
            "app_cpu": share(app_cpu), "test_cpu": share(test_cpu),      # each group's CPU too (D1385)
            "containers": n}


class Watch:
    """The sampling thread: start(fresh) empties the file first; stop() ends it. A sample that fails is skipped."""

    def __init__(self, path: Path, run=_docker, seconds: int | None = None):
        self.path, self.run, self.seconds = Path(path), run, seconds or every()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.ncpu = 0

    def start(self, fresh: bool = True) -> Watch:
        """Sampling started in the background (fresh: the file emptied first); itself, to keep and stop later."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if fresh:
            self.path.write_text("", encoding="utf-8")
        self.ncpu = cpus(self.run)
        self._thread = threading.Thread(target=self._loop, name="eax-resource-watch", daemon=True)
        self._thread.start()
        return self

    def once(self) -> dict | None:
        """One sample taken and added to the file; the sample, or None when Docker gave none or it could not be kept."""
        if not self.ncpu:                  # Docker did not say at the start (busy): asked again, not summed as one CPU (D1385)
            self.ncpu = cpus(self.run)
        s = sample(self.run, self.ncpu)
        if s is not None:
            s["cpus"] = self.ncpu
            try:
                with self.path.open("a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps(s) + "\n")
            except OSError:
                return None
        return s

    def _loop(self) -> None:
        while not self._stop.is_set():
            self.once()
            self._stop.wait(self.seconds)

    def stop(self) -> None:
        """Sampling ended (waits up to 5 s for the thread)."""
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5)


def read(path: Path) -> list[dict]:
    """The samples kept, in time order (a broken line skipped)."""
    out = []
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    for line in lines:
        try:
            s = json.loads(line)
        except ValueError:
            continue
        if isinstance(s, dict) and isinstance(s.get("t"), (int, float)):
            out.append(s)
    return sorted(out, key=lambda s: s["t"])


def _clock(t: float) -> str:
    return time.strftime("%H:%M", time.localtime(t))


def _figures(rows: list[dict]) -> dict:
    top = max(rows, key=lambda s: s.get("mem_mb") or 0)
    busy = max(rows, key=lambda s: s.get("cpu") or 0)
    apps = [s["app_mb"] for s in rows if isinstance(s.get("app_mb"), (int, float))]   # none in samples before D1325
    return {"peak_memory_mb": top.get("mem_mb"), "peak_memory_at": _clock(top["t"]),
            "app_peak_mb": max(apps) if apps else None,
            "app_average_mb": round(sum(apps) / len(apps), 1) if apps else None,
            "test_peak_mb": max(s.get("test_mb") or 0 for s in rows),
            "test_average_mb": round(sum(s.get("test_mb") or 0 for s in rows) / len(rows), 1),
            "peak_cpu": busy.get("cpu"), "peak_cpu_at": _clock(busy["t"]),
            "average_cpu": round(sum(s.get("cpu") or 0 for s in rows) / len(rows), 1),
            "average_memory_mb": round(sum(s.get("mem_mb") or 0 for s in rows) / len(rows), 1), "samples": len(rows),
            **_group_cpu(rows)}


def _group_cpu(rows: list[dict]) -> dict:
    """The application's and the tests' CPU, peak and average (D1385); nothing for samples made before they were kept."""
    out = {}
    for g in ("app", "test"):
        xs = [s[f"{g}_cpu"] for s in rows if isinstance(s.get(f"{g}_cpu"), (int, float))]
        if xs:
            out[f"{g}_peak_cpu"], out[f"{g}_average_cpu"] = max(xs), round(sum(xs) / len(xs), 1)
    return out


def summary(samples: list[dict], times: dict | None = None) -> dict | None:
    """The whole run's peaks and each step's (times: a step's title -> (start, end)); None without samples."""
    if not samples:
        return None
    whole = _figures(samples)
    top_t = max(samples, key=lambda s: s.get("mem_mb") or 0)["t"]
    steps = []
    for title, (t0, t1) in (times or {}).items():
        rows = [s for s in samples if t0 - 1 <= s["t"] <= t1 + 1]
        if rows:
            steps.append({"title": title, **_figures(rows)})
        if t0 - 1 <= top_t <= t1 + 1:
            whole["peak_memory_step"] = title
    steps.sort(key=lambda x: (times or {})[x["title"]][0])
    gaps = [b["t"] - a["t"] for a, b in zip(samples, samples[1:], strict=False)]
    whole["every_seconds"] = round(sorted(gaps)[len(gaps) // 2]) if gaps else None
    whole["cpus"] = next((s.get("cpus") for s in reversed(samples) if s.get("cpus")), None)
    return {"whole": whole, "steps": steps}


def gb(mb) -> str:
    """MB as "8.1 GB"."""
    return "-" if mb is None else f"{float(mb) / 1000:.1f} GB"


def lines(r: dict | None) -> list[str]:
    """The console's lines (and report.md's): the whole run, then each step."""
    if not r:
        return ["", "Set 3: memory and CPU", "  no samples (Docker did not answer docker stats)"]
    w = r["whole"]
    out = ["", "Set 3: memory and CPU (every container on this computer, sampled every "
           f"{w.get('every_seconds') or EVERY} s)",
           f"  EA Explorer memory: peak {gb(w.get('app_peak_mb'))}, average {gb(w.get('app_average_mb'))}",
           f"  test containers' memory: peak {gb(w['test_peak_mb'])}, average {gb(w.get('test_average_mb'))}",
           f"  all containers' memory: peak {gb(w['peak_memory_mb'])} at {w['peak_memory_at']}"
           + (f" (during {w['peak_memory_step']})" if w.get("peak_memory_step") else "")
           + f", average {gb(w.get('average_memory_mb'))}",
           f"  peak CPU {w['peak_cpu']}% at {w['peak_cpu_at']}, average {w['average_cpu']}%"
           + (f" (of {w['cpus']} CPUs)" if w.get("cpus") else "")]
    for x in r.get("steps") or []:
        out.append(f"  {x['title']}: EA Explorer {gb(x.get('app_peak_mb'))} peak, {gb(x.get('app_average_mb'))} average; "
                   f"test containers {gb(x['test_peak_mb'])} peak, {gb(x.get('test_average_mb'))} average; "
                   f"all {gb(x['peak_memory_mb'])} peak, {gb(x.get('average_memory_mb'))} average; "
                   f"CPU {x['peak_cpu']}% peak, {x['average_cpu']}% average")
    return out
