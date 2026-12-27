"""D1194: eax upgrade with nothing to type (owner, 14 Dec 2026, 16:44: "why cant it just upgrade to next version?";
16:48: "eax upgrade <<<<<<<<<, Upgrades to next version", "eax upgrade latest <<<<<<< upgrades incrementally to
latest"), and the upgrade test from the last three releases by both paths ("Further in the full test test upgrades from
last 3 releases"; Test 1 straight to the latest, Test 2 one release at a time; "They need to be updated in each
release"). Everything here runs with fakes: no Docker, no GitHub, nothing started."""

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


def make(monkeypatch, args, codes=None, answers=(), here="17.1.1", offered=("18.0.0", "18.0.1", "19.0.0")):
    state, ran = {"v": here}, []

    def fake(argv):
        ran.append(argv)
        if argv[0] == "update" and not (codes or {}).get("update@" + argv[argv.index("--to") + 1]):
            state["v"] = argv[argv.index("--to") + 1]
        if argv[0] == "update":
            return (codes or {}).get("update@" + argv[argv.index("--to") + 1], 0)
        return (codes or {}).get(argv[0], 0)
    monkeypatch.setattr(UP, "installed_version", lambda root=None: state["v"])
    monkeypatch.setattr(UP.Upgrade, "report", lambda self, frm, to, code: code)
    asked, questions = iter(answers), []
    u = UP.Upgrade(args, run=fake, ask=lambda q: questions.append(q) or next(asked, ""), offered=[v(x) for x in offered])
    return u, ran, state, questions


def test_plain_eax_upgrade_goes_to_the_next_release_asking_only_yes(monkeypatch):
    u, ran, state, questions = make(monkeypatch, [], answers=["YES"])
    assert u.go() == 0 and state["v"] == "18.0.0"
    assert [a[0] for a in ran] == ["eax-drill", "update", "test"]
    assert "--smoke-after" in ran[0] and ran[1] == ["update", "--channel", "prod", "--to", "18.0.0", "--yes"]
    assert ran[2] == ["test", "smoke"]
    assert questions == ["Type YES to go ahead: "]                       # no version, no tests asked


def test_with_yes_nothing_is_asked_and_from_is_only_a_check(monkeypatch):
    u, ran, _, questions = make(monkeypatch, ["--yes"])
    assert u.go() == 0 and questions == []
    u, _, _, _ = make(monkeypatch, ["--from", "18.0.0", "--yes"])
    with pytest.raises(Failure, match="reports 17.1.1, not 18.0.0"):
        u.go()


def test_upgrade_latest_goes_one_release_at_a_time_to_the_newest(monkeypatch):
    u, ran, state, _ = make(monkeypatch, ["latest", "--yes"])
    assert u.go() == 0 and state["v"] == "19.0.0"
    assert [a[0] for a in ran] == ["eax-drill", "update", "update", "update", "test"]   # the DR check once, the test once
    assert [a[a.index("--to") + 1] for a in ran if a[0] == "update"] == ["18.0.0", "18.0.1", "19.0.0"]


def test_upgrade_latest_stops_at_a_failed_release_and_never_rolls_back_by_itself(monkeypatch):
    u, ran, state, _ = make(monkeypatch, ["latest", "--yes"], codes={"update@18.0.1": 1})
    assert u.go() == 1 and state["v"] == "18.0.0"
    assert [a[0] for a in ran] == ["eax-drill", "update", "update"] and ["rollback", "--yes"] not in ran


def test_upgrade_latest_on_the_newest_says_so(monkeypatch):
    u, _, _, _ = make(monkeypatch, ["latest", "--yes"], here="19.0.0")
    with pytest.raises(Failure, match="Nothing to upgrade to"):
        u.go()
    assert [x.version for x in UP.path_to_latest("17.1.1", "prod", [v("18.0.0"), v("18.0.1")])] == ["18.0.0", "18.0.1"]


def rel(*versions):
    return [{"tag": "v" + x, "version": x, "title": "", "notes": "", "date": "", "prerelease": R.is_rc(x)} for x in versions]


