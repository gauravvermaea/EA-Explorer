"""D1198: eax test lifecycle, backups, restores, DR and upgrades end to end with eax commands only, on an installation made
as a site makes it (owner, 15 Dec 2026, 09:46: "I am really worried about backup restores dr and upgrade reliabilities";
09:50: "we dont have a concept of rollback, if things break we will roll back from a DR pack")."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import fullreport as FR  # noqa: E402
from eaxcli import lifecycle_test as L  # noqa: E402
from eaxcli import upgrade_test as UT  # noqa: E402


def rel(*versions: str) -> list[dict]:
    return [{"version": v, "tag": f"v{v}"} for v in versions]


def _run(monkeypatch, tmp_path, fail=lambda words: None):
    """The whole test with every command faked: (the test, the commands run as words)."""
    folder = tmp_path / "inst-lifecycle"
    t = L.Test(folder, tmp_path / "rep", True, run=None)
    seen = []

    def fake(cmd, cwd, env, seconds):
        w = " ".join(str(c) for c in cmd)
        seen.append(w)
        got = fail(w)
        if got is not None:
            return got
        if cmd[:2] == ["git", "clone"]:
            (folder / "work" / "updates").mkdir(parents=True, exist_ok=True)
            (folder / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=laptop\n", encoding="utf-8")
        if " dr-pack " in w:
            pack = Path(cmd[-1])
            pack.mkdir(parents=True, exist_ok=True)
            (pack / "PACK.sha256").write_text("x", encoding="utf-8")
        if w.endswith("drill info"):
            here = "19.0.2" if "-back" in str(cwd) else UT.version()
            return 0, json.dumps({"version": here})
        if " update --channel prod --to 99.0.0" in w:
            return 1, "99.0.0 is not a published release"
        if "lifecycle-more.json" in w and "content-check" in w:
            return 1, "the content differs"            # gone after the restore, as it should be
        return 0, "READY: the smoke test passed\n" if ("--silent" in cmd or "/silent" in cmd) else "ok"
    t.run_ = fake
    monkeypatch.setattr(L, "launcher", lambda: ["eax"])
    monkeypatch.setattr(UT, "build_args", lambda: ["docker", "compose", "--profile", "test", "build"])
    life = L.run(t, "19.0.2")
    return t, life, seen


def test_every_scenario_runs_in_order_with_eax_commands_only(monkeypatch, tmp_path):
    t, life, seen = _run(monkeypatch, tmp_path)
    assert all(r["ok"] is not False for r in t.results), [r for r in t.results if r["ok"] is False]
    assert list(life.ok) == ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9"] and all(life.ok.values())
    def first(words: str) -> int:
        return next(i for i, w in enumerate(seen) if words in w)
    # the release installed as a site installs it, its runner first; the way back made before the upgrade
    assert first("git clone -q --depth 1 --branch v19.0.2") < first("testrunner:19.0.2") < first("silent")
    assert first(" dr-pack ") < first("backup lifecycle-before") < first("deploy_repo.py --to")
    # rolled back from the DR pack (there is no other rollback), into a folder of its own, then removed
    dr = seen[first("eax-dr")]
    assert ("--pack" in dr or "-Pack" in dr) and "inst-lifecycle-drpack" in dr and "eaexplorer-lifecycle-back" in dr
    removed = first("drill remove-copy eaexplorer-lifecycle-back")
    assert first("eax-dr") < removed and any("up --wait-all" in w for w in seen[removed + 1:removed + 2])   # then started again
    assert not any(" rollback" in w for w in seen)
    # the old backup on this code, a full backup and restore, the cases, the drill, the impossible update
    assert first("restore lifecycle-before --what full --yes") < first("backup lifecycle-b1") \
        < first("restore lifecycle-b1 --what full --yes") < first("test backup-cases") < first("eax-drill") \
        < first("update --channel prod --to 99.0.0")
    assert "--smoke-after" in seen[first("eax-drill")] or "-SmokeAfter" in seen[first("eax-drill")]
    assert seen[-1] == "eax up --wait-all"                                       # this installation started again
    assert "update" not in " ".join(w for w in seen if w.startswith("eax "))      # nothing done to this installation


def test_a_scenario_that_fails_does_not_hide_the_others(monkeypatch, tmp_path):
    t, life, seen = _run(monkeypatch, tmp_path, fail=lambda w: (1, "the drill failed") if "eax-drill" in w else None)
    assert life.ok["L8"] is False and life.ok["L9"] and life.ok["L7"]
    assert any(r["name"].startswith("L8 dr/eax-drill") and r["ok"] is False for r in t.results)


def test_what_needs_the_upgrade_is_skipped_when_it_failed(monkeypatch, tmp_path):
    t, life, seen = _run(monkeypatch, tmp_path, fail=lambda w: (1, "no") if "deploy_repo.py --to" in w else None)
    assert life.ok["L3"] is False and "L4" not in life.ok and "L9" not in life.ok
    skipped = [r["name"] for r in t.results if r["ok"] is None]
    assert any(n.startswith("L4 rolled back from the DR pack: skipped") for n in skipped)
    assert not any("eax-dr" in w for w in seen) and seen[-1] == "eax up --wait-all"


def test_the_report_and_the_full_test_show_each_scenario(monkeypatch, tmp_path):
    t, life, _seen = _run(monkeypatch, tmp_path)
    assert L.write_report(t, "19.0.2", life)
    md = (tmp_path / "rep" / "report.md").read_text(encoding="utf-8")
    assert "| L4 | passed |" in md and "19.0.2 installed as a site installs it" in md
    kinds = {k: (title, prefix) for k, title, prefix, _c in FR.MORE}
    assert kinds["lifecycle"] == ("lifecycle test", "lifecycle-") and kinds["packs"] == ("release pack test", "release-pack-test-")
    assert kinds["release"][1] == "release-2"                                    # never a release pack test's folder
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'full_step("lifecycle test", lambda: lifecycle_test.main([]))' in main and '"--no-lifecycle"' in main
    assert 'full_step("release pack test", lambda: releasepack_test.main([]))' in main
    assert 'rest[:1] == ["lifecycle"]' in main and 'rest[:1] == ["release-pack"]' in main


def test_it_starts_from_the_newest_release_and_skips_when_there_is_none(tmp_path, monkeypatch):
    assert L.newest_release(rel("18.0.1", "19.0.0", "19.0.2"), "19.5.0") == "19.0.2"
    monkeypatch.setattr(L, "WORK", tmp_path)
    monkeypatch.setattr(L, "ROOT", tmp_path)
    assert L.main([], published=[]) == 0
    md = next(tmp_path.glob("tests/lifecycle-*/report.md")).read_text(encoding="utf-8")
    assert "SKIPPED: no published release before" in md


def test_the_dr_tools_are_run_as_a_person_runs_them():
    win = L.dr_tool(Path("C:/EA"), "eax-dr", ["--pack", "P", "--install", "B", "--project", "x"], windows=True)
    assert win[:5] == ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"] and win[5].endswith("eax-dr.ps1")
    assert win[6:] == ["-Pack", "P", "-Install", "B", "-Project", "x"]
    drill = L.dr_tool(Path("C:/EA"), "eax-drill", ["--smoke-after", "--then-back"], windows=True)
    assert drill[-2:] == ["-SmokeAfter", "-ThenBack"]
    assert L.dr_tool(Path("/srv/ea"), "eax-dr", ["--pack", "P"], windows=False) == ["bash", "/srv/ea/dr/eax-dr.sh", "--pack", "P"]
    help_txt = (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "  lifecycle  backups, restores, DR and upgrades end to end" in help_txt and "$ {eax} test lifecycle" in help_txt


def test_a_refused_older_backup_fails_l5(monkeypatch, tmp_path):
    """D1200: an older backup onto newer code is restored (only a newer one onto older code is refused), so L5 is strict."""
    t, life, _seen = _run(monkeypatch, tmp_path,
                          fail=lambda w: (1, "refused") if "restore lifecycle-before" in w else None)
    assert life.ok["L5"] is False
    assert any(r["name"] == "L5 eax restore lifecycle-before on this code: restored" and r["ok"] is False for r in t.results)
