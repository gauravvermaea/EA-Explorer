"""Test runs started by the operations helper (phase 36.1, D367, D523, D525).

The helper has Docker, so it starts the test runner (image eaexplorer/testrunner:<version>, built by `eax test` or
`docker compose --profile test build testrunner`) with the api container's settings on the backend and frontend
networks, and, for the security suite, an OWASP ZAP baseline scan of the front door and Trivy scans of EA Explorer's
images next to it; then the runner reads their reports (collect) and closes the run. Files: work/tests/<folder>.

  GET  /tests                   whether the runner image is there, the run going on (if any)
  POST /tests                   {run_id, level, suites, role, area, watch, by}: start a run the API has recorded (Self-test)
  POST /tests/stop              {run_id, by}: stop it (the runner ends at its next step; if it does not, it is removed)
  POST /tests/build             {by, then?}: build the runner image (`eax test --build` in the Command centre's
                                short-lived container, D554), then start `then` (a run the API recorded) if given (D570)
  GET  /tests/build/<id>?from=  the build's record, its log from byte `from` and its steps
  POST /tests/settings          {auto_build, keep_days, by}: build it automatically after each start or update; how many
                                days test results are kept (R2.43) (persist/settings.json)
  POST /tests/results/delete    {folders}: removes test runs' folders in work/tests (R2.43)
  ops.py test [--smoke|--detailed] [--suite S]... [--role R] [--area A] [--version V] [--ci]
                                the same from `eax test`, at once, following the runner's output in the console
  ops.py test failed [N] [--warnings] [--new]
                                only the checks that failed in run N (the newest finished run when no N), R2.36;
                                --new: and the API scenarios and journeys run N never had (D1345)

Bound to ops.py's helpers with bind(globals()) (ops.py runs as __main__, so it is not imported back)."""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import socket
import subprocess
import threading
import time

H: dict = {}                                   # ops.py's globals: docker, containers, jobs, _in_background...
SUITES = ("api", "api-scenario", "ui", "story", "demos", "tutorials", "db", "jobs", "mcp", "security", "reports", "performance", "attack", "backup", "restore")   # story (D1026); performance (R5.18); attack (R8.2); backup (R2.45), then restore (R3.8, the command line only)
# only when asked for by name, never in the full test (owner, 15 Nov 2026: "I dont want full test to run performance test"; R5.29)
ON_DEMAND = ("performance", "attack")            # by name only, never in the full test (R5.29, R8.2)
FULL_SUITES = tuple(s for s in SUITES if s not in ON_DEMAND)
# the quick test (D1190; owner, 14 Dec 2026, 12:30: "Is it possible to have something more than a smoke test but not full
# test"; "I want the tests to run under 15 min"; "Build this quick test"; 12:31: "Put it on the main page where can do full and
# smoke tests"): every API endpoint as every role, every page and journey in the browser, the database, the job queue and
# MCP; never longer than QUICK_MINUTES: at the limit the run is stopped, and what ran is its report. The API keeps the same
# list (eax/testing/store.py QUICK_SUITES; tests/test_d1190_quick_test.py keeps the two in step).
QUICK_SUITES = ("api", "ui", "db", "jobs", "mcp")
QUICK_MINUTES = 15
LIMIT_MARGIN = 75                               # seconds before the limit the stop is asked: the runner is removed a minute later
ALIASES = {"backup-restore": "restore"}   # R5.6-B1: eax runs it itself (eaxcli/backup_restore.py); a run leaves it out
ZAP_IMAGE = os.environ.get("EAX_IMAGE_ZAP", "ghcr.io/zaproxy/zaproxy:2.16.1")     # R5.17: 2.15.0 was out of date
# ZAP's Java given a ceiling (owner, 27 Dec 2026, 06:34: "Yes add ZAP cealing"; D1290): left to itself zap.sh gives Java a
# quarter of the machine's memory, and the full test of 27 Dec rose by 4.5 GB in the signed-in scan and 6 GB in the full
# scan (the peak, 12.9 GB). "-z" hands it to zap.sh, which takes an argument starting with -Xmx as Java's (zap.sh 2.16:
# after its own sizing, so it wins); Java then collects its garbage sooner, nothing is stopped. EAX_TEST_ZAP_MEMORY: 1g, 3g
ZAP_MEMORY = os.environ.get("EAX_TEST_ZAP_MEMORY", "2g")


def zap_memory() -> list[str]:
    """The packaged scans' -z option that sets Java's ceiling: -Xmx<EAX_TEST_ZAP_MEMORY> (a number and m or g only)."""
    size = ZAP_MEMORY.strip().lower()
    return ["-z", f"-Xmx{size}"] if re.fullmatch(r"[1-9][0-9]{0,5}[mg]", size) else []
TRIVY_IMAGE = os.environ.get("EAX_IMAGE_TRIVY", "aquasec/trivy:0.60.0")
K6_IMAGE = os.environ.get("EAX_IMAGE_K6", "grafana/k6:0.54.0")                  # the load test (R5.18, D695)
WORK = "/eax-work"
_lock = threading.Lock()
current: dict = {}


def bind(ns: dict) -> None:
    """Takes ops.py's helpers."""
    H.update(ns)


def suites_of(args: list[str] | str | None) -> list[str]:
    """The suites asked for, checked (the full test's when none or all: every suite but performance, R5.29)."""
    if isinstance(args, str):
        args = args.replace(",", " ").split()
    asked = [ALIASES.get(a.lower(), a.lower()) for a in (args or []) if a and not a.startswith("--")]
    if not asked or "all" in asked:
        return list(FULL_SUITES)
    bad = [a for a in asked if a not in SUITES]
    if bad:
        raise ValueError(f"Unknown suite {', '.join(bad)}: choose from {', '.join(SUITES)} (or all).")
    return [s for s in SUITES if s in asked]


def _api_container() -> dict:
    api = [s for s in H["api_servers"]() if s["state"] == "running"]
    if not api:
        raise RuntimeError("The API is not running: start EA Explorer first (eax up).")
    return json.loads(H["docker"]("inspect", "--format", "{{json .}}", api[0]["id"]))


def runner_image(info: dict | None = None) -> str:
    """The test runner's image for this version."""
    info = info or _api_container()
    tag = info["Config"]["Image"].rsplit(":", 1)[-1] if ":" in info["Config"]["Image"] else "dev"
    return f"eaexplorer/testrunner:{tag}"


def image_present(image: str) -> bool:
    """Whether an image is there."""
    try:
        H["docker"]("image", "inspect", image, timeout=30)
        return True
    except RuntimeError:
        return False


def host_work() -> str:
    """The work folder's path on the host (the source of this helper's /eax-work mount): new containers bind it."""
    me = json.loads(H["docker"]("inspect", "--format", "{{json .Mounts}}", socket.gethostname()))
    for m in me:
        if m.get("Destination") == WORK:
            return m["Source"]
    raise RuntimeError("The operations helper has no /eax-work mount.")


def host_mount(dest: str) -> str:
    """The host's source of one of this helper's own mounts ("" when it has none)."""
    try:
        me = json.loads(H["docker"]("inspect", "--format", "{{json .Mounts}}", socket.gethostname()))
    except Exception:  # noqa: BLE001 - not in a container, or Docker away
        return ""
    return next((m.get("Source") or "" for m in me if m.get("Destination") == dest), "")