def test_the_three_releases_are_read_each_time_from_github():
    published = rel("14.5.0", "16.5.0", "17.1.1", "18.0.0", "18.0.1", "19.0.0", "19.0.1-rc.1")
    # newest first, this release's own; the last 2 since D1296 ("Always do this for last 3 releases only", the one
    # tested counted)
    assert UT.STARTS == 2
    assert UT.starts_for(published, "19.0.1") == ["19.0.0", "18.0.1"]
    assert UT.starts_for(published, "20.0.0") == ["19.0.0", "18.0.1"]
    assert UT.starts_for(rel("14.5.0", "14.8.0"), "15.0.0") == ["14.8.0"]              # nothing older than 14.8.0
    assert UT.path_from(published, "18.0.0", "19.0.1-rc.1") == ["18.0.1", "19.0.0", "19.0.1-rc.1"]
    assert UT.path_from(published, "19.0.0", "19.0.1-rc.1") == ["19.0.1-rc.1"]


def test_the_full_upgrade_test_runs_both_paths_from_the_older_releases(monkeypatch, tmp_path):
    folder = tmp_path / "inst-upgrade-test"
    t = UT.Test(folder, tmp_path / "rep", True, run=None)
    seen, at, dr = [], {"v": ""}, {"from": ""}

    def fake(cmd, cwd, env, seconds):
        seen.append(cmd)
        if cmd[:2] == ["git", "clone"]:
            at["v"] = cmd[cmd.index("--branch") + 1][1:]
            (folder / "work" / "updates").mkdir(parents=True, exist_ok=True)
            (folder / "services" / "api").mkdir(parents=True, exist_ok=True)
            (folder / "services" / "api" / "version.toml").write_text(f'version = "{at["v"]}"\n')
            (folder / "work" / "updates" / "installed.json").write_text(f'{{"version": "{at["v"]}"}}')
        if "upgrade" in cmd and "--to" in cmd:
            dr["from"] = cmd[cmd.index("--from") + 1]
            at["v"] = cmd[cmd.index("--to") + 1]
            (folder / "work" / "updates" / "installed.json").write_text(f'{{"version": "{at["v"]}"}}')
        if "dr-pack" in cmd:                                                  # the way back (D1200)
            Path(cmd[-1]).mkdir(parents=True, exist_ok=True)
            (Path(cmd[-1]) / "PACK.sha256").write_text("x")
        if any(str(c).endswith(("eax-dr.sh", "eax-dr.ps1")) for c in cmd):    # back from the DR pack into a new folder
            back = Path(cmd[cmd.index("--install") + 1] if "--install" in cmd else cmd[cmd.index("-Install") + 1])
            (back / "work" / "updates").mkdir(parents=True, exist_ok=True)
            (back / "work" / "updates" / "installed.json").write_text(f'{{"version": "{dr["from"]}"}}')
        if cmd[-2:] == ["help", "upgrade"]:
            return 0, "### upgrade --from <version>"                          # an older eax: no upgrade latest
        return 0, "READY: the smoke test passed\n" if ("--silent" in cmd or "/silent" in cmd) else "ok"
    t.run_ = fake
    monkeypatch.setattr(UT, "launcher", lambda: ["eax"])
    monkeypatch.setattr(UT, "features_there", lambda f, state, frm, env: {"migration": UT.newest_migration(), "checked": []})
    published = rel("18.0.0", "18.0.1", "19.0.0", "19.0.1-rc.1")
    UT.run_all(t, ["19.0.0", "18.0.1", "18.0.0"], "19.0.1-rc.1", published)
    assert all(r["ok"] is not False for r in t.results), [r for r in t.results if r["ok"] is False]
    words = [" ".join(c) for c in seen]
    assert sum(1 for w in words if w.startswith("eax stop")) == 1 and words[-1].startswith("eax up --wait-all")
    clones = [w.split("--branch ")[1].split()[0] for w in words if w.startswith("git clone")]
    assert clones == ["v19.0.0", "v18.0.1", "v18.0.1", "v18.0.0", "v18.0.0"]        # each path from a fresh install
    ups = [w.split("upgrade --from ")[1].split(" --channel")[0] for w in words if "upgrade --from" in w]
    assert ups == ["19.0.0 --to 19.0.1-rc.1",
                   "18.0.1 --to 19.0.0", "19.0.0 --to 19.0.1-rc.1",                                    # 18.0.1, test 1
                   "18.0.1 --to 19.0.0", "19.0.0 --to 19.0.1-rc.1",                                    # 18.0.1, test 2
                   "18.0.0 --to 18.0.1", "18.0.1 --to 19.0.0", "19.0.0 --to 19.0.1-rc.1",              # 18.0.0, test 1
                   "18.0.0 --to 18.0.1", "18.0.1 --to 19.0.0", "19.0.0 --to 19.0.1-rc.1"]              # 18.0.0, test 2
    names = [r["name"] for r in t.results]
    assert any(n.startswith("18.0.0 straight to 19.0.1-rc.1: at 19.0.1-rc.1: the content reads back") for n in names)
    for stop in ("18.0.1", "19.0.0", "19.0.1-rc.1"):                          # test 2 checks at every release
        assert any(n.startswith(f"18.0.0 one release at a time to 19.0.1-rc.1: at {stop}: the content reads back") for n in names)
    assert not any(n.startswith("18.0.0 straight to 19.0.1-rc.1: at 18.0.1") for n in names)    # test 1 checks only at the end
    # the newest goes one release up; the way back from a DR pack is the lifecycle test's (D1260): never eax rollback,
    # and no DR pack made or restored here
    assert not any(" rollback" in w for w in words)
    assert not any(" dr-pack " in w for w in words) and not any(w.endswith(("eax-dr.sh", "eax-dr.ps1")) for w in words)
    assert not any(r["name"].startswith("6 ") for r in t.results)


