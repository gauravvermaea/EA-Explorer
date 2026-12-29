"""D1302 (owner, 27 Dec 2026, 14:50: "moving forward every bug fixed need to be logged in github with a release number.
Same goes for feature request and feature discussions"; 15:05: "a script that provides bug or feature and the release it
was done in and logged in, including our open security issues"; 15:06: "moving forward all work will first be published to
github and tracked from there").

tools/github_log.py reads what the repository keeps (decisions, release notes, to-do items, security findings accepted for
now) and posts each as an issue with its labels and release milestone, through gh. What can be abused: text posted where
it should not be, a command run through a shell, a token seen. It posts only to --repo or origin, every value goes to gh as
an argument or on its input (no shell), no token is read; the marker keeps it from posting twice."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("github_log_d1302", REPO / "tools/github_log.py")
G = importlib.util.module_from_spec(spec)
sys.modules["github_log_d1302"] = G
spec.loader.exec_module(G)


def _repo(tmp_path: Path) -> Path:
    (tmp_path / "docs").mkdir()
    (tmp_path / "releases").mkdir()
    (tmp_path / "releases" / "1.0.0.md").write_text("# EA Explorer 1.0.0\n\nRelease 1 (10 Nov 2026): the first.\n", encoding="utf-8")
    (tmp_path / "releases" / "2.0.0.md").write_text("# EA Explorer 2.0.0\n\nRelease of 20 November 2026: more (D4).\n", encoding="utf-8")
    (tmp_path / "releases" / "2.0.0-rc.1.md").write_text("# rc\n\nRelease of 18 November 2026.\n", encoding="utf-8")
    (tmp_path / "releases" / "README.md").write_text("# Releases\n", encoding="utf-8")
    (tmp_path / "docs" / "decisions.md").write_text(
        "# Decision log\n\n| ID | Decision |\n| --- | --- |\n"
        "| D1 | A principle with no date |\n"
        "| D2 | **The login screen crash fixed (owner, 9 Nov 2026: \"it broke\")**: the cause and the fix | 9 Nov 2026 |\n"
        "| D3 | **A new report (owner, 15 Nov 2026)**: what it shows | 15 Nov 2026 |\n"
        "| D4 | Something with no date of its own |\n"
        "| D5 | **A thing done after the last release** | 27 Dec 2026 |\n"
        "| D3 | a second row with the same number is not a second decision |\n", encoding="utf-8")
    (tmp_path / "docs" / "todo.md").write_text(
        "# To do\n\n## Release 20: the videos\n- [ ] Link the demos on the website\n- [x] The how do I links done\n"
        "- [ ] The owner: git push\n- [ ] The export button is broken on Firefox (owner, 21 Nov 2026)\n\n"
        "## Decisions waiting before their phase\n- [ ] Which charts to offer\n\n"
        "## Phase 4 questions (answered 4 Nov 2026)\n- [x] Reports in both formats (D3)\n", encoding="utf-8")
    sec = tmp_path / "services" / "api" / "eax" / "testing"
    sec.mkdir(parents=True)
    (sec / "security_accepted.json").write_text(json.dumps({"accepted": [
        {"id": "zap:10055", "where": "", "reason": "CSP style-src", "until": "2027-02-15", "by": "R5.17"},
        {"id": "bandit:B608", "reason": "accepted for good"}]}), encoding="utf-8")
    return tmp_path


def _by_key(entries):
    return {e.key: e for e in entries}


# ---------------------------------------------------------------- what is read
def test_a_decision_is_a_bug_or_a_feature_with_the_release_it_came_in(tmp_path):
    root = _repo(tmp_path)
    d = _by_key(G.decisions(root))
    assert set(d) == {"D1", "D2", "D3", "D4", "D5"}                                    # D3 once
    assert d["D2"].kind == "bug" and d["D2"].release == "1.0.0" and d["D2"].done
    assert d["D3"].kind == "feature" and d["D3"].release == "2.0.0"                    # not the release candidate
    assert d["D4"].release == "2.0.0"                                                  # the date of the one before it
    assert d["D1"].release == "1.0.0"                                                  # before any date: the first release
    assert d["D5"].release == G.NEXT and d["D5"].milestone() == "Next release"
    assert d["D2"].title == "D2: The login screen crash fixed" and "it broke" in d["D2"].body


def test_releases_are_read_with_their_dates_and_the_decisions_they_name(tmp_path):
    rels = G.releases(_repo(tmp_path))
    assert [r["version"] for r in rels] == ["1.0.0", "2.0.0-rc.1", "2.0.0"]
    assert rels[0]["date"] == (2026, 11, 10) and rels[2]["date"] == (2026, 11, 20) and rels[2]["names"] == {"4"}


def test_to_do_items_are_bugs_requests_or_discussions_and_chores_are_left_out(tmp_path):
    t = {e.title: e for e in G.todo(_repo(tmp_path))}
    assert set(t) == {"Link the demos on the website", "The how do I links done", "Which charts to offer",
                      "The export button is broken on Firefox", "Reports in both formats (D3)"}             # no "The owner: git push"
    assert t["Link the demos on the website"].kind == "feature" and t["Link the demos on the website"].release == "20.0.0"
    assert t["The export button is broken on Firefox"].kind == "bug" and not t["The export button is broken on Firefox"].done
    assert t["The export button is broken on Firefox"].opened == "2.0.0"                    # the release out on 21 Nov
    assert t["Which charts to offer"].kind == "discussion" and not t["Which charts to offer"].done
    q = t["Reports in both formats (D3)"]
    assert q.kind == "discussion" and q.done and not q.close_only and "Ticked in docs/todo.md" in q.body   # a question answered
    assert t["The how do I links done"].done and t["The how do I links done"].release == "20.0.0"


def test_a_ticked_item_is_done_in_the_release_of_the_decision_it_names(tmp_path):
    root = _repo(tmp_path)
    t = {e.title: e for e in G.everything(root)}
    assert t["Reports in both formats (D3)"].release == "2.0.0"


def test_a_to_do_item_keeps_its_key_when_it_is_ticked(tmp_path):
    root = _repo(tmp_path)
    before = {e.title: e.key for e in G.todo(root)}["Link the demos on the website"]
    f = root / "docs" / "todo.md"
    f.write_text(f.read_text(encoding="utf-8").replace("- [ ] Link the demos", "- [x] Link the demos"), encoding="utf-8")
    after = [e for e in G.todo(root) if e.title == "Link the demos on the website"][0]
    assert after.key == before and after.done


def test_every_entry_says_the_release_it_was_opened_in(tmp_path):
    root = _repo(tmp_path)
    d = {e.key: e for e in G.decisions(root)}
    assert d["D3"].opened == "1.0.0" and d["D3"].release == "2.0.0"                    # opened on 15 Nov, done in 2.0.0
    assert "Opened in 1.0.0; done in 2.0.0." in d["D3"].body and "opened-1.0.0" in d["D3"].all_labels()
    rels = G.releases(root)
    assert G.opened_in((2026, 11, 5), rels) == "1.0.0" and G.opened_in(None, rels) == ""


# ---------------------------------------------------------------- the newest full test's tests not passing: open bugs
def _run(tests: Path, name: str, version: str, unit=(), selftest=(), backup=()):
    (tests / name).mkdir(parents=True)
    (tests / name / "summary.json").write_text(json.dumps({
        "folder": name, "version": version, "started_at": "2027-01-05T08:00:00Z",
        "dev": {"unit_failures": list(unit)}, "selftest": {"failed_lines": list(selftest)}, "backup": {"failures": list(backup)},
        "more": [{"title": "Site mirror", "failures": []}]}), encoding="utf-8")


def test_the_newest_runs_tests_not_passing_are_open_bugs_by_name_only(tmp_path):
    tests = tmp_path / "tests"
    _run(tests, "full-20270105T080000Z", "20.0.0",
         unit=["FAILED tests/test_a.py::test_b - AssertionError: password=hunter2 in C:\\Users\\gaura\\x"],
         selftest=["FAILED api: the login check: 500 token=abc /home/eax/app"], backup=["S7: /var/lib/secret"])
    e = {x.title: x for x in G.test_failures(tests)}
    assert set(e) == {"Test not passing: tests/test_a.py::test_b (unit tests)", "Test not passing: api (self-test)",
                      "Test not passing: S7 (backup and restore)"}
    for x in e.values():
        assert x.kind == "bug" and not x.done and x.opened == "20.0.0" and x.release == G.NEXT
        for never in ("hunter2", "abc", "gaura", "/home", "/var", "secret", "failed"):
            assert never not in (x.title + x.body).lower(), never


def test_a_test_passing_again_closes_its_issue(tmp_path):
    tests = tmp_path / "tests"
    _run(tests, "full-20270105T080000Z", "20.0.0", unit=["FAILED tests/test_a.py::test_b - x", "FAILED tests/test_c.py::test_d - y"])
    _run(tests, "full-20270106T080000Z", "20.0.1", unit=["FAILED tests/test_c.py::test_d - y"])
    e = G.test_failures(tests)
    open_ = [x for x in e if not x.close_only]
    gone = [x for x in e if x.close_only]
    assert [x.title for x in open_] == ["Test not passing: tests/test_c.py::test_d (unit tests)"] and open_[0].opened == "20.0.1"
    assert len(gone) == 1 and gone[0].done and "test_a.py::test_b" in gone[0].title
    assert G.test_failures(tmp_path / "none") == []


def test_open_security_items_are_the_ones_accepted_for_now(tmp_path):
    s = G.security(_repo(tmp_path) / "services/api/eax/testing/security_accepted.json")
    assert [e.key for e in s] == ["security-zap:10055"]
    assert s[0].kind == "security" and not s[0].done and "2027-02-15" in s[0].title and "CSP style-src" in s[0].body


def test_since_keeps_the_later_decisions_and_every_open_item(tmp_path):
    root = _repo(tmp_path)
    keys = {e.key for e in G.everything(root, since="2.0.0")}
    assert {"D3", "D4", "D5"} <= keys and "D1" not in keys and "D2" not in keys
    assert "security-zap:10055" in keys and any(k.startswith("todo-") for k in keys)


def test_labels_and_milestone():
    e = G.Entry("D9", "feature", "D9: x", "b", "19.6.0", True)
    assert e.all_labels() == ["enhancement", "eax-log", "release-19.6.0"] and e.milestone() == "19.6.0"


def test_the_whole_repository_reads_without_error():
    entries = G.everything(REPO)
    assert len(entries) > 1000 and {e.kind for e in entries} >= {"bug", "feature", "security"}
    assert len({e.key for e in entries}) == len(entries)


# ---------------------------------------------------------------- posting, with gh faked
class Fake:
    def __init__(self, issues=(), labels=("bug",), milestones=("1.0.0",), private=False):
        self.calls, self.issues, self.labels, self.milestones, self.made = [], list(issues), list(labels), list(milestones), 0
        self.private = private

    def __call__(self, cmd, input=None, capture_output=True, text=True, encoding=None):
        assert isinstance(cmd, list) and cmd[0] == "gh"                           # a list: never a shell
        self.calls.append((cmd, input))
        out = ""
        if cmd[1:3] == ["issue", "list"]:
            out = json.dumps(self.issues)
        elif cmd[1:3] == ["label", "list"]:
            out = json.dumps([{"name": n} for n in self.labels])
        elif cmd[1] == "api" and "milestones?" in cmd[2]:
            out = json.dumps([{"title": t} for t in self.milestones])
        elif cmd[1:3] == ["repo", "view"]:
            out = json.dumps({"isPrivate": self.private})
        elif cmd[1:3] == ["issue", "create"]:
            self.made += 1
            out = f"https://github.com/o/r/issues/{100 + self.made}\n"
        return type("R", (), {"returncode": 0, "stdout": out, "stderr": ""})()


def test_post_makes_labels_milestones_and_issues_and_closes_the_done_ones():
    fake = Fake(issues=[{"number": 7, "state": "CLOSED", "body": "x <!-- eax-log:D1 -->"}])
    entries = [G.Entry("D1", "feature", "D1: old", "b", "1.0.0", True), G.Entry("D2", "bug", "D2: a crash fixed", "body", "2.0.0", True),
               G.Entry("todo-abc", "feature", "Open thing", "b", G.NEXT, False)]
    n = G.post(entries, "o/r", say=lambda *_: None, run=fake, sleep=lambda *_: None)
    assert n == 2                                                                  # D1 already there
    cmds = [c for c, _i in fake.calls]
    assert ["gh", "label", "create", "release-2.0.0", "--repo", "o/r", "--force"] in cmds
    assert ["gh", "label", "create", "eax-log", "--repo", "o/r", "--force"] in cmds
    assert ["gh", "api", "repos/o/r/milestones", "-f", "title=2.0.0"] in cmds
    assert ["gh", "api", "repos/o/r/milestones", "-f", "title=Next release"] in cmds
    create = [(c, i) for c, i in fake.calls if c[1:3] == ["issue", "create"]]
    assert create[0][0][create[0][0].index("--title") + 1] == "D2: a crash fixed"
    assert create[0][0][create[0][0].index("--label") + 1] == "bug,eax-log,release-2.0.0"
    assert create[0][0][create[0][0].index("--milestone") + 1] == "2.0.0"
    assert create[0][1].endswith("<!-- eax-log:D2 -->") and create[0][1].startswith("body")
    closes = [c for c in cmds if c[1:3] == ["issue", "close"]]
    assert len(closes) == 1 and closes[0][3] == "https://github.com/o/r/issues/101" and "Done in 2.0.0." in closes[0]


def test_something_done_since_it_was_posted_is_closed_and_a_passing_test_is_never_posted_new():
    fake = Fake(issues=[{"number": 9, "state": "OPEN", "body": "<!-- eax-log:todo-aaa -->"},
                        {"number": 10, "state": "CLOSED", "body": "<!-- eax-log:todo-bbb -->"},
                        {"number": 11, "state": "OPEN", "body": "<!-- eax-log:test-ddd -->"}])
    entries = [G.Entry("todo-aaa", "feature", "Done thing", "b", G.NEXT, True),
               G.Entry("todo-bbb", "feature", "Closed thing", "b", G.NEXT, True),
               G.Entry("test-ddd", "bug", "Test not passing: x", "", G.NEXT, True, close_only=True),
               G.Entry("test-eee", "bug", "Test not passing: y", "", G.NEXT, True, close_only=True)]
    assert G.post(entries, "o/r", say=lambda *_: None, run=fake, sleep=lambda *_: None) == 0
    closes = [c for c, _i in fake.calls if c[1:3] == ["issue", "close"]]
    assert closes == [["gh", "issue", "close", "9", "--repo", "o/r", "--comment", "Done (ticked in docs/todo.md)."],
                      ["gh", "issue", "close", "11", "--repo", "o/r", "--comment", "Done (passing again in the newest full test)."]]
    assert not [c for c, _i in fake.calls if c[1:3] == ["issue", "create"]]


def test_a_title_that_looks_like_a_flag_or_a_shell_command_stays_one_argument():
    fake = Fake()
    G.post([G.Entry("D3", "bug", "--repo evil/x; rm -rf /", "$(whoami)", "1.0.0", False)], "o/r", say=lambda *_: None, run=fake,
           sleep=lambda *_: None)
    create = [(c, i) for c, i in fake.calls if c[1:3] == ["issue", "create"]][0]
    cmd = create[0]
    assert cmd[cmd.index("--title") + 1] == "--repo evil/x; rm -rf /" and cmd[cmd.index("--repo") + 1] == "o/r"
    assert "$(whoami)" in create[1] and "$(whoami)" not in cmd


def test_the_repository_comes_from_origin_and_must_be_on_github():
    ok = lambda *a, **k: type("R", (), {"stdout": "https://github.com/GauravVermaEA/EA-Explorer.git\n"})()  # noqa: E731
    assert G.origin_repo(REPO, run=ok) == "GauravVermaEA/EA-Explorer"
    ssh = lambda *a, **k: type("R", (), {"stdout": "git@github.com:o/r.git"})()  # noqa: E731
    assert G.origin_repo(REPO, run=ssh) == "o/r"
    other = lambda *a, **k: type("R", (), {"stdout": "https://gitlab.com/o/r.git"})()  # noqa: E731
    with pytest.raises(RuntimeError):
        G.origin_repo(REPO, run=other)


def test_nothing_is_posted_without_post_and_bad_arguments_are_refused(capsys, monkeypatch):
    monkeypatch.setattr(G, "gh", lambda *a, **k: pytest.fail("gh called without --post"))
    assert G.main([]) == 0 and "Nothing posted" in capsys.readouterr().out
    for bad in (["--since", "x; rm"], ["--repo", "a b/c"], ["--since"]):
        with pytest.raises(SystemExit):
            G.main(bad)


def test_no_token_is_read_and_no_shell_is_used():
    src = (REPO / "tools/github_log.py").read_text(encoding="utf-8")
    assert "shell=True" not in src and "GITHUB_TOKEN" not in src and "GH_TOKEN" not in src and "os.system" not in src


def test_the_laptop_script_runs_the_tool_and_checks_for_gh_before_posting():
    ps1 = REPO / "work" / "log-to-github.ps1"
    if not ps1.is_file():
        pytest.skip("work/ is not in this checkout")
    s = ps1.read_text(encoding="utf-8")
    assert "Set-Location" in s and "tools\\github_log.py" in s and "Get-Command gh" in s


# ---------------------------------------------------------------- security work is never public (owner, 15:15)
def test_security_work_is_its_own_kind_wherever_it_comes_from(tmp_path):
    root = _repo(tmp_path)
    f = root / "docs" / "decisions.md"
    f.write_text(f.read_text(encoding="utf-8") + "| D6 | **A CVE in the image fixed** | 20 Dec 2026 |\n"
                 "| D7 | **The XSS in the search box put right** | 21 Dec 2026 |\n", encoding="utf-8")
    t = root / "docs" / "todo.md"
    t.write_text(t.read_text(encoding="utf-8") + "\n## Release 21\n- [ ] Rotate the leaked token\n", encoding="utf-8")
    e = {x.title: x for x in G.everything(root)}
    assert e["D6: A CVE in the image fixed"].kind == "security" and e["D7: The XSS in the search box put right"].kind == "security"
    assert e["Rotate the leaked token"].kind == "security"
    assert e["D2: The login screen crash fixed"].kind == "bug" and e["D3: A new report"].kind == "feature"
    tests = tmp_path / "tests"
    _run(tests, "full-20270105T080000Z", "20.0.0", selftest=["FAILED security: the CSP header: missing"])
    assert [x.kind for x in G.test_failures(tests)] == ["security"]


def test_open_security_work_stays_private_and_is_public_once_fixed():
    """Owner, 15:17: "We will post these private ones when we fix them"."""
    public, private = G.split([G.Entry("D1", "security", "a fixed one", "", "1.0.0", True), G.Entry("D2", "bug", "b", "", "1.0.0", True),
                               G.Entry("security-x", "security", "waiting", "", G.NEXT, False)])
    assert [e.key for e in public] == ["D1", "D2"]                                    # fixed: public, closed
    assert [(e.key, e.close_only) for e in private] == [("security-x", False), ("D1", True)]   # D1 only to close it privately


def test_a_fixed_security_item_closes_its_private_issue():
    fake = Fake(issues=[{"number": 3, "state": "OPEN", "body": "<!-- eax-log:security-x -->"}], private=True)
    _public, private = G.split([G.Entry("security-x", "security", "fixed now", "", "20.0.0", True)])
    assert G.post(private, "o/private", say=lambda *_: None, run=fake, sleep=lambda *_: None) == 0
    assert [c for c, _i in fake.calls if c[1:3] == ["issue", "close"]][0][3] == "3"
    assert not [c for c, _i in fake.calls if c[1:3] == ["issue", "create"]]


def test_security_is_never_posted_to_a_repository_that_is_not_private():
    fake = Fake(private=False)
    with pytest.raises(RuntimeError, match="not private"):
        G.post([G.Entry("security-x", "security", "s", "b", G.NEXT, False)], "o/public", say=lambda *_: None, run=fake,
               sleep=lambda *_: None)
    assert not [c for c, _i in fake.calls if c[1:3] == ["issue", "create"]]
    ok = Fake(private=True)
    assert G.post([G.Entry("security-x", "security", "s", "b", G.NEXT, False)], "o/private", say=lambda *_: None, run=ok,
                  sleep=lambda *_: None) == 1


def test_main_posts_the_public_items_only_and_keeps_security_off_without_a_private_repository(monkeypatch, capsys):
    sent = []
    monkeypatch.setattr(G, "origin_repo", lambda *a, **k: "o/public")
    monkeypatch.setattr(G, "gh", lambda args, **k: "")
    monkeypatch.setattr(G, "post", lambda entries, repo, **k: sent.append((repo, entries)) or 0)
    assert G.main(["--post"]) == 0
    assert len(sent) == 1 and sent[0][0] == "o/public"
    assert not [e for e in sent[0][1] if e.kind == "security" and not e.done]                     # nothing open and secret
    assert "kept off GitHub until they are fixed" in capsys.readouterr().out


def test_main_refuses_a_security_repository_that_is_public_or_the_same_one(monkeypatch, capsys):
    monkeypatch.setattr(G, "origin_repo", lambda *a, **k: "o/public")
    monkeypatch.setattr(G, "gh", lambda args, **k: "")
    monkeypatch.setattr(G, "post", lambda entries, repo, **k: 0)
    monkeypatch.setattr(G, "is_private", lambda repo, **k: False)
    assert G.main(["--post", "--security-repo", "o/other"]) == 1 and "not private" in capsys.readouterr().out
    assert G.main(["--post", "--security-repo", "o/public"]) == 1 and "must not be the public one" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        G.main(["--post", "--security-repo", "bad name"])


def test_only_posts_the_entries_whose_title_holds_the_text(monkeypatch, tmp_path):
    root = _repo(tmp_path)
    monkeypatch.setattr(G, "ROOT", root)
    monkeypatch.setattr(G, "SECURITY", root / "services/api/eax/testing/security_accepted.json")
    monkeypatch.setattr(G, "TESTS", root / "work/tests")
    monkeypatch.setattr(G, "origin_repo", lambda *a, **k: "o/public")
    monkeypatch.setattr(G, "gh", lambda args, **k: "")
    sent = []
    monkeypatch.setattr(G, "post", lambda entries, repo, **k: sent.append([e.title for e in entries]) or 0)
    assert G.main(["--post", "--only", "link the DEMOS"]) == 0
    assert sent == [["Link the demos on the website"]]


def test_issues_of_items_no_longer_open_here_are_closed_with_every_entry_only():
    # Fix, D1346 (owner, 29 Dec 2026, 08:32: "why do we have 142 issues open, please fix it to be the correct count";
    # 08:33: "Lot of this stuff is fixed ages ago"): an item reworded or tidied away left its first issue open, and a test's
    # issue stayed open once its full test was pruned; with every entry (no --only) they are closed
    issues = [{"number": 20, "state": "OPEN", "body": "<!-- eax-log:todo-old -->"},       # reworded since: gone here
              {"number": 21, "state": "OPEN", "body": "<!-- eax-log:todo-now -->"},       # still open here: kept
              {"number": 22, "state": "OPEN", "body": "<!-- eax-log:test-pruned -->"},    # its full test pruned
              {"number": 23, "state": "OPEN", "body": "<!-- eax-log:D5 -->"},             # a decision: never touched here
              {"number": 24, "state": "CLOSED", "body": "<!-- eax-log:todo-shut -->"}]
    entries = [G.Entry("todo-now", "feature", "Still open", "b", G.NEXT, False)]
    have = {"todo-old": (20, "OPEN"), "todo-now": (21, "OPEN"), "test-pruned": (22, "OPEN"), "D5": (23, "OPEN"),
            "todo-shut": (24, "CLOSED")}
    assert G.stale(entries, have) == [("todo-old", 20), ("test-pruned", 22)]
    fake = Fake(issues=issues)
    G.post(entries, "o/r", say=lambda *_: None, run=fake, sleep=lambda *_: None, tidy=True)
    closes = [c[3] for c, _i in fake.calls if c[1:3] == ["issue", "close"]]
    assert closes == ["20", "22"]
    fake = Fake(issues=issues)                       # --only: a few entries, so nothing else is closed
    G.post(entries, "o/r", say=lambda *_: None, run=fake, sleep=lambda *_: None)
    assert not [c for c, _i in fake.calls if c[1:3] == ["issue", "close"]]
    src = (REPO / "tools" / "github_log.py").read_text(encoding="utf-8")
    assert "post(public, repo, tidy=not only)" in src and "post(secret, secure_repo, tidy=not only)" in src


def test_the_old_checklists_are_ticked_so_their_issues_close():
    # D1346: the to-do items of releases shipped long ago (14.8 to 15, phases 5, 7 and 14, the tests of phase 13.0.x)
    # ticked, their words unchanged so each closes its own issue; today's work stays open
    items = G.todo(REPO)
    old = [e for e in items if "Test phase 8.3 (0.8.4)" in e.title or "Tag v15.0.0 once everything is pushed" in e.title]
    assert old and all(e.done for e in old)
    assert any(not e.done for e in items if "Tutorial M-07" in e.title or "Release 19.10" in e.title)
