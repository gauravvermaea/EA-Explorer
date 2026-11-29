"""Updates (phase 36, D417, D510 to D516): channels, forward only, one release at a time, retry, roll back, schedule.

Everything runs against a local bare git repository made here, with tags on release (v0.18.0, v0.19.0, v0.20.0), rc
(v0.20.0-rc.1, v0.21.0-rc.1) and commits on main; docker compose, the operations helper and the API are fakes.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from eaxcli import releases as R  # noqa: E402
from eaxcli import updater as U  # noqa: E402

pytestmark = pytest.mark.skipif(not shutil.which("git"), reason="git is not installed")


def sh(*args, cwd):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=cwd, check=True,
                   capture_output=True, text=True)


def commit(work: Path, version: str, msg: str, notes: str | None = None) -> None:
    (work / "services" / "api").mkdir(parents=True, exist_ok=True)
    (work / "services" / "api" / "version.toml").write_text(f'version = "{version}"\n')
    (work / "docker-compose.yml").write_text(f"# {version}\n")
    if notes:
        (work / "releases").mkdir(exist_ok=True)
        (work / "releases" / f"{version}.md").write_text(notes)
    if version == "0.20.0":
        (work / "new-in-0.20.txt").write_text("new file\n")
    (work / "CHANGES.txt").write_text(msg + "\n")
    sh("add", "-A", cwd=work)
    sh("commit", "-q", "-m", msg, cwd=work)


@pytest.fixture()
def origin(tmp_path):
    """A bare repository with the three channels."""
    bare, work = tmp_path / "origin.git", tmp_path / "author"
    sh("init", "-q", "--bare", str(bare), cwd=tmp_path)
    sh("init", "-q", "-b", "main", str(work), cwd=tmp_path)
    for v, notes in [("0.18.0", "# 0.18.0\nBatch 2."), ("0.19.0", "# 0.19.0\nThe last set."),
                     ("0.20.0-rc.1", None), ("0.20.0", "# 0.20.0\nThe twentieth."), ("0.21.0-rc.1", "# 0.21.0-rc.1\nTrying.")]:
        commit(work, v, f"version {v}", notes)
        sh("tag", f"v{v}", cwd=work)
    commit(work, "0.21.0", "main: after the rc")
    commit(work, "0.21.0", "main: another change")
    sh("branch", "release", "v0.20.0", cwd=work)
    sh("branch", "rc", "v0.21.0-rc.1", cwd=work)
    sh("push", "-q", str(bare), "main", "release", "rc", "--tags", cwd=work)
    return str(bare)


# ---------------------------------------------------------------- versions
def test_versions_sort_and_compare():
    assert R.newer("0.20.0", "0.20.0-rc.3") and R.newer("0.20.0-rc.2", "0.20.0-rc.1") and R.newer("0.20.0", "0.19.9")
    assert not R.newer("0.19.0", "0.19.0") and not R.newer("nonsense", "0.1.0")
    assert R.base("0.20.0-rc.2") == "0.20.0" and R.is_rc("v0.20.0-rc.2")


def published(monkeypatch, tags=("0.18.0", "0.19.0", "0.20.0-rc.1", "0.20.0", "0.21.0-rc.1"), bodies=None):
    """The repository's GitHub Releases stand in (R5.6-U1): the given tags published, RCs as pre-releases."""
    rel = [{"tag": f"v{v}", "version": v, "title": f"EA Explorer {v}", "notes": (bodies or {}).get(v, ""),
            "date": "2026-11-01T00:00:00Z", "prerelease": R.is_rc(v)} for v in tags]
    monkeypatch.setattr(R, "github_releases", lambda url, fetcher=None: sorted(rel, key=lambda x: R.parse(x["version"]), reverse=True))


