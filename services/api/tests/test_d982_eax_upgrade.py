"""Release 22 (D982): eax upgrade, one release up the safe way, and eax test upgrade, its automated test. Everything
here runs with fakes: no Docker, no GitHub, nothing started."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from eaxcli import releases as R  # noqa: E402
from eaxcli import upgrade as UP  # noqa: E402
from eaxcli import upgrade_test as UT  # noqa: E402
from eaxcli.core import Failure  # noqa: E402


def v(x: str) -> R.Version:
    return R.Version(channel="rc" if R.is_rc(x) else "prod", version=x, ref="v" + x)


class Fake:
    """eax and the DR tools as one fake: each command's exit code by its first word."""

    def __init__(self, codes=None, after=None):
        self.ran: list[list[str]] = []
        self.codes, self.after = codes or {}, after or (lambda argv: None)

    def __call__(self, argv):
        self.ran.append(argv)
        self.after(argv)
        return self.codes.get(argv[0], 0)


def up(monkeypatch, args, fake, answers=(), here="14.8.0", offered=("15.0.0", "15.1.0")):
    state = {"v": here}
    monkeypatch.setattr(UP, "installed_version", lambda root=None: state["v"])   # a test may replace it
    monkeypatch.setattr(UP.Upgrade, "report", lambda self, frm, to, code: code)
    asked = iter(answers)
    u = UP.Upgrade(args, run=fake, ask=lambda q: next(asked, ""), offered=[v(x) for x in offered])
    return u, state


def test_the_order_is_dr_check_then_upgrade_then_final_check(monkeypatch):
    state = {}

    def after(argv):
        if argv[0] == "update":
            state["v"] = "15.0.0"
    fake = Fake(after=after)
    u, st = up(monkeypatch, ["--from", "14.8.0", "--dr-test", "smoke", "--test", "full", "--yes"], fake)
    monkeypatch.setattr(UP, "installed_version", lambda root=None: state.get("v", "14.8.0"))
    assert u.go() == 0
    kinds = [a[0] for a in fake.ran]
    assert kinds == ["eax-drill", "update", "test"]
    drill = fake.ran[0]
    assert "--strict" in drill and "--then-back" in drill and "--smoke-after" in drill
    assert fake.ran[1] == ["update", "--channel", "prod", "--to", "15.0.0", "--yes"]          # the next release only
    assert fake.ran[2][:2] == ["test", "full"] and "--no-dr" in fake.ran[2] and "--no-upgrade" in fake.ran[2]


def test_the_full_dr_check_runs_the_full_test_on_the_copy():
    assert "--full-after" in UP.drill_args(Path("/x/inst"), "full")
    assert UP.drill_args(Path("/x/inst"), "smoke")[4] == "/x/inst-upgrade-dr"
    assert UP.final_args("smoke") == ["test", "smoke"]


def test_the_version_given_must_be_the_one_installed(monkeypatch):
    u, _ = up(monkeypatch, ["--from", "14.5.0", "--yes"], Fake())
    with pytest.raises(Failure, match="reports 14.8.0, not 14.5.0"):
        u.go()


def test_nothing_older_than_14_8_0(monkeypatch):
    u, _ = up(monkeypatch, ["--from", "14.5.0", "--yes"], Fake(), here="14.5.0")
    with pytest.raises(Failure, match="older than 14.8.0"):
        u.go()


def test_only_the_next_release(monkeypatch):
    u, _ = up(monkeypatch, ["--from", "14.8.0", "--to", "15.1.0", "--yes"], Fake())
    with pytest.raises(Failure, match="One release at a time"):
        u.go()


def test_a_failed_dr_check_changes_nothing(monkeypatch):
    fake = Fake({"eax-drill": 1})
    u, _ = up(monkeypatch, ["--from", "14.8.0", "--dr-test", "smoke", "--test", "smoke", "--yes"], fake)
    assert u.go() == 1 and [a[0] for a in fake.ran] == ["eax-drill"]


def test_both_tests_are_smoke_when_not_given(monkeypatch):
    """No longer asked (D1194): smoke unless --dr-test or --test say full; only YES is asked."""
    fake = Fake({"update": 1})
    u, _ = up(monkeypatch, ["--from", "14.8.0"], fake, answers=["YES", "LEAVE"])
    assert u.go() == 1
    assert "--smoke-after" in fake.ran[0]                                    # the DR check: smoke
    assert [a[0] for a in fake.ran] == ["eax-drill", "update"]               # left: no rollback