def test_data_folder(work: str) -> str:
    """testbench/data beside the work folder, in the host's own spelling: on Windows the work mount's source is
    C:\\...\\work, so cutting at "/" left "...\\work/testbench/data", a folder that does not exist, and Docker mounted an
    empty one (R2.0.1: the laptop's full run found no deliveries/good.xlsx)."""
    sep = "\\" if "\\" in work and "/" not in work else "/"
    base = re.sub(r"[\\/]work$", "", work.rstrip("\\/"))
    return sep.join([base, "testbench", "data"])


def _networks(info: dict) -> list[str]:
    return list(((info.get("NetworkSettings") or {}).get("Networks") or {}).keys())


NOT_BUILT = ("The test runner is prepared when a test starts (the first time about 1.5 GB, 5 to 15 minutes); "
             "nothing to do by hand.")


def status() -> dict:
    """The self-test's state: running, the runner image and its build, the settings."""
    extra = {"build": build_status(), "auto_build": auto_build(_deployment()), "keep_days": keep_days(), "size_gb": RUNNER_SIZE_GB,
             "build_minutes": BUILD_MINUTES}
    try:
        image = runner_image()
        present = image_present(image)
    except RuntimeError as exc:
        return {"image": "", "image_present": False, "running": dict(current), "message": str(exc), **extra}
    risky_ok, risky_why = attack_allowed()        # the risky suite and full site replication: test installations only
    return {"image": image, "image_present": present, "running": dict(current),
            "message": "" if present else NOT_BUILT, "risky_allowed": risky_ok, "risky_why": "" if risky_ok else risky_why, **extra}


# ---------------------------------------------------------------- building the runner from the page (D570)
RUNNER_SIZE_GB = 1.5
BUILD_MINUTES = [5, 15]
SETTINGS = "settings.json"                     # in persist/ (D558): {"testrunner_auto_build": true|false, ...}
AUTO_KEY = "testrunner_auto_build"
BUILD_STEPS = (("base", "Base image (python:3.12-slim)"), ("python", "Python packages"),
               ("chromium", "Chromium for the browser tests"), ("scanners", "Scanners (pip-audit)"),
               ("code", "EA Explorer's code"))
build_state: dict = {}                         # {busy, run_id, by, then, started, state, reason}


def _persist():
    try:
        from eaxcli import persist
        return persist
    except Exception:  # noqa: BLE001 - an older compose file without the eaxcli mount
        return None


def _deployment() -> str:
    try:
        return H["_values"](H["_read_config"]()).get("EAX_DEPLOYMENT", "")
    except Exception:  # noqa: BLE001
        return ""


def auto_build(deployment: str = "") -> bool:
    """Build the runner automatically after each start or update: persist/settings.json, else on everywhere (owner,
    11 Nov 2026, D584: a test right after a start should not wait for the build; about 1.5 GB of disk)."""
    default = True
    P = _persist()
    if P is None:
        return default
    data, _warn = P.read_json(P.folder() / SETTINGS, {})
    value = data.get(AUTO_KEY)
    return default if value is None else bool(value)