def test_each_channel_offers_only_newer_published_releases_with_notes(origin, tmp_path, monkeypatch):
    published(monkeypatch, bodies={"0.20.0": "GitHub's own text for 0.20.0"})
    prod = R.available(origin, "prod", {"version": "0.18.0"}, tmp_path / "c")
    assert [v.version for v in prod] == ["0.19.0", "0.20.0"]                  # no pre-releases, nothing at or below 0.18.0
    assert prod[-1].notes == "GitHub's own text for 0.20.0" and prod[-1].date and prod[-1].title == "EA Explorer 0.20.0"
    assert prod[0].notes.startswith("# 0.19.0") and prod[0].commit            # no text on GitHub: the file at the tag
    rc = R.available(origin, "rc", {"version": "0.19.0"}, tmp_path / "c")
    assert [v.version for v in rc] == ["0.20.0-rc.1", "0.20.0", "0.21.0-rc.1"]
    assert rc[2].notes.startswith("# 0.21.0-rc.1")
    assert R.available(origin, "prod", {"version": "0.20.0"}, tmp_path / "c") == []   # forward only


def test_a_tag_without_a_published_release_is_not_offered(origin, tmp_path, monkeypatch):
    published(monkeypatch, tags=("0.18.0", "0.19.0"))                        # v0.20.0 is tagged but not published
    assert [v.version for v in R.available(origin, "prod", {"version": "0.18.0"}, tmp_path / "c")] == ["0.19.0"]


def test_the_main_branch_is_never_offered(origin, tmp_path, monkeypatch):
    published(monkeypatch)
    assert set(R.CHANNELS) == {"prod", "rc"}
    with pytest.raises(R.ReleaseError, match="never the main branch"):
        R.available(origin, "latest", {"version": "0.19.0", "commit": ""}, tmp_path / "c")
    up = U.Updater.__new__(U.Updater)
    with pytest.raises(R.ReleaseError, match="not a release"):
        up.checkout(origin, "main")
    with pytest.raises(R.ReleaseError, match="not a release"):
        up.checkout(origin, R.tags(origin)["v0.19.0"])                      # a commit id neither


def test_plan_goes_one_release_at_a_time(origin, tmp_path, monkeypatch):
    """D982: only the next release; three behind is three updates."""
    published(monkeypatch)
    offered = R.available(origin, "rc", {"version": "0.18.0"}, tmp_path / "c")
    pick = R.plan(offered)
    assert pick.version == "0.19.0" and pick.steps == ["v0.19.0"]
    assert R.plan(offered, "0.19.0").steps == ["v0.19.0"]
    with pytest.raises(R.ReleaseError, match="One release at a time"):
        R.plan(offered, "0.21.0-rc.1")                                      # never two releases in one go
    with pytest.raises(R.ReleaseError):
        R.plan(offered, "0.17.0")                                           # never backwards
    with pytest.raises(R.ReleaseError):
        R.plan([], "")


def test_nothing_older_than_14_8_0_is_updated():
    assert R.FLOOR == "14.8.0"
    assert R.below_floor("14.8.0") == "" and R.below_floor("15.0.0") == "" and R.below_floor("14.8.1-rc.1") == ""
    assert "older than 14.8.0" in R.below_floor("14.5.0")
    assert "not known" in R.below_floor("")
    v = R.Version(channel="prod", version="15.0.0", ref="v15.0.0")
    with pytest.raises(R.ReleaseError, match="older than 14.8.0"):
        R.plan([v], installed="14.0.0")
    assert R.plan([v], installed="14.8.0").steps == ["v15.0.0"]


def test_the_next_release_is_its_final_version_when_offered():
    vs = [R.Version(channel="rc", version=x, ref="v" + x) for x in ("15.0.0-rc.1", "15.0.0-rc.2", "15.0.0", "15.1.0")]
    assert R.plan(vs).version == "15.0.0"
    assert R.plan(vs[:2]).version == "15.0.0-rc.2"                        # no release yet: its newest RC
    assert R.plan(vs, "15.0.0-rc.1").version == "15.0.0-rc.1"             # an RC of the next release may be asked for