def test_a_failed_upgrade_asks_and_rolls_back_when_told(monkeypatch):
    fake = Fake({"update": 1})
    u, _ = up(monkeypatch, ["--from", "14.8.0", "--dr-test", "smoke", "--test", "smoke"], fake,
              answers=["YES", "maybe", "ROLLBACK"])
    assert u.go() == 1 and fake.ran[-1] == ["rollback", "--yes"]


def test_a_failed_test_after_the_upgrade_never_rolls_back(monkeypatch):
    """Owner, 29 Nov 2026, 08:00: a smoke or full test failing after the upgrade never rolls the installation back."""
    for test in ("smoke", "full"):
        state = {"v": "14.8.0"}
        fake = Fake({"test": 1}, after=lambda a, st=state: st.update(v="15.0.0") if a[0] == "update" else None)
        u, _ = up(monkeypatch, ["--from", "14.8.0", "--dr-test", "smoke", "--test", test], fake, answers=["YES", "ROLLBACK"])
        monkeypatch.setattr(UP, "installed_version", lambda root=None, st=state: st["v"])
        assert u.go() == 1
        assert ["rollback", "--yes"] not in fake.ran and [a[0] for a in fake.ran] == ["eax-drill", "update", "test"]
        assert u.steps[-1][:2] == ("decision", "kept")


def test_with_nobody_to_ask_it_never_rolls_back_by_itself(monkeypatch):
    fake = Fake({"update": 1})
    u, _ = up(monkeypatch, ["--from", "14.8.0", "--dr-test", "smoke", "--test", "smoke", "--yes"], fake)
    assert u.go() == 1 and ["rollback", "--yes"] not in fake.ran
    assert ("decision", "left", "no one to ask: left as it is", 0) in u.steps


def test_a_wrong_test_name_is_refused(monkeypatch):
    u, _ = up(monkeypatch, ["--from", "14.8.0", "--dr-test", "medium", "--yes"], Fake())
    with pytest.raises(Failure, match="smoke or full"):
        u.go()


# ---------------------------------------------------------------- eax test upgrade
def rel(*versions):
    return [{"tag": "v" + x, "version": x, "title": "", "notes": "", "date": "", "prerelease": R.is_rc(x)} for x in versions]


def test_the_upgrade_test_picks_the_release_before_and_the_candidate():
    assert UT.pick(rel("14.8.0", "15.0.0-rc.1", "15.0.0-rc.2"), "15.0.0") == ("14.8.0", "15.0.0-rc.2", "")
    assert UT.pick(rel("14.8.0", "15.0.0-rc.1", "15.0.0"), "15.0.0") == ("14.8.0", "15.0.0", "")
    frm, to, why = UT.pick(rel("14.8.0"), "15.0.0")
    assert frm == "14.8.0" and to == "" and "v15.0.0-rc.1" in why            # skipped, saying what to publish
    assert "no published release before" in UT.pick(rel("15.0.0-rc.1"), "15.0.0")[2]
    assert "older than 14.8.0" in UT.pick(rel("14.5.0", "15.0.0-rc.1"), "15.0.0", frm="14.5.0")[2]


def test_the_upgrade_test_is_skipped_not_failed_without_a_candidate(monkeypatch, tmp_path):
    monkeypatch.setattr(UT, "WORK", tmp_path)
    monkeypatch.setattr(UT, "ROOT", tmp_path)
    monkeypatch.setattr(UT, "version", lambda: "15.0.0")
    monkeypatch.setattr(UT, "upgrade_folder", lambda root=None: tmp_path / "x-upgrade-test")
    ran = []
    monkeypatch.setattr(UT, "run", lambda t, frm, to: ran.append((frm, to)))
    assert UT.main([], published=rel(), linux=False) == 0 and ran == []                  # nothing published to upgrade from
    report = next((tmp_path / "tests").glob("upgrade-test-*/report.md")).read_text()
    assert "SKIPPED" in report and "no published release before" in report
    # no candidate of this version yet: not skipped any more, but upgraded to this code (D1195)
    to_code = []
    monkeypatch.setattr(UT, "run_all_to_code", lambda t, starts, published: to_code.append(starts))
    monkeypatch.setattr(UT, "code_label", lambda: "main (15.0.0, abc)")
    UT.main([], published=rel("14.8.0"), linux=False)
    assert to_code == [["14.8.0"]] and ran == []


