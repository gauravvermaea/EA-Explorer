"""D1286: the demos suite (owner, 26 Dec 2026, 17:12: "one more type of tests called demo test which run all the demos
thye work like other UI tests, but do not record one can watch them if people like"). And D1285: the story's part 8
opens the EA capability wizard by its address, names the project before Key questions, finds the questions in their
boxes. What can be abused here: the runner reads a copy of the demo scripts, read only; the demos open and look, never
save (dialogs dismissed); signed in only as the run's own Super Admin."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from eax import testing as T
from eax.testing import demos_check as DC

ROOT = Path(__file__).resolve().parents[3]


def _module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_a_suite_everywhere_and_in_the_full_test():
    assert "demos" in T.SUITES and "demos" in T.WEB_SUITES
    src = (ROOT / "services" / "ops" / "testruns.py").read_text(encoding="utf-8")
    assert 'SUITES = ("api", "api-scenario", "ui", "story", "demos",' in src
    assert '"demos"' in (ROOT / "eaxcli" / "commands.py").read_text(encoding="utf-8")
    assert '["demos", "Demos",' in (ROOT / "services" / "web" / "src" / "TestRuns.jsx").read_text(encoding="utf-8")
    run = (ROOT / "services" / "api" / "eax" / "testing" / "run.py").read_text(encoding="utf-8")
    assert 'if "demos" in suites' in run and "demo_tests(r, ids, ticket)" in run and '"demos": "Demos"' in run


def test_never_recorded():
    src = (ROOT / "services" / "api" / "eax" / "testing" / "demos_check.py").read_text(encoding="utf-8")
    code = "\n".join(ln for ln in src.splitlines() if not ln.lstrip().startswith("#"))
    assert "record_video_dir=" not in code.replace("never record_video_dir", "")
    assert "screencast.Caster(" in src                      # watchable live


def test_the_scripts_are_copied_from_the_videos_folder(tmp_path):
    ds = _module(ROOT / "eaxcli" / "demo_scripts.py", "demo_scripts_t")
    root, work = tmp_path / "repo", tmp_path / "repo" / "work"
    (root / "videos").mkdir(parents=True)
    for f in ds.FILES:
        (root / "videos" / f).write_text("# " + f, encoding="utf-8")
    (root / "videos" / "secret.env").write_text("x", encoding="utf-8")
    assert ds.stage(root, work) == len(ds.FILES)
    got = sorted(p.name for p in (work / "tests" / ds.FOLDER).iterdir())
    assert got == sorted(ds.FILES)                          # only the scripts
    (root / "videos" / "pilot.py").unlink()
    assert ds.stage(root, work) == 0 and not (work / "tests" / ds.FOLDER).exists()   # never an old copy
    assert ds.FILES == DC.FILES


def test_without_the_scripts_one_skipped_result(tmp_path, monkeypatch):
    monkeypatch.setenv("EAX_TEST_RESULTS", str(tmp_path))
    got = []
    counts = DC.run({}, "t" * 30, tmp_path, lambda *a, **k: got.append(a))
    assert counts == {"demos": 1, "skipped": 1} and got[0][1] == "skipped" and "videos folder" in got[0][2]


def test_signed_in_as_the_runs_super_admin_whatever_is_put_after():
    url = DC.entry_url("https://h", "TICKET")
    assert url == "https://h/?eaxrole=super-admin&eaxselftest=TICKET&eaxdemo="
    assert (url + "/#/projects").count("TICKET") == 1 and "TICKET/" not in url + "/#/x"


def test_a_demo_played_scene_by_scene(monkeypatch):
    class MD:
        A = object()

        @staticmethod
        def address(url, screen, ids):
            return None if "{gone}" in screen else url + "/" + screen

    seen, ticks = [], []

    def scene(page, A, target, do, before):
        seen.append(target)
        return ["not found on the screen: tab \"Options\""] if "bad" in target else []

    monkeypatch.setattr(DC, "scene", scene)

    class Page:
        def screenshot(self, **k):
            return b"jpg"

    v = {"name": "20-01", "scenes": [{"screen": "", "do": ""}, {"screen": "#/ok", "do": ""},
                                      {"screen": "#/bad", "do": 'tab "Options"'}, {"screen": "#/{gone}", "do": ""}]}
    problems, pic = DC.play(v, Page(), MD, "U", {}, ticks.append, lambda: None)
    assert seen == ["U/#/ok", "U/#/bad"]                    # the card is not opened
    assert problems == ['scene 3 (#/bad): not found on the screen: tab "Options"',
                        "scene 4 (#/{gone}): the sample it shows was not found, so it would be a card"]
    assert pic == b"jpg" and ticks[0].startswith("20-01: scene 2 of 4")


def test_the_story_part_8_opens_the_wizard_by_its_address():
    from eax.testing import story as S
    part = next(p for p in S.PARTS if p["title"] == "Northwind sets up its EA capability")
    first = part["scenes"][0]["steps"]
    assert not any(s.get("click") == "Establish or evolve the EA capability" for s in first)
    assert first[-1]["open"] == "#/projects/new?template=ea-capability"
    kq = part["scenes"][2]["steps"]
    named = next(i for i, s in enumerate(kq) if s.get("fill") == "Name")
    asked = next(i for i, s in enumerate(kq) if s.get("click_re", "").endswith("Key questions"))
    assert named < asked and sum(1 for s in kq if "expect_sel" in s) == 4