def test_github_releases_reads_the_published_ones_newest_first():
    pages = {1: [{"tag_name": "v1.0.0", "name": "One", "body": "b1", "published_at": "2026-01-01T00:00:00Z", "draft": False, "prerelease": False},
                 {"tag_name": "v1.2.0", "name": "", "body": None, "published_at": "2026-03-01T00:00:00Z", "draft": True, "prerelease": False},
                 {"tag_name": "nightly", "name": "n", "body": "", "published_at": "", "draft": False, "prerelease": True},
                 {"tag_name": "v1.1.0-rc.1", "name": "rc", "body": "", "published_at": "2026-02-01T00:00:00Z", "draft": False, "prerelease": True}]
             + [{"tag_name": f"v0.{i}.0", "name": "", "body": "", "published_at": "", "draft": False, "prerelease": False} for i in range(96)],
             2: [{"tag_name": "v1.1.0", "name": "", "body": "", "published_at": "2026-02-10T00:00:00Z", "draft": False, "prerelease": False}]}
    asked = []

    def fetch(url):
        asked.append(url)
        assert url.startswith("https://api.github.com/repos/gauravvermaea/EA-Explorer/releases?per_page=100&page=")
        return pages.get(int(url.rsplit("=", 1)[1]), [])
    got = R.github_releases("https://github.com/gauravvermaea/EA-Explorer.git", fetch)
    assert [r["tag"] for r in got[:3]] == ["v1.1.0", "v1.1.0-rc.1", "v1.0.0"]     # the draft and "nightly" left out
    assert len(asked) == 2 and got[2]["title"] == "One" and got[1]["prerelease"]
    prod = R.offered_releases("https://github.com/gauravvermaea/EA-Explorer", "prod", fetch)
    assert "v1.1.0-rc.1" not in [r["tag"] for r in prod] and prod[0]["tag"] == "v1.1.0"
    with pytest.raises(R.ReleaseError, match="github.com"):
        R.github_releases("https://git.acme.test/eax", fetch)


def test_github_unreachable_or_limited_is_said_in_words(monkeypatch):
    import io
    import urllib.error
    import urllib.request

    def limited(req, timeout=20):
        raise urllib.error.HTTPError(req.full_url, 403, "rate limited", {"X-RateLimit-Reset": "1800000000"}, io.BytesIO(b""))
    monkeypatch.setattr(urllib.request, "urlopen", limited)
    with pytest.raises(R.ReleaseError, match="limit on calls without a sign-in"):
        R._real_get_json("https://api.github.com/repos/a/b/releases")

    def down(req, timeout=20):
        raise urllib.error.URLError("no route")
    monkeypatch.setattr(urllib.request, "urlopen", down)
    with pytest.raises(R.ReleaseError, match="cannot be reached"):
        R._real_get_json("https://api.github.com/repos/a/b/releases")
    out = __import__("io").StringIO()
    monkeypatch.setattr(R, "_get_json", R._real_get_json)
    monkeypatch.setattr(sys, "stdout", out)
    assert R.main(["published", "https://github.com/a/b", "prod"]) == 1
    assert "cannot be reached" in json.loads(out.getvalue())["error"]


def test_export_writes_one_versions_files(origin, tmp_path):
    sha = R.export(origin, "v0.19.0", tmp_path / "out")
    assert len(sha) == 40 and '"0.19.0"' in (tmp_path / "out" / "services" / "api" / "version.toml").read_text()


def test_the_support_policy_is_the_same_in_the_api():
    sys.path.insert(0, str(REPO / "services" / "api"))
    from eax import releases_policy as P
    rel = ["0.17.0", "0.18.0", "0.18.1", "0.19.0", "0.20.0-rc.1"]
    for v in ["0.17.0", "0.18.1", "0.19.0", "0.20.0-rc.1", "0.19.0-rc.2", "0.21.0", "x"]:
        assert P.supported(v, rel) == R.supported(v, rel), v
    assert R.supported("0.17.0", rel)[0] is False and R.supported("0.18.0", rel)[0] is True
    assert R.supported("0.19.0-rc.2", rel)[0] is False                      # its release is out


