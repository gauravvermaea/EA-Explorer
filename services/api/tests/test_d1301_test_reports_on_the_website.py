"""D1301 (owner, 27 Dec 2026, 14:38: "Moving forward from next release onwards I also want to publish the test report of
the release, the summary page. The summary should be printed after a test in the release notes page in a tab so that if
someone clicks it they can see test history. Also as the page grows the last 5 releases need to be kept in main page,
rest go into an archive page loaded seperately. Same for last 5 test runs and the rest go into an archive page").

eax test full keeps a public copy of its summary (eaxcli/published_tests.py, releases/tests/<run>.json); eax site build
picks up any run not yet kept; tools/build_website.py makes Releases with two tabs (the newest five releases, the newest
five test runs), an archive page for each, a page a run, and a release's notes list its runs. What can be abused: a
published summary carrying what must stay on the laptop (a failure's text, a path, a person, a secret in a log line).
The copy is built field by field from counts and step titles, paths cut out; nothing else from the summary goes in."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import published_tests as P  # noqa: E402

SITE_JS = (ROOT / "docs/site/assets/site.js").read_text(encoding="utf-8")
SITE_CSS = (ROOT / "docs/site/assets/site.css").read_text(encoding="utf-8")
MAIN = (ROOT / "eaxcli/main.py").read_text(encoding="utf-8")
SITE_CLI = (ROOT / "eaxcli/site_cli.py").read_text(encoding="utf-8")


def _summary(folder="full-20270105T080000Z", version="20.0.0", passed=False, started="2027-01-05T08:00:00Z") -> dict:
    return {"folder": folder, "version": version, "by": "gaura", "started_at": started, "finished_at": "2027-01-05T15:00:00Z",
            "began_local": "10:00", "minutes": 420.04, "passed": passed, "details": ["dev-check-x.log", "20270105T080001Z"],
            "steps": [{"title": "dev check", "passed": True, "why": "", "kind": "dev", "failed_of": [0, 9005], "minutes": 30.0},
                      {"title": "self-test", "passed": False, "why": "token=abc123 in C:\\Users\\gaura\\work\\x.log", "kind": "selftest",
                       "failed_of": [3, 2006], "minutes": 200},
                      {"title": "story (the end-to-end story)", "passed": True, "kind": "story", "within": "self-test",
                       "failed_of": [0, 40]}],
            "dev": {"file": "dev-check-x.log", "passed": True, "unit": [2, 8998], "unit_skipped": 5,
                    "unit_failures": ["FAILED tests/test_a.py::test_b - password=hunter2"]},
            "selftest": {"folder": "20270105T080001Z", "failed_lines": ["FAILED api: secret leaked"],
                         "by_suite": {"api": {"passed": 2000, "failed": 3, "warning": 2, "skipped": 1}},
                         "coverage": {"percent": 86.2, "lines": 100000, "run": 86200, "goal": 85, "api": 88.0,
                                      "api_lines": 40000, "api_run": 35200},
                         "screens": {"screens": 221, "covered": 200, "percent": 90.5, "bar": 85.0}},
            "backup": {"folder": "backup-restore-x", "passed": True, "checks": 60, "failed": 0, "skipped": 0,
                       "all_failures": ["S7: /var/lib/secret"]},
            "sonar": {"folder": "sonar-x", "passed": True, "to_fix": 0, "issues": 185, "hotspots": 0, "accepted": 185,
                      "findings": [{"rule": "secrets:S6698", "file": "deploy/templates/eaexplorer.laptop.env"}]},
            "resources": {"whole": {"peak_memory_mb": 9120.5, "peak_memory_at": "13:05", "test_peak_mb": 1800.2, "peak_cpu": 97.5,
                                    "peak_cpu_at": "11:20", "average_cpu": 61.3, "average_memory_mb": 6400.1, "samples": 800,
                                    "peak_memory_step": "self-test C:\\Users\\gaura", "every_seconds": 30, "cpus": 8},
                          "steps": [{"title": "dev check", "peak_memory_mb": 5200.0, "test_peak_mb": 900.0, "peak_cpu": 80.0,
                                     "average_cpu": 50.0, "peak_memory_at": "10:12", "samples": 60}]}}


# ---------------------------------------------------------------- which runs: from the next release onwards
@pytest.mark.parametrize(("version", "kept"), [("19.6.0", True), ("19.5.0", True), ("19.6.1", True), ("19.10.0", True),
                                               ("20.0.0", True), ("20.0.0-rc.1", True), ("", False), ("dev", False),
                                               ("20.0.0; rm -rf /", False)])
def test_every_run_with_a_release_number_is_published(version, kept):     # any release (D1323)
    assert (P.public(_summary(version=version)) is not None) is kept


def test_a_summary_without_its_run_name_is_not_published():
    assert P.public(_summary(folder="")) is None and P.public(_summary(folder="../../etc")) is None


def test_versions_sort_as_numbers_and_a_pre_release_before_its_release():
    assert P.version_key("19.10.0") > P.version_key("19.9.0")
    assert P.version_key("20.0.0-rc.1") < P.version_key("20.0.0") and P.version_key("20.0.0-rc.1") > P.version_key("19.6.0")


# ---------------------------------------------------------------- what goes in, and what never does
def test_the_public_copy_has_what_the_summary_page_prints():
    p = P.public(_summary())
    assert p["run"] == "20270105T080000Z" and p["version"] == "20.0.0" and p["minutes"] == 420.0
    assert [s["title"] for s in p["steps"]] == ["dev check", "self-test", "story (the end-to-end story)"]
    assert p["steps"][1]["passed_of"] == [2003, 2006] and p["steps"][2]["within"] == "self-test"
    assert p["tests"]["total"] == ["Total", 9005 + 2006 + 60, 8998 + 2002 + 60, 5, 6]
    assert p["coverage"]["total"][3] == 86.2 and "Screens: 200 of 221" in p["coverage"]["screens"]
    assert p["sonar"] == {"to_fix": 0, "issues": 185, "hotspots": 0, "accepted": 185, "ok": True}


def test_memory_and_cpu_are_published_as_figures():
    r = P.public(_summary())["resources"]
    assert r["whole"]["peak_memory_mb"] == 9120.5 and r["whole"]["test_peak_mb"] == 1800.2 and r["whole"]["cpus"] == 8
    assert r["whole"]["peak_memory_at"] == "13:05" and r["whole"]["peak_memory_step"] == "self-test"          # the path cut
    assert r["whole"]["average_cpu"] == 61.3 and r["whole"]["average_memory_mb"] == 6400.1
    assert r["steps"] == [{"title": "dev check", "peak_memory_mb": 5200.0, "average_memory_mb": None, "app_peak_mb": None,
                           "app_average_mb": None, "test_peak_mb": 900.0, "test_average_mb": None, "peak_cpu": 80.0,
                           "average_cpu": 50.0, "app_peak_cpu": None, "app_average_cpu": None,    # each group's CPU (D1385)
                           "test_peak_cpu": None, "test_average_cpu": None}]
    s = _summary()
    s["resources"] = None
    assert P.public(s)["resources"] is None


# ---------------------------------------------------------------- the verdict: 95% of the tests, and every smoke check
def _rate(passed: int, failed: int, smoke_failed: int = 0) -> dict:
    s = _summary()
    s["dev"]["unit"], s["dev"]["unit_skipped"] = [failed, passed], 50
    s["selftest"]["by_suite"] = {"smoke": {"passed": 20, "failed": smoke_failed}}
    s["backup"] = None
    return P.public(s)


def test_95_percent_passed_is_a_pass_and_below_is_not():
    hi = _rate(passed=9480, failed=500)              # with the 20 smoke checks: 9500 of 10000 counted
    assert hi["pass_rate"] == 95.0 and hi["verdict"] == "passed" and hi["pass_bar"] == 95.0
    lo = _rate(passed=9479, failed=501)              # 9499 of 10000: 94.99%, under the bar however it is rounded
    assert lo["pass_rate"] == 94.99 and lo["verdict"] == "below"
    assert _rate(passed=9000, failed=980)["verdict"] == "below"


def test_a_smoke_check_not_passed_is_never_a_pass_however_high_the_rest():
    r = _rate(passed=99999, failed=0, smoke_failed=1)
    assert r["pass_rate"] > 99.9 and r["verdict"] == "smoke"


def test_skipped_tests_are_not_counted():
    assert _rate(passed=980, failed=0)["pass_rate"] == 100.0                      # 50 skipped left out


def test_nothing_published_says_failed():
    """Owner, 14:50: "we cant go around callling things failed, if we publish them"."""
    p = P.public(_summary())
    assert "passed" not in set(p) and "fail" not in json.dumps({k: v for k, v in p.items() if k != "tests"}).lower()


def test_nothing_from_the_laptop_goes_on_the_web():
    """Abuse: a failure's text, a path, a person, a finding's file, a secret in a log line."""
    text = json.dumps(P.public(_summary()))
    for never in ("abc123", "hunter2", "secret", "gaura", "Users", "work", ".log", "dev-check-x", "backup-restore-x", "sonar-x",
                  "S6698", "eaexplorer.laptop.env", "why", "failed_lines", "unit_failures", "all_failures", "findings",
                  "details", "folder"):
        assert never not in text, never
    assert set(P.public(_summary())) == {"run", "version", "started_at", "finished_at", "minutes", "began_local", "ended_local",
                                         "verdict", "pass_rate", "pass_bar", "steps", "tests", "coverage", "sonar", "resources",
                                         "api_times", "build"}
    s = _summary()
    s["began_local"], s["steps"][0]["start"] = "10:00 token=x", "C:\\Users\\gaura"
    p = P.public(s)
    assert p["began_local"] == "" and p["steps"][0]["start"] == ""                      # a clock or nothing


def test_a_step_title_with_a_path_loses_the_path():
    s = _summary()
    s["steps"][0]["title"] = "dev check C:\\Users\\gaura\\x.log and /home/eax/y"
    assert P.public(s)["steps"][0]["title"] == "dev check and"


def test_record_writes_one_file_named_by_the_run_and_skips_one_with_no_release(tmp_path):
    out = P.record(_summary(), tmp_path)
    assert out == tmp_path / "20270105T080000Z.json" and json.loads(out.read_text(encoding="utf-8"))["run"] == "20270105T080000Z"
    assert out.read_bytes().endswith(b"}\n") and b"\r" not in out.read_bytes()
    assert P.record(_summary(folder="full-20261227T100000Z", version="dev"), tmp_path) is None
    assert sorted(f.name for f in tmp_path.iterdir()) == ["20270105T080000Z.json"]


def test_site_build_picks_up_a_run_only_in_work_tests_once(tmp_path):
    tests, dest = tmp_path / "tests", tmp_path / "releases"
    for name, version in (("full-20270105T080000Z", "20.0.0"), ("full-20261227T100000Z", "dev")):
        (tests / name).mkdir(parents=True)
        (tests / name / "summary.json").write_text(json.dumps(_summary(folder=name, version=version)), encoding="utf-8")
    (tests / "full-20270106T080000Z").mkdir()                               # a run with no summary: left alone
    (tests / "full-20270107T080000Z").mkdir()
    (tests / "full-20270107T080000Z" / "summary.json").write_text("not json", encoding="utf-8")
    assert [p.name for p in P.pick_up(tests, dest)] == ["20270105T080000Z.json"]
    assert P.pick_up(tests, dest) == []                                     # already kept: not written again
    assert P.pick_up(tmp_path / "none", dest) == []


def test_runs_are_newest_first_and_a_stray_file_is_left_out(tmp_path):
    for i, day in enumerate(("03", "05", "04")):
        P.record(_summary(folder=f"full-202701{day}T080000Z", started=f"2027-01-{day}T08:00:00Z", passed=bool(i)), tmp_path)
    (tmp_path / "notes.json").write_text("{}", encoding="utf-8")
    (tmp_path / "20270109T080000Z.json").write_text(json.dumps({"run": "other", "version": "20.0.0"}), encoding="utf-8")
    assert [r["run"] for r in P.runs(tmp_path)] == ["20270105T080000Z", "20270104T080000Z", "20270103T080000Z"]


# ---------------------------------------------------------------- printed after the test, picked up by the site build
def test_the_full_test_keeps_the_public_copy_after_its_summary_and_never_fails_for_it():
    i = MAIN.index("published_tests.record(summary, ROOT / \"releases\" / \"tests\")")
    assert MAIN.index("folder = fullreport.write(WORK / \"tests\", summary)") < i
    assert "The run could not be kept for the website" in MAIN[i:i + 800]


def test_eax_site_build_picks_up_runs_but_site_check_writes_nothing():
    i = SITE_CLI.index("published_tests.pick_up(WORK / \"tests\", Path(ROOT) / \"releases\" / \"tests\")")
    assert 'if what != "check":' in SITE_CLI[i - 200:i] and SITE_CLI.index("builder = _builder()") < i


# ---------------------------------------------------------------- the website
def _builder(monkeypatch, tmp_path, runs: int, notes: int):
    spec = importlib.util.spec_from_file_location("build_website_d1301", ROOT / "tools/build_website.py")
    W = importlib.util.module_from_spec(spec)
    sys.modules["build_website_d1301"] = W
    spec.loader.exec_module(W)
    (tmp_path / "releases" / "tests").mkdir(parents=True)
    for i in range(runs):
        P.record(_summary(folder=f"full-202701{i + 1:02d}T080000Z", started=f"2027-01-{i + 1:02d}T08:00:00Z"),
                 tmp_path / "releases" / "tests")
    for i in range(notes):
        (tmp_path / "releases" / f"20.{i}.0.md").write_text(f"# EA Explorer 20.{i}.0\n\nNotes.\n", encoding="utf-8")
    (tmp_path / "releases" / "20.0.0.md").write_text("# EA Explorer 20.0.0\n\nNotes.\n", encoding="utf-8")
    monkeypatch.setattr(W, "ROOT", tmp_path)
    paths = sorted((tmp_path / "releases").glob("*.md"), key=lambda p: W._version_key(p.stem), reverse=True)
    return W, {p.out: p for p in W.release_pages(paths, W.test_runs())}


def test_releases_has_two_tabs_with_the_newest_five_and_archives_for_the_rest(monkeypatch, tmp_path):
    _W, pages = _builder(monkeypatch, tmp_path, runs=8, notes=7)
    index = pages["releases/index.html"].extra_html
    assert 'data-tab="releases"' in index and 'data-tab="tests"' in index and index.count('class="tab-pane"') == 2
    rel, tst = index.split('data-pane="tests"')
    assert rel.count("<li>") == 5 and 'href="archive.html">Older releases (2)' in rel
    assert tst.count("<tr><td>") == 5 and 'href="tests/archive.html">Older test runs (3)' in tst
    assert "20270108T080000Z.html" in tst and "20270103T080000Z.html" not in tst            # the newest five
    old = pages["releases/tests/archive.html"].extra_html
    assert old.count("<tr><td>") == 3 and 'href="20270103T080000Z.html"' in old and 'href="../index.html#tests"' in old
    assert pages["releases/archive.html"].extra_html.count("<li>") == 2


def test_with_few_there_is_no_link_to_an_archive_and_with_none_a_plain_line(monkeypatch, tmp_path):
    _W, pages = _builder(monkeypatch, tmp_path, runs=0, notes=2)
    index = pages["releases/index.html"].extra_html
    assert "Older releases" not in index and "Older test runs" not in index
    assert "No test report yet" in index and "Nothing older yet." in pages["releases/tests/archive.html"].extra_html


def test_a_run_page_has_the_summary_pages_look_and_links_its_release_notes(monkeypatch, tmp_path):
    """Owner, 14:46: "Keep the look and feel for each report like the cards we currently have": the summary page's own
    styles, rings and pills (eaxcli/fullreport.py); 14:50: memory, and nothing called failed."""
    W, _pages = _builder(monkeypatch, tmp_path, runs=1, notes=1)
    from eaxcli import fullreport as F
    page = W.run_html(W.test_runs()[0], {"20.0.0"})
    assert page.startswith("<!DOCTYPE html>") and f"<style>{F.CSS}{W.PASSED_CSS}</style>" in page
    assert '<table class="steps">' in page and '<div class="grid">' in page and page.count('<section class="card') >= 6
    assert '<span class="pill good">Passed</span>' in page and "<svg" in page                    # 99.9% passed: a pass
    for words in ("The tests by kind", "Memory and CPU", "peak at 13:05 (during self-test)", "<td>9.1 GB</td>", "of 8 CPUs", "The whole run",
                  "Code coverage", "Screens covered by journeys", "SonarQube", "Where it stands:", "of the tests passed, bar 95%",
                  "2,006", "86.2", "Unit tests (dev check)", 'href="../20.0.0.html">the release notes',
                  'href="../index.html#tests">Releases › Test reports', "story (the end-to-end story) (within the self-test)"):
        assert words in page, words
    assert "failed" not in page.lower() and "fail" not in page.lower()


def test_a_run_below_the_bar_or_with_a_smoke_check_not_passed_says_so_without_failed(monkeypatch, tmp_path):
    W, _pages = _builder(monkeypatch, tmp_path, runs=0, notes=0)
    folder = tmp_path / "releases" / "tests"
    for i, r in enumerate((_rate(9000, 980), _rate(99999, 0, smoke_failed=1))):
        r = dict(r, run=f"2027030{i + 1}T080000Z")
        (folder / f"{r['run']}.json").write_text(json.dumps(r), encoding="utf-8")
    smoke, below = W.test_runs()
    assert "Smoke test not passed" in W.run_html(smoke, set()) and "Below 95% passed" in W.run_html(below, set())
    table = W.runs_table([smoke, below], "")
    for text in (W.run_html(smoke, set()), W.run_html(below, set()), table):
        assert "fail" not in text.lower()
    assert "<th>EA Explorer memory, peak / average</th><th>Test containers' memory, peak / average</th>" in table
    assert "1.8 / -" in table                                                                         # D1325


def test_every_run_gets_its_page_and_links_to_it_are_known(monkeypatch, tmp_path):
    src = (ROOT / "tools/build_website.py").read_text(encoding="utf-8")
    assert '| {f"releases/tests/{r[\'run\']}.html" for r in runs})' in src
    assert 'files[f"releases/tests/{r[\'run\']}.html"] = run_html(r, notes)' in src


def test_a_run_of_a_version_with_no_notes_yet_links_nowhere(monkeypatch, tmp_path):
    W, _pages = _builder(monkeypatch, tmp_path, runs=0, notes=0)
    P.record(_summary(folder="full-20270201T080000Z", version="20.1.0"), tmp_path / "releases" / "tests")
    assert "the release notes" not in W.run_html(W.test_runs()[0], {"20.0.0"})


def test_a_release_page_lists_its_own_runs(monkeypatch, tmp_path):
    W, _pages = _builder(monkeypatch, tmp_path, runs=2, notes=1)
    P.record(_summary(folder="full-20270201T080000Z", version="20.1.0"), tmp_path / "releases" / "tests")
    mine = [r for r in W.test_runs() if r["version"] == "20.0.0"]
    table = W.runs_table(mine, "tests/")
    assert table.count("<tr><td>") == 2 and "20270201T080000Z" not in table
    src = (ROOT / "tools/build_website.py").read_text(encoding="utf-8")
    assert 'f\'<h2 id="test-reports">Test reports for {html.escape(p.stem)}</h2>\'' in src


def test_html_in_a_kept_file_is_escaped(monkeypatch, tmp_path):
    """Abuse: a hand-edited releases/tests file with markup in it."""
    W, _pages = _builder(monkeypatch, tmp_path, runs=1, notes=0)
    f = tmp_path / "releases" / "tests" / "20270101T080000Z.json"
    r = json.loads(f.read_text(encoding="utf-8"))
    r["version"], r["steps"][0]["title"] = "<script>x</script>", "<img src=x onerror=alert(1)>"
    f.write_text(json.dumps(r), encoding="utf-8")
    run = W.test_runs()[0]
    html = W.run_html(run, set()) + W.runs_table([run], "")
    assert "<script>" not in html and "<img" not in html and "&lt;script&gt;" in html


def test_the_tabs_work_in_the_page_script_and_without_it_both_show():
    assert 'document.querySelector(".tabbed")' in SITE_JS and '"releases", false' in SITE_JS
    for rule in (".js .tab-pane { display: none; }", ".js .tab-pane.on { display: block; }", ".run-ok", ".run-short"):
        assert rule in SITE_CSS, rule


def test_the_first_card_says_what_passed(monkeypatch, tmp_path):
    """Owner, 15:17: "on the cards with QA report clearly highlight what passed in some summary"."""
    W, _pages = _builder(monkeypatch, tmp_path, runs=1, notes=0)
    page = W.run_html(W.test_runs()[0], set())
    grid = page[page.index('<div class="grid">'):]
    assert grid.index("What passed") < grid.index("The tests by kind")                      # first
    card = grid[:grid.index("</section>")]
    assert "11,060 of 11,065 tests passed (99.95%)" in card and "1 of 2 steps passed in full" in card
    assert "<li>dev check: 9,005 of 9,005</li>" in card and "SonarQube: clear, 0 to fix" in card
    assert "Passed most of their tests" in card and "self-test: 2,003 of 2,006 (99.9%)" in card
    assert "fail" not in card.lower()


def test_the_pass_criteria_are_called_out_on_the_releases_page_and_every_run(monkeypatch, tmp_path):
    """Owner, 15:32: "clearly call out our test case pass crtieria %"."""
    W, pages = _builder(monkeypatch, tmp_path, runs=1, notes=0)
    words = "A full test passes when at least 95% of the tests counted pass and every smoke check passes."
    assert W.pass_criteria().startswith(words)
    index = pages["releases/index.html"].extra_html
    tests = index[index.index('data-pane="tests"'):]
    assert '<p class="criteria"><strong>Pass criteria: 95% of the tests, and every smoke check.</strong>' in tests and words in tests
    page = W.run_html(W.test_runs()[0], set())
    assert page.index('class="criteria"') < page.index('<table class="steps">') and words in page
    assert ".criteria {" in SITE_CSS


def test_one_release_tested_many_times_on_many_days_each_run_its_own_page(tmp_path):
    # D1323: "For a release we can run a test multiple times. On multiple days"
    for folder in ("full-20261227T100000Z", "full-20261228T061216Z", "full-20261230T090000Z"):
        assert P.record(_summary(folder=folder, version="19.6.0"), tmp_path) is not None
    assert sorted(f.name for f in tmp_path.iterdir()) == ["20261227T100000Z.json", "20261228T061216Z.json", "20261230T090000Z.json"]
    assert {json.loads(f.read_text(encoding="utf-8"))["version"] for f in tmp_path.iterdir()} == {"19.6.0"}