def test_a_release_whose_eax_knows_latest_uses_it(monkeypatch, tmp_path):
    folder = tmp_path / "inst-upgrade-test"
    t = UT.Test(folder, tmp_path / "rep", True, run=None)
    seen = []

    def fake(cmd, cwd, env, seconds):
        seen.append(cmd)
        if cmd[:2] == ["git", "clone"]:
            (folder / "work" / "updates").mkdir(parents=True, exist_ok=True)
        if "latest" in cmd:
            (folder / "work" / "updates" / "installed.json").write_text('{"version": "21.0.0"}')
        if cmd[-2:] == ["help", "upgrade"]:
            return 0, "### upgrade [latest] ...\n$ {eax} upgrade latest"
        return 0, "READY: the smoke test passed\n" if ("--silent" in cmd or "/silent" in cmd) else "ok"
    t.run_ = fake
    monkeypatch.setattr(UT, "features_there", lambda f, state, frm, env: {"migration": UT.newest_migration(), "checked": []})
    UT.straight(t, "20.0.0", "21.0.0", ["20.0.1", "21.0.0"])
    words = [" ".join(c) for c in seen]
    assert any("upgrade latest --channel rc --dr-test smoke --test smoke --yes" in w for w in words)
    assert not any("upgrade --from" in w for w in words)


