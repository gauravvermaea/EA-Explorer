"""D1325 (owner, 28 Dec 2026, 11:55): "report should clearly call out in the table the application memory and test
container memory, this will allow easy demarcation"; "As a part of eax full test add a step to publish the results with
build number, details etc. So that everytime the test is run this is published".
What can be abused: what goes on a public website; only the run's public figures and the site, only the paths named,
git's own sign-in, never someone's own waiting commits pushed."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import build_website as W  # noqa: E402
from eaxcli import fullreport as F  # noqa: E402
from eaxcli import publish_run as PR  # noqa: E402
from eaxcli import published_tests as P  # noqa: E402
from eaxcli import resource_watch as RW  # noqa: E402


# ---------------------------------------------------------------- the application's memory and the test containers'
def test_each_container_is_the_application_a_test_container_or_other():
    k = RW.kind
    assert k("eaexplorer-api-1", "eaexplorer") == "app" and k("eaexplorer-drawio-1", "eaexplorer") == "app"
    assert k("eaexplorer-dms-broker-1", "eaexplorer") == "app"
    assert k("eaexplorer-testrunner-run-3f2a", "eaexplorer") == "test" and k("eaexplorer-sonarqube-1", "eaexplorer") == "test"
    assert k("eaexplorer-sonar-scanner-run-1", "eaexplorer") == "test" and k("eaexplorer-testrunner-service-1", "eaexplorer") == "test"
    for p in ("eaexplorer-upgrade-test-api-1", "eaexplorer-release-test-db-1", "eaexplorer-pack-test-web-1",
              "eaexplorer-lifecycle-ops-1", "eaexplorer-dr-api-1"):
        assert k(p, "eaexplorer") == "test", p
    assert k("buildx_buildkit_default", "eaexplorer") == "other" and k("/EAEXPLORER-API-1", "eaexplorer") == "app"
    assert k("eaexplorer-dr-api-1", "eaexplorer-dr") == "app"          # a DR copy's own full test: its own application


def test_a_sample_counts_them_apart():
    stats = "\n".join(json.dumps({"Name": n, "MemUsage": f"{m}MiB / 31GiB", "CPUPerc": "10%"}) for n, m in (
        ("eaexplorer-api-1", 1000), ("eaexplorer-db-1", 500), ("eaexplorer-testrunner-run-1", 2000),
        ("eaexplorer-sonarqube-1", 1500), ("eaexplorer-upgrade-test-api-1", 700), ("other-thing", 100)))
    s = RW.sample(lambda args: stats, ncpu=2, now=1.0, own="eaexplorer")
    mib = 1024 ** 2 / 1e6
    assert round(s["app_mb"], 0) == round(1500 * mib, 0) and round(s["test_mb"], 0) == round(4200 * mib, 0)
    assert round(s["mem_mb"], 0) == round(5800 * mib, 0) and s["containers"] == 6


def test_the_peaks_each_its_own_and_none_for_old_samples():
    r = RW.summary([{"t": 1.0, "mem_mb": 9000, "app_mb": 5000, "test_mb": 3000, "cpu": 50},
                    {"t": 2.0, "mem_mb": 8000, "app_mb": 6000, "test_mb": 1000, "cpu": 40}], {"self-test": (0.0, 3.0)})
    w = r["whole"]
    assert (w["app_peak_mb"], w["test_peak_mb"], w["peak_memory_mb"], w["app_average_mb"]) == (6000, 3000, 9000, 5500.0)
    old = RW.summary([{"t": 1.0, "mem_mb": 9000, "test_mb": 3000, "cpu": 50}])
    assert old["whole"]["app_peak_mb"] is None


def _res():
    return {"whole": {"peak_memory_mb": 12237.4, "peak_memory_at": "20:14", "app_peak_mb": 6100.0, "app_average_mb": 5000.0,
                      "test_peak_mb": 5485.7, "peak_cpu": 148.2, "peak_cpu_at": "18:54", "average_cpu": 52.3,
                      "average_memory_mb": 5862.9, "samples": 10, "every_seconds": 32, "cpus": 8},
            "steps": [{"title": "self-test", "peak_memory_mb": 12237.4, "app_peak_mb": 6100.0, "test_peak_mb": 5485.7,
                       "peak_cpu": 148.2, "average_cpu": 55.4}]}


def test_the_summary_page_and_the_console_call_them_out():
    page = F.resources_html(_res())
    assert ('<th colspan="2">EA Explorer memory</th><th colspan="2">Test containers\' memory</th>'
            '<th colspan="2">All containers\' memory</th><th colspan="2">CPU</th>') in page
    assert "<th>Peak</th><th>Average</th>" * 4 in page                               # each type, peak and average
    assert ('<tr class="whole"><td>The whole run</td><td>6.1 GB</td><td>5.0 GB</td><td>5.5 GB</td><td>-</td>'
            '<td>12.2 GB</td><td>5.9 GB</td><td>148.2%</td><td>52.3%</td></tr>') in page
    assert "<tr><td>self-test</td><td>6.1 GB</td><td>-</td><td>5.5 GB</td>" in page
    assert "table tr:nth-child(even)>td{background:" in F.CSS                          # shaded a row in turn
    text = "\n".join(RW.lines(_res()))
    assert "EA Explorer memory: peak 6.1 GB, average 5.0 GB" in text and "test containers' memory: peak 5.5 GB" in text


# ---------------------------------------------------------------- the build
def _git(answers):
    calls = []

    def run(cmd, **k):
        calls.append(cmd)
        key = " ".join(cmd[3:5])
        out, code = answers.get(key, ("", 0))
        return type("R", (), {"returncode": code, "stdout": out, "stderr": ""})()
    return run, calls


def test_the_build_is_the_commit_count_the_commit_the_branch_and_any_changes():
    run, _ = _git({"rev-parse HEAD": ("a1b2c3d4e5f6a7b8\n", 0), "rev-list --count": ("4812\n", 0),
                   "rev-parse --abbrev-ref": ("main\n", 0), "status --porcelain": (" M eaxcli/main.py\n", 0)})
    assert PR.build(Path("."), run) == {"number": 4812, "commit": "a1b2c3d4e5f6a7b8", "branch": "main", "changes": True}
    run, _ = _git({"rev-parse HEAD": ("", 128)})
    assert PR.build(Path("."), run) is None


def test_the_build_is_published_and_shown():
    assert P.build({"number": 4812, "commit": "a1b2c3d4e5f6", "branch": "main", "changes": False}) == {
        "number": 4812, "commit": "a1b2c3d4e5f6", "branch": "main", "changes": False}
    assert P.build({"commit": "not-hex; rm"}) is None and P.build(None) is None
    assert W._build({"number": 4812, "commit": "a1b2c3d4e5f6"}) == "4812 (a1b2c3d)"
    assert W._build({"commit": "a1b2c3d4e5f6", "changes": True}) == "a1b2c3d, and changes not committed"
    assert W._build({}) == "-"
    assert F.build_text({"number": 4812, "commit": "a1b2c3d4e5f6", "branch": "main"}) == " · build 4812 (a1b2c3d) on main"


def test_the_runs_table_has_the_build_and_both_memories():
    r = {"run": "20261228T061216Z", "version": "19.6.0", "build": {"number": 4812, "commit": "a1b2c3d4e5f6"},
         "resources": _res(), "tests": {"total": ["Total", 100, 99, 1, 0]}, "pass_rate": 99.0, "verdict": "passed"}
    t = W.runs_table([r], "")
    assert "<th>Build</th>" in t and "<td>4812 (a1b2c3d)</td>" in t
    assert "<th>EA Explorer memory, peak / average</th><th>Test containers' memory, peak / average</th>" in t
    assert "<td>6.1 / 5.0 GB</td><td>5.5 / -</td>" in t


# ---------------------------------------------------------------- published every run
def _publish(tmp_path, ahead="0", changed=("releases/tests/x.json",), site_code=0, push_code=0, fetch_code=0):
    seen = []

    def run(cmd, **k):
        seen.append(cmd[3:])
        a = cmd[3:]
        out, code = "", 0
        if a[:1] == ["fetch"]:
            code = fetch_code
        elif a[:2] == ["rev-list", "--count"]:
            out = ahead + "\n"
        elif a[:2] == ["status", "--porcelain"]:
            want = a[a.index("--") + 1:]
            out = "".join(f"?? {f}\n" for f in changed if any(f.startswith(w) for w in want))
        elif "push" in a:
            code = push_code
        return type("R", (), {"returncode": code, "stdout": out, "stderr": "rejected" if code else ""})()
    s = {"version": "19.6.0", "build": {"number": 4812, "commit": "a1b2c3d4e5f6"}}
    got = PR.publish(s, tmp_path / "20261228T061216Z.json", root=tmp_path, run=run, site=lambda a: site_code)
    return got, seen


def test_the_report_then_the_website_committed_apart_and_pushed(tmp_path):
    (ok, why), seen = _publish(tmp_path, changed=("releases/tests/20261228T061216Z.json", "services/web/public/site/a.html",
                                                  "services/web/public/site/b.pdf"))
    commits = [c for c in seen if c[:1] == ["commit"]]
    assert ok and "19.6.0, build 4812 (a1b2c3d)" in why
    assert commits[0][-2:] == ["--", "releases/tests/20261228T061216Z.json"]
    assert commits[0][3] == "Test report 20261228T061216Z: 19.6.0, build 4812 (a1b2c3d) (D1325)"
    assert commits[1][-2:] == ["--", "services/web/public/site/a.html"] and commits[2][-2:] == ["--", "services/web/public/site/b.pdf"]
    assert sum("push" in c for c in seen) == 2                     # the PDF on its own, then the rest


def test_someones_own_waiting_commits_are_never_pushed(tmp_path):
    (ok, why), seen = _publish(tmp_path, ahead="2")
    assert not ok and "2 commit(s) of yours waiting" in why and not any("push" in c for c in seen)


def test_no_github_no_build_problems_no_release_number_and_switched_off(tmp_path, monkeypatch):
    (ok, why), seen = _publish(tmp_path, fetch_code=1)
    assert not ok and "could not be reached" in why and not any(c[:1] == ["commit"] for c in seen)
    (ok, why), seen = _publish(tmp_path, site_code=1)
    assert not ok and "site build found problems" in why and not any(c[:1] == ["commit"] for c in seen)
    assert PR.publish({}, None, root=tmp_path, run=None) == (True, "nothing to publish: the run has no release number")
    monkeypatch.setenv("EAX_FULL_PUBLISH", "0")
    assert PR.publish({}, tmp_path / "x.json", run=None)[1] == "left out (EAX_FULL_PUBLISH=0)"


def test_nothing_new_is_already_published_and_a_failed_push_is_said(tmp_path):
    (ok, why), _ = _publish(tmp_path, changed=())
    assert ok and why.startswith("already on the website")
    (ok, why), _ = _publish(tmp_path, push_code=1)
    assert not ok and "not pushed (rejected)" in why


def test_the_full_test_ends_with_it():
    main = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'summary["build"] = publish_run.build(ROOT)' in main
    assert main.index('summary["build"] = publish_run.build(ROOT)') < main.index("folder = fullreport.write(WORK")
    assert "published = (publish or publish_run.publish)(summary, kept)" in main and "publish the results:" in main
    assert "return 0 if all(p for _t, p, _w in steps) else 1" in main        # publishing never changes the exit code


def _run_end(monkeypatch, tmp_path, publish=None):
    import time

    from eaxcli import main as M
    monkeypatch.setattr(M, "WORK", tmp_path)
    monkeypatch.setattr(M, "ROOT", tmp_path)
    monkeypatch.setattr(M, "say", lambda *a, **k: None)
    monkeypatch.setattr(M, "version", lambda: "19.6.0")
    monkeypatch.setattr(PR, "build", lambda root: {"number": 1, "commit": "a1b2c3d4e5f6"})
    kept = []
    code = M.full_summary([("self-test", True, "")], time.time() - 60, keep=kept.append, containers=lambda: [],
                          publish=publish)
    return code, kept


def test_a_test_that_ends_a_run_leaves_no_report_and_publishes_nothing(monkeypatch, tmp_path):
    code, kept = _run_end(monkeypatch, tmp_path)
    assert code == 0 and kept and not (tmp_path / "releases" / "tests").exists()


def test_publishing_is_asked_for_and_a_failed_one_does_not_fail_the_run(monkeypatch, tmp_path):
    got = []
    code, _ = _run_end(monkeypatch, tmp_path, publish=lambda s, k: got.append((s["build"], k)) or (False, "no GitHub"))
    assert code == 0 and got and got[0][0] == {"number": 1, "commit": "a1b2c3d4e5f6"}
    assert got[0][1].parent == tmp_path / "releases" / "tests" and got[0][1].is_file()


def test_the_test_containers_average_is_kept_too():
    r = RW.summary([{"t": 1.0, "mem_mb": 9000, "app_mb": 5000, "test_mb": 3000, "cpu": 50},
                    {"t": 2.0, "mem_mb": 8000, "app_mb": 6000, "test_mb": 1000, "cpu": 40}])
    assert r["whole"]["test_average_mb"] == 2000.0 and "test_average_mb" in P.MEMORY_KEYS


# ---------------------------------------------------------------- the headline, and printing
def _s():
    return {"version": "19.6.0", "build": {"number": 4812, "commit": "a1b2c3d4e5f6", "branch": "main"},
            "totals": {"tests": 5749, "passed": 5466, "failed": 13, "skipped": 270, "percent": 99.76}}


def test_the_headline_release_and_build_in_bold_then_the_figures():
    h = F.headline(_s())
    assert h.startswith('<p class="headline-figures"><b>Release 19.6.0 · build 4812 (a1b2c3d) on main</b><br>')
    assert "<b>99.76% passed</b> · 5,749 tests · 5,466 passed · 13 failed · 270 skipped (not counted)" in h
    assert "13 not passed" in F.headline(_s(), failed_word="not passed")
    assert F.headline({"version": "19.6.0", "totals": dict(_s()["totals"], skipped=0)}).count("skipped") == 0


def test_totals_are_set_1s_total_and_kept_with_the_summary(tmp_path):
    s = F.gather(tmp_path, 0.0, [("self-test", True, "")])
    s["folder"] = "full-20261228T061216Z"
    F.write(tmp_path, s)
    kept = json.loads((tmp_path / "full-20261228T061216Z" / "summary.json").read_text(encoding="utf-8"))
    assert set(kept["totals"]) == {"tests", "passed", "failed", "skipped", "percent"}


def test_every_report_prints_or_saves_as_a_pdf():
    assert "window.print()" in F.PRINT and "Save as PDF" in F.PRINT
    assert "@page{size:A4 landscape" in F.CSS and "@media print{.print{display:none}" in F.CSS
    assert "print-color-adjust:exact" in F.CSS                                       # the shading kept on paper
    page = F.page(dict(F.gather(Path("."), 0.0, []), folder="full-x", finished_at="x"))
    assert F.PRINT in page and "headline-figures" in page
    run = {"run": "20261228T061216Z", "version": "19.6.0", "build": _s()["build"], "tests": {"total": ["Total", 5749, 5466, 13, 270]},
           "pass_rate": 99.76, "verdict": "passed"}
    html_ = W.run_html(run, set())
    assert W.RUN_PRINT in html_ and "13 not passed" in html_ and "fail" not in html_.lower().replace("print-color", "")
    assert "onclick" not in html_ and 'class="print"' in html_                     # site.js answers it (D1330)
    jsx = (ROOT / "services/web/src/FullSummary.jsx").read_text(encoding="utf-8")
    assert "Print or save as PDF" in jsx and "export function Headline" in jsx and "<Headline s={s} version={one.version} />" in jsx
    assert ".full-steps tbody tr:nth-child(even) td" in (ROOT / "services/web/src/styles.css").read_text(encoding="utf-8")
    assert ".test-runs tbody tr:nth-child(even) td { background: var(--zebra); }" in (
        ROOT / "docs/site/assets/site.css").read_text(encoding="utf-8")