def test_the_upgrade_test_runs_every_step_and_starts_this_installation_again(monkeypatch, tmp_path):
    folder = tmp_path / "inst-upgrade-test"
    t = UT.Test(folder, tmp_path / "rep", True, run=None)
    seen = []

    def fake(cmd, cwd, env, seconds):
        seen.append(cmd)
        if cmd[:2] == ["git", "clone"]:
            (folder / "work").mkdir(parents=True)
            (folder / "services" / "api").mkdir(parents=True)
            (folder / "services" / "api" / "version.toml").write_text('version = "14.8.0"\n')
        if "upgrade" in cmd:
            (folder / "work" / "updates").mkdir(parents=True, exist_ok=True)
            (folder / "work" / "updates" / "installed.json").write_text('{"version": "15.0.0-rc.1"}')
        if "dr-pack" in cmd:                                                  # the way back (D1200)
            Path(cmd[-1]).mkdir(parents=True, exist_ok=True)
            (Path(cmd[-1]) / "PACK.sha256").write_text("x")
        if any(str(c).endswith(("eax-dr.sh", "eax-dr.ps1")) for c in cmd):
            back = Path(cmd[cmd.index("--install") + 1])
            (back / "work" / "updates").mkdir(parents=True, exist_ok=True)
            (back / "work" / "updates" / "installed.json").write_text('{"version": "14.8.0"}')
        silent = "--silent" in cmd or "/silent" in cmd
        return 0, "READY: the smoke test passed\n" if silent else "ok"
    t.run_ = fake
    monkeypatch.setattr(UT, "launcher", lambda: ["eax"])
    asked = []                     # what the release brings, checked there after the upgrade (D1109)
    monkeypatch.setattr(UT, "features_there", lambda f, state, frm, env: asked.append(frm) or
                        {"migration": UT.newest_migration(), "checked": ["17.0.0: operating models in a project"], "made": [{"ok": True}]})
    UT.run(t, "14.8.0", "15.0.0-rc.1")
    assert all(r["ok"] for r in t.results), [r for r in t.results if not r["ok"]]
    assert asked == ["14.8.0"] and any("operating models" in r["name"] for r in t.results)
    words = [" ".join(c) for c in seen]
    order = [next(i for i, w in enumerate(words) if k in w) for k in
             ("git clone", "eax stop", "--silent", "drill content ", "upgrade --from 14.8.0 --to 15.0.0-rc.1",
              "drill content-check", "down -v", "eax up --wait-all")]
    assert order == sorted(order)
    assert not any("dr-pack" in w or "eax-dr.sh --pack" in w for w in words)     # the way back is the lifecycle test's (D1260)
    assert "EAX_UPDATE_RC=on" in (folder / "work" / "eaexplorer.env").read_text()
    assert (folder / "work" / "compose-project").read_text().strip() == UT.PROJECT


def test_the_upgrade_test_never_empties_a_folder_that_is_not_its_own(tmp_path, monkeypatch):
    folder = tmp_path / "someone-else"
    (folder / "keep").mkdir(parents=True)
    t = UT.Test(folder, tmp_path / "rep", True, run=lambda *a: (0, ""))
    monkeypatch.setattr(UT, "launcher", lambda: ["eax"])
    UT.run(t, "14.8.0", "15.0.0-rc.1")
    assert (folder / "keep").exists() and t.results[0]["ok"] is False


def test_the_full_test_has_the_upgrade_test_last_and_a_dr_copy_leaves_it_out():
    main = (ROOT / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert main.index('full_step("release test"') < main.index('full_step("upgrade test"')
    assert "--no-upgrade" in main and "--no-upgrade" in (ROOT / "dr" / "eax-drill.sh").read_text(encoding="utf-8")
    assert "--no-upgrade" in (ROOT / "dr" / "eax-drill.ps1").read_text(encoding="utf-8")
