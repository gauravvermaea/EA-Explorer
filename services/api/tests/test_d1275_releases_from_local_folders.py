"""D1275: the upgrade, release pack and lifecycle tests read the published releases from the local repositories, never
GitHub (the full test of 26 Dec 2026: all three stopped at "GitHub refused: its limit on calls without a sign-in is
reached until 06:20 UTC"; owner, 08:10: "dont rely on github just copy data from local folder").

What can be abused here, each tested: a tag only in the code repository (not yet published) offered as a release; a
release's deploy files taken from GitHub when the local deploy repository has them; the mirror answering anything
but the releases list, or to another machine (it listens on 127.0.0.1 only); a site's updater reading local folders
(only the tests set EAX_RELEASES_LOCAL).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from eaxcli import releases as R  # noqa: E402

pytestmark = pytest.mark.skipif(not shutil.which("git"), reason="needs git")


def _repo(folder: Path, tags: list[str], notes: dict[str, str] | None = None) -> Path:
    folder.mkdir(parents=True)
    run = lambda *a: subprocess.run(["git", *a], cwd=folder, check=True, capture_output=True)  # noqa: E731
    run("init", "-q")
    run("config", "user.email", "t@example.invalid")
    run("config", "user.name", "t")
    for tag in tags:
        v = tag.lstrip("v")
        (folder / "releases").mkdir(exist_ok=True)
        (folder / "releases" / f"{v}.md").write_text((notes or {}).get(v, f"# {v}\n"), encoding="utf-8")
        run("add", "-A")
        run("commit", "-q", "-m", v)
        run("tag", tag)
    return folder


@pytest.fixture
def local(tmp_path, monkeypatch):
    code = _repo(tmp_path / "EA-Enterpise", ["v19.0.1", "v19.5.0", "v19.6.0", "v19.6.1", "v20.0.0-rc.1", "not-a-version"],
                 {"19.6.0": "# 19.6.0\nthe notes"})
    _repo(tmp_path / "EA-Explorer-Deploy", ["v19.0.1", "v19.5.0", "v19.6.0", "v20.0.0-rc.1"])
    monkeypatch.setenv(R.LOCAL_DEPLOY, "x")
    monkeypatch.delenv(R.LOCAL_DEPLOY)
    monkeypatch.setenv(R.LOCAL, str(code))
    return code


def test_the_releases_come_from_the_local_repositories_tagged_in_both(local, monkeypatch):
    def never(url):
        raise AssertionError(f"GitHub asked: {url}")
    monkeypatch.setattr(R, "_get_json", never)
    rel = R.github_releases(R.DEFAULT_REPO)
    assert [r["version"] for r in rel] == ["20.0.0-rc.1", "19.6.0", "19.5.0", "19.0.1"]     # 19.6.1: not in the deploy repo
    assert rel[0]["prerelease"] is True and rel[1]["notes"] == "# 19.6.0\nthe notes" and rel[1]["tag"] == "v19.6.0"
    assert [r["version"] for r in R.offered_releases(R.DEFAULT_REPO, "prod")] == ["19.6.0", "19.5.0", "19.0.1"]


def test_without_the_tests_setting_it_github_is_asked(monkeypatch):
    monkeypatch.delenv(R.LOCAL, raising=False)
    asked = []
    R.github_releases(R.DEFAULT_REPO, fetcher=lambda url: asked.append(url) or [])
    assert asked and asked[0].startswith(R.GITHUB_API) and R.local_folders() is None


def test_a_missing_deploy_repository_is_said(local, monkeypatch, tmp_path):
    monkeypatch.setenv(R.LOCAL_DEPLOY, str(tmp_path / "nowhere"))
    with pytest.raises(R.ReleaseError, match="is not a git repository here"):
        R.github_releases(R.DEFAULT_REPO)


def test_the_deploy_files_are_cloned_from_the_local_repository(local, tmp_path):
    src = R.deploy_source("https://github.com/gauravvermaea/EA-Explorer-Deploy", "v19.5.0")
    assert src.startswith("file://") and src.endswith("EA-Explorer-Deploy")
    dest = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--branch", "v19.5.0", src, str(dest)], check=True, capture_output=True)
    assert (dest / "releases" / "19.5.0.md").is_file()
    assert R.deploy_source("https://example.invalid/deploy", "v19.6.1") == "https://example.invalid/deploy"   # not there


def test_the_mirror_answers_the_releases_list_only_and_only_here(local, monkeypatch):
    monkeypatch.setenv("EAX_GITHUB_API", "x")
    monkeypatch.delenv("EAX_GITHUB_API")
    url = R.serve_mirror()
    assert url.startswith("http://127.0.0.1:")
    with urllib.request.urlopen(f"{url}/repos/gauravvermaea/EA-Explorer/releases?per_page=100&page=1", timeout=10) as r:
        rows = json.loads(r.read())
    assert [x["tag_name"] for x in rows] == ["v20.0.0-rc.1", "v19.6.0", "v19.5.0", "v19.0.1"]
    assert rows[0]["prerelease"] is True and rows[1]["draft"] is False and rows[1]["body"].endswith("the notes")
    with urllib.request.urlopen(f"{url}/repos/gauravvermaea/EA-Explorer/releases?per_page=100&page=2", timeout=10) as r:
        assert json.loads(r.read()) == []
    for bad in ("/", "/repos/a/b/tags", "/etc/passwd", "/repos/a/b/releases/../../x"):
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(url + bad, timeout=10)
        assert e.value.code == 404
    # an older release's updater reading it as it reads GitHub (EAX_GITHUB_API): the same releases
    def as_github(u):
        with urllib.request.urlopen(u.replace(R.GITHUB_API, url), timeout=10) as r:
            return json.loads(r.read())
    got = R.github_releases(R.DEFAULT_REPO, fetcher=as_github)
    assert [x["version"] for x in got] == ["20.0.0-rc.1", "19.6.0", "19.5.0", "19.0.1"]


def test_use_local_points_the_commands_started_at_the_mirror(local, monkeypatch):
    import os
    for k in (R.LOCAL, "EAX_GITHUB_API"):
        monkeypatch.setenv(k, "x")          # recorded, so the test leaves the environment as it found it
        monkeypatch.delenv(k)
    R.use_local(local)
    assert os.environ[R.LOCAL] == str(local) and os.environ["EAX_GITHUB_API"].startswith("http://127.0.0.1:")


def test_the_three_tests_and_the_release_pack_read_locally():
    E = ROOT / "eaxcli"
    for name in ("upgrade_test.py", "lifecycle_test.py", "releasepack_test.py"):
        s = (E / name).read_text(encoding="utf-8")
        i = s.index("R.use_local(ROOT)")
        assert i < s.index("R.github_releases(R.DEFAULT_REPO)", i), name
    for name, where in (("upgrade_test.py", 'R.deploy_source(DEPLOY_REPO, f"v{frm}")'),
                        ("lifecycle_test.py", 'R.deploy_source(UT.DEPLOY_REPO, f"v{life.n}")'),
                        ("releasepack.py", "R.deploy_source(DEPLOY_REPO, tag)")):
        assert where in (E / name).read_text(encoding="utf-8"), name


def test_a_versions_code_is_fetched_from_the_local_repository(local, tmp_path):
    # owner, 26 Dec 2026, 08:32: "we wont get code from github but from the local repo"
    assert R.code_source(R.DEFAULT_REPO) == str(local) and R.code_source(R.DEFAULT_REPO + ".git") == str(local)
    assert R.code_source("https://github.com/someone/else") == "https://github.com/someone/else"   # only our own
    cache = R.cache_repo(tmp_path / "cache.git")
    sha = R.fetch(cache, R.DEFAULT_REPO, "v19.6.0")
    assert R.show(cache, sha, "releases/19.6.0.md").startswith("# 19.6.0")
    assert "refs/tags/v19.6.1" in R.remote_refs(R.DEFAULT_REPO)
    dest = tmp_path / "files"
    R.export(R.DEFAULT_REPO, "v19.5.0", dest)
    assert (dest / "releases" / "19.5.0.md").is_file()


def test_the_upgrade_test_asks_github_nothing_when_local():
    s = (ROOT / "eaxcli" / "upgrade_test.py").read_text(encoding="utf-8")
    i = s.index("def code_on_github")
    body = s[i:s.index("\ndef ", i + 10)]
    assert body.index("if R.local_folders():") < body.index('"git", "ls-remote"') and "return" in body[:body.index('"git", "ls-remote"')]
