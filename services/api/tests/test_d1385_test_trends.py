"""D1385: the website's Test reports show trends above the list of runs (owner, 1 Jan 2027, 11:36): the tests (run,
passed, not passed, skipped, % passed), memory and CPU (all containers, the tests, EA Explorer; peak and average), the
coverage, by release and time, as lines or bars (the reader's choice), and the newest run as a pie. The resource watch
keeps each group's CPU so the charts can show it."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from eaxcli import resource_watch as RW  # noqa: E402
from test_d1301_test_reports_on_the_website import ROOT, _builder  # noqa: E402


def test_the_charts_are_above_the_list_of_runs(monkeypatch, tmp_path):
    W, pages = _builder(monkeypatch, tmp_path, runs=3, notes=1)
    index = pages["releases/index.html"].extra_html
    assert '<section class="trends" data-chart-kind="line">' in index
    assert index.index('class="trends"') < index.index('class="test-runs"')
    for words in ("The tests: run, passed, not passed and skipped", "Memory: all containers, the tests and EA Explorer",
                  "CPU: all containers", "Code coverage:", "The newest run:", 'data-kind="line"', 'data-kind="bar"'):
        assert words in index, words
    assert index.count('<div class="as-line">') == 4 and index.count('<div class="as-bar">') == 4
    grid = index[index.index('<div class="trend-grid">'):]
    assert grid.index("Code coverage:") < grid.index("The newest run:")             # two by two, the pie below (13:35)
    assert "fail" not in W.trend_charts(W.test_runs()).lower()


def test_each_run_is_a_point_oldest_first(monkeypatch, tmp_path):
    W, _pages = _builder(monkeypatch, tmp_path, runs=3, notes=0)
    runs = W.test_runs()
    html_ = W.trend_charts(runs)
    line = html_[html_.index('<div class="as-line">'):html_.index('<div class="as-bar">')]
    assert line.count('<circle class="s1"') == len(runs)
    first = runs[-1]["version"]
    assert line.index(f">{first}<") < line.index(f">{runs[0]['version']}<") or first == runs[0]["version"]


def test_a_missing_figure_is_left_out_and_the_pie_adds_up():
    svg = __import__("build_website_d1301").svg_chart([("1", ""), ("2", "")], [("a", [5, None])], "", "line")
    assert svg.count("<circle") == 1
    pie = __import__("build_website_d1301").svg_pie([("passed", 90), ("not passed", 0), ("skipped", 10)])
    assert pie.count("<path") == 2 and "passed: 90 (90.00%)" in pie and 'class="p3"' in pie
    assert __import__("build_website_d1301").svg_pie([("passed", 5), ("skipped", 0)]).count("<circle") == 1


def test_the_watch_keeps_each_groups_cpu():
    out = "\n".join([
        '{"Name": "eaexplorer-api-1", "MemUsage": "1GiB / 8GiB", "CPUPerc": "40%"}',
        '{"Name": "eaexplorer-testrunner-1", "MemUsage": "512MiB / 8GiB", "CPUPerc": "20%"}'])
    s = RW.sample(lambda args: out, ncpu=4, now=1.0, own="eaexplorer")
    assert s["cpu"] == 15.0 and s["app_cpu"] == 10.0 and s["test_cpu"] == 5.0
    f = RW._figures([s, {**s, "app_cpu": 20.0, "t": 2.0}])
    assert f["app_peak_cpu"] == 20.0 and f["app_average_cpu"] == 15.0 and f["test_peak_cpu"] == 5.0
    assert "app_peak_cpu" not in RW._figures([{"t": 1.0, "mem_mb": 1, "cpu": 1}])     # old samples: nothing made up


def test_the_switch_is_kept_in_site_js():
    js = (ROOT / "docs/site/assets/site.js").read_text(encoding="utf-8")
    assert 'querySelectorAll(".trends")' in js and '"eax-site-charts"' in js
    css = (ROOT / "docs/site/assets/site.css").read_text(encoding="utf-8")
    assert re.search(r'\.trends\[data-chart-kind="bar"\] \.as-bar \{ display: block; \}', css)


def test_the_colours_are_on_the_svg_and_the_assets_carry_their_checksum(monkeypatch, tmp_path):
    """Owner, 1 Jan 2027, 13:09: "The graphs are all in black color": a browser that kept the site.css of before drew
    every line and bar black. The colours are on the SVG itself, and the pages ask for site.css?v=<checksum>."""
    W, pages = _builder(monkeypatch, tmp_path, runs=2, notes=0)
    svg = W.svg_chart([("1", ""), ("2", "")], [("a", [1, 2]), ("b", [2, 1])], "", "line")
    assert 'stroke="#2563eb"' in svg and 'fill="none"' in svg and 'fill="#16a34a"' in svg
    bars = W.svg_chart([("1", "")], [("a", [1])], "", "bar")
    assert '<rect class="s1" fill="#2563eb"' in bars
    assert 'fill="#16a34a"' in W.svg_pie([("passed", 9), ("skipped", 1)])
    assert re.fullmatch(r"\?v=[0-9a-f]{10}", W.asset_version("site.css")) and W.asset_version("favicon.svg") == ""


def test_cpu_is_never_more_than_every_cpu_and_the_count_is_asked_again():
    out = '{"Name": "eaexplorer-api-1", "MemUsage": "1GiB / 8GiB", "CPUPerc": "1700%"}'
    assert RW.sample(lambda args: out, ncpu=16, now=1.0, own="eaexplorer")["cpu"] == 100.0
    asked = []

    def run(args):
        asked.append(args[0])
        return "8" if args[0] == "info" else out
    w = RW.Watch(ROOT / "work" / "never-written.jsonl", run=run)
    w.path = Path("/dev/null")
    w.once()
    assert "info" in asked and w.ncpu == 8