# ---------------------------------------------------------------- the updater
class FakeEnv(U.Env):
    def __init__(self, root, fail_builds=0, fail_health_at=""):
        super().__init__(root, "eaxtest")
        self.calls, self.fail_builds, self.fail_health_at = [], fail_builds, fail_health_at
        self.backups, self.restores = [], []

    def compose(self, args, log=None, timeout=3600):
        self.calls.append(args[0])
        if args[0] == "build" and self.fail_builds:
            self.fail_builds -= 1
            raise U.UpdateError("docker compose build failed (exit 1)")

    def ops(self, method, path, body=None, timeout=30):
        if path == "/backups/backup":
            name = f"2026-backup-{len(self.backups) + 1}"
            self.backups.append((name, body))
            self._last = name
            return {"started": True}
        if path == "/backups":
            return {"state": {"busy": False, "result": {"status": "ok", "name": getattr(self, "_last", "")}}}
        if path == "/backups/restore":
            self.restores.append(body)
            return {"restore": "r1"}
        if path.startswith("/restores/"):
            return {"status": "ok"}
        raise AssertionError(path)

    def heartbeat(self):
        toml = (self.root / "services" / "api" / "version.toml").read_text()
        v = toml.split('"')[1]
        if v == self.fail_health_at:
            return {"version": "old", "versions_match": False, "status": "warning"}
        return {"version": v, "versions_match": True, "status": "ok"}

    def sleep(self, s):
        pass


