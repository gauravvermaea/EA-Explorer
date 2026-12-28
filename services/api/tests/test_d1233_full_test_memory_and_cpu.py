"""The full test's memory and CPU on its summary (D1233; owner, 18 Dec 2026, 18:55: "please do type peak memory ... for
test and CPU %"; "Put in summary screen please")."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eaxcli import fullreport  # noqa: E402
from eaxcli import resource_watch as W  # noqa: E402

STATS = "\n".join(json.dumps(x) for x in [
    {"Name": "eaexplorer-api-1", "MemUsage": "1.5GiB / 15.5GiB", "CPUPerc": "120.00%"},
    {"Name": "eaexplorer-testrunner-run-1a2b", "MemUsage": "1000MiB / 15.5GiB", "CPUPerc": "80.00%"},
    {"Name": "eaexplorer-sonarqube-1", "MemUsage": "0B / 0B", "CPUPerc": "--"},
    "not json"])


def fake(out=STATS, ncpu="8"):
    return lambda args: ncpu if args[0] == "info" else out


def test_sizes_as_docker_writes_them():
    assert W.size_mb("1.5GiB") == 1610.6 and W.size_mb("512MiB") == 536.9 and W.size_mb("0B") == 0.0
    assert W.size_mb("100kB") == 0.1 and W.size_mb("2GB") == 2000.0 and W.size_mb("junk") == 0.0


def test_one_sample_of_every_container():
    s = W.sample(fake(), ncpu=8, now=100.0)
    assert s["mem_mb"] == round(1610.6 + 1048.6, 1) and s["test_mb"] == 1048.6
    assert s["cpu"] == 25.0 and s["containers"] == 3                # 200% of 8 CPUs
    assert W.sample(fake(out=""), ncpu=8) is None


def test_the_watch_keeps_its_samples_and_stops(tmp_path):
    f = tmp_path / "tests" / W.FILE
    w = W.Watch(f, run=fake(), seconds=3600).start(fresh=True)
    w.once()
    w.stop()
    rows = W.read(f)
    assert len(rows) >= 1 and rows[0]["cpus"] == 8
    f.write_text(f.read_text() + "broken\n")
    assert len(W.read(f)) == len(rows)
    W.Watch(f, run=fake(out=""), seconds=3600).start(fresh=True).stop()
    assert W.read(f) == []                                           # fresh: emptied first
    assert W.read(tmp_path / "missing") == []


def test_peaks_for_the_run_and_each_step():
    samples = [{"t": 100.0 * i, "mem_mb": m, "cpu": c, "test_mb": t, "cpus": 8}
               for i, (m, c, t) in enumerate([(5000, 10, 0), (8000, 50, 1500), (7000, 90, 1200), (6000, 20, 0)])]
    r = W.summary(samples, {"self-test": (90.0, 210.0), "DR drill": (290.0, 310.0)})
    w = r["whole"]
    assert w["peak_memory_mb"] == 8000 and w["peak_memory_step"] == "self-test" and w["peak_cpu"] == 90
    assert w["test_peak_mb"] == 1500 and w["average_cpu"] == 42.5 and w["every_seconds"] == 100 and w["cpus"] == 8
    assert [x["title"] for x in r["steps"]] == ["self-test", "DR drill"]
    assert r["steps"][1]["peak_memory_mb"] == 6000 and r["steps"][0]["samples"] == 2
    assert W.summary([], {}) is None


def test_on_the_summary_page_the_console_and_the_kept_summary(tmp_path):
    samples = [{"t": 10.0, "mem_mb": 7900, "cpu": 60, "test_mb": 1400, "cpus": 8},
               {"t": 40.0, "mem_mb": 8100, "cpu": 75, "test_mb": 1300, "cpus": 8}]
    r = W.summary(samples, {"self-test": (0.0, 50.0)})
    s = fullreport.gather(tmp_path, 0.0, [("self-test", True, "")], resources=r)
    assert s["resources"]["whole"]["peak_memory_mb"] == 8100
    page = fullreport.page(s)
    assert "Memory and CPU" in page and "<td>8.1 GB</td>" in page and "<td>75%</td>" in page and "1.4 GB" in page
    assert '<th colspan="2">EA Explorer memory</th>' in page                                              # D1325
    text = "\n".join(fullreport.console(s))
    assert "Set 3: memory and CPU" in text and "all containers' memory: peak 8.1 GB" in text
    assert "self-test: EA Explorer - peak, - average; test containers 1.4 GB peak" in text  # samples before D1325: no app
    assert "resources" not in fullreport.gather(tmp_path, 0.0, [])
    assert "Set 3" not in "\n".join(fullreport.console(fullreport.gather(tmp_path, 0.0, [])))


def test_watched_through_the_whole_full_test():
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    # clean-restart-full-test: from just after the cleanup (which deletes work/), the scan before up included
    assert 'if full_test and step[0] == "init" and not watch:' in main and 'os.environ["EAX_WATCH_KEEP"] = "1"' in main
    assert 'if os.environ.get("EAX_WATCH_KEEP") != "1":' in main                       # test full on its own
    assert "resources=used" in main


def test_the_summary_tab_shows_it():
    jsx = (REPO / "services/web/src/FullSummary.jsx").read_text(encoding="utf-8")
    assert "<Resources r={s.resources} />" in jsx and "export function Resources({ r })" in jsx
    assert "<th colSpan={2}>EA Explorer memory</th>" in jsx and "<th colSpan={2}>CPU</th>" in jsx       # D1325
    assert "gb(x.app_peak_mb), gb(x.app_average_mb), gb(x.test_peak_mb), gb(x.test_average_mb)" in jsx
