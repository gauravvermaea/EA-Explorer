"""D1363: a full test run on a test server, published from this computer (owner, 30 Dec 2026, 15:36: "when the test is
run on the server, I want to copy the results on this laptop and then publish it to website"): eax publish-results
--from <folder> copies each run's summary here, makes its public copy as the full test does, and publishes the newest
as the full test publishes its own."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from eaxcli import publish_results as P
from eaxcli.core import Failure

REPO = Path(__file__).resolve().parents[3]


def summary(run: str, version: str = "19.6.0") -> dict:
    return {"folder": run, "version": version, "started_at": "2026-12-30T11:36:00Z",
            "finished_at": "2026-12-30T17:00:00Z", "minutes": 324.0, "passed": True,
            "steps": [{"title": "dev check", "minutes": 18.0, "passed": True}],
            "build": {"number": 1500, "commit": "abc1234def", "branch": "main", "changes": False}}


@pytest.fixture
def server(tmp_path):
    """A server's folder as the laptop reads it: work/tests with two runs and a self-test folder."""
    tests = tmp_path / "server" / "work" / "tests"
    for run in ("full-20261229T120046Z", "full-20261230T170000Z"):
        (tests / run).mkdir(parents=True)
        (tests / run / "summary.json").write_text(json.dumps(summary(run)), encoding="utf-8")
        (tests / run / "index.html").write_text("<html>summary</html>", encoding="utf-8")
        (tests / run / "big-video.webm").write_bytes(b"x" * 10)                 # not copied
    (tests / "20261230T120818Z").mkdir()
    return tmp_path / "server"


@pytest.fixture
def here(tmp_path):
    return tmp_path / "laptop", tmp_path / "laptop" / "work"


def test_it_finds_the_runs_wherever_it_is_pointed(server):
    tests = server / "work" / "tests"
    names = ["full-20261229T120046Z", "full-20261230T170000Z"]
    assert [p.name for p in P.runs_in(server)] == names
    assert [p.name for p in P.runs_in(tests)] == names
    assert [p.name for p in P.runs_in(tests / names[1])] == names[1:]
    assert P.runs_in(tests / "20261230T120818Z") == []


def test_it_copies_records_and_publishes_the_newest(server, here, monkeypatch):
    root, work = here
    got = []
    monkeypatch.setattr("eaxcli.published_tests.public", lambda s: {"run": s["folder"].removeprefix("full-")})
    monkeypatch.setattr("eaxcli.published_tests.record", lambda s, dest: (dest.mkdir(parents=True, exist_ok=True),
                        (dest / f"{s['folder'].removeprefix('full-')}.json").write_text("{}"),
                        dest / f"{s['folder'].removeprefix('full-')}.json")[2])
    code = P.main(["--from", str(server)], root=root, work=work, publish=lambda s, kept: got.append((s, kept)) or (True, "on"))
    assert code == 0
    copied = work / "tests" / "full-20261230T170000Z"
    assert (copied / "summary.json").is_file() and (copied / "index.html").is_file()
    assert not (copied / "big-video.webm").exists()                               # only the summary's files
    assert (root / "releases" / "tests" / "20261229T120046Z.json").is_file()
    assert len(got) == 1 and got[0][0]["folder"] == "full-20261230T170000Z"       # the newest published
    assert got[0][1] == root / "releases" / "tests" / "20261230T170000Z.json"


def test_no_push_publishes_nothing(server, here, monkeypatch):
    root, work = here
    monkeypatch.setattr("eaxcli.published_tests.record", lambda s, dest: None)
    called = []
    assert P.main([str(server), "--no-push"], root=root, work=work, publish=lambda *a: called.append(a)) == 0
    assert called == [] and (work / "tests" / "full-20261229T120046Z" / "summary.json").is_file()


def test_a_failed_publish_says_so(server, here, monkeypatch):
    root, work = here
    monkeypatch.setattr("eaxcli.published_tests.public", lambda s: {"run": "x"})
    monkeypatch.setattr("eaxcli.published_tests.record", lambda s, dest: dest / "x.json")
    assert P.main(["--from", str(server)], root=root, work=work, publish=lambda s, k: (False, "not pushed")) == 1


def test_wrong_use_is_refused(tmp_path, here):
    root, work = here
    for bad in ([], ["--from"], ["--no-push"], ["a", "b"], ["--x"]):
        with pytest.raises(Failure):
            P.main(bad, root=root, work=work)
    with pytest.raises(Failure, match="No folder"):
        P.main(["--from", str(tmp_path / "missing")], root=root, work=work)
    (tmp_path / "empty").mkdir()
    with pytest.raises(Failure, match="No full test run"):
        P.main(["--from", str(tmp_path / "empty")], root=root, work=work)


def test_every_form_of_eax_has_it():
    main = (REPO / "eaxcli" / "main.py").read_text(encoding="utf-8")
    assert 'if command == "publish-results":' in main and "publish_results.main(rest)" in main
    assert "|jenkins|publish-results|setup|" in (REPO / "eax.sh").read_text(encoding="utf-8")
    assert '"jenkins", "publish-results", "setup"' in (REPO / "eax.ps1").read_text(encoding="utf-8")
    assert "### publish-results <folder> [--no-push]" in (REPO / "eaxcli" / "help.txt").read_text(encoding="utf-8")
    from eaxcli import command_tests as C
    assert "publish-results" in C.NOT_RUN


def test_kill_asks_for_the_name_and_publishing_runs_on_this_computer_only():
    """kill takes EA Explorer offline: from the Command centre or Jenkins it is an IT Admin's, with the installation's
    name typed (D1361 had it as a plain command); publish-results pushes with this computer's own sign-in."""
    from eaxcli import commands as C
    from eaxcli import jenkins as J
    assert C.kind_of("kill") == "offline" and J.kind("kill") in J.CHANGES_EVERYTHING
    assert C.kind_of("publish-results") == "host" and C.HOST_WHY["publish-results"]
