"""D1190: the quick test (owner, 14 Dec 2026, 12:29: "The whole test takes around 12 hours. Is it possible to have something
more than a smoke test but not full test"; 12:30: "I want the tests to run under 15 min"; "Build this quick test"; 12:31:
"Put it on the main page where can do full and smoke tests"): every API endpoint as every role, every page and journey,
the database, the job queue and MCP, stopped at 15 minutes whatever it is doing; eax test quick and a third card on the
Self-test page."""
from __future__ import annotations

import importlib.util
import time
from pathlib import Path

from eax.testing import store

REPO = Path(__file__).resolve().parents[3]


def _src(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def _ops():
    spec = importlib.util.spec_from_file_location("ops_testruns_d1190", REPO / "services" / "ops" / "testruns.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_api_and_the_helper_have_the_same_quick_test():
    ops = _ops()
    assert tuple(ops.QUICK_SUITES) == tuple(store.QUICK_SUITES) == ("api", "ui", "db", "jobs", "mcp")
    assert ops.QUICK_MINUTES == store.QUICK_MINUTES == 15
    assert set(ops.QUICK_SUITES) < set(ops.FULL_SUITES)                    # less than the full test
    for heavy in ("api-scenario", "story", "tutorials", "security", "reports", "backup", "performance", "attack"):
        assert heavy not in ops.QUICK_SUITES, heavy


def test_eax_test_quick_runs_its_suites_with_the_limit(capsys):
    ops = _ops()
    seen = {}

    def fake_run(level, suites, role, area, watch, **kw):
        seen.update(level=level, suites=list(suites), limit=kw.get("limit_minutes"))
        return {"run_id": 7, "folder": "f", "code": 0}
    ops.run_sequence = fake_run
    assert ops.cli(["quick"]) == 0
    assert seen == {"level": "detailed", "suites": list(ops.QUICK_SUITES), "limit": 15}
    assert "quick test" in capsys.readouterr().out
    ops.run_sequence = lambda *a, **kw: {"run_id": 8, "folder": "g", "code": 1, "limited": True}
    assert ops.cli(["quick"]) == 1                                          # not finished: never "passed"
    assert "15-minute limit" in capsys.readouterr().out


def test_smoke_and_full_are_as_they_were():
    ops = _ops()
    seen = []
    ops.run_sequence = lambda level, suites, *a, **kw: seen.append((level, list(suites), kw.get("limit_minutes"))) or {
        "run_id": 1, "folder": "f", "code": 0}
    ops.attack_allowed = lambda: (False, "not here: a real installation")
    ops.cli(["smoke"])
    ops.cli(["full", "--ci"])
    assert seen[0][0] == "smoke" and seen[0][2] == 0                       # no limit
    assert seen[1][0] == "detailed" and "story" in seen[1][1] and "security" in seen[1][1] and seen[1][2] == 0


def test_the_limit_stops_the_run_and_says_so():
    ops = _ops()
    ops.LIMIT_MARGIN = 0
    stopped, said = [], []
    ops.stop = lambda body: stopped.append(body["by"]) or {}
    ops.current.clear()
    ops.current.update(busy=True, started=time.time() - 15 * 60, stop="")
    lim = ops.time_limit(15, said.append)
    time.sleep(1.5)
    assert lim.reached and stopped == ["the 15-minute limit of the quick test"] and "limit is reached" in said[0]
    ops.current.update(busy=True, started=time.time(), stop="")             # a run well inside its time: never stopped
    later = ops.time_limit(15, said.append)
    later.cancel()
    assert not later.reached and len(stopped) == 1
    ops.current.clear()


def test_the_web_start_sends_the_limit():
    ops = _src("services/ops/testruns.py")
    assert '"limit_minutes": max(0, min(int(body.get("limit_minutes") or 0), 240))' in ops
    api = _src("services/api/eax/api/platform_tests.py")
    assert 'quick = bool(data.get("quick"))' in api
    assert 'level, suites, journeys, pages_only = "detailed", list(store.QUICK_SUITES), [], False' in api
    assert '"limit_minutes": store.QUICK_MINUTES if quick else 0' in api
    assert '"quick_suites": list(store.QUICK_SUITES)' in api


def test_the_self_test_page_has_the_quick_test_beside_smoke_and_full():
    jsx = _src("services/web/src/TestRuns.jsx")
    choices = jsx.split("const CHOICES = [", 1)[1].split("];", 1)[0]
    assert choices.index('["smoke"') < choices.index('["quick", "Quick test"') < choices.index('["full"')
    assert 'ask === "quick" ? { quick: true }' in jsx
    assert 'const QUICK_SUITES = ["api", "ui", "db", "jobs", "mcp"];' in jsx
    assert 'isQuick(r.suites) ? "Quick test"' in jsx                       # its runs never shown as the full test
    assert "<code>eax test quick</code>" in jsx
    assert "### test [smoke|quick|full|" in _src("eaxcli/help.txt") and "  quick   at most 15 minutes" in _src("eaxcli/help.txt")
    assert '"choices": ["smoke", "quick", "full",' in _src("eaxcli/commands.py")
