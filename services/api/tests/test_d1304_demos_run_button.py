"""D1304 (owner, 27 Dec 2026, 16:16: "why demo run tab doesnt have a button to run it?"): System Admin › Tools › Self-test ›
Demos gets "▶ Run the demos": a self-test of the demos suite alone, started the way the Tutorials tab starts its own, and
followed on the Run tab (where Watch shows the browser). What can be abused: a run started by someone who may not, or two at
once. The start is the self-test's own (system.operate only; refused while another run goes on), and the button is off
while a run goes on."""

from __future__ import annotations

from pathlib import Path

from eax import testing
from eax.testing import store

REPO = Path(__file__).resolve().parents[3]


def _src(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def test_the_demos_tab_has_a_run_button_that_starts_the_demos_alone():
    tab = _src("services/web/src/DemosTab.jsx")
    assert "export default function DemosTab({ runs, onOpen, busy, onStarted })" in tab
    assert 'apiFetch("/api/v1/admin/tests", { method: "POST", body: JSON.stringify({ level: "detailed", suites: ["demos"] }) })' in tab
    assert '"▶ Run the demos"' in tab and "disabled={busy || starting}" in tab and "onStarted?.()" in tab
    assert "Follow it on the Run tab." in tab and "eax test demos" in tab


def test_the_self_test_page_passes_whether_a_run_is_going_on_and_opens_the_run_tab_when_started():
    jsx = _src("services/web/src/TestRuns.jsx")
    assert ('{tab === "demos" && data && <DemosTab runs={data.runs} busy={!!live} onStarted={() => { setTab("run"); void load(); }} '
            'onOpen={setOpen} />}') in jsx


def test_the_api_takes_a_run_of_the_demos_alone_and_never_two_runs_at_once():
    assert store.clean_suites(["demos"]) == ["demos"]
    assert "demos" in testing.WEB_SUITES and "demos" not in testing.ON_DEMAND        # also in every Full test
    api = _src("services/api/eax/api/platform_tests.py")
    start = api[api.index('"""Starts a self-test now'):]
    before = api[:api.index('"""Starts a self-test now')]
    assert before.rstrip().endswith('@require_auth("system.operate")\n    def post(self, data):')          # operators only
    assert "is going on: stop it or wait for it to finish." in start


def test_a_run_of_the_demos_alone_plays_them():
    run = _src("services/api/eax/testing/run.py")
    assert 'if "demos" in suites and not area and not role and not args.pages_only and not journeys:' in run
