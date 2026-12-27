"""The self-test's Chromium started afresh every so often, and code coverage only when a test asks for it (D1231; owner,
18 Dec 2026, 18:23: "Implement restarts"; "Have full test and code coverage as an option so that we enable it when
needed")."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]


# ---------------------------------------------------------------- Chromium started afresh
class _Ctx:
    def __init__(self):
        self.on_close = []

    def on(self, event, fn):
        assert event == "close"
        self.on_close.append(fn)

    def close(self):
        for fn in self.on_close:
            fn()


class _Chromium:
    made = 0

    def __init__(self):
        _Chromium.made += 1
        self.closed = False
        self.version = "130"

    def new_context(self, **_kw):
        return _Ctx()

    def close(self):
        self.closed = True


def test_a_fresh_chromium_only_when_nothing_is_open():
    from eax.testing.ui_journeys import Browser
    _Chromium.made = 0
    b = Browser(_Chromium)
    first = b.it
    ctx = b.new_context()
    assert b.fresh() is False and b.it is first and b.restarts == 0     # a journey's context still open: kept
    ctx.close()
    assert b.fresh() is True and first.closed and b.it is not first and b.restarts == 1 and _Chromium.made == 2


def test_how_often(monkeypatch):
    from eax.testing import ui_journeys as J
    monkeypatch.delenv("EAX_TEST_BROWSER_EVERY", raising=False)
    assert J.browser_every() == J.BROWSER_EVERY == 15                    # 25 until D1278
    monkeypatch.setenv("EAX_TEST_BROWSER_EVERY", "0")
    assert J.browser_every() == 0                                        # never
    monkeypatch.setenv("EAX_TEST_BROWSER_EVERY", "ten")
    assert J.browser_every() == 15


def test_the_journeys_and_tutorials_use_it():
    src = (ROOT / "eax" / "testing" / "ui_journeys.py").read_text(encoding="utf-8")
    assert "browser = Browser(lambda: pw.chromium.launch(" in src
    assert "if made[0] and ((every and made[0] % every == 0) or browser_memory.high()):" in src   # D1278
    journeys = src.index("# the journeys")
    assert "browser.fresh()" in src[journeys:journeys + 200]             # the sweeps' memory left behind
    assert 'counts["browser restarts"] = browser.restarts' in src
    film = (ROOT / "eax" / "testing" / "tutorials_film.py").read_text(encoding="utf-8")
    assert "self.chains and self.ctx is None and ((every and self.chains % every == 0) or browser_memory.high())" in film   # D1288
    story = (ROOT / "eax" / "testing" / "story.py").read_text(encoding="utf-8")
    assert "Browser(" not in story                                       # the story's people take turns in one browser


class _Page:
    """Enough of a Playwright page for a sweep: every page opens with a heading and no links."""
    made = 0

    def __init__(self):
        _Page.made += 1
        self.n = _Page.made
        self.opened: list[str] = []
        self.keyboard = self
        self.context = None

    def on(self, *_a):
        pass

    def route(self, *_a):
        pass

    def goto(self, *_a, **_k):
        pass

    def press(self, *_a):
        pass

    def wait_for_selector(self, *_a, **_k):
        pass

    def wait_for_timeout(self, *_a):
        pass

    def wait_for_load_state(self, *_a, **_k):
        pass

    def evaluate(self, js, *args):
        from eax.testing import ui_pages
        if js == ui_pages.PAGE_JS:
            return {"head": "A page", "links": []}
        return "" if js == ui_pages.HELP_JS else None


def test_the_page_sweep_takes_a_fresh_chromium_every_so_many_pages():
    from eax.testing import ui_pages
    _Page.made = 0
    pages = [_Page()]

    def renew():
        pages.append(_Page())
        return pages[-1], lambda r: pages[-1].opened.append(r)
    pages[0].opened = []
    routes = [f"#/admin/x{i}" for i in range(60)]
    got = []
    counts = ui_pages.sweep(pages[0], lambda r: pages[-1].opened.append(r), {}, lambda *a, **k: got.append(a),
                            routes=routes, renew=renew, every=25)
    assert counts["pages"] == 60 and len(pages) == 3                      # pages 1-25, 26-50, 51-60
    assert ui_pages.sweep(_Page(), lambda r: None, {}, lambda *a, **k: None, routes=routes[:30])["pages"] == 30


def test_the_sweeps_are_given_it():
    src = (ROOT / "eax" / "testing" / "ui_journeys.py").read_text(encoding="utf-8")
    assert src.count("renew=renew, every=every") == 3                    # the page sweep and both pop-up sweeps
    pops = (ROOT / "eax" / "testing" / "ui_popups.py").read_text(encoding="utf-8")
    assert ("if renew is not None and opened and ((every and opened % every == 0) or browser_memory.high()):" in pops
            and "watch(page)" in pops)                                    # D1278


# ---------------------------------------------------------------- code coverage when asked for
def test_the_api_measures_when_a_test_asked(monkeypatch, tmp_path):
    from eax import coverage_probe as cp
    monkeypatch.setattr(cp, "_cov", {"c": None})
    monkeypatch.setenv("EAX_COVERAGE", "off")
    switch = tmp_path / "coverage-on"
    monkeypatch.setenv("EAX_COVERAGE_SWITCH", str(switch))
    assert cp.enabled() is False and cp.asked() is False
    switch.write_text("asked\n")
    assert cp.enabled() is True and cp.asked() is True
    switch.unlink()
    monkeypatch.setenv("EAX_COVERAGE", "on")
    assert cp.enabled() is True                                          # measured always
    monkeypatch.setenv("EAX_COVERAGE", "off")
    monkeypatch.setattr(cp, "_cov", {"c": object()})
    assert cp.enabled() is True                                          # started measuring: says so until it stops
    monkeypatch.setattr(cp, "_cov", {"c": None})
    why = cp._build()["why"]
    assert "--no-coverage" in why and "EAX_COVERAGE=on" in why          # D1232: on by default, switched off by a flag


def _stack(monkeypatch, tmp_path, coverage="off"):
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from eaxcli import stack
    monkeypatch.setattr(stack, "WORK", tmp_path)
    monkeypatch.setattr(stack, "setting", lambda name, default="": coverage if name == "EAX_COVERAGE" else default)
    monkeypatch.setattr(stack, "say", lambda *a, **k: None)
    calls = []
    monkeypatch.setattr(stack, "compose", lambda args: calls.append(args))
    monkeypatch.setattr(stack, "wait_core", lambda minutes=15: calls.append(["wait", minutes]) or True)
    import atexit
    monkeypatch.setattr(atexit, "register", lambda *a, **k: calls.append(["atexit", a[0].__name__, a[1:]]))
    return stack, calls


def test_coverage_for_one_test_restarts_the_api_and_is_taken_away_after(monkeypatch, tmp_path):
    stack, calls = _stack(monkeypatch, tmp_path)
    stack.coverage_for_this_run()
    assert (tmp_path / "coverage-on").is_file()
    assert ["restart", "api"] in calls and ["wait", 10] in calls
    assert ["atexit", "coverage_switch", (False,)] in calls
    stack.coverage_switch(False)
    assert not (tmp_path / "coverage-on").exists()


def test_after_a_clean_restart_the_api_is_not_restarted_again(monkeypatch, tmp_path):
    stack, calls = _stack(monkeypatch, tmp_path)
    stack.coverage_for_this_run(restart=False)
    assert (tmp_path / "coverage-on").is_file() and ["restart", "api"] not in calls


def test_measured_always_needs_nothing(monkeypatch, tmp_path):
    stack, calls = _stack(monkeypatch, tmp_path, coverage="on")
    stack.coverage_for_this_run()
    assert calls == [] and not (tmp_path / "coverage-on").exists()


def test_the_commands_take_it():
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    # since D1232 on by default, --no-coverage switches it off (test_d1232 checks the details)
    assert "coverage, switched_off = coverage_wanted(rest, last)" in main
    assert 'dev_cli_main(["check", *([] if coverage else ["--no-coverage"])])' in main
    assert "stack.coverage_switch(False)          # one left by a test that was cut off" in main
    dev = (REPO / "eaxcli" / "dev_cli.py").read_text(encoding="utf-8")
    assert 'measure = "--no-coverage" not in rest' in dev
    help_txt = (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "### dev check [--quick] [--web] [--no-coverage]" in help_txt and "[--detach] [--coverage|--no-coverage]" in help_txt
    assert "clean-restart-full-test --no-coverage" in help_txt and "EAX_TEST_BROWSER_EVERY" in help_txt


def test_the_api_container_sees_the_switch():
    import yaml
    api = yaml.safe_load((REPO / "docker-compose.yml").read_text())["services"]["api"]
    assert "./work:/eax-work:ro" in api["volumes"]
    from eax import coverage_probe as cp
    assert cp.SWITCH == "/eax-work/coverage-on"
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from eaxcli import stack
    assert stack.COVERAGE_SWITCH == "coverage-on"


def test_on_on_a_laptop_again_off_on_a_server():
    # D1232 (owner, 18 Dec 2026, 18:45: "keep code coverage on by default"): the laptop and lite measure again; a
    # server does not, and its full test switches it on for that test
    for name, value in (("eaexplorer.laptop.env", "on"), ("eaexplorer.lite.env", "on"), ("eaexplorer.server.env", "off")):
        text = (REPO / "deploy" / "templates" / name).read_text(encoding="utf-8")
        assert f"\nEAX_COVERAGE={value}" in text, name