def test_help_and_the_full_test_say_so():
    help_txt = (ROOT / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    assert "### upgrade [latest] [--from <version>]" in help_txt and "$ {eax} upgrade latest" in help_txt
    assert "the last three releases" in " ".join(help_txt.split())


def test_both_the_command_line_and_the_website_list_each_upgrade_proved(tmp_path):
    """Owner, 14 Dec 2026, 17:04: "Ensure both the command line and the website tests show that last 3 release upgrades
    were tested": the upgrade test's report lists each path; the full test's summary (its page, the console and the
    Self-test page's Summary tab) shows them."""
    from eaxcli import fullreport as FR
    t = UT.Test(tmp_path / "f", tmp_path / "upgrade-test-x", True, run=None)
    t.upgrades = [{"from": "19.0.1", "how": "one release up and back", "route": "19.0.1 -> 19.0.2 -> 19.0.1", "passed": True},
                  {"from": "19.0.0", "how": "straight to the latest", "route": "19.0.0 -> 19.0.1 -> 19.0.2", "passed": True},
                  {"from": "19.0.0", "how": "one release at a time", "route": "19.0.0 -> 19.0.1 -> 19.0.2", "passed": True},
                  {"from": "18.0.1", "how": "straight to the latest", "route": "18.0.1 -> 19.0.0 -> 19.0.1 -> 19.0.2", "passed": False},
                  {"from": "18.0.1", "how": "one release at a time", "route": "18.0.1 -> 19.0.0 -> 19.0.1 -> 19.0.2", "passed": True}]
    t.rec("1 which upgrades", True)
    UT.write_report(t, "19.0.1, 19.0.0, 18.0.1", "19.0.2", "")
    md = (tmp_path / "upgrade-test-x" / "report.md").read_text()
    assert "## The upgrades proved: to 19.0.2, from 19.0.1, 19.0.0, 18.0.1" in md and "| 18.0.1 | straight to the latest |" in md
    m = FR.part_summary(tmp_path / "upgrade-test-x", "upgrade", "Upgrade test")
    assert len(m["upgrades"]) == 5
    card = FR.more_card(m, None)
    assert "The upgrades proved: to 19.0.2, from 19.0.1, 19.0.0, 18.0.1" in card and "18.0.1 -&gt; 19.0.0" in card
    lines = FR.upgrades_lines({"more": [m]})
    assert lines[1] == "The upgrades proved: to 19.0.2, from 19.0.1, 19.0.0, 18.0.1"
    assert any(ln.strip().startswith("FAILED  18.0.1 to 19.0.2, straight to the latest") for ln in lines)
    assert "The upgrades proved: to 19.0.2, from" in "\n".join(FR.console({"more": [m]}))
    jsx = (ROOT / "services" / "web" / "src" / "FullSummary.jsx").read_text(encoding="utf-8")
    assert "(m.upgrades || []).length > 0" in jsx and "The upgrades proved: to {m.upgraded_to" in jsx


def test_before_publishing_it_upgrades_the_last_two_releases_to_this_code(monkeypatch, tmp_path):
    """D1195 (owner, 14 Dec 2026, 17:08: "We can take the last 2 published releases and the latest code from github not
    published ... So last 2 releases and whatever is on main branch"): no candidate published, so the two newest releases
    go to this code, its images built here once; nothing is skipped."""
    folder = tmp_path / "inst-upgrade-test"
    t = UT.Test(folder, tmp_path / "rep", True, run=None)
    seen, at = [], {"v": ""}
    here = UT.version()

    def fake(cmd, cwd, env, seconds):
        seen.append(cmd)
        if cmd[:2] == ["git", "clone"]:
            at["v"] = cmd[cmd.index("--branch") + 1][1:]
            (folder / "work" / "updates").mkdir(parents=True, exist_ok=True)
            (folder / "work" / "updates" / "installed.json").write_text(f'{{"version": "{at["v"]}"}}')
        if "upgrade" in cmd and "--to" in cmd:
            (folder / "work" / "updates" / "installed.json").write_text(f'{{"version": "{cmd[cmd.index("--to") + 1]}"}}')
        if cmd[:2] == ["git", "ls-remote"]:
            return 0, "abc\trefs/heads/main"
        if cmd[:2] == ["git", "rev-parse"]:
            return 0, "abc"
        if cmd[:2] == ["git", "status"]:
            return 0, ""
        return 0, "READY: the smoke test passed\n" if ("--silent" in cmd or "/silent" in cmd) else "ok"
    t.run_ = fake
    monkeypatch.setattr(UT, "launcher", lambda: ["eax"])
    monkeypatch.setattr(UT, "build_args", lambda: ["docker", "compose", "build"])
    monkeypatch.setattr(UT, "features_there", lambda f, state, frm, env: {"migration": UT.newest_migration(), "checked": []})
    published = rel("18.0.1", "19.0.0", "19.0.1")
    assert UT.to_code_starts(published, "19.0.2") == ["19.0.1", "19.0.0"]
    assert UT.path_from(published, "19.0.0", UT.CODE) == ["19.0.1", UT.CODE]
    UT.run_all_to_code(t, ["19.0.1", "19.0.0"], published)
    assert all(r["ok"] is not False for r in t.results), [r for r in t.results if r["ok"] is False]
    words = [" ".join(c) for c in seen]
    assert any(" build" in w for w in words[:6])                                   # this code's images, built once, first
    assert sum(1 for w in words if w.endswith(" build")) == 1
    clones = [w.split("--branch ")[1].split()[0] for w in words if w.startswith("git clone")]
    assert clones == ["v19.0.1", "v19.0.0", "v19.0.0"]                             # 19.0.1 once, 19.0.0 by both paths
    assert sum(1 for w in words if "deploy_repo.py --to" in w) == 3                # each path ends on this code
    assert [w.split("upgrade --from ")[1].split(" --channel")[0] for w in words if "upgrade --from" in w] == \
        ["19.0.0 --to 19.0.1", "19.0.0 --to 19.0.1"]                               # the published release on the way
    assert [u["how"] for u in t.upgrades] == ["straight to this code", "straight to the latest", "one release at a time"]
    assert all(u["passed"] for u in t.upgrades) and t.upgrades[0]["route"].startswith("19.0.1 -> main (" + here)
    names = [r["name"] for r in t.results]
    assert any(n.startswith("19.0.0 one release at a time to main") and ": at 19.0.1: the content reads back" in n for n in names)
    assert "the code tested is GitHub's main, committed" in names


def test_from_a_release_you_choose_all_the_way_up_to_main(monkeypatch, tmp_path):
    """D1195 (owner, 14 Dec 2026, 17:16: "allow upgrades testing to be done from a given source version all the way upto
    latets"; "latest being main"): eax test upgrade --from 18.0.0 goes through every published release after it to this
    code, straight and one release at a time; a release that is not published, or older than 14.8.0, is refused."""
    monkeypatch.setattr(UT, "WORK", tmp_path)
    monkeypatch.setattr(UT, "ROOT", tmp_path)
    monkeypatch.setattr(UT, "upgrade_folder", lambda root=None: tmp_path / "x-upgrade-test")
    monkeypatch.setattr(UT, "code_label", lambda: "main (19.0.2, abc)")
    chosen = []
    monkeypatch.setattr(UT, "run_all_to_code", lambda t, starts, published: chosen.append(starts))
    published = rel("17.1.1", "18.0.0", "18.0.1", "19.0.0", "19.0.1", "19.0.2")         # even once this version is out
    monkeypatch.setattr(UT, "version", lambda: "19.0.2")
    UT.main(["--from", "18.0.0"], published=published)
    assert chosen == [["18.0.0"]]
    assert UT.path_from(published, "18.0.0", UT.CODE) == ["18.0.1", "19.0.0", "19.0.1", "19.0.2", UT.CODE]
    assert UT.main(["--from", "18.0.5"], published=published) == 1                       # not published
    assert UT.main(["--from", "14.5.0"], published=published + rel("14.5.0")) == 1       # older than 14.8.0
    assert chosen == [["18.0.0"]]


def test_the_self_test_page_gives_the_upgrade_commands():
    jsx = (ROOT / "services" / "web" / "src" / "TestRuns.jsx").read_text(encoding="utf-8")
    assert "<code>eax test upgrade</code>" in jsx and "<code>eax test upgrade --from 18.0.0</code>" in jsx
    assert "Not tested on this page: backups, disaster recovery and upgrades" in jsx
    # on the page where testing starts, beside the smoke, quick and full tests (owner, 14 Dec 2026, 17:19)
    choices = jsx[jsx.index('<div className="self-test-choices">'):jsx.index("self-test-elsewhere")]
    assert "<h3>Upgrade test</h3>" in choices and "eax test upgrade --from 18.0.0" in choices
    help_txt = " ".join((ROOT / "eaxcli" / "help.txt").read_text(encoding="utf-8").split())
    assert "$ {eax} test upgrade --from 18.0.0" in help_txt and "all the way up to this code (main)" in help_txt