def set_auto_build(on: bool, by: str = "") -> dict:
    """Whether the runner is built by itself after an update."""
    P = _persist()
    if P is None:
        raise RuntimeError("persist/ is not reachable from the operations helper (docker-compose.yml mounts it).")
    path = P.folder() / SETTINGS
    data, _warn = P.read_json(path, {"version": P.VERSION})
    data.update({AUTO_KEY: bool(on), f"{AUTO_KEY}_by": by or "?",
                 f"{AUTO_KEY}_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    P.write_json(path, data)
    return {"auto_build": bool(on)}


KEEP_KEY = "testrunner_keep_days"              # how long test results are kept (R2.43): 0 keeps them


def keep_days() -> int:
    """How many days test results are kept."""
    P = _persist()
    if P is None:
        return 30
    data, _warn = P.read_json(P.folder() / SETTINGS, {})
    try:
        return max(0, int(data.get(KEEP_KEY, 30)))
    except (TypeError, ValueError):
        return 30


def set_keep_days(days: int, by: str = "") -> dict:
    """Sets how many days test results are kept."""
    P = _persist()
    if P is None:
        raise RuntimeError("persist/ is not reachable from the operations helper (docker-compose.yml mounts it).")
    if int(days) < 0 or int(days) > 3650:
        raise ValueError("Keep test results 0 (always) to 3650 days.")
    path = P.folder() / SETTINGS
    data, _warn = P.read_json(path, {"version": P.VERSION})
    data.update({KEEP_KEY: int(days), f"{KEEP_KEY}_by": by or "?",
                 f"{KEEP_KEY}_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    P.write_json(path, data)
    return {"keep_days": int(days)}


def delete_results(folders: list[str]) -> dict:
    """Removes test runs' folders in work/tests (R2.43): the report, the log, the videos and screenshots; and the
    detailed files of a full test's steps, folders or files (D825). Only plain names directly under work/tests;
    returns which went and which could not."""
    removed, left = [], []
    base = os.path.realpath(f"{WORK}/tests")
    for name in folders:
        name = str(name or "")
        path = os.path.realpath(os.path.join(base, name))
        if not re.match(r"^[A-Za-z0-9._-]+$", name) or os.path.dirname(path) != base:
            left.append(name)
            continue
        if not os.path.exists(path):
            removed.append(name)
            continue
        if os.path.isfile(path) and not os.path.islink(path):    # a file there too: a dev check's log (D825)
            try:
                os.remove(path)
            except OSError:
                pass
        else:
            shutil.rmtree(path, ignore_errors=True)
        (left if os.path.exists(path) else removed).append(name)
    return {"removed": removed, "left": left}


def build_steps(log: str, finished: bool = False, ok: bool = False) -> list[dict]:
    """The build's steps from its plain log: base (FROM / load metadata), then the EAX-STEP markers the Dockerfile
    echoes; each step before the last seen is done; the last is running until the build ends."""
    seen = []
    if re.search(r"load metadata for|FROM docker\.io|\[1/\d+\] FROM", log):
        seen.append("base")
    for m in re.finditer(r"EAX-STEP (\w+)", log):
        if m.group(1) not in seen:
            seen.append(m.group(1))
    out, last = [], seen[-1] if seen else ""
    for key, label in BUILD_STEPS:
        if key not in seen:
            state = "done" if finished and ok else "waiting"
        elif key != last or (finished and ok):
            state = "done"
        else:
            state = "failed" if finished and not ok else "running"
        out.append({"key": key, "label": label, "state": state})
    return out


def _reason(log: str) -> str:
    lines = [x for x in log.splitlines() if x.strip() and not x.startswith("[finished")]
    bad = [x for x in lines if re.search(r"error|failed|denied|no space|could not|not found", x, re.IGNORECASE)]
    return (bad[-1] if bad else (lines[-1] if lines else "The build stopped without a message."))[-400:]


def build_status() -> dict:
    """The build going on or the last one (from this helper's memory, else the Command centre's history)."""
    st = dict(build_state)
    if not st.get("run_id"):
        try:
            last = [r for r in H["commandcentre"].history(100) if (r.get("argv") or [])[:2] == ["test", "--build"]]
        except Exception:  # noqa: BLE001
            last = []
        if not last:
            return {}
        r = last[0]
        st = {"run_id": r["id"], "by": r.get("by"), "busy": r.get("state") == "running",
              "state": {"done": "done", "running": "running"}.get(r.get("state"), "failed")}
    st.pop("then", None)
    return st


def build_detail(run_id: str, start: int = 0) -> dict:
    """The runner build's state and log, with its steps."""
    d = H["commandcentre"].detail(run_id, 0)
    rec = d["status"]
    log = d["text"]
    finished = rec.get("state") != "running" and not d.get("running")
    ok = finished and rec.get("exit_code") == 0
    return {"status": rec, "text": log[max(0, start):], "next": len(log.encode()) if start == 0 else d["next"],
            "steps": build_steps(log, finished, ok), "finished": finished, "ok": ok,
            "reason": "" if ok or not finished else _reason(log)}


def build(body: dict) -> dict:
    """Start `eax test --build` in the Command centre's short-lived container (it has the installation folder and
    Docker); `then` (a run the API recorded) starts when the image is there."""
    by, then = str(body.get("by") or "someone"), body.get("then") or None
    cc = H["commandcentre"]
    with _lock:
        if build_state.get("busy"):
            if then:
                build_state["then"] = then
            return {k: v for k, v in build_state.items() if k != "then"}
        run_id = cc._new_id("testbuild")
        cc._launch(["test", "--build"], by, run_id, env={"BUILDKIT_PROGRESS": "plain"})
        build_state.clear()
        build_state.update(busy=True, run_id=run_id, by=by, then=then, started=time.time(), state="running", reason="")
    threading.Thread(target=_after_build, args=(run_id,), daemon=True).start()
    return {"run_id": run_id, "busy": True, "state": "running",
            "message": "Building the test runner: about 1.5 GB, 5 to 15 minutes."}


def _after_build(run_id: str) -> None:
    cc = H["commandcentre"]
    time.sleep(5)
    while cc._container(run_id):
        time.sleep(5)
    try:
        d = build_detail(run_id)
        ok, reason = d["ok"], d["reason"]
    except Exception as exc:  # noqa: BLE001
        ok, reason = False, str(exc)
    if ok:
        try:
            ok = image_present(runner_image())
            reason = "" if ok else "The build ended but the image for this version is not there."
        except RuntimeError as exc:
            ok, reason = False, str(exc)
    with _lock:
        then = build_state.get("then")
        build_state.update(busy=False, state="done" if ok else "failed", reason=reason, finished=time.time(), then=None)
    if then and ok:
        try:
            start(then)
        except Exception as exc:  # noqa: BLE001
            print(f"ops: the self-test after the build did not start ({exc})", flush=True)
    elif then and then.get("run_id"):
        try:
            api = _api_container()                       # the runner is not there: the api's own copy closes the run
            H["docker"]("exec", "-e", "EAX_TEST_RESULTS=/tmp/eax-test-results", api["Id"], "python", "-m", "eax.testing",
                        "collect", "--run-id", str(int(then["run_id"])),
                        "--error", f"The test runner could not be built: {reason}"[:1500], timeout=300)
        except Exception as exc:  # noqa: BLE001
            print(f"ops: could not close run {then.get('run_id')} ({exc})", flush=True)


def auto_build_loop() -> None:
    """When the setting is on: build the runner in the background after start-up (and so after an update, which
    starts this helper again), and whenever the image for the running version is missing; looked at every 15 minutes."""
    time.sleep(120)                           # let the stack come up first
    while True:
        try:
            gave_up = build_state.get("state") == "failed" and build_state.get("by") == "automatic build"
            if (auto_build(_deployment()) and not gave_up and not build_state.get("busy") and not current.get("busy")
                    and not image_present(runner_image()) and not H["commandcentre"].busy()):
                print("ops: building the test runner (automatic build is on)", flush=True)
                build({"by": "automatic build"})
        except Exception as exc:  # noqa: BLE001 - the API not up yet, Docker busy: try again later
            print(f"ops: automatic test-runner build skipped ({exc})", flush=True)
        time.sleep(900)


def _runner_args(info: dict, name: str, folder: str, cmd: list[str]) -> list[str]:
    env = [e for e in (info["Config"].get("Env") or []) if not e.startswith(("EAX_ROLE=", "PATH=", "HOME="))]
    args = ["create", "--name", name, "--label", "eaexplorer.test-runner=1"]
    # EAX_RUNNER_NAME: how the installation's containers reach this one (full site replication's simulator, D999)
    for e in env + ["EAX_TEST_RESULTS=/results", "EAX_TEST_DATA=/testdata", f"EAX_RUNNER_NAME={name}"]:
        args += ["-e", e]
    work = host_work()
    # work/tests read only, the run's own folder writable on it: the run reads what is beside it, the unit tests'
    # coverage of the last eax dev check (unit-coverage.json) and the earlier runs' figures, as the compose testrunner
    # does (R14: the full test of 24 Nov 2026 never joined the two coverages, "joined": false, for only the run's folder
    # was mounted here)
    args += ["-v", f"{work}/tests:/results:ro", "-v", f"{work}/tests/{folder}:/results/{folder}"]
    # the test data the browser journeys upload (testbench/data, D580), beside work/ in the installation folder, as
    # docker-compose.yml's testrunner service mounts it (R2.0.1: a run started here had none, so the journeys stopped)
    args += ["-v", f"{test_data_folder(work)}:/testdata:ro"]
    # the api container's secret files, read only (the owner's smoke test from Jenkins, 18 Nov 2026, 12:19: "fe_sendauth:
    # no password supplied"): the passwords live in /run/secrets since they can be rotated, and only the environment was
    # copied, so the runner had none
    for m in info.get("Mounts") or []:
        dest = str(m.get("Destination") or "")
        if m.get("Source") and (dest == "/run/secrets" or dest.startswith("/run/secrets/")):
            args += ["-v", f"{m['Source']}:{dest}:ro"]
    # certificate mode (Release 11, the owner's smoke test, 22 Nov 2026, 20:18: "root certificate file /eax-certs/ca.crt
    # does not exist"): the environment copied says PGSSLROOTCERT=/eax-certs/ca.crt, so the runner needs the api
    # container's own certificates folder too: the same volume, the same subpath (only the api's folder, never the
    # authority's key), read only
    args += certs_mount(info)
    persist = host_mount("/eax-persist")               # persist/, read only: the database checks read its settings
    if persist:                                        # (R3.13: "persist/ is not mounted in the runner")
        args += ["-v", f"{persist}:/persist:ro"]
    nets = _networks(info)
    backend = next((n for n in nets if n.endswith("backend")), nets[0] if nets else "")
    if backend:
        args += ["--network", backend]
    return args + [runner_image(info), *cmd]


def certs_mount(info: dict) -> list[str]:
    """The api container's /eax-certs as a --mount for the runner: [] in password mode (no such mount)."""
    for m in (info.get("HostConfig") or {}).get("Mounts") or []:
        if m.get("Target") == "/eax-certs" and m.get("Type") == "volume" and m.get("Source"):
            sub = ((m.get("VolumeOptions") or {}).get("Subpath") or "api").strip("/")
            return ["--mount", f"type=volume,src={m['Source']},dst=/eax-certs,volume-subpath={sub},readonly"]
    for m in info.get("Mounts") or []:                  # older Docker: the volume by name, the api's folder
        if m.get("Destination") == "/eax-certs" and m.get("Type") == "volume" and m.get("Name"):
            return ["--mount", f"type=volume,src={m['Name']},dst=/eax-certs,volume-subpath=api,readonly"]
    return []


def copy_secrets(source: str, target: str, popen=subprocess.Popen, timeout: int = 60) -> None:
    """The api container's secret files copied into the runner before it starts (the owner's smoke test from Jenkins, 18
    Nov 2026, 12:28, again "fe_sendauth: no password supplied"): compose makes secrets that come from the environment by
    copying a file into each container, not by a mount, so docker inspect lists none to pass on. Streamed from one
    container to the other (docker cp ... - | docker cp - ...), never written to disk here. Raises when it fails: a runner
    with no passwords can only fail."""
    out = popen(["docker", "cp", f"{source}:/run/secrets", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    into = popen(["docker", "cp", "-", f"{target}:/run"], stdin=out.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if out.stdout:
        out.stdout.close()                       # the second one holds it now
    _o, err = into.communicate(timeout=timeout)
    first = out.wait(timeout=timeout)
    if first != 0 or into.returncode != 0:
        said = (out.stderr.read().decode(errors="replace") if out.stderr else "") + (err or b"").decode(errors="replace")
        raise RuntimeError(f"The passwords could not be given to the test runner: {said.strip()[-300:] or 'docker cp failed'}")


def _start_runner(info: dict, name: str, folder: str, cmd: list[str]) -> str:
    for n in (name,):
        try:
            H["docker"]("rm", "-f", n, timeout=60)
        except RuntimeError:
            pass
    cid = H["docker"](*_runner_args(info, name, folder, cmd), timeout=120).strip()
    if info.get("Id"):
        H.get("copy_secrets", copy_secrets)(info["Id"], cid)   # tests put their own in H
    for n in _networks(info):
        if not n.endswith("backend"):
            try:
                H["docker"]("network", "connect", n, cid, timeout=60)
            except RuntimeError:
                pass
    H["docker"]("start", cid, timeout=120)
    return cid


def _wait(cid: str, follow=None, limit: int = 7200, to_file: str = "") -> tuple[int, str]:
    """Waits for the container to end; returns its exit code and output (and prints it as it comes with follow). With
    to_file every line is also written to that file as it comes (R12.1: the full test of 21 Nov 2026 stopped in the
    reports suite and its output, kept only in memory until the end, was lost with the reason)."""
    out: list[str] = []
    if follow or to_file:
        keep = None
        if to_file:
            try:
                keep = open(to_file, "a", encoding="utf-8")   # noqa: SIM115 - closed below, whatever happens
            except OSError:
                keep = None
        try:
            p = subprocess.Popen(["docker", "logs", "-f", cid], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in p.stdout:                     # ends when the container stops
                out.append(line)
                if keep is not None:
                    keep.write(line)
                    keep.flush()
                if follow:
                    follow(line.rstrip("\n"))
            p.wait()
        finally:
            if keep is not None:
                keep.close()
    code = int((H["docker"]("wait", cid, timeout=limit) or "1").strip() or 1)
    if not (follow or to_file):
        out.append(H["docker"]("logs", cid, timeout=120))
    return code, "".join(out)


TOKEN_FILES = ("zap-auth.txt", "attack-auth.txt", "bench-tokens.txt")   # a run's test users' tokens for the helper's scans


def forget_tokens(folder: str) -> None:
    """The tokens left for the helper's scans deleted, however the run ended (R12.1: zap-auth.txt was left behind)."""
    for name in TOKEN_FILES:
        try:
            os.remove(os.path.join(folder, name))
        except OSError:
            pass


def helper_log(folder: str, say):
    """`say` that also keeps each line, with its time, in the run's helper.log (R12.1)."""
    path = os.path.join(folder, "helper.log")

    def said(line: str) -> None:
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S ", time.gmtime()) + str(line) + "\n")
        except OSError:
            pass
        say(line)
    return said


def scans_wanted(folder: str) -> dict | None:
    """A repeat's scans (R2.36): scans.json in the run's folder, {zap, images: [... or "*"]}; None: every scan."""
    try:
        with open(f"{WORK}/tests/{folder}/scans.json", encoding="utf-8") as f:
            got = json.load(f)
        return {"zap": bool(got.get("zap")), "images": [str(i) for i in got.get("images") or []]}
    except (OSError, ValueError):
        return None


def _security_scans(info: dict, folder: str, say) -> None:
    hostdir = f"{host_work()}/tests/{folder}"
    only = scans_wanted(folder)
    nets = _networks(info)
    front = next((n for n in nets if n.endswith("frontend")), "")
    if only is not None and not only["zap"]:
        say("ZAP: not repeated (it passed in the run being repeated)")
    else:
        _zap(hostdir, front, say)
        _zap_api(folder, hostdir, front, say)
    images = sorted({c["image"] for c in H["containers"]() if str(c.get("image", "")).startswith("eaexplorer/")})
    if only is not None and "*" not in only["images"]:
        images = [i for i in images if i in only["images"]]
    _trivy(hostdir, images, say)


def _zap(hostdir: str, front: str, say) -> None:
    say(f"OWASP ZAP baseline scan of the front door ({ZAP_IMAGE})")
    try:
        code, out = _attackscans().run_tagged(["docker", "run", "--rm", *(["--network", front] if front else []), "-v",
                                               f"{hostdir}:/zap/wrk:rw", "-t", ZAP_IMAGE, "zap-baseline.py", "-t",
                                               "https://proxy/", "-J", "zap.json", "-I", *zap_memory()], os.path.basename(hostdir),
                                              "zap-baseline", 3600)
        if code in (124, 127):
            say(f"ZAP did not run: {out.strip()[-300:]}")
    except OSError as exc:
        say(f"ZAP did not run: {exc}")


def _zap_api(folder: str, hostdir: str, front: str, say) -> None:
    """The signed-in ZAP scan (R5.17 (2)): the API's reads in the run's own test data (zap-openapi.json, written by the
    runner), signed in as the run's Architect (zap-auth.txt), its active rules on the query strings. The token file is
    deleted when the scan ends, whatever happens."""
    spec, auth = f"{WORK}/tests/{folder}/zap-openapi.json", f"{WORK}/tests/{folder}/zap-auth.txt"
    if not (os.path.exists(spec) and os.path.exists(auth)):
        say("ZAP signed-in scan: no scope from the runner (an older runner image): left out")
        return
    try:
        with open(auth, encoding="utf-8") as f:
            token = f.read().strip()
    finally:
        try:
            os.remove(auth)
        except OSError:
            pass
    if not re.fullmatch(r"[A-Za-z0-9._~+/=-]{8,8000}", token):
        say("ZAP signed-in scan: the runner's token could not be read: left out")
        return
    env = {**os.environ, "ZAP_AUTH_HEADER_VALUE": f"Bearer {token}"}   # ZAP's packaged scans add it to every request
    say(f"OWASP ZAP signed-in scan of the API's reads in the run's test data ({ZAP_IMAGE})")
    try:
        code, out = _attackscans().run_tagged(
            ["docker", "run", "--rm", *(["--network", front] if front else []), "-v", f"{hostdir}:/zap/wrk:rw",
             "-e", "ZAP_AUTH_HEADER=Authorization", "-e", "ZAP_AUTH_HEADER_VALUE",   # the value from env: not on the command line
             "-t", ZAP_IMAGE, "zap-api-scan.py", "-t", "/zap/wrk/zap-openapi.json", "-f", "openapi", "-O", "https://proxy",
             "-J", "zap-api.json", "-I", "-T", "30", *zap_memory()], folder, "zap-api", 3600, env)
        if code in (124, 127):
            say(f"ZAP signed-in scan did not run: {out.strip()[-300:]}")
    except OSError as exc:
        say(f"ZAP signed-in scan did not run: {exc}")


def _k6(info: dict, folder: str, say) -> None:
    """The load test (R5.18, D695): k6 in its own container on the front door's network, the run's test users' tokens
    from bench-tokens.txt (deleted at once), the plan from bench-plan.json; every container's memory and CPU sampled
    while it runs (bench-resources.json). k6's summary becomes bench-load.json."""
    here = f"{WORK}/tests/{folder}"
    hostdir = f"{host_work()}/tests/{folder}"
    try:
        with open(f"{here}/bench-plan.json", encoding="utf-8") as f:
            plan = json.load(f)
        with open(f"{here}/bench-tokens.txt", encoding="utf-8") as f:
            tokens = f.read().strip()
    except (OSError, ValueError) as exc:
        say(f"k6: no plan from the runner ({exc}): left out")
        return
    finally:
        try:
            os.remove(f"{here}/bench-tokens.txt")
        except OSError:
            pass
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "benchmark.js")
    try:
        shutil.copy(script, f"{here}/benchmark.js")
    except OSError as exc:
        say(f"k6: the script is not in the helper ({exc}): left out")
        return
    nets = _networks(info)
    front = next((n for n in nets if n.endswith("frontend")), "")
    users, minutes = int(plan.get("users") or 20), float(plan.get("minutes") or 2)
    say(f"k6 ({K6_IMAGE}): {users} people at once for {minutes:g} minutes on {len(plan.get('paths') or [])} reads")
    stop = threading.Event()
    samples: dict = {}
    threading.Thread(target=_sample_resources, args=(stop, samples), daemon=True, name="k6-resources").start()
    env = {**os.environ, "TOKENS": tokens}
    try:
        code, out = _attackscans().run_tagged(
            ["docker", "run", "--rm", *(["--network", front] if front else []), "-v", f"{hostdir}:/bench:rw",
             "-e", "TOKENS", "-e", f"TARGET={plan.get('target') or 'https://proxy'}", "-e", f"USERS={users}",
             "-e", f"MINUTES={minutes}", "-e", "PLAN=/bench/bench-plan.json", "-e", "OUT=/bench/bench-load.json",
             K6_IMAGE, "run", "--quiet", "/bench/benchmark.js"], folder, "k6", int(minutes * 60) + 600, env)
        if code in (124, 127):
            say(f"k6 did not run: {out.strip()[-300:]}")
    except OSError as exc:
        say(f"k6 did not run: {exc}")
    finally:
        stop.set()
    try:
        with open(f"{here}/bench-resources.json", "w", encoding="utf-8") as f:
            json.dump(samples, f)
    except OSError:
        pass


def _sample_resources(stop: threading.Event, out: dict, every: float = 5) -> None:
    """Every container's memory (peak, and its limit) and CPU (peak) while the load test runs."""
    while not stop.is_set():
        try:
            lines = H["docker"]("stats", "--no-stream", "--format", "{{json .}}", timeout=60).splitlines()
        except Exception:  # noqa: BLE001 - measuring is never in the test's way
            lines = []
        for line in lines:
            try:
                row = json.loads(line)
                name = str(row.get("Name") or "")
                used, _, limit = str(row.get("MemUsage") or "").partition("/")
                cpu = float(str(row.get("CPUPerc") or "0").rstrip("%") or 0)
            except (ValueError, TypeError):
                continue
            c = out.setdefault(name, {"peak_mb": 0.0, "limit_mb": 0.0, "cpu_peak": 0.0})
            c["peak_mb"] = max(c["peak_mb"], _mb(used))
            c["limit_mb"] = _mb(limit)
            c["cpu_peak"] = max(c["cpu_peak"], cpu)
        stop.wait(every)


def _mb(v: str) -> float:
    m = re.match(r"\s*([0-9.]+)\s*([KMGT]?i?B)", v or "")
    if not m:
        return 0.0
    unit = m.group(2).replace("i", "")
    return float(m.group(1)) * {"B": 1 / 1048576, "KB": 1 / 1024, "kB": 1 / 1024, "MB": 1, "GB": 1024, "TB": 1048576}.get(unit, 1)


def _attackscans():
    """The attack test's scanners (R8.2, attackscans.py beside this file)."""
    try:
        import attackscans
    except ImportError:                                # loaded by path (the tests): its neighbour by path too
        import importlib.util
        spec = importlib.util.spec_from_file_location("attackscans", os.path.join(os.path.dirname(__file__), "attackscans.py"))
        attackscans = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(attackscans)
    return attackscans


def attack_allowed() -> tuple[bool, str]:
    """Whether this installation may be attacked (R8.2): a laptop, or one marked as a test installation."""
    try:
        values = H["_values"](H["_read_config"]())
    except Exception:  # noqa: BLE001 - no config file: a laptop's defaults
        values = {}
    return _attackscans().allowed(values)


def _trivy(hostdir: str, images: list[str], say) -> None:
    for image in images:
        short = re.sub(r"[^a-z0-9-]", "-", image.split("/")[-1].split(":")[0])
        say(f"Trivy scan of {image}")
        try:
            code, out = _attackscans().run_tagged(
                ["docker", "run", "--rm", "-v", "/var/run/docker.sock:/var/run/docker.sock",
                 "-v", "eaexplorer-trivy-cache:/root/.cache/", "-v", f"{hostdir}:/out", TRIVY_IMAGE, "image",
                 "--quiet", "--format", "json", "--output", f"/out/trivy-{short}.json",
                 "--severity", "HIGH,CRITICAL", image], os.path.basename(hostdir), f"trivy-{short}", 3600)
            if code in (124, 127):
                say(f"Trivy did not run on {image}: {out.strip()[-300:]}")
        except OSError as exc:
            say(f"Trivy did not run on {image}: {exc}")


def run_sequence(level: str, suites: list[str], role: str = "", area: str = "", watch: bool = False, run_id: int = 0,
                 by: str = "", trigger: str = "web", follow=None, journeys: list[str] | None = None,
                 pages_only: bool = False, repeat: int | None = None, warnings: bool = False,
                 bench: dict | None = None, live_slow: bool = False, risky: bool = False, replication: bool = False,
                 film: bool = False, limit_minutes: int = 0, howdoi: bool = False, new: bool = False,
                 repeat_from: str = "") -> dict:
    """The whole run: the runner, then (detailed with security) ZAP and Trivy, then collect. Returns {run_id, folder, code};
    limited: true when limit_minutes (the quick test, D1190) ran out and the run was stopped."""
    say = follow or (lambda _m: None)
    with _lock:
        if current.get("busy"):
            raise RuntimeError(f"A self-test is going on already (run {current.get('run_id') or '?'}).")
        current.clear()
        current.update(busy=True, started=time.time(), run_id=run_id, level=level, suites=suites, by=by, stop="")
    folder = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + (f"-run{run_id}" if run_id else "")
    beating = memory = limiter = None
    if "attack" in suites or risky or replication:    # never against a real installation (R8.2, D927, D999)
        ok, why = attack_allowed()
        if not ok:
            with _lock:
                current.update(busy=False, finished=time.time())
            say(why)
            return {"run_id": run_id, "folder": "", "code": 2, "error": why}
    project = H["project"]() or "eaexplorer"
    name = f"{project}-testrunner"
    try:
        info = _api_container()
        image = runner_image(info)
        if not image_present(image):
            raise RuntimeError(f"The test runner image {image} is not there: start the test again (it prepares the runner first).")
        os.makedirs(f"{WORK}/tests/{folder}", exist_ok=True)
        os.chmod(f"{WORK}/tests/{folder}", 0o777)
        current["folder"] = folder
        say = helper_log(f"{WORK}/tests/{folder}", say)   # the helper's own lines kept on disk too (R12.1)
        # test containers left by an earlier run (owner, 14:40), never those of a run still going (its heartbeat, D1254)
        left = _attackscans().sweep(alive=still_going)
        if left:
            say(f"removed {len(left)} test container(s) left by an earlier run: {', '.join(left)}")
        beating = keep_beating(f"{WORK}/tests/{folder}")   # this run is being run, scans and collect included (R2.64)
        memory = memory_watch(folder, run_id, level, suites)  # every container's memory while it runs (R3.5-M1)
        cmd = ["run", "--level", level, "--suites", ",".join(suites), "--trigger", trigger, "--folder", folder]
        for flag, value in (("--run-id", str(run_id) if run_id else ""), ("--by", by), ("--role", role), ("--area", area)):
            if value:
                cmd += [flag, value]
        if watch:
            cmd.append("--watch")
        for j in journeys or []:                       # one browser journey only (D577)
            cmd += ["--journey", j]
        if pages_only:
            cmd.append("--pages-only")
        if howdoi:                                     # the How do I pages only (D1199): eax test howdoi
            cmd.append("--howdoi")
        if risky:                                      # the risky suite too (D927)
            cmd.append("--risky")
        if replication:                                # full site replication (D999); the risky suite runs it too
            cmd.append("--replication")
        if live_slow:                                  # slow motion and pause after each step, to be watched (R5.20)
            cmd.append("--live-slow")
        if film and "tutorials" in suites:             # the tutorials filmed, only when asked (D1133)
            cmd.append("--film")
        for k, v in (bench or {}).items():             # the benchmark's size, people and minutes (R5.18)
            if v:
                cmd += [f"--bench-{k}", str(v)]
        if repeat is not None:                         # the failed checks of an earlier run only (R2.36)
            cmd += ["--repeat", str(int(repeat))] + (["--warnings"] if warnings else []) + (["--new"] if new else [])
            if repeat_from:                            # after a clean restart: that run brought back first (D1352)
                cmd += ["--repeat-from", repeat_from]
        cid = _start_runner(info, name, folder, cmd)
        current["container"] = cid
        say(f"the test runner started ({cid[:12]}); its output: runner-output.log")
        if limit_minutes:                              # the quick test: stopped at its limit, whatever it is doing (D1190)
            limiter = time_limit(limit_minutes, say)
        code, out = _wait(cid, follow, to_file=f"{WORK}/tests/{folder}/runner-output.log.part")
        say(f"the test runner ended with exit {code}")
        m = re.search(r"RUN_ID=(\d+)", out)
        run_id = run_id or (int(m.group(1)) if m else 0)
        current["run_id"] = run_id
        with open(f"{WORK}/tests/{folder}/runner-output.log", "w", encoding="utf-8") as f:
            f.write(out)
        try:                                           # the whole output is kept: the part written as it came goes
            os.remove(f"{WORK}/tests/{folder}/runner-output.log.part")
        except OSError:
            pass
        H["docker"]("rm", "-f", cid, timeout=60)
        if limiter is not None:
            limiter.cancel()
        if current.get("stop") and run_id:
            _collect(info, name, folder, run_id, ["--stopped", current["stop"]])
        elif run_id and code == 0 and ("SCANS_NEXT" in out or (repeat is None and level == "detailed"
                                                                and ("security" in suites or "performance" in suites
                                                                     or "attack" in suites))):
            if os.path.exists(f"{WORK}/tests/{folder}/bench-plan.json"):   # the load test first, on a quiet system (R5.18)
                _k6(info, folder, say)
            if "security" in suites or os.path.exists(f"{WORK}/tests/{folder}/scans.json"):
                _security_scans(info, folder, say)
            if "attack" in suites:                    # the attack test's scanners, each brought up to date first (R8.2)
                _attackscans().run_all(H, info, folder, WORK, host_work(), say)
            code = _collect(info, name, folder, run_id, [], follow)
        elif not run_id:                              # nothing to repeat: no run was made, nor is its folder needed
            try:
                for f in os.listdir(f"{WORK}/tests/{folder}"):
                    os.remove(f"{WORK}/tests/{folder}/{f}")
                os.rmdir(f"{WORK}/tests/{folder}")
            except OSError:
                pass
        return {"run_id": run_id, "folder": folder, "code": code, "limited": bool(limiter is not None and limiter.reached)}
    except Exception as exc:  # noqa: BLE001 - closes the run as an error, with the reason, when it was recorded
        say(f"ERROR: {exc}")
        if run_id:
            with contextlib.suppress(Exception):  # noqa: BLE001, S110
                _collect(_api_container(), name, folder, run_id, ["--error", str(exc)[:1500]])
        return {"run_id": run_id, "folder": folder, "code": 1, "error": str(exc)}
    finally:
        if current.get("folder") == folder:
            forget_tokens(f"{WORK}/tests/{folder}")
            with contextlib.suppress(Exception):  # nothing of this run left running, however it ended; noqa: BLE001, S110 - never in the way of closing the run
                left = _attackscans().sweep(folder)
                if left:
                    say(f"removed {len(left)} test container(s) of this run still there: {', '.join(left)}")
        if limiter is not None:
            limiter.cancel()
        if beating is not None:
            beating.set()
        if memory is not None:
            memory.set()
        with _lock:
            current.update(busy=False, finished=time.time())


class _Limit:
    """The quick test's time limit (D1190): at started + minutes, less LIMIT_MARGIN, the run is asked to stop, as Stop on
    the Self-test page does (the runner removed a minute later if it is still busy, the run closed as stopped)."""

    def __init__(self, minutes: int, say) -> None:
        self.minutes, self.say, self.reached = minutes, say, False
        wait = max(1.0, float(current.get("started") or time.time()) + minutes * 60 - LIMIT_MARGIN - time.time())
        self.timer = threading.Timer(wait, self.fire)
        self.timer.daemon = True

    def fire(self) -> None:
        """The limit reached: the run still going is asked to stop, as Stop on the Self-test page does."""
        if current.get("busy") and not current.get("stop"):
            self.reached = True
            self.say(f"the {self.minutes}-minute limit is reached: the run is stopped; what ran is in the report")
            stop({"by": f"the {self.minutes}-minute limit of the quick test"})

    def cancel(self) -> None:
        """The run ended before its limit: the clock stopped."""
        self.timer.cancel()


def time_limit(minutes: int, say) -> _Limit:
    """Starts the limit's clock (D1190)."""
    lim = _Limit(minutes, say)
    lim.timer.start()
    return lim


def memory_watch(folder: str, run_id: int, level: str, suites: list[str]):
    """Watches every container's memory (the test runner's too) from the run's start to its end (R3.5-M1): memory.md in
    the run's folder and in work/footprint. Never stops a run: without the footprint module or Docker's stats, nothing."""
    try:
        from pathlib import Path

        import footprint
        label = f"self-test {run_id or ''} {level} {','.join(suites)}".replace("  ", " ").strip()
        return footprint.watch_in_background(label, Path(f"{WORK}/tests/{folder}"))
    except Exception:  # noqa: BLE001 - measuring is never in a test's way
        return None


# "being run" (R2.64): the same heartbeat as services/api/eax/testing/alive.py (this helper does not import it): .alive in
# the run's folder every 20 seconds; the API closes a running run as stopped when it is older than 3 minutes
BEAT_FILE, BEAT_EVERY = ".alive", 20


def still_going(folder: str) -> bool:
    """Whether a run's folder had its heartbeat lately (three beats): its run, from here or from eax test full on the
    machine, is still going (D1254)."""
    try:
        return time.time() - os.path.getmtime(os.path.join(WORK, "tests", os.path.basename(folder), BEAT_FILE)) < 3 * BEAT_EVERY
    except OSError:
        return False


def keep_beating(folder: str) -> threading.Event:
    """Writes the run's heartbeat every 20 seconds until stopped."""
    stop = threading.Event()

    def loop() -> None:
        while not stop.is_set():
            try:
                with open(os.path.join(folder, BEAT_FILE), "w", encoding="utf-8") as f:
                    f.write(str(int(time.time())))
            except OSError:
                pass
            stop.wait(BEAT_EVERY)
    threading.Thread(target=loop, daemon=True, name="selftest-heartbeat").start()
    return stop


def _collect(info: dict, name: str, folder: str, run_id: int, extra: list[str], follow=None) -> int:
    cid = _start_runner(info, name, folder, ["collect", "--run-id", str(run_id), *extra])
    code, _ = _wait(cid, follow)
    H["docker"]("rm", "-f", cid, timeout=60)
    return code


def stop(body: dict) -> dict:
    """The runner sees the stop in the database at its next step and ends; if it is in a long step (a scan), it is
    removed after a minute and the run closed as stopped."""
    by = str(body.get("by") or "someone")
    if not current.get("busy"):
        return {"message": "No self-test is running here."}
    current["stop"] = by

    def later() -> None:
        time.sleep(60)
        cid = current.get("container")
        if current.get("busy") and cid:
            try:
                H["docker"]("rm", "-f", cid, timeout=60)
            except RuntimeError:
                pass
    threading.Thread(target=later, daemon=True).start()
    return {"message": "Stopping: the runner ends at its next step."}


def start(body: dict) -> dict:
    """POST /tests from the API: at once, in the background; the Self-test page follows the run in the database."""
    suites = suites_of(body.get("suites"))
    if current.get("busy"):
        raise RuntimeError(f"A self-test is going on already (run {current.get('run_id') or '?'}).")
    threading.Thread(target=run_sequence, kwargs={
        "level": "detailed" if body.get("level") == "detailed" else "smoke", "suites": suites, "role": str(body.get("role") or ""),
        "area": str(body.get("area") or ""), "watch": bool(body.get("watch")), "run_id": int(body.get("run_id") or 0),
        "by": str(body.get("by") or ""), "trigger": "web", "journeys": [str(j) for j in body.get("journeys") or []][:20],
        "pages_only": bool(body.get("pages_only")),
        "repeat": int(body["repeat"]) if body.get("repeat") is not None else None,   # a repeat (R2.36)
        "warnings": bool(body.get("warnings")), "live_slow": bool(body.get("live_slow")),
        "risky": bool(body.get("risky")), "replication": bool(body.get("replication")),   # D927, D999: checked in run_sequence
        "film": bool(body.get("film")),                # the tutorials filmed, only when asked (D1133)
        "howdoi": bool(body.get("howdoi")),            # the How do I pages only (D1199)
        "limit_minutes": max(0, min(int(body.get("limit_minutes") or 0), 240)),   # the quick test's limit (D1190)
        "bench": {k: body.get(f"bench_{k}") for k in ("size", "users", "minutes") if body.get(f"bench_{k}")}}, daemon=True).start()
    return {"run_id": int(body.get("run_id") or 0), "suites": suites, "message": "The self-test is starting."}


def _opt(args: list[str], flag: str) -> str:
    return args[args.index(flag) + 1] if flag in args and args.index(flag) + 1 < len(args) else ""


def cli(args: list[str]) -> int:
    """ops.py test [smoke|full] [--version V] [--ci] [--no-attack]   (R2.0.1, D592: two choices only; full = every suite,
    every page and journey, and the attack test where it may run, D823). The older forms (--smoke, --detailed, --suite S, --role R, --area A, --journey J, --pages-only) still work
    for CI and scripts, but are no longer shown.
    ops.py test failed [N] [--warnings]: only the checks that failed in run N, or the newest finished run (R2.36, D605)."""
    if args[:1] == ["failed"]:
        return _cli_failed(args[1:])
    # full site replication alone (D999): eax test replication; the risky suite (--risky) runs it too, --replication adds it
    replication = "replication" in args or "--replication" in args
    if "replication" in args:
        args = [a for a in args if a != "replication"] + ["--suite", "db"]
    full = "full" in args
    if full:
        args = [a for a in args if a != "full"] + ["--detailed"]
    quick = "quick" in args and not full               # the quick test (D1190): its suites, at most QUICK_MINUTES
    if quick:
        args = [a for a in args if a != "quick"] + ["--suite", ",".join(QUICK_SUITES)]
    howdoi = "howdoi" in args and not full and not quick   # every How do I page (D1199): the browser suite, only those
    if howdoi:
        args = [a for a in args if a != "howdoi"] + ["--suite", "ui"]
    args = [a for a in args if a != "smoke"]
    level = "detailed" if "--detailed" in args else "smoke"
    picked = [args[i + 1] for i, a in enumerate(args) if a in ("--suite", "--suites") and i + 1 < len(args)]
    picked += [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in
               ("--suite", "--suites", "--role", "--area", "--version", "--journey", "--size", "--users", "--minutes"))]
    try:
        suites = suites_of(",".join(picked))
    except ValueError as exc:
        print(exc)
        return 2
    role, area = _opt(args, "--role"), _opt(args, "--area")
    # the full test from the command line has the attack test too, where it may run (owner, 21 Nov 2026, 13:03: "make
    # attack part of full test suite from command line"; D823): a laptop, or an installation marked as a test one;
    # never in CI (--ci) or when asked not to (--no-attack); elsewhere the full test runs as before and says so
    if full and not picked and "--ci" not in args:
        ok, why = attack_allowed()
        if "--no-attack" in args:
            print("The attack test is left out of this full test (--no-attack).", flush=True)
        elif ok:
            suites = [s for s in SUITES if s in suites or s == "attack"]
        else:
            print("The attack test is left out of this full test: " + why.split(":", 1)[0] + ".", flush=True)
    if "attack" in suites and "security" not in suites:   # the attack test is the security suite and more (R8.2)
        suites = [s for s in SUITES if s in suites or s == "security"]
    if "restore" in suites:     # the backup and restore test runs from eax itself, after this run (R5.6-B1)
        suites = [x for x in suites if x != "restore"]
        if not suites:
            print("The backup and restore test runs from eax itself: eax test backup-restore.", flush=True)
            return 0
    journeys = [args[i + 1] for i, a in enumerate(args) if a == "--journey" and i + 1 < len(args)]
    pages_only = "--pages-only" in args
    # the tutorials filmed (D1133; owner, 8 Dec 2026, 22:03: "Fllming is not on by default command line or UI"): only
    # with --film, and only the tutorials suite is filmed (eax test tutorials --film)
    film = "--film" in args
    if film and "tutorials" not in suites:
        print("--film films the tutorials only: eax test tutorials --film. This run is not filmed.", flush=True)
        film = False
    elif film:
        print("The tutorials are filmed: their loads done on the screens in a browser, a video a chain "
              "(System admin > Self-test > Tutorials).", flush=True)
    if journeys or pages_only:                        # a journey or the page sweep: the browser suite, detailed (D577)
        suites, level = ["ui"], "detailed"
    if picked and level == "smoke":
        level = "detailed"                            # choosing suites means the detailed tests
    shown = "the How do I test (every How do I page: done on the screens, opened, or said how it is tested)" if howdoi \
        else (f"quick test (every API endpoint as every role, every page and journey, the database, the job queue and MCP; "
             f"at most {QUICK_MINUTES} minutes: stopped there, what ran is the report)") if quick \
        else "smoke test" if level == "smoke" else "full test" if set(FULL_SUITES) <= set(suites) else f"detailed ({', '.join(suites)})"
    if "attack" in suites and set(FULL_SUITES) <= set(suites):
        shown = ("full test, with the attack test (an hour or two more: ZAP full scan, API fuzzing, Nuclei, Semgrep "
                 "and Gitleaks, each brought up to date first)")
    elif "attack" in suites:
        shown = ("the attack test (an hour or more: ZAP full scan, API fuzzing, Nuclei, Semgrep and Gitleaks, each "
                 "brought up to date first, beside the security suite)")
    print(f"Self-test now: {shown}" + (f", role {role}" if role else "")
          + (f", area {area}" if area else "") + ". It removes test data left by earlier runs, starts its own test container, "
          "makes its own self_test_<id>_<n> models, project and accounts and tests in them; nothing else changes. The container "
          "is removed when it ends. Results: System Admin > Tools > Self-test, and work/tests.", flush=True)
    bench = {k: _opt(args, f"--{k}") for k in ("size", "users", "minutes") if _opt(args, f"--{k}")}   # R5.18
    # the risky suite (D927; owner, 25 Nov 2026, 16:37: "they will run if and only if someone in full test enables risky
    # option"): only when asked, and only where the attack test may run (a laptop, or an installation marked as a test
    # one), as it deletes and puts settings back
    risky = "--risky" in args
    if replication:
        ok, why = attack_allowed()
        if not ok:
            print("Full site replication is left out: " + why.split(":", 1)[0] + ". It puts the entire site back over "
                  "itself: a laptop or an installation marked as a test one only.", flush=True)
            replication = False
            if not [a for a in args if not a.startswith("--") and a != "db"] and _opt(args, "--suite") == "db" and not full:
                return 2
        else:
            print("Full site replication is on: the site pairing both ways, content and DR, chosen and the entire site; the "
                  "entire site is put back over itself from what it sent minutes before.", flush=True)
    if risky:
        ok, why = attack_allowed()
        if not ok:
            print("The risky suite is left out: " + why.split(":", 1)[0] + ".", flush=True)
            risky = False
        else:
            print("The risky suite is on (--risky): logs and old history deleted, settings saved back as they were, the run's "
                  "model put back over itself from its own backup. Never a restart, the installation taken down, the "
                  "secrets rotated or a full restore.", flush=True)
    if bench.get("size") and bench["size"] not in ("small", "medium", "large"):
        print("--size: small, medium or large")
        return 2
    r = run_sequence(level, suites, role, area, False, by="eax test", trigger="ci" if "--ci" in args else "eax",
                     follow=lambda line: print(line, flush=True), journeys=journeys, pages_only=pages_only, bench=bench,
                     risky=risky, replication=replication, film=film, limit_minutes=QUICK_MINUTES if quick else 0,
                     **({"howdoi": True} if howdoi else {}))
    if r.get("error"):
        print(f"The self-test could not finish: {r['error']}")
        return 1
    if r.get("limited"):                               # the quick test ran out of time (D1190): not finished, so not passed
        print(f"Self-test {r['run_id']} reached the quick test's {QUICK_MINUTES}-minute limit and was stopped: what ran is in "
              f"the report, work/tests/{r['folder']}/report.html", flush=True)
        return 1
    print(f"Self-test {r['run_id']} {'passed' if r['code'] == 0 else 'FAILED'}. Report: work/tests/{r['folder']}/report.html",
          flush=True)
    return 0 if r["code"] == 0 else 1


def _cli_failed(args: list[str]) -> int:
    """`eax test failed [N] [--warnings]` (R2.36, D605): a new run of only the checks that failed in run N (the newest
    finished run when no N is given); the runner says what it repeats, or that nothing failed."""
    if "--version" in args:                          # eax adds the version it prepared the runner for
        i = args.index("--version")
        args = args[:i] + args[i + 2:]
    frm = ""
    if "--from" in args:                             # eax test full --failed after a clean restart (D1352)
        i = args.index("--from")
        frm = args[i + 1] if i + 1 < len(args) else ""
        args = args[:i] + args[i + 2:]
        if not re.fullmatch(r"[0-9A-Za-z_.-]+", frm or ""):
            print("Usage: eax test failed --from <folder of work/tests>")
            return 2
    nums = [a for a in args if a.isdigit()]
    bad = [a for a in args if not a.isdigit() and a not in ("--warnings", "--ci", "--new")]
    if bad or len(nums) > 1:
        print("Usage: eax test failed [run] [--warnings] [--new] [--from <folder>]   (the run's number from Self-test > "
              "History or eax test --last)")
        return 2
    of = int(nums[0]) if nums else 0
    warnings, new = "--warnings" in args, "--new" in args
    print(("Self-test now: the failed checks " + (f"of run {of}" if of else "of the last finished run")
           + (" and its warnings" if warnings else "")
           + (", and the API scenarios and journeys it never had (--new)" if new else "") + ". It removes test data left by earlier runs, makes fresh test "
           "models, project and accounts, and runs only those checks. Results: System Admin > Tools > Self-test, and "
           "work/tests."), flush=True)
    r = run_sequence("smoke", list(FULL_SUITES), by="eax test", trigger="ci" if "--ci" in args else "eax",
                     follow=lambda line: print(line, flush=True), repeat=of, warnings=warnings, new=new, repeat_from=frm)
    if r.get("error"):
        print(f"The self-test could not finish: {r['error']}")
        return 1
    if not r.get("run_id"):
        return r["code"]                              # nothing to repeat (said by the runner), or it could not start
    print(f"Self-test {r['run_id']} {'passed' if r['code'] == 0 else 'FAILED'}. Report: work/tests/{r['folder']}/report.html",
          flush=True)
    return 0 if r["code"] == 0 else 1