@pytest.fixture()
def install(origin, tmp_path):
    """An installation: a git checkout at v0.18.0 with a local change and its work folder."""
    root = tmp_path / "install"
    subprocess.run(["git", "clone", "-q", origin, str(root)], check=True)
    sh("checkout", "-q", "--detach", "v0.18.0", cwd=root)
    (root / "work").mkdir()
    (root / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=laptop\n")
    (root / "docker-compose.yml").write_text("# 0.18.0 with a local change\n")
    (root / "library" / "templates").mkdir(parents=True)
    (root / "library" / "templates" / "mine.docx").write_text("the owner's file")
    return root


def request(u, origin, steps, to, uid="u1"):
    req = {"id": uid, "by": "user_it_admin", "channel": "rc", "to": to, "url": origin, "steps": steps}
    U.write_json(u.dir / uid / "request.json", req)
    return req


def test_an_update_backs_up_then_goes_one_release_at_a_time(install, origin):
    env = FakeEnv(install)
    u = U.Updater(env)
    with pytest.raises(U.UpdateError, match="One release at a time"):       # D982: never two releases in one update
        u.start(request(u, origin, ["v0.19.0", "v0.20.0"], "0.20.0", uid="u0"))
    out = u.start(request(u, origin, ["v0.19.0"], "0.19.0"))
    assert out["status"] == "ok" and [s["status"] for s in out["steps"]] == ["ok"]
    assert env.backups[0][1]["pinned"] and env.backups[0][1]["version"] == "0.18.0"
    assert env.calls == ["build", "up"]
    inst = json.loads((u.dir / "installed.json").read_text())
    assert inst["version"] == "0.19.0" and inst["ref"] == "v0.19.0"
    assert not (install / "work" / "maintenance.json").exists() and not u.current_path.exists()
    hist = json.loads((u.dir / "history.json").read_text())
    assert hist[-1]["status"] == "ok" and hist[-1]["from"]["version"] == "0.18.0"
    code = json.loads((u.dir / "u1" / "code.json").read_text())
    assert "docker-compose.yml" in code["local_changes"]                    # local changes kept in the backup
    assert (install / "library" / "templates" / "mine.docx").exists()


def test_a_failed_step_stops_and_retry_carries_on(install, origin):
    env = FakeEnv(install, fail_builds=1)
    u = U.Updater(env)
    out = u.start(request(u, origin, ["v0.19.0"], "0.19.0"))
    assert out["status"] == "failed" and "Step 1" in out["error"]
    assert (install / "work" / "maintenance.json").exists()                 # the maintenance page stays on
    assert json.loads(u.current_path.read_text())["status"] == "failed"
    with pytest.raises(U.UpdateError):
        U.Updater(env).start(request(u, origin, ["v0.19.0"], "0.19.0", uid="u2"))   # one at a time
    out = U.Updater(env).retry("user_super_admin")
    assert out["status"] == "ok" and json.loads((u.dir / "installed.json").read_text())["version"] == "0.19.0"


def test_rollback_puts_back_the_code_and_the_backup(install, origin):
    env = FakeEnv(install, fail_health_at="0.19.0")
    U.HEALTH_MINUTES = 0
    u = U.Updater(env)
    out = u.start(request(u, origin, ["v0.19.0"], "0.19.0"))
    assert out["status"] == "failed" and "0.19.0" in (install / "CHANGES.txt").read_text()
    out = U.Updater(env).rollback("user_it_admin")
    assert out["status"] == "rolled-back" and out["failed_version"] == "0.19.0"
    assert '"0.18.0"' in (install / "services" / "api" / "version.toml").read_text()
    assert (install / "docker-compose.yml").read_text() == "# 0.18.0 with a local change\n"   # local change back
    assert "version 0.18.0" in (install / "CHANGES.txt").read_text()       # the release's own changes gone
    assert (install / "library" / "templates" / "mine.docx").exists()       # never touched
    assert env.restores[0]["name"] == "2026-backup-1" and env.restores[0]["what"] == "full"
    assert env.restores[0]["version"] == "0.18.0"
    assert json.loads((u.dir / "failed-versions.json").read_text()) == ["0.19.0"]
    assert not (install / "work" / "maintenance.json").exists()
    U.HEALTH_MINUTES = 20


def test_a_backup_that_fails_changes_nothing(install, origin):
    env = FakeEnv(install)
    env.ops = lambda *a, **k: (_ for _ in ()).throw(U.UpdateError("the backup container is not running"))
    u = U.Updater(env)
    out = u.start(request(u, origin, ["v0.19.0"], "0.19.0"))
    assert out["status"] == "not-started" and env.calls == []
    assert '"0.18.0"' in (install / "services" / "api" / "version.toml").read_text()
    assert not (install / "work" / "maintenance.json").exists()


def test_a_folder_that_is_not_a_git_checkout_is_updated_from_the_version_files(install, origin):
    shutil.rmtree(install / ".git")
    env = FakeEnv(install)
    u = U.Updater(env)
    assert u.start(request(u, origin, ["v0.19.0"], "0.19.0"))["status"] == "ok"
    assert '"0.19.0"' in (install / "services" / "api" / "version.toml").read_text()
    assert (install / "work" / "eaexplorer.env").exists() and (install / "library" / "templates" / "mine.docx").exists()


def test_an_installation_from_the_deploy_repository_pulls_the_release_images(install, origin):
    """D973, D982: no code to build: EAX_VERSION moves to the release (a dated copy of the config first) and its
    published images are pulled and named eaexplorer/<image>:<version>; files from the deploy repository's tag."""
    (install / "work" / "eaexplorer.env").write_text("EAX_DEPLOYMENT=laptop\nEAX_IMAGES_FROM=registry\n"
                                                    f"EAX_VERSION=0.18.0\nEAX_DEPLOY_GIT_URL={origin}\n")
    env = FakeEnv(install)
    ran = []
    env.run = lambda cmd, timeout=3600, log=None: ran.append(cmd) or (1 if cmd[:3] == ["docker", "image", "inspect"] else 0)
    u = U.Updater(env)
    assert u.from_registry() and u.files_url("https://example.test/code") == origin
    out = u.start(request(u, "https://example.test/not-used", ["v0.19.0"], "0.19.0"))
    assert out["status"] == "ok" and env.calls == ["up"]                    # nothing built
    assert "EAX_VERSION=0.19.0" in (install / "work" / "eaexplorer.env").read_text()
    assert list((install / "work").glob("eaexplorer.env.*.bak"))
    pulls = [c[-1] for c in ran if c[:2] == ["docker", "pull"]]
    assert pulls[0] == "ghcr.io/gauravvermaea/eaexplorer-api:0.19.0" and len(pulls) == len(U.OURS)
    assert ["docker", "tag", "ghcr.io/gauravvermaea/eaexplorer-api:0.19.0", "eaexplorer/api:0.19.0"] in ran


# ---------------------------------------------------------------- the operations helper: schedule
def _ops_updates(tmp_path, monkeypatch):
    monkeypatch.setenv("EAX_WORK_MOUNT", str(tmp_path / "work"))
    monkeypatch.setenv("EAX_REPO_MOUNT", str(REPO))
    spec = importlib.util.spec_from_file_location("ops_updates", REPO / "services" / "ops" / "updates.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_a_scheduled_update_starts_when_its_time_comes(tmp_path, monkeypatch):
    m = _ops_updates(tmp_path, monkeypatch)
    started = []
    monkeypatch.setattr(m, "_launch", lambda ch, pick, by, rid="": started.append((ch, pick.steps, by, rid)))
    at = (datetime.now(UTC) + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    m._write("scheduled.json", {"id": "s1", "channel": "prod", "to": "0.20.0", "ref": "v0.20.0",
                                "steps": ["v0.19.0", "v0.20.0"], "at": at, "by": "user_it_admin"})
    assert m.scheduler_tick() == "waiting" and not started
    assert m.scheduler_tick(now=datetime.now(UTC).timestamp() + 7200) == "started"
    assert started == [("prod", ["v0.19.0", "v0.20.0"], "user_it_admin", "s1")]
    assert m._read("scheduled.json") is None


def test_times_are_read_plainly(tmp_path, monkeypatch):
    m = _ops_updates(tmp_path, monkeypatch)
    assert m._parse_at("23:59").endswith("Z")
    later = (datetime.now(UTC) + timedelta(days=2)).strftime("%Y-%m-%dT12:00")      # midday: no time zone can move its date
    assert m._parse_at(later).startswith(later[:10])
    with pytest.raises(ValueError):
        m._parse_at("2020-01-01T10:00")
    with pytest.raises(ValueError):
        m._parse_at("tonight")


def test_the_container_scripts_are_quoted(tmp_path, monkeypatch):
    m = _ops_updates(tmp_path, monkeypatch)
    cmd = m._shell("/srv/eax", "abc", "updater", ["run", "--id", "abc", "--by", "o'neil"])
    assert "cp -r eaxcli work/updates/abc/runner/" in cmd and "'o'\\''neil'" in cmd


# ---------------------------------------------------------------- the API's copy of the history
def test_history_rows_are_mapped_safely():
    sys.path.insert(0, str(REPO / "services" / "api"))
    from eax import updates as up
    r = up._row({"id": "u1", "status": "weird", "channel": "nightly", "from": {"version": "0.18.0", "commit": "abc"},
                 "to": "0.19.0", "started": "2026-11-10T20:00:00Z", "steps": [{"ref": "v0.19.0", "status": "ok"}]})
    assert r["status"] == "failed" and r["channel"] == "prod" and r["from_version"] == "0.18.0"
    assert r["started_at"].year == 2026 and json.loads(r["steps"])[0]["ref"] == "v0.19.0"


def test_the_migration_and_the_backup_cover_the_history():
    sql = (REPO / "services" / "api" / "migrations" / "sql" / "0044_updates.sql").read_text()
    assert "core.update_history" in sql and "'0.19.0'" in sql


# ---------------------------------------------------------------- the installation folder (R2.0.1, R2.8)
def test_the_installation_folder_is_found_from_any_of_the_helpers_mounts():
    """"The installation folder is not known" stopped the self-test, updates and deploy on a laptop: the folder now comes
    from any of the installation's files mounted into the helper, else Compose's working_dir label."""
    spec = importlib.util.spec_from_file_location("ops_updates_folder", REPO / "services" / "ops" / "updates.py")
    U = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(U)
    f = U.install_folder
    assert f({"Mounts": [{"Destination": "/eax-repo/docker-compose.yml", "Source": "/home/me/eax/docker-compose.yml"}]}) == "/home/me/eax"
    desk = "/run/desktop/mnt/host/c/Users/gaura/Github/EA-Enterpise"
    assert f({"Mounts": [{"Destination": "/eax-work", "Source": desk + "/work"}]}) == desk
    assert f({"Mounts": [{"Destination": "/eax-repo/services/api/version.toml", "Source": "/srv/eax/services/api/version.toml"}]}) == "/srv/eax"
    win = "C:/Users/gaura/Github/EA-Enterpise"
    assert f({"Mounts": [], "Config": {"Labels": {"com.docker.compose.project.working_dir": "C:\\Users\\gaura\\Github\\EA-Enterpise"}}}) == win
    assert f({"Mounts": []}) == ""
    # R2.49 (owner, 12 Nov 2026): on Windows a short-lived container's working directory must be a Linux path ("the
    # working directory 'C:/Users/...' is invalid"), and /run/desktop/mnt/host/c/... mounted an empty folder ("No module
    # named 'eaxcli'"): the Windows path is the mount's source and /eax-install where the container sees it
    assert f({"Mounts": [{"Destination": "/eax-repo/docker-compose.yml",
                          "Source": "C:\\Users\\gaura\\Github\\EA-Enterpise\\docker-compose.yml"}]}) == win
    assert U.inside(win) == "/eax-install" and U.is_windows(win) and U.inside("/srv/eax") == "/srv/eax"
    assert U.mount_args({"install": win, "inside": U.inside(win)}) == ["-v", f"{win}:/eax-install", "-w", "/eax-install"]
    src = (REPO / "services" / "ops" / "updates.py").read_text(encoding="utf-8")
    assert "label=com.docker.compose.service=ops" in src and "Run eax up (or eax clean-restart)" in src


def test_the_command_centre_runs_in_the_installation_folder_on_windows(monkeypatch):
    """R2.49 (owner, 12 Nov 2026, 19:17: docker logs said "No module named 'eaxcli'"): the Command centre's container
    (which also prepares the test runner for the Self-test page) gets the Windows folder as its mount's source and works
    in /eax-install; a command that starts or stops containers is refused there with the PowerShell line to type."""
    import sys
    sys.path.insert(0, str(REPO))
    spec = importlib.util.spec_from_file_location("ops_cc_windows", REPO / "services" / "ops" / "commandcentre.py")
    cc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cc)
    made = []
    win = "C:/Users/gaura/Github/EA-Enterpise"
    cc.hooks.update(docker=lambda *a, **k: made.append(a) or "", me=lambda: {"project": "eaexplorer", "image": "ops:1",
                                                                             "install": win, "inside": "/eax-install", "windows": True})
    monkeypatch.setattr(cc, "_config_values", lambda: {})
    cc._launch(["test", "--build"], "me", "20261112T171205Z-testbuild-f91d")
    create = next(a for a in made if a[0] == "create")
    assert f"{win}:/eax-install" in create and create[create.index("-w") + 1] == "/eax-install"
    assert "EAX_PERSIST_DIR=/eax-install/persist" in create
    monkeypatch.setattr(cc, "_need", lambda: None)
    with pytest.raises(cc.C.Refused, match=r"PowerShell .*\.\\eax restart"):
        cc.start({"argv": ["restart"], "by": "me", "roles": ["super-admin"]})
